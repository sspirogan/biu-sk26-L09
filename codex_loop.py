"""Reduced Codex experiment. Run with the same Python environment as run_loop.py."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import threading
import time

from agy_runner import parse_and_validate_judge
import loop_io

ROOT = Path(__file__).resolve().parent
RUN = ROOT / "runs/codex"
MODEL = "gpt-6-luna"
CMD = ["codex", "exec", "--ephemeral", "--ignore-user-config", "--skip-git-repo-check",
       "--sandbox", "read-only", "--json", "-m", MODEL, "-c", 'model_reasoning_effort="low"',
       "-c", 'web_search="disabled"', "-c", "project_doc_max_bytes=0",
       "--disable", "shell_tool", "--disable", "apps", "--disable", "plugins",
       "--disable", "multi_agent", "-"]
STEPS = [("en_to_fr", "fr"), ("fr_to_he", "he"), ("he_to_en", "en")]
LOCK = threading.Lock()


def freeze(name, data):
    path = RUN / name
    payload = json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    if not path.exists():
        with path.open("x") as file:
            file.write(payload)
    if path.read_text() != payload:
        raise SystemExit(f"Settings changed: {path}")


def call(log, item, stage, prompt, inp):
    rec = dict(item, stage=stage, model=MODEL, prompt=prompt, input_text=inp)
    env = {k: os.environ[k] for k in ("HOME", "PATH", "CODEX_HOME", "TMPDIR") if k in os.environ}
    with tempfile.TemporaryDirectory() as wd, tempfile.TemporaryDirectory() as home:
        source = Path(env.get("CODEX_HOME", Path.home() / ".codex"))
        (Path(home) / "auth.json").symlink_to(source / "auth.json")
        (Path(home) / "models_cache.json").write_bytes((source / "models_cache.json").read_bytes())
        env["CODEX_HOME"] = home
        start = time.monotonic()
        p = subprocess.run(CMD, input=prompt, text=True, capture_output=True, cwd=wd, env=env)
        rec.update(raw_stdout=p.stdout, raw_stderr=p.stderr, exit_code=p.returncode,
                   duration_seconds=round(time.monotonic() - start, 4))
    try:
        if p.returncode:
            raise RuntimeError(f"Codex exited {p.returncode}. See {log}")
        events = [json.loads(line) for line in p.stdout.splitlines() if line.strip()]
        if any(e["type"] in ("error", "turn.failed") or
               e.get("item", {}).get("type") not in (None, "agent_message", "reasoning")
               for e in events):
            raise RuntimeError("Codex error or unexpected tool activity")
        usage, = [e["usage"] for e in events if e["type"] == "turn.completed"]
        out = [e["item"]["text"] for e in events if e["type"] == "item.completed"
               and e["item"]["type"] == "agent_message"][-1].strip()
        if not out or not {"input_tokens", "output_tokens"} <= usage.keys():
            raise ValueError("Missing output or usage")
        rec.update(usage=usage, output_text=out, status="SUCCESS")
        if stage == "judge":
            rec["verdict"] = parse_and_validate_judge(out)
    except Exception as exc:
        loop_io.append_log(log, LOCK, dict(rec, status="ERROR", error=str(exc)))
        raise
    loop_io.append_log(log, LOCK, rec)
    return rec


def run(version):
    prompts, texts, items = loop_io.load_inputs(ROOT, version)
    items = [i for i in items if i["text"] in ("t1", "t2")]
    inputs = {i["id"]: loop_io.apply_noise(texts[i["text"]], i["noise"], i["level"]) for i in items}
    judge = prompts.pop("judge")
    hashes = {n: hashlib.sha256((ROOT / n).read_bytes()).hexdigest()
              for n in ("noise.py", "judge_tools.py", "loop_io.py", "agy_runner.py")}
    freeze("settings.json", dict(command=CMD, cli=subprocess.check_output(
        ["codex", "--version"], text=True, stderr=subprocess.DEVNULL).strip(),
        items=items, inputs=inputs, judge=judge, workers=1, stages=STEPS, hashes=hashes,
        originals={k: texts[k] for k in ("t1", "t2")}, cwd="fresh temporary directory"))
    freeze("isolation.json", dict(home="fresh CODEX_HOME with auth link and local model catalog",
        transport="stdin", runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()))
    freeze(f"translators-{version}.json", prompts)
    log = RUN / f"log-{version}.jsonl"
    csv = ROOT / f"results/codex/{version}.csv"
    state = loop_io.load_log(log)
    loop_io.write_csv(csv, items, state)
    for i in items:
        key = i["id"]
        stages = state.setdefault(key, {})
        original, value = texts[i["text"]], inputs[key]
        for stage, lang in STEPS:
            if stage not in stages:
                stages[stage] = call(log, i, stage, prompts[lang] + "\n\n" + value, value)
            value = stages[stage]["output_text"]
        if "metrics" not in stages:
            import judge_tools
            stages["metrics"] = dict(i, stage="metrics", status="SUCCESS",
                                     metrics=judge_tools.compute_metrics(original, value))
            loop_io.append_log(log, LOCK, stages["metrics"])
        if "judge" not in stages:
            metrics = json.dumps(stages["metrics"]["metrics"])
            prompt = f"{judge}\n\nORIGINAL:\n{original}\n\nFINAL:\n{value}\n\njudge_tools.py metrics:\n{metrics}\n"
            stages["judge"] = call(log, i, "judge", prompt, value)
        print(key, loop_io.write_csv(csv, items, state))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("version", choices=["A", "B"])
    RUN.mkdir(parents=True, exist_ok=True)
    with (RUN / ".lock").open("a") as guard:
        fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
        run(parser.parse_args().version)

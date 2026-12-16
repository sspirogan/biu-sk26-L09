# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "sentence-transformers",
#   "rapidfuzz",
# ]
# ///
"""Run translation-loop experiments with per-stage checkpointing and resume."""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import pathlib
import sys
import threading

import agy_runner
import judge_tools
import loop_io

BASE = pathlib.Path(__file__).resolve().parent
TRANS_MODEL = "gemini-4-hydrogen-low"
JUDGE_MODEL = "gemini-4-hydrogen-medium"


def _run_stage(
    item: dict, stage: str, model: str, prompt: str,
    input_text: str, log_path: pathlib.Path, lock: threading.Lock,
) -> dict:
    res = agy_runner.run_isolated_agy(model, prompt, f"{item['id']}_{stage}")
    env = res["envelope"]
    out_text = env.get("response", "").strip()
    rec = {
        **item, "stage": stage, "status": "SUCCESS", "model": model,
        "input_text": input_text, "output_text": out_text,
        "usage": env.get("usage", {}), "duration_seconds": env.get("duration_seconds"),
        "wall_seconds": res["wall_seconds"], "conversation_id": env.get("conversation_id"),
        "raw_stdout": res["raw_stdout"], "raw_stderr": res["raw_stderr"],
    }
    if stage == "judge":
        rec["verdict"] = agy_runner.parse_and_validate_judge(out_text)
    loop_io.append_log(log_path, lock, rec)
    return rec


def process_item(
    item: dict, orig: str, prompts: dict[str, str], stages: dict[str, dict],
    log_path: pathlib.Path, lock: threading.Lock, stop_event: threading.Event,
) -> dict[str, dict]:
    """Run all missing stages for one (text, condition) item."""
    noisy_input = loop_io.apply_noise(orig, item["noise"], item["level"])
    trans_steps = [("en_to_fr", "fr", None), ("fr_to_he", "he", "en_to_fr"), ("he_to_en", "en", "fr_to_he")]
    for stage, pkey, prev in trans_steps:
        if stop_event.is_set():
            raise RuntimeError("Stopped due to fatal quota/auth error")
        if stage not in stages:
            inp = noisy_input if prev is None else stages[prev]["output_text"]
            stages[stage] = _run_stage(
                item, stage, TRANS_MODEL, f"{prompts[pkey]}\n\n{inp}", inp, log_path, lock
            )

    final_text = stages["he_to_en"]["output_text"]
    if "metrics" not in stages:
        m = judge_tools.compute_metrics(orig, final_text)
        m_rec = {**item, "stage": "metrics", "status": "SUCCESS", "metrics": m}
        loop_io.append_log(log_path, lock, m_rec)
        stages["metrics"] = m_rec

    if stop_event.is_set():
        raise RuntimeError("Stopped due to fatal quota/auth error")
    if "judge" not in stages:
        m_json = json.dumps(stages["metrics"]["metrics"])
        j_prompt = (
            f"{prompts['judge']}\n\nORIGINAL:\n{orig}\n\nFINAL:\n{final_text}\n\n"
            f"judge_tools.py metrics:\n{m_json}\n"
        )
        stages["judge"] = _run_stage(item, "judge", JUDGE_MODEL, j_prompt, final_text, log_path, lock)
    return stages


def main() -> None:
    parser = argparse.ArgumentParser(description="Run translation loop experiment.")
    parser.add_argument("--version", required=True, help="Prompt version directory under versions/")
    parser.add_argument("--workers", type=int, default=2, help="Parallel worker count")
    args = parser.parse_args()

    ver = args.version
    prompts, originals, items = loop_io.load_inputs(BASE, ver)
    log_path, csv_path = BASE / f"runs/log-{ver}.jsonl", BASE / f"results/{ver}.csv"
    state = loop_io.load_log(log_path)
    judge_tools._get_model()
    lock, stop_event, failures = threading.Lock(), threading.Event(), []

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = {
            pool.submit(
                process_item, it, originals[it["text"]], prompts,
                state.setdefault(it["id"], {}), log_path, lock, stop_event
            ): it
            for it in items
        }
        for fut in as_completed(futs):
            it = futs[fut]
            try:
                state[it["id"]] = fut.result()
            except agy_runner.QuotaOrAuthError as exc:
                stop_event.set()
                for pending in futs:
                    pending.cancel()
                loop_io.append_log(log_path, lock, {**it, "stage": "fatal", "status": "ERROR", "error": str(exc)})
                failures.append((it["id"], str(exc)))
                break
            except Exception as exc:
                loop_io.append_log(log_path, lock, {**it, "stage": "error", "status": "ERROR", "error": str(exc)})
                failures.append((it["id"], str(exc)))

    rows, in_tok, out_tok = loop_io.write_csv(csv_path, items, state)
    print(f"Completed rows: {rows}/{len(items)} | input_tokens={in_tok} | output_tokens={out_tok} | failures={len(failures)}")
    for fid, msg in failures:
        print(f"FAILURE {fid}: {msg}", file=sys.stderr)
    if failures or stop_event.is_set():
        sys.exit(1)


if __name__ == "__main__":
    main()

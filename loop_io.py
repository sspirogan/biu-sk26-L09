"""I/O, JSONL checkpointing, noise application, and CSV export for run_loop."""

import csv
import datetime as dt
import json
import pathlib
import threading

import noise

TEXTS = ("t1", "t2", "t3", "t4")
CONDITIONS: tuple[tuple[str, float | int], ...] = (
    ("none", 0), ("char", 0.2), ("char", 0.4), ("word", 0.2), ("word", 0.4)
)
SEED = 42
CSV_FIELDS = [
    "id", "text", "noise", "level", "cosine_sim", "levenshtein_sim",
    "judge_score", "meaning_preserved", "input_tokens", "output_tokens",
    "cost_usd", "seconds",
]


def load_inputs(base: pathlib.Path, ver: str) -> tuple[dict[str, str], dict[str, str], list[dict]]:
    """Load translator/judge prompts, original texts, and condition items."""
    prompts = {
        "fr": (base / f"versions/{ver}/translator-fr.md").read_text(encoding="utf-8").strip(),
        "he": (base / f"versions/{ver}/translator-he.md").read_text(encoding="utf-8").strip(),
        "en": (base / f"versions/{ver}/translator-en.md").read_text(encoding="utf-8").strip(),
        "judge": (base / "versions/judge.md").read_text(encoding="utf-8").strip(),
    }
    originals = {t: (base / f"texts/{t}.txt").read_text(encoding="utf-8").strip() for t in TEXTS}
    items = [
        {"id": f"{t}_{n}_{lvl}", "text": t, "noise": n, "level": lvl, "seed": SEED}
        for t in TEXTS
        for n, lvl in CONDITIONS
    ]
    return prompts, originals, items


def apply_noise(text: str, noise_type: str, level: float | int) -> str:
    """Apply configured noise to original text before the first translation."""
    if noise_type == "none":
        return text
    fn = noise.char_noise if noise_type == "char" else noise.word_noise
    return fn(text, float(level), SEED)


def load_log(log_path: pathlib.Path) -> dict[str, dict[str, dict]]:
    """Load successful stage records keyed by item_id -> stage."""
    state: dict[str, dict[str, dict]] = {}
    if not log_path.exists():
        return state
    for line in log_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        if rec.get("status") == "SUCCESS":
            state.setdefault(rec["id"], {})[rec["stage"]] = rec
    return state


def append_log(log_path: pathlib.Path, lock: threading.Lock, record: dict) -> None:
    """Thread-safely append one JSONL stage record and flush immediately."""
    record["timestamp"] = dt.datetime.now(dt.timezone.utc).isoformat()
    line = json.dumps(record, ensure_ascii=False)
    with lock:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with log_path.open("a", encoding="utf-8") as fh:
            fh.write(line + "\n")
            fh.flush()


def write_csv(csv_path: pathlib.Path, items: list[dict], state: dict[str, dict[str, dict]]) -> tuple[int, int, int]:
    """Write completed rows to CSV and return (rows, input_tokens, output_tokens)."""
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    total_in, total_out, count = 0, 0, 0
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for item in items:
            st = state.get(item["id"], {})
            if not all(k in st for k in ("en_to_fr", "fr_to_he", "he_to_en", "metrics", "judge")):
                continue
            agi_stages = [st[k] for k in ("en_to_fr", "fr_to_he", "he_to_en", "judge")]
            in_tok = sum((s.get("usage") or {}).get("input_tokens", 0) for s in agi_stages)
            out_tok = sum((s.get("usage") or {}).get("output_tokens", 0) for s in agi_stages)
            secs = round(sum(float(s.get("duration_seconds") or 0.0) for s in agi_stages), 3)
            m, v = st["metrics"]["metrics"], st["judge"]["verdict"]
            writer.writerow({
                "id": item["id"], "text": item["text"], "noise": item["noise"], "level": item["level"],
                "cosine_sim": m["cosine_sim"], "levenshtein_sim": m["levenshtein_sim"],
                "judge_score": v["score"], "meaning_preserved": str(v["meaning_preserved"]).lower(),
                "input_tokens": in_tok, "output_tokens": out_tok, "cost_usd": "", "seconds": secs,
            })
            total_in += in_tok
            total_out += out_tok
            count += 1
    return count, total_in, total_out

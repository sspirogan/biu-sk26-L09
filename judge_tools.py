# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "sentence-transformers",
#   "rapidfuzz",
# ]
# ///
"""Text similarity metrics: Levenshtein similarity and multilingual MiniLM cosine."""

import argparse
from functools import lru_cache
import json
import pathlib
import sys

from rapidfuzz.distance import Levenshtein
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

SELFTEST_TEXTS = {
    "ORIG": "Dr. Cohen did not approve the budget for 2025, because the report arrived late.",
    "R1": "Dr. Cohen did not approve the 2025 budget because the report came late.",
    "R3": "Dr. Kahn approved the budget for 2025, although the report arrived late.",
}


@lru_cache(maxsize=1)
def _get_model() -> SentenceTransformer:
    """Load the SentenceTransformer model once per process."""
    try:
        return SentenceTransformer(MODEL_NAME, device="cpu", local_files_only=True)
    except Exception:
        return SentenceTransformer(MODEL_NAME, device="cpu")


def levenshtein_sim(a: str, b: str) -> float:
    """Compute 1 - Levenshtein distance / max length, handling empty strings."""
    max_len = max(len(a), len(b))
    if max_len == 0:
        return 1.0
    return 1.0 - (Levenshtein.distance(a, b) / max_len)


def cosine_sim(a: str, b: str) -> float:
    """Compute dot product of normalized MiniLM embeddings for a and b."""
    model = _get_model()
    emb = model.encode([a, b], normalize_embeddings=True, show_progress_bar=False)
    return float(emb[0] @ emb[1])


def cosine_dist(a: str, b: str) -> float:
    """Compute 1 - cosine_sim(a, b)."""
    return 1.0 - cosine_sim(a, b)


def compute_metrics(a: str, b: str) -> dict[str, float]:
    """Compute levenshtein_sim, cosine_sim, and cosine_dist for a pair of texts."""
    c_sim = cosine_sim(a, b)
    return {
        "levenshtein_sim": round(levenshtein_sim(a, b), 6),
        "cosine_sim": round(c_sim, 6),
        "cosine_dist": round(1.0 - c_sim, 6),
    }


def run_selftest() -> None:
    """Run built-in comparison on ORIG vs R1 and ORIG vs R3 and print table."""
    orig = SELFTEST_TEXTS["ORIG"]
    rows = []
    for label in ("R1", "R3"):
        m = compute_metrics(orig, SELFTEST_TEXTS[label])
        rows.append((f"ORIG vs {label}", m["levenshtein_sim"], m["cosine_sim"], m["cosine_dist"]))

    print("| Pair | levenshtein_sim | cosine_sim | cosine_dist |")
    print("| --- | ---: | ---: | ---: |")
    for pair, lev, csim, cdist in rows:
        print(f"| {pair} | {lev:.6f} | {csim:.6f} | {cdist:.6f} |")


def main() -> None:
    """Parse CLI arguments and run selftest or compare two UTF-8 text files."""
    parser = argparse.ArgumentParser(description="Compute text similarity metrics.")
    parser.add_argument("file_a", nargs="?", type=pathlib.Path, help="First UTF-8 file")
    parser.add_argument("file_b", nargs="?", type=pathlib.Path, help="Second UTF-8 file")
    parser.add_argument("--selftest", action="store_true", help="Run built-in selftest")
    args = parser.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    if args.selftest:
        run_selftest()
        return

    if args.file_a is None or args.file_b is None:
        parser.error("FILE_A and FILE_B are required unless --selftest is specified")

    text_a = args.file_a.read_text(encoding="utf-8")
    text_b = args.file_b.read_text(encoding="utf-8")
    print(json.dumps(compute_metrics(text_a, text_b), indent=2))


if __name__ == "__main__":
    main()

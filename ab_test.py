"""Paired Monte Carlo sign-flip tests on the reduced Codex experiment."""
import csv
from decimal import Decimal
from pathlib import Path
from random import Random
from statistics import mean, stdev

FOLDER = Path(__file__).resolve().parent / "results/codex"
METRICS = ("judge_score", "cosine_sim")
KEYS = [(text, noise, Decimal(level)) for text in ("t1", "t2")
        for noise, level in (("none", "0"), ("char", "0.2"), ("char", "0.4"),
                             ("word", "0.2"), ("word", "0.4"))]
TRIALS = 10_000
ALPHA = 0.05


def load(path):
    if not path.is_file():
        raise SystemExit(f"Waiting for {path.name}. No report written.")
    rows = {}
    with path.open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            key = row["text"], row["noise"], Decimal(row["level"])
            if key not in KEYS or key in rows:
                raise SystemExit(f"{path.name} has an unexpected or duplicate pair {key}")
            values = {name: Decimal(row[name]) for name in METRICS}
            if values["judge_score"] not in range(1, 6) or not -1 <= values["cosine_sim"] <= 1:
                raise SystemExit(f"Invalid scores for {key}")
            rows[key] = values
    if len(rows) != len(KEYS):
        raise SystemExit(f"{path.name} contains {len(rows)}/10 cases. No report written.")
    return rows


def sign_flip(diffs):
    rng = Random(0)
    observed = sum(diffs)
    hits = 0
    for _ in range(TRIALS):
        flipped = sum(d if rng.getrandbits(1) else -d for d in diffs)
        hits += flipped >= observed
    sd = stdev(diffs)
    effect = f"{mean(diffs)/sd:.4f}" if sd else "Undefined (zero SD)"
    return (hits + 1) / (TRIALS + 1), effect


def main():
    a, b = (load(FOLDER / name) for name in ("A.csv", "B.csv"))
    lines = ["# Codex A/B paired comparison", "",
             "H0 for each metric is that swapping A and B within pairs leaves the joint "
             "distribution unchanged. The one-sided alternative is a positive mean B − A.", "",
             "Ten pairs matched by text, noise and level. Each test uses 10,000 random sign "
             "flips with seed 0. We count flipped sums at least as large as the observed sum and use p = (count + 1) / 10,001. "
             "Effect size is mean B − A divided by the sample SD of paired differences.", "",
             "| Metric | Mean A | Mean B | Mean B − A | One-sided p | Effect size |",
             "|---|---:|---:|---:|---:|---:|"]
    conclusions = ["", "## Conclusion", "", "Each test uses α = 0.05 without adjustment.", ""]
    for metric in METRICS:
        x, y = ([rows[k][metric] for k in KEYS] for rows in (a, b))
        diffs = [v-u for u, v in zip(x, y)]
        p, effect = sign_flip(diffs)
        lines.append(f"| {metric} | {mean(x):.7f} | {mean(y):.7f} | {mean(diffs):.7f} "
                     f"| {p:.6f} | {effect} |")
        decision = ("Reject H0. The data support a higher mean for B." if p < ALPHA else
                    "Do not reject H0. The data do not establish a higher mean for B.")
        conclusions.append(f"- **{metric}** — {decision}")
    conclusions.extend(["", "The ten conditions reuse two texts, limiting generalization."])
    report = "\n".join(lines + conclusions) + "\n"
    (FOLDER / "ab.md").write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()

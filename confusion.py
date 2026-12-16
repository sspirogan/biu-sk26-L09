"""Compare saved Codex A predictions with confirmed review labels. Requires Pillow."""
import csv
from collections import Counter
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parent
folder = root / "results/codex"


def read(path):
    with path.open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    indexed = {r["id"]: r for r in rows}
    if len(indexed) != len(rows) or len(rows) != 10:
        raise ValueError(f"Expected ten unique rows in {path}")
    return indexed


human = read(folder / "human.csv")
mapping = read(root / "runs/codex/human-map.csv")
results = read(folder / "A.csv")
assert human.keys() == mapping.keys() and {m["source_id"] for m in mapping.values()} == results.keys()
methods = {
    "Judge": lambda r: {"true": True, "false": False}[r["meaning_preserved"]],
    "Cosine ≥ 0.85": lambda r: float(r["cosine_sim"]) >= .85,
}
note = "ChatGPT suggested labels and explanations before the reviewer confirmed them."
scope = "The human review was AI-assisted and was not independent."
report = ["# Codex A · Agreement with confirmed labels", "", note + " " + scope, "",
          "Positive means meaning preserved. The judge uses `meaning_preserved` and the cosine rule uses `cosine_sim >= 0.85`.", "",
          "| Method | TP | FP | FN | TN | Accuracy | Precision | Recall |",
          "|---|---:|---:|---:|---:|---:|---:|---:|"]
details = ["", "## Disagreements", ""]
ink = "#16334a"
im = Image.new("RGB", (2800, 1600), "#f6f9fc")
draw = ImageDraw.Draw(im)


def text(x, y, value, size=23, color=ink, bold=False):
    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size*2)
    except OSError:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", size*2, index=int(bold))
    draw.text((2*x, 2*y), str(value), font=font, fill=color, anchor="mm")


def percent(a, b):
    return f"{a/b:.0%}" if b else "N/A"


text(700, 58, "Codex A  ·  Agreement with confirmed labels", 39, bold=True)
text(700, 114, "10 pairs   /   Positive means meaning preserved   /   Rows show review labels", 24)
for index, (method, predict) in enumerate(methods.items()):
    counts = Counter()
    differences = []
    for key, row in human.items():
        result = results[mapping[key]["source_id"]]
        actual = {"yes": True, "no": False}[row["human_kept"]]
        predicted = predict(result)
        kind = ("T" if predicted == actual else "F") + ("P" if predicted else "N")
        counts[kind] += 1
        if actual != predicted:
            reason = f"{key} ({kind})"
            if method.startswith("Cosine") and key == "P04" and kind == "FP":
                reason += (f" scored {result['cosine_sim']}. The final text retains the inventory rollout topic "
                           "but changes warehouses to websites, Clara Vance to Delara Van, and Monday to Friday.")
            differences.append(reason)
    details.append(f"- **{method}** " + (" ".join(differences) or "agreed on all ten pairs."))
    tp, fp, fn, tn = values = [counts[k] for k in ("TP", "FP", "FN", "TN")]
    metrics = [percent(tp+tn, len(human)), percent(tp, tp+fp), percent(tp, tp+fn)]
    report.append("| " + " | ".join([method, *map(str, values), *metrics]) + " |")
    x = 350 + index*700
    text(x, 197, method, 31, bold=True)
    for j, label in enumerate(("Yes", "No")):
        text(x-48+j*235, 261, "Predicted " + label, 21)
        text(x-236, 347+j*134, "Review " + label, 21)
    for j, kind in enumerate(("TP", "FN", "FP", "TN")):
        cx, cy = x-48+j%2*235, 347+j//2*134
        color = "#096b62" if kind[0]=="T" else ("#ac481b" if counts[kind] else "#e4ebf2")
        draw.rounded_rectangle(((cx-114)*2,(cy-63)*2,(cx+114)*2,(cy+63)*2),18,fill=color)
        text(cx, cy, f"{kind}   {counts[kind]}", 34, "white" if counts[kind] else ink, True)
    for j, label in enumerate(("Accuracy", "Precision", "Recall")):
        text(x-200+j*200, 593, label, 22)
        text(x-200+j*200, 635, metrics[j], 28, bold=True)
text(700, 710, note, 22)
text(700, 749, scope, 22)
im.resize((1400,800), Image.Resampling.LANCZOS).save(folder / "confusion.png")
(folder / "confusion.md").write_text("\n".join(report + details) + "\n", encoding="utf-8")

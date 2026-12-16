"""Plot the reduced Codex A experiment with Pillow."""
import csv
from pathlib import Path
from statistics import mean
from PIL import Image, ImageDraw, ImageFont

folder = Path(__file__).resolve().parent / "results/codex"
with (folder / "A.csv").open(encoding="utf-8") as source:
    rows = list(csv.DictReader(source))

series = [
    ("cosine_sim", "Cosine similarity", "#1167bb"),
    ("levenshtein_sim", "Levenshtein similarity", "#008574"),
    ("judge_score", "Judge score / 5", "#ce501e"),
]


def scores(kind, level):
    group = [r for r in rows if r["noise"] == (kind if level else "none")
             and float(r["level"]) == level]
    if sorted(r["text"] for r in group) != ["t1", "t2"]:
        raise ValueError(f"Expected t1 and t2 once each for {kind} {level}")
    return [mean(float(r[key]) for r in group) / (5 if key == "judge_score" else 1)
            for key, _, _ in series]


ink = "#182f48"
muted = "#455f74"
image = Image.new("RGB", (3200, 1800), "white")
draw = ImageDraw.Draw(image)


def label(x, y, value, size=24, color=ink, anchor="mm", bold=False):
    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size*2)
    except OSError:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", size*2, index=int(bold))
    draw.text((2*x, 2*y), value, font=font, fill=color, anchor=anchor)


def line(points, color, width=2):
    draw.line([(2*x, 2*y) for x, y in points], fill=color, width=2*width)


def marker(x, y, index, color):
    x, y = x*2, y*2
    box = (x-16, y-16, x+16, y+16)
    if index == 0:
        draw.ellipse(box, fill=color)
    elif index == 1:
        draw.rectangle(box, fill=color)
    else:
        draw.polygon([(x, y-22), (x-20, y+15), (x+20, y+15)], fill=color)


label(800, 60, "Translation quality under noise", 42, bold=True)
label(800, 118, "Codex A  ·  Mean across t1 and t2  ·  Shared no-noise baseline", 25, muted)
for i, (_, name, color) in enumerate(series):
    x = [276, 612, 1040][i]
    line([(x, 185), (x+60, 185)], color, 4)
    marker(x+30, 185, i, color)
    label(x+80, 185, name, anchor="lm")

for kind, left, title in [("char", 120, "Character noise"), ("word", 900, "Word noise")]:
    label(left+310, 266, title, 30, bold=True)
    label(left-20, 309, "Score", 21, muted, "rm")
    for tick in range(6):
        y = 740 - 80*tick
        label(left-20, y, f"{tick/5:.1f}", 22, muted, "rm")
        line([(left, y), (left+620, y)], "#dce4eb" if tick else muted, 1)
    xs = [left+25, left+310, left+595]
    values = [scores(kind, level) for level in (0, .2, .4)]
    print(kind, values)
    for x, percent in zip(xs, (0, 20, 40)):
        label(x, 776, f"{percent}%", 23, muted)
    label(left+310, 836, "Noise level", 25)
    for i, (_, _, color) in enumerate(series):
        points = [(x, 740-400*v[i]) for x, v in zip(xs, values)]
        line(points, color, 4)
        for x, y in points:
            marker(x, y, i, color)

image.resize((1600, 900), Image.Resampling.LANCZOS).save(folder / "noise-A.png")

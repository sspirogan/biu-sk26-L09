# L09 · Does a translator checklist protect meaning?

This individual project compares two prompts on an English → French → Hebrew → English translation loop. It asks how well meaning survives noisy input and whether a silent checklist helps preserve facts.

**Start with the [evaluation](evals.md)** for the findings, limitations and token audit. The [prompt history](prompts/history.md) records how the experiment evolved.

## Codex experiment

The reduced-run fallback uses [an academic abstract](texts/t1.txt) and [a news item](texts/t2.txt) from the original four texts. Both versions used the same ten cases, covering five conditions per text. [Noise](noise.py) was applied once before the first translation with seed 42.

| Input | Levels |
|---|---|
| Clean | 0% |
| Character edits | 20%, 40% |
| Unrelated word replacements | 20%, 40% |

[Version A](versions/A/) requested only a translation. [Version B](versions/B/) added a professional role and a silent check of names, numbers, dates and negations. Only the translator prompts changed.

[The runner](codex_loop.py) used one worker and Codex CLI 0.178.0 with `gpt-6-luna` at low reasoning effort. Each translator and the [judge](versions/judge.md) ran in a fresh, ephemeral, read-only session. Each translator received just its instruction and current input. The judge received the original, final English and local metrics from RapidFuzz and multilingual MiniLM. See [settings and inputs](runs/codex/settings.json) and [isolation settings](runs/codex/isolation.json).

## What happened?

| Mean over ten pairs | [A](results/codex/A.csv) | [B](results/codex/B.csv) | One-sided p |
|---|---:|---:|---:|
| Judge score out of 5 | 2.40 | 2.40 | 0.7481 |
| Cosine similarity | 0.76055 | 0.76219 | 0.4592 |

The [paired sign-flip tests](results/codex/ab.md) did not establish an improvement for B. In A, word noise reduced all three scores more than character noise at both levels. At 40% character noise, mean cosine similarity was still 0.832 while the judge averaged only 2/5.

[![Version A scores by noise type and level](results/codex/noise-A.png)](results/codex/interpretation-A.md)

The judge agreed with all ten [confirmed labels](results/codex/human.csv). The cosine threshold of 0.85 missed a factual error in P04, where warehouses became websites and Monday became Friday. **ChatGPT suggested labels and explanations before the reviewer confirmed them. The human review was AI-assisted and was not independent.** With two texts and one run per condition per version, these results have limited generalizability.

[Agreement report](results/codex/confusion.md) · [Confusion matrices](results/codex/confusion.png) · [All Codex results](results/codex/) · [Raw logs and checkpoints](runs/codex/)

## Reproduce the analysis

Use Python 3.11+ on macOS or Linux with a Helvetica or DejaVu Sans font. From the project root, the following commands regenerate derived reports and charts from the saved CSVs and ID mapping, without translation or judging. Use a disposable copy to keep the original outputs intact.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install Pillow
python plot.py
python confusion.py
python ab_test.py
```

The A/B script requires all ten matched pairs. It tests B > A with 10,000 paired random sign flips and seed 0. The confusion script uses the original confirmed labels, with meaning preserved as the positive class.

### Run fresh translations (optional, consumes quota)

The saved logs already contain completed stages. To run new calls without overwriting them, start in the project root with the virtual environment above active. Use Python 3.13 as in the local runner environment. Install the matching Codex CLI, sign in through ChatGPT and confirm access to the saved model. The runner expects local Codex authentication and a model catalog in the Codex home directory. MiniLM may download on first use.

```bash
python -m pip install sentence-transformers==6.3.0 rapidfuzz==3.14.7
codex --version
codex login status
(
set -e
work=$(mktemp -d)
cp -R *.py texts versions "$work/"
mkdir -p "$work/runs/codex"
cp runs/codex/{settings,isolation,translators-A,translators-B}.json "$work/runs/codex/"
cd "$work"
pwd
python codex_loop.py A && python codex_loop.py B && python ab_test.py
python plot.py
)
```

Use Bash or Zsh. Keep the printed directory path. To resume there after an interruption, rerun the same runner commands. Completed stages are reused, and the frozen settings guard against changes between versions. Seed 42 fixes noise only, so model outputs may vary. For a new human evaluation, shuffle A pairs with seed 1, assign neutral IDs and collect fresh labels before computing agreement. The saved labels apply only to the original outputs.

## Earlier Gemini experiment

Antigravity used `gemini-4-hydrogen-low` for translation and `gemini-4-hydrogen-medium` for judging. Weekly quota exhaustion stopped A at **14 of 20** cases across four texts. Its [partial CSV](results/A.csv) and [stage log](runs/log-A.jsonl) are separate from all Codex comparisons.

## Checkpoint screenshots

| Step | Evidence |
|---|---|
| 4 · Translation loop | [![Step 4](screenshots/step04.png)](screenshots/step04.png) |
| 6 · Metric checks | [![Step 6](screenshots/step06.png)](screenshots/step06.png) |
| 9 · Noise analysis | [![Step 9](screenshots/step09.png)](screenshots/step09.png) |
| 10 · Human review | [![Step 10](screenshots/step10.png)](screenshots/step10.png) |
| 11 · A/B comparison | [![Step 11](screenshots/step11.png)](screenshots/step11.png) |

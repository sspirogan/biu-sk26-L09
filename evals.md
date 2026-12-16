# L09 · Translation loop evaluation

**B did not show a statistically established improvement over A.** The mean judge score stayed flat and cosine similarity rose by only 0.001642.

## Setup and results

The reduced run used two texts (t1 and t2), each clean or with 20% or 40% character or word noise applied once before translation (seed 42). Three translators ran English → French → Hebrew → English. A requested translation only. B added a silent check of names, numbers, dates and negations. A separate judge saw only the original, final text and local metrics.

Both versions used Codex CLI 0.178.0 with one worker and fresh, isolated, read-only `gpt-6-luna` sessions at low reasoning effort for every role. Only the translator instructions changed.

| Metric | [A mean](results/codex/A.csv) | [B mean](results/codex/B.csv) | B − A | One-sided p |
|---|---:|---:|---:|---:|
| Judge (1–5) | 2.40 | 2.40 | 0 | 0.7481 |
| Cosine | 0.760552 | 0.762194 | +0.001642 | 0.4592 |

[Paired tests](results/codex/ab.md) used 10 matched pairs, 10,000 sign flips, seed 0 and α = 0.05. [A noise plot](results/codex/noise-A.png) · [Label agreement](results/codex/confusion.md) · [Confusion matrices](results/codex/confusion.png)

## Where metrics can mislead

- **Levenshtein** penalizes harmless rewording and can reward nearly identical text with a reversed negation.
- **Cosine** scored P04 at 0.892 despite changes to the executive’s name, training day and deployment sites.
- **AI judge** agreement on all ten pairs can overstate reliability when the reference labels are AI-assisted.

## 10/90 audit

| Category | Successful calls | Input tokens | Output tokens | Cost (USD) |
|---|---:|---:|---:|---:|
| Product · A translators | 30 | 282,259 | 5,029 | N/A |
| Testing · A judges, all B, reruns | 50 | 476,976 | 6,797 | N/A |
| Recorded total | 80 | 759,235 | 11,826 | N/A |

Product accounted for **37.3%** of recorded tokens and testing **62.7%**. The [A](runs/codex/log-A.jsonl) and [B](runs/codex/log-B.jsonl) logs count each successful stage once. Two failed A attempts count as testing with usage N/A. No successful stage was repeated. Costs were unavailable.

## Limits and next steps

ChatGPT suggested labels and explanations before the reviewer confirmed them. The human review was AI-assisted and was not independent. Two texts, ten human labels and one run per condition per text and version limit generalization. Future work could add varied texts, repeat runs across seeds and collect independent labels.

**Separate experiment.** Gemini stopped at 14/20 rows because of quota exhaustion. Its results and usage are excluded throughout.

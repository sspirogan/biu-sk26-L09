# Prompt History

## P01

```text
Work only in ~/AI-Course/L09. Step 2 of the translation-loop exercise.

Create texts/t1.txt through t4.txt in UTF-8, each 60–100 English words, about information systems and management:
t1: academic abstract.
t2: short news item.
t3: informal paragraph rich in idioms.
t4: fictional factual report with at least 2 person names, 2 numbers, 1 date and 1 negation.

Use fictitious people and events, no private data.
Verify word counts and required elements. Print only a compact verification table.
Save this exact user prompt as P01 in prompts/history.md.
Do not translate or run experiments yet.
```


## P02

```text
Step 3, in ~/AI-Course/L09.

Create versions/A/translator-fr.md, translator-he.md, translator-en.md.
Each contains one instruction:
"Translate the text you receive from X to Y. Output only the translation."

Directions:
translator-fr: English to French.
translator-he: French to Hebrew.
translator-en: Hebrew to English.

These prompts will be used in separate fresh agy calls, each seeing only its input text. Creating files alone does not register native sub-agents. Do not run translations yet.

Append this exact prompt as P02 to prompts/history.md.
Show the three short file contents.
```


## P03

```text
Step 4, in ~/AI-Course/L09.

Run texts/t1.txt through English → French → Hebrew → English using the version A prompts and three fresh agy --print calls. Use model gemini-4-hydrogen-low for all three calls, without --continue or --resume.

Each translator receives only its instruction and its immediate input text. Prevent access to project files, tools and conversation history; use an isolated temporary working directory. Inspect agy capabilities first. If isolation cannot be ensured, report the limitation instead of claiming a blind run.

Save the original, French, Hebrew and blind final English in runs/t1-loop.md. Preserve raw call outputs and available usage metadata; do not invent token counts or costs.

Then YOU, in this existing session, translate the Hebrew output into English. Append it as "final English (same session)". Compare both finals with the original and briefly explain possible context leakage. Identical results are acceptable; do not force differences.

Append this exact prompt as P03 to prompts/history.md. Run only this one loop, not the full experiment.
```


## P04

```text
Step 5, in ~/AI-Course/L09.

Create or correct noise.py (max 150 lines, standard library only):
- char_noise(text, level, seed): affect a fraction of letters by randomly replacing with a keyboard neighbour, deleting, or swapping with the next letter.
- word_noise(text, level, seed): replace a fraction of words with unrelated English words.
Preserve punctuation. UTF-8. Same seed must give identical output.
CLI: uv run noise.py FILE --type char|word --level 0.2 --seed 42

Demo on texts/t4.txt: char 20%, char 40%, word 20%, word 40%.
Verify repeatability with seed 42 and different output with seed 7.
Save results to runs/noise-check.md.
Append this exact prompt to prompts/history.md using the next number.
No translation calls. Reply briefly.
```


## P05

```text
Step 6, in ~/AI-Course/L09.

Create judge_tools.py, max 150 lines, with inline uv dependencies: sentence-transformers and rapidfuzz.
Functions:
levenshtein_sim(a,b) = 1 - Levenshtein distance / max length; handle empty strings.
cosine_sim(a,b): paraphrase-multilingual-MiniLM-L12-v2, normalized embeddings, dot product.
cosine_dist = 1 - cosine_sim.
Load the model once per process.
CLI: uv run judge_tools.py FILE_A FILE_B prints JSON with all three metrics.

Add --selftest using these exact texts:
ORIG: Dr. Cohen did not approve the budget for 2025, because the report arrived late.
R1: Dr. Cohen did not approve the 2025 budget because the report came late.
R3: Dr. Kahn approved the budget for 2025, although the report arrived late.

Run the selftest, print the actual comparison table, and save it with a short interpretation to runs/metrics-check.md.
Do not force results to match slide examples.
Append this exact prompt as P05 to prompts/history.md.
No translation-model calls. Reply briefly.
```


## P06

```text
Step 7, in ~/AI-Course/L09.

Create versions/judge.md for an independent QA judge:
Never translate or inspect intermediate translations.
Given ORIGINAL and FINAL, use judge_tools.py metrics and check meaning, names, numbers/dates, negations and invented information. High cosine alone does not prove meaning was preserved.

Return only JSON:
{"score":1-5,"meaning_preserved":boolean,"names_ok":boolean,"numbers_ok":boolean,"negation_ok":boolean,"invented":boolean,"cosine_sim":number,"levenshtein_sim":number,"reason":"one line"}

Test on the exact ORIG and R3 from step 6:
Compute actual metrics locally, then pass only ORIGINAL, FINAL and those metrics to one fresh isolated agy --print call using gemini-4-hydrogen-medium. Reuse the working isolation approach from step 4. No intermediate texts or project access.

Save the raw response, usage metadata and parsed verdict to runs/judge-check.json. Validate the JSON and print the verdict. Report the actual result; do not force a score.
Append this exact prompt as P06 to prompts/history.md.
Do not run the full experiment. Reply briefly.
```


## P07

```text
Step 8, in ~/AI-Course/L09.

Create run_loop.py (max 150 lines per Python file; split into modules if needed). Reuse the working isolated agy calls from steps 4 and 7. Keep all required runner code inside this project.

--version A:
4 texts × conditions [none 0, char 0.2, char 0.4, word 0.2, word 0.4], seed 42.
Apply noise.py only before the first translator.
Each translation uses a fresh isolated agy call, model gemini-4-hydrogen-low.
Judge: fresh isolated gemini-4-hydrogen-medium call, receiving only original, final and locally computed metrics.
Use versions/A prompts and versions/judge.md.

Save every intermediate text, raw response, usage and timing to runs/log-A.jsonl.
Write results/A.csv: id, text, noise, level, cosine_sim, levenshtein_sim, judge_score, meaning_preserved, input_tokens, output_tokens, cost_usd, seconds.
Costs unavailable from agy must be blank, not invented.
Use 2 parallel workers. Save after every completed stage and resume without repeating successful calls. Stop on quota/authentication errors.

Run version A once. Report completed rows, actual token totals and failures briefly.
Append this exact prompt as P07 to prompts/history.md.
```


## P08

```text
Continue my individual L09 translation-loop project. Reply briefly in Russian.

Read prompts/history.md, run_loop.py, agy_runner.py, loop_io.py and the saved results/logs.

Antigravity hit its weekly quota during version A. The archive I checked contained 14 completed rows and 60 successful model calls, plus partial loops. Preserve all existing evidence. Never call agy again while its quota is exhausted.

First:
1. Verify the actual saved progress.
2. Inspect codex exec --help and available authentication/model configuration without exposing secrets.
3. Propose a minimal Codex adaptation using fresh isolated calls for translators and an independent judge.
4. Keep Gemini and Codex results separate. A/B must use the same backend, models, texts, noise and seed; only translator instructions change.
5. Append this prompt to prompts/history.md using the next number.

Do not run translation or judge calls yet. Report the saved progress and the proposed next action.
```

## P09

```text
Preserve the incomplete Gemini experiment unchanged.

Use the slide's reduced-run fallback for a separate Codex experiment: texts t1 and t2, all 5 noise conditions, seed 42.

Implement fresh isolated translator and judge calls using an economical available model. Record exact settings and keep them identical for A and B; only translator instructions may change.
Checkpoint every successful stage and stop on quota errors.
Save outputs separately in runs/codex/ and results/codex/.
Run A only: 10 complete loops. Save intermediate texts, raw responses, actual usage and timing. Max 150 lines per Python file.
Append this prompt to history. Reply briefly in English.
```

## P10

```text
Step 9. Read results/codex/A.csv; do not rerun any model calls.
Create plot.py and results/codex/noise-A.png:
two panels, char and word noise; x = 0%, 20%, 40%; y = score.
Plot mean cosine_sim, levenshtein_sim and judge_score/5 across texts. Use the no-noise rows as the baseline in both panels.
Add title, axis labels and legend.
Save a two-sentence interpretation based on actual results: which noise hurts more, and whether the metrics agree.
Append this prompt to history. Reply briefly in English.
```

## P11

```text
Step 10. Prepare all 10 Codex A rows for blind human labeling, shuffled with seed 1.

Create results/codex/human.csv: id, original, final, human_kept. Leave human_kept empty.
Create human-review.html with numbered original/final pairs, without scores, metrics, judge verdicts or condition names. Use neutral display IDs and keep the mapping separately.
Do not assign human labels.

Append this prompt to history. No model calls. Reply briefly in English.
```

## P12

```text
Record my confirmed labels for pairs P01–P10:
no, no, no, no, yes, no, yes, no, yes, no.

Use the separate ID mapping to update results/codex/human.csv.
Disclose that ChatGPT suggested labels and explanations before I confirmed them; this was AI-assisted human review, not independent labeling.

Create and run confusion.py: compare these labels with judge meaning_preserved and cosine_sim >= 0.85. Positive = meaning preserved.
Report TP, FP, FN, TN, accuracy, precision and recall for both.
Save results/codex/confusion.md and confusion.png. Explain any disagreements; do not invent one if none exists.

Append this prompt to history. No model calls. Reply briefly in English.
```

## P13

```text
Step 11. Create versions/B/translator-fr.md, translator-he.md and translator-en.md with the same directions as A:

ROLE: professional translator X→Y.
TASK: silently identify every name, number, date and negation; translate; check that each survived.
FORMAT: output only the final translation. Never print the checklist.

Keep Codex models, settings, judge, t1/t2, noise conditions and seed 42 identical to A. Preserve all A results.
Prepare B with the existing checkpointed runner. Do not launch model calls inside your network-restricted environment; give me the exact command to run in ordinary Terminal.

Create ab_test.py: pair Codex A/B by text, noise and level; require all 10 pairs. For judge_score and cosine_sim, use 10,000 paired random sign flips, seed 0, one-sided test for B>A. Report mean A/B, mean difference, p and effect size (mean difference / sample SD of differences; handle zero SD).
Save results/codex/ab.md with H0 and a conclusion after B is complete. Do not invent results.
Append this prompt to history. Reply briefly in English.
```

## P14

```text
Step 12. Write evals.md in the project root, in English, under one page, using saved evidence only.

Include:
1. Setup: actual agents/models/settings, translation directions, two-text reduced-run fallback, five noise conditions and seed 42.
2. Results: a compact A/B summary table and relative links to results/codex/A.csv, B.csv, noise-A.png, confusion.md, confusion.png and ab.md. State that B improvement was not statistically established.
3. One sentence per metric explaining when it can mislead: Levenshtein, cosine and the AI judge.
4. A 10/90 audit using actual saved usage: classify A translator calls as product calls; A judge calls, all B calls and reruns as testing. Avoid double-counting. Report input/output tokens and available costs; unavailable costs must be N/A. Do not force a 10/90 ratio.
5. Limits: two texts, ten human labels, one run per condition, and limited generalization. Preserve the existing labeling description.
6. Brief possible next steps, without implementing them.

Mention separately that the earlier Gemini run stopped at 14/20 rows because of quota; do not mix its results with Codex A/B.

Do not rerun any model calls, change existing results or publish anything.
Append this prompt to prompts/history.md using the next number.
Reply briefly in English with a link to evals.md.
```

## P15

```text
Prepare this individual L09 project for GitHub.

Create README.md in English with:
- project purpose and actual setup;
- instructions to reproduce the experiment;
- links to evals.md, results, charts and prompt history;
- brief findings and insights from saved results;
- checkpoint screenshots for steps 4, 6, 9, 10 and 11, using files actually present in screenshots/. Report any missing screenshots; do not invent them.
Explain the two-text fallback and keep the incomplete Gemini experiment separate from Codex A/B.

Add an appropriate .gitignore. Check that project files contain no credentials or secrets, without printing sensitive values. Preserve experiment evidence and existing results.

Check existing Git configuration, remotes, and whether authenticated GitHub CLI access is available. Do not create or publish a repository yet.
Do not run translation or judge calls.
Append this prompt to history. Reply briefly in English with readiness, missing items and GitHub access status.
```

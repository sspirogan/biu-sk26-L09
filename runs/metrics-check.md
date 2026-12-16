# Metrics Check (`judge_tools.py --selftest`)

- **Model**: `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (normalized embeddings, dot product)
- **Command**: `uv run judge_tools.py --selftest`

## Texts

- **ORIG**: `Dr. Cohen did not approve the budget for 2025, because the report arrived late.`
- **R1**: `Dr. Cohen did not approve the 2025 budget because the report came late.`
- **R3**: `Dr. Kahn approved the budget for 2025, although the report arrived late.`

## Comparison Table

| Pair | levenshtein_sim | cosine_sim | cosine_dist |
| --- | ---: | ---: | ---: |
| ORIG vs R1 | 0.734177 | 0.983826 | 0.016174 |
| ORIG vs R3 | 0.759494 | 0.684515 | 0.315485 |

## Short Interpretation

- **Levenshtein vs. paraphrasing and negation**: `ORIG vs R3` scores slightly higher on `levenshtein_sim` (`0.759494`) than `ORIG vs R1` (`0.734177`). Word reordering (`budget for 2025` → `2025 budget`) and punctuation changes in `R1` incur more character edits than substituting `Cohen` → `Kahn`, dropping `did not`, and replacing `because` → `although` in `R3`, even though `R3` inverts the decision.
- **Embedding similarity captures semantic drift**: `cosine_sim` strongly favors the meaning-preserving paraphrase `R1` (`0.983826`, `cosine_dist = 0.016174`) over `R3` (`0.684515`, `cosine_dist = 0.315485`).
- **Takeaway**: Character overlap penalizes surface rewording and fails to flag negated/inverted claims, while dense embeddings separate faithful paraphrases from semantic reversals—though `R3` still retains moderate cosine similarity (`0.684515`) due to shared domain vocabulary (`budget`, `2025`, `report`, `arrived late`).

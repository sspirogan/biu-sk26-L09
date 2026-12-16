# Codex A · Agreement with confirmed labels

ChatGPT suggested labels and explanations before the reviewer confirmed them. The human review was AI-assisted and was not independent.

Positive means meaning preserved. The judge uses `meaning_preserved` and the cosine rule uses `cosine_sim >= 0.85`.

| Method | TP | FP | FN | TN | Accuracy | Precision | Recall |
|---|---:|---:|---:|---:|---:|---:|---:|
| Judge | 3 | 0 | 0 | 7 | 100% | 100% | 100% |
| Cosine ≥ 0.85 | 3 | 1 | 0 | 6 | 90% | 75% | 100% |

## Disagreements

- **Judge** agreed on all ten pairs.
- **Cosine ≥ 0.85** P04 (FP) scored 0.892164. The final text retains the inventory rollout topic but changes warehouses to websites, Clara Vance to Delara Van, and Monday to Friday.

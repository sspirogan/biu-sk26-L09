# Codex A/B paired comparison

H0 for each metric is that swapping A and B within pairs leaves the joint distribution unchanged. The one-sided alternative is a positive mean B − A.

Ten pairs matched by text, noise and level. Each test uses 10,000 random sign flips with seed 0. We count flipped sums at least as large as the observed sum and use p = (count + 1) / 10,001. Effect size is mean B − A divided by the sample SD of paired differences.

| Metric | Mean A | Mean B | Mean B − A | One-sided p | Effect size |
|---|---:|---:|---:|---:|---:|
| judge_score | 2.4000000 | 2.4000000 | 0.0000000 | 0.748125 | 0.0000 |
| cosine_sim | 0.7605515 | 0.7621935 | 0.0016420 | 0.459154 | 0.0266 |

## Conclusion

Each test uses α = 0.05 without adjustment.

- **judge_score** — Do not reject H0. The data do not establish a higher mean for B.
- **cosine_sim** — Do not reject H0. The data do not establish a higher mean for B.

The ten conditions reuse two texts, limiting generalization.

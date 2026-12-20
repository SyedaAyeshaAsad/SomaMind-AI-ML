# SomaMind Project 2 — EDA summary

## Scope and reproducibility
- Development: 25 participants, 782 observations.
- Held out: 7 participants. No detailed EDA performed on this subset.
- Split seed: 42; reuse participant_split.json in Milestone 3.
- Full-data summary statistics were previously inspected during preparation.

## Associations (descriptive only)
- Daily steps vs stress: pooled Pearson 0.030; within-person centered Pearson -0.055.
- Sleep score vs stress: pooled Pearson -0.006; within-person centered Pearson -0.106.
- Active ratio vs stress: pooled Pearson -0.011; within-person centered Pearson -0.145.
- These are weak descriptive associations, not evidence that changing a behavior causes changes in stress. Repeated observations, unmeasured confounders and uncertain sleep-date semantics limit interpretation.

## Feature redundancy and quality
- Steps vs active ratio: Spearman 0.774.
- Stress vs anxiety: Spearman 0.668.
- Sleep vs deep sleep: Spearman 0.538.
- Recorded minutes vs steps: Spearman 0.417. Step totals may reflect both activity and recording completeness.
- Preserve valid extremes and compare recording thresholds during model evaluation. IQR flags are not anomaly labels.

## Modeling decisions
- Start with Model A (daily steps, sleep score, stress score).
- Compare Model B (extended features) and Model C (behavior-only) on development validation folds; do not select using the held-out participants.
- Exclude IDs, dates and recording-quality indicators from model inputs initially.
- Fit scaling only on training folds. Use prior eligible days only for prospective personal baselines.

## Limitations
Fixed UTC−6 reference timezone, uncertain sleep timestamp semantics, incomplete recording coverage, selection bias from filtering, small number of independent participants, unequal histories and limited generalizability. No causal or diagnostic claims.

## Follow-up
Review histograms, participant-level summaries, temporal trends and sensitivity tables; add interpretations as warranted. Keep generated data and reports local pending reuse/privacy review.

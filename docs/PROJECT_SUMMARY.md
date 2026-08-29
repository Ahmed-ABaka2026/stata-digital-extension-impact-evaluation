# Results summary

These results are generated from synthetic data and demonstrate interpretation style only.

## Baseline balance

The treatment and control groups are closely balanced across gender, age, brick-phone ownership, literacy, household income, and rice-production spending. None of the six differences is statistically significant at the 5% level. This pattern is consistent with successful simulated random assignment.

## Synthetic treatment effects

OLS models include randomization-strata fixed effects and HC1 robust standard errors.

| Outcome | Treatment effect | Robust SE | N |
|---|---:|---:|---:|
| GPS-area yield (kg/ha) | 682.56 | 99.07 | 680 |
| Reported-area yield (kg/ha) | 782.81 | 86.11 | 680 |
| Vegetation index | 0.267 | 0.011 | 2,000 |

All three effects are statistically significant in the simulated data. They are intention-to-treat effects of assignment, not effects of treatment compliance. The smaller survey-outcome sample reflects simulated endline nonresponse among cohort-1 farmers, while the remote-sensing outcome covers the full sample.

## Follow-up sampling

The workflow selects 10 farmers from each district x cohort x treatment cell. With six districts, two cohorts, and two treatment groups, this produces exactly 240 farmers. It then assigns 60 farmers per cohort to Form A and 60 per cohort to Form B using a separate reproducible random seed.


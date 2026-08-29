# Synthetic data codebook

| Variable | Description |
|---|---|
| `farmer_id` | Fictional unique farmer identifier |
| `cohort` | Baseline cohort: 1 or 2 |
| `treatment` | Random assignment: 0 control, 1 treatment |
| `rand_strata` | Randomization stratum |
| `district_id` | Fictional district code, 1-6 |
| `female` | Female respondent indicator |
| `age_years` | Respondent age in years |
| `brick_phone` | General/feature phone indicator |
| `can_read` | Respondent can read |
| `hh_income` | Simulated annual household income |
| `cost_*` | Nine simulated rice-production cost items |
| `rice_cost_total` | Sum of the nine cost items |
| `plot_area_reported` | Self-reported rice plot area in hectares |
| `plot_area_gps` | GPS-measured rice plot area in hectares |
| `harvest_kg` | Endline rice harvest in kilograms |
| `yield_reported` | Harvest divided by reported plot area |
| `yield_gps` | Harvest divided by GPS plot area |
| `fertilizer_use` | Any fertilizer applied |
| `fertilizer_type` | DAP, NPK, urea, or blank for non-use |
| `used_dap`, `used_npk`, `used_urea` | Fertilizer-type indicators |
| `vegetation_index` | Simulated remote-sensing vegetation index |
| `followup_selected` | Selected for long-term follow-up |
| `survey_form` | Follow-up instrument version A or B |

The raw cohort-2 file intentionally contains code `998` for some unknown phone responses. The workflow converts it to Stata missing before creating the brick-phone indicator.


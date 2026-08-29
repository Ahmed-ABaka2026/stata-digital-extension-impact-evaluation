# Digital Agricultural Extension Impact Evaluation in Stata

This portfolio project demonstrates a reproducible Stata 14 workflow for a randomized digital agricultural-extension program. It uses entirely synthetic farmer-level data and is designed to show practical research-associate skills: survey-data cleaning, panel-style merging, variable construction, balance checks, treatment-effect estimation, visualization, and reproducible stratified sampling.

## Project overview

A fictional program sends timely agronomic advice to rice farmers through recorded mobile-phone messages. Farmers are randomly assigned to treatment or control within randomization strata. The analysis combines two baseline cohorts, one phone-survey endline, and full-sample remote-sensing outcomes.

This repository is an independent portfolio project. It does not reproduce or disclose any recruitment assessment, proprietary questionnaire, confidential instructions, or real respondent data.

## Skills demonstrated

- Cleaning coded missing values and harmonizing variable types
- Constructing binary indicators, cost aggregates, and yield measures
- Appending survey cohorts and performing validated one-to-one merges
- Producing academic-style baseline balance statistics
- Plotting skewed agricultural outcome distributions transparently
- Estimating intention-to-treat effects with strata fixed effects and robust standard errors
- Drawing replicable, balanced follow-up samples
- Using assertions, labels, logs, relative paths, and automated exports

## Repository structure

```text
code/                 Stata workflow and synthetic-data generator
data/raw/             Synthetic input datasets
data/processed/       Created by the Stata workflow
docs/                 Codebook, disclosure, and career descriptions
output/figures/       Example analytical figure
output/tables/        Example results tables
```

## How to reproduce

Open Stata, change directory to the repository root, and run:

```stata
do code/digital_extension_workflow.do
```

The do-file uses only official Stata 14 commands. It creates cleaned datasets, a text log, balance and regression tables, a yield-distribution figure, and a 240-farmer follow-up sample.

Expected final message:

```text
Workflow completed successfully; all assertions passed.
```

## Headline findings from the synthetic data

The treatment and control groups are closely balanced at baseline. The simulated program produces positive intention-to-treat effects on both survey-based yield and the remote-sensing vegetation index. These results are illustrative and must not be interpreted as evidence about any real program.

## Responsible use

All locations, identifiers, measurements, and program effects are simulated. See [CONFIDENTIALITY.md](docs/CONFIDENTIALITY.md) for the public-sharing statement and [CODEBOOK.md](docs/CODEBOOK.md) for variable definitions.

The exact illustrative estimates are summarized in [PROJECT_SUMMARY.md](docs/PROJECT_SUMMARY.md).

## Author

Ahmed Aminu — Research, Data Manager, Monitoring, Evaluation and Data Analysis professional. 

Email: ahmed.aminu@aun.edu.ng 

LinkedIn: https://www.linkedin.com/in/ahmed-aminu-8b365261/

GitHub: https://github.com/Ahmed-ABaka2026.

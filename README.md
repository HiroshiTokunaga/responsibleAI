# Auditing Satellite-Based HDI Estimates for Aid Targeting in Indonesia

CSCI 382 Responsible AI/ML, Fall 2026, Williams College.

## Research question

When satellite-based HDI estimates are used to target aid to Indonesia's poorest
districts, are poor districts inside better-off provinces missed more often than
poor districts inside poor provinces? And can separate cutoffs for each group
of provinces close the gap?

## How this differs from the original paper

Sherman et al. (2026, *Nature Communications*) estimate HDI for districts
worldwide from satellite imagery. Their Indonesia check asks how closely the
estimates match official values (R² of 0.61 within the country and 0.53 within
provinces). We ask a different question: if a government acted on these
estimates, which truly poor districts would be left out, and are the misses
concentrated in a particular kind of place?

## What we do

- **Needy** = a district in the bottom 20% of official HDI (103 of 513 districts).
- **Targeting** = sort districts by a score and give aid to the 103 lowest.
  We compare two scores: the satellite estimate, and the province average
  (every district gets its province's HDI, which is what a government without
  district data would know).
- **Fairness rule** = equal opportunity: a needy district should have the same
  chance of being picked whatever province it is in, so the true positive rate
  (TPR) should be equal across province groups.
- **Province groups** = the 29 provinces ranked by HDI and split into thirds;
  the bottom third is "poor", the other two are combined.

## Experiments

| | Question | Script | Figure |
|---|---|---|---|
| 1 | Does the satellite pick needy districts better than the province average, at any budget? | `exp_01_roc.py` | `fig1_roc.png` |
| 2 | Are needy districts picked equally in poor and better-off provinces? | `exp_02_group_tpr.py` | `fig2_tpr_by_group.png` |
| 3 | Does the gap line up with province wealth or with inequality inside provinces? | `exp_03_wealth_vs_inequality.py` | `fig3_wealth_vs_inequality.png` |
| 4 | Can separate cutoffs per province group reach equal TPR, and at what cost? | `exp_04_group_cutoffs.py` | `fig4_group_cutoffs.png` |
| Appendix | Replication, who counts as needy, baselines, other budgets | `exp_05_appendix.py` | `appA`, `appB`, `appC` |

## Main results

- The satellite ranks districts better than the province average overall
  (area under the ROC curve 0.87 vs. 0.78), but at a 20% budget the gain is
  small: 60% vs. 55% of needy districts picked.
- The satellite picks 75% of needy districts in poor provinces but only 26%
  (8 of 31) in middle and better-off provinces. The gap holds at 10% and 30%
  budgets and under other ways of grouping provinces.
- The gap lines up mainly with how well-off the province is, more than with
  inequality inside it, though Papua drives much of the pattern.
- Separate cutoffs can make both groups' TPR equal (about 46%), but overall TPR
  falls from 60% to 47%. Keeping poor provinces at 75% instead would take a
  budget of 195 districts instead of 103.

## Data

Both files come from the authors' public repository
([Global-Policy-Lab/hdi_downscaling_mosaiks](https://github.com/Global-Policy-Lab/hdi_downscaling_mosaiks),
MIT license) and are saved in `data/raw/`:

- `hdi_preds_at_adm2.csv`: satellite HDI estimates for every district worldwide (2019)
- `2019_hdi_by_gender_indonesia.xlsx`: official 2019 district HDI from BPS, by sex

`data/load_indonesia.py` joins them into one table of 513 districts. It averages
male and female HDI, drops blank duplicate rows for Papua, fixes 8 district
names spelled differently in the two files, and drops 4 polygons that are lakes
or forests. Note: the authors' file places the 7 Kepulauan Riau districts in
the Papua province; removing them changes our results by less than one
percentage point, so we use the data as published.

## How to run

```bash
conda env create -f env.yaml
conda activate hdi-audit
python exp_runner.py
```

This builds the district table, runs every experiment in the order of the
paper, and saves tables to `results/` and figures to `results/figures/`.
Each experiment can also be run on its own, e.g. `python exp_02_group_tpr.py`.

## Repository layout

```
README.md
env.yaml                          conda environment
data/
  load_indonesia.py               joins and cleans the two source files
  raw/                            source data (MIT license)
src/
  utils/io.py                     paths, loading, saving tables
  hdi_audit/targeting.py          needy labels, targeting rule, province groups, group cutoffs
  metrics/confusion.py            confusion counts, TPR and FPR
  metrics/validation.py           R² checks from the original paper
  metrics/plots.py                shared figure style
exp_runner.py                     runs all experiments
exp_01_roc.py                     Experiment 1
exp_02_group_tpr.py               Experiment 2
exp_03_wealth_vs_inequality.py    Experiment 3
exp_04_group_cutoffs.py           Experiment 4
exp_05_appendix.py                Appendix checks and figures
results/                          output tables and figures
```

## Reference

Sherman, L., Proctor, J., Druckenmiller, H., Tapia, H., and Hsiang, S. (2026).
Global high-resolution estimates of the United Nations Human Development Index
using satellite imagery and machine learning. *Nature Communications*, 17.

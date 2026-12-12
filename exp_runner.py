"""
Main experiment runner. From the repo root:

    python exp_runner.py

Builds the district table if needed, runs every experiment in the order of
the paper, and writes tables to results/ and figures to results/figures/.
"""

import exp_01_roc
import exp_02_group_tpr
import exp_03_wealth_vs_inequality
import exp_04_group_cutoffs
import exp_05_appendix

EXPERIMENTS = [
    ("Experiment 1: does the satellite help overall? (Figure 1)", exp_01_roc),
    ("Experiment 2: needy districts picked by province group (Figure 2)", exp_02_group_tpr),
    ("Experiment 3: province wealth vs. inequality (Figure 3)", exp_03_wealth_vs_inequality),
    ("Experiment 4: separate cutoffs per province group (Figure 4)", exp_04_group_cutoffs),
    ("Appendix: replication, needy definition, baselines, other budgets", exp_05_appendix),
]

if __name__ == "__main__":
    for title, module in EXPERIMENTS:
        print("=" * len(title)); print(title); print("=" * len(title))
        module.run()
        print()

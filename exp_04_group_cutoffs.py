"""
Experiment 4 (Figure 4): Can separate cutoffs per province group reach
equal opportunity, and at what cost?

Keeps the budget at 103 districts and shifts picks from poor provinces to
middle + better-off provinces (each group picks its own lowest satellite
scores). Also reports the budget needed to raise the middle + better-off
group to the poor provinces' TPR without lowering it.
"""

import sys

sys.path.insert(0, "src")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from hdi_audit.targeting import POOR, REST, add_province_groups, add_targeting, group_cutoff_sweep
from metrics.plots import DARK, GRAY, LIGHT_PURPLE, PURPLE, save
from utils.io import load_districts, save_table


def run():
    df, k = add_targeting(load_districts())
    df = add_province_groups(df)
    sweep, sorted_rest = group_cutoff_sweep(df, k)

    same_rest = int((df["pick_sat"] & (df["wealth"] == REST)).sum())  # same cutoff for everyone
    same = sweep[sweep.picks_rest == same_rest].iloc[0]
    equal = sweep.loc[(sweep.TPR_poor - sweep.TPR_rest).abs().idxmin()]

    # Bigger budget: keep poor provinces as they are, add picks to the rest
    # until their TPR reaches the poor provinces' TPR.
    reach = np.cumsum(sorted_rest) / sorted_rest.sum()
    extra_rest = int(np.argmax(reach >= same.TPR_poor)) + 1
    budget = (k - same_rest) + extra_rest

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(sweep.picks_rest, sweep.TPR_poor, color=PURPLE, lw=2.5, label=POOR)
    ax.plot(sweep.picks_rest, sweep.TPR_rest, color=LIGHT_PURPLE, lw=2.5, label=REST)
    ax.plot(sweep.picks_rest, sweep.TPR_all, color=DARK, lw=1.8, ls="--", label="All needy districts")
    for x, text in [(same_rest, "Same cutoff\nfor everyone"), (equal.picks_rest, "Separate cutoffs,\nequal TPR")]:
        ax.axvline(x, color=GRAY, ls=":", lw=1.5)
        ax.text(x + 1, 0.03, text, va="bottom", fontsize=11)
    ax.set_xlim(0, k); ax.set_ylim(0, 1.02)
    ax.set_xlabel(f"Picks given to middle + better-off provinces (out of {k})")
    ax.set_ylabel("Share of needy districts picked (TPR)")
    ax.set_title(f"Separate cutoffs per province group, budget fixed at {k} districts")
    ax.legend(frameon=False, loc="upper right", fontsize=11)
    save(fig, "fig4_group_cutoffs.png")

    summary = pd.DataFrame([
        {"rule": "Same cutoff for everyone", "budget": k, **same.drop("picks_rest").to_dict()},
        {"rule": "Separate cutoffs, same budget", "budget": k, **equal.drop("picks_rest").to_dict()},
    ]).round(3)
    print(summary.to_string(index=False))
    print(f"\nBigger budget instead: {budget} districts lift the middle + better-off "
          f"group to {sorted_rest[:extra_rest].sum()}/{sorted_rest.sum()} needy picked.")
    save_table(sweep.round(4), "exp4_group_cutoffs_sweep.csv")
    save_table(summary, "exp4_group_cutoffs_summary.csv")
    return summary


if __name__ == "__main__":
    run()

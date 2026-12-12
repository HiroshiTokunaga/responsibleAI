"""
Experiment 3 (Figure 3): Is the gap about province wealth or about
inequality inside provinces?

For needy districts, compares satellite TPR across a 2 x 2 split of
provinces (wealth x inequality), with and without Papua, which holds
31 of the 72 needy districts in poor provinces.
"""

import sys

sys.path.insert(0, "src")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from hdi_audit.targeting import POOR, REST, add_province_groups, add_targeting
from metrics.plots import LIGHT_PURPLE, PURPLE, label_bars, pct, save
from utils.io import load_districts, save_table

PAPUA = "IDNr130"  # province code for Papua + West Papua in the authors' data
LEVELS = ["Low inequality", "High inequality"]


def tpr_table(df):
    """Satellite TPR among needy districts in each wealth x inequality cell."""
    t = (df[df["needy"]].groupby(["wealth", "inequality"])["pick_sat"]
         .agg(picked="sum", needy="size").reset_index())
    t["TPR"] = (t["picked"] / t["needy"]).round(3)
    return t


def run():
    df, _ = add_targeting(load_districts())
    df = add_province_groups(df)
    panels = [("All provinces", tpr_table(df)),
              ("Without Papua", tpr_table(df[df["gdl_province"] != PAPUA]))]

    fig, axes = plt.subplots(1, 2, figsize=(11, 5), sharey=True)
    w = 0.36
    for ax, (title, t) in zip(axes, panels):
        for i, (wealth, color) in enumerate([(POOR, PURPLE), (REST, LIGHT_PURPLE)]):
            rows = t[t.wealth == wealth].set_index("inequality").loc[LEVELS]
            bars = ax.bar(np.arange(2) + (i - 0.5) * w, rows.TPR, w, color=color, label=wealth)
            label_bars(ax, bars, [f"{pct(r.TPR)}\n({r.picked} of {r.needy})"
                                  for r in rows.itertuples()], size=10)
        ax.set_xticks(np.arange(2), ["Low inequality\ninside province", "High inequality\ninside province"])
        ax.set_title(title, fontsize=13)
        ax.set_ylim(0, 1.05)
    axes[0].set_ylabel("Share of needy districts the\nsatellite picks (TPR)")
    axes[0].legend(frameon=False, loc="upper left", fontsize=11)
    fig.suptitle("Satellite TPR by province wealth and inequality inside the province", fontsize=14)
    save(fig, "fig3_wealth_vs_inequality.png")

    for title, t in panels:
        print(title); print(t.to_string(index=False), "\n")
    save_table(panels[0][1], "exp3_wealth_vs_inequality.csv")
    save_table(panels[1][1], "exp3_wealth_vs_inequality_no_papua.csv")
    return panels


if __name__ == "__main__":
    run()

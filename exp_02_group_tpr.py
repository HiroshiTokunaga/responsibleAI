"""
Experiment 2 (Figure 2): Are needy districts picked equally in every
province group? (equal opportunity)

Reports TPR by province group for both methods at the 20% budget, and
checks that the gap does not depend on how provinces are grouped.
"""

import sys

sys.path.insert(0, "src")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from hdi_audit.targeting import POOR, REST, add_province_groups, add_targeting
from metrics.plots import PURPLE, YELLOW, label_bars, pct, save
from utils.io import load_districts, save_table


def tpr_by_group(df, poor_mask, pick):
    """(picked, needy) counts among needy districts, for poor and rest."""
    out = []
    for m in (poor_mask, ~poor_mask):
        needy = df["needy"] & m
        out.append((int((needy & df[pick]).sum()), int(needy.sum())))
    return out


def run():
    df, k = add_targeting(load_districts())
    df = add_province_groups(df)
    poor = df["wealth"] == POOR

    rows = []
    for name, pick in [("Province average", "pick_prov"), ("Satellite estimate", "pick_sat")]:
        for group, (picked, needy) in zip([POOR, REST], tpr_by_group(df, poor, pick)):
            rows.append({"method": name, "group": group, "picked": picked,
                         "needy": needy, "TPR": round(picked / needy, 3)})
    table = pd.DataFrame(rows)

    # Figure 2
    fig, ax = plt.subplots(figsize=(7.5, 5))
    x, w = np.arange(2), 0.36
    for i, (name, color) in enumerate([("Province average", YELLOW), ("Satellite estimate", PURPLE)]):
        t = table[table.method == name]
        bars = ax.bar(x + (i - 0.5) * w, t.TPR, w, color=color, label=name)
        label_bars(ax, bars, [f"{pct(r.TPR)}\n({r.picked} of {r.needy})" for r in t.itertuples()])
    ax.set_xticks(x, [POOR, REST.replace(" + ", " +\n")])
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Share of needy districts picked (TPR)")
    ax.set_title("Needy districts picked at a 20% budget, by province group")
    ax.legend(frameon=False, loc="upper right")
    save(fig, "fig2_tpr_by_group.png")

    # Check: does the gap depend on how we group provinces?
    prov_hdi = df.groupby("gdl_province")["hdi_province"].first()
    splits = {
        "Thirds (main)": poor,
        "Government line: province HDI below 70": df["hdi_province"] < 0.70,
        "Halves: below the median province": df["gdl_province"].map(prov_hdi < prov_hdi.median()),
    }
    check = []
    for name, mask in splits.items():
        (p1, n1), (p2, n2) = tpr_by_group(df, mask, "pick_sat")
        check.append({"grouping": name, "TPR_poor": f"{p1}/{n1} = {pct(p1 / n1)}",
                      "TPR_rest": f"{p2}/{n2} = {pct(p2 / n2)}"})
    check = pd.DataFrame(check)

    print(table.to_string(index=False), "\n")
    print("Satellite TPR under other province groupings:")
    print(check.to_string(index=False))
    save_table(table, "exp2_tpr_by_group.csv")
    save_table(check, "exp2_grouping_check.csv")
    return table


if __name__ == "__main__":
    run()

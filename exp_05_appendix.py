"""
Appendix checks and figures:
  A. Replication of the authors' Indonesia validation (R^2) and data note
  B. Who counts as needy (Figure A1) and the four methods (Figure A2)
  C. The province-group gap at 10%, 20% and 30% budgets (Figure A3)
"""

import sys

sys.path.insert(0, "src")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from hdi_audit.targeting import POOR, REST, add_province_groups, add_targeting
from metrics.confusion import rates
from metrics.plots import DARK, GRAY, LIGHT_GRAY, LIGHT_PURPLE, PURPLE, YELLOW, label_bars, pct, save
from metrics.validation import within_country, within_province
from utils.io import load_districts, save_table


def replication(df):
    """Recompute the paper's R^2 (paper: 0.61 within country, 0.53 within province)."""
    t = pd.DataFrame([
        {"comparison": "Within country", "paper_R2": 0.61, "ours_R2": round(within_country(df)["R2"], 3)},
        {"comparison": "Within province", "paper_R2": 0.53, "ours_R2": round(within_province(df)["R2"], 3)},
    ])
    print(t.to_string(index=False))
    print(f"Spread (SD): official {df.hdi_true.std():.3f}, satellite {df.hdi_sat.std():.3f}")
    # Data note: the authors' file puts the 7 Kepulauan Riau districts in Papua.
    d, k = add_targeting(df[df["bps_province"] != "KEPULAUAN RIAU"])
    print(f"Without Kepulauan Riau: satellite TPR {rates(d.needy, d.pick_sat)['TPR']:.3f}\n")
    save_table(t, "appA_replication.csv")


def needy_and_baselines(df, k):
    # Figure A1: official HDI with the needy districts and BPS category lines
    fig, ax = plt.subplots(figsize=(8, 4.5))
    bins = np.arange(0.28, 0.88, 0.01)
    ax.hist(df.loc[~df.needy, "hdi_true"], bins=bins, color=LIGHT_GRAY, label="Other districts")
    ax.hist(df.loc[df.needy, "hdi_true"], bins=bins, color=DARK, label=f"Needy: poorest 20% ({k})")
    top = ax.get_ylim()[1]
    for x, side, text in [(0.60, "right", f"BPS 'low'\n(below 60): {(df.hdi_true < 0.6).sum()}"),
                          (0.70, "left", f"BPS 'medium or low'\n(below 70): {(df.hdi_true < 0.7).sum()}")]:
        ax.axvline(x, color="black", ls="--", lw=1)
        ax.text(x + (-0.003 if side == "right" else 0.003), top * 0.95, text, ha=side, va="top", fontsize=10)
    ax.set_xlabel("Official HDI (BPS, 2019)")
    ax.set_ylabel("Number of districts")
    ax.set_title("Official HDI of Indonesian districts, 2019")
    ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(0, 0.75), fontsize=11)
    save(fig, "appA_needy_histogram.png")

    # Figure A2: share of needy districts picked by each method
    vals = [k / len(df), rates(df.needy, df.pick_prov)["TPR"], rates(df.needy, df.pick_sat)["TPR"], 1.0]
    labels = ["Random picks", "Province average", "Satellite estimate", "Perfect information"]
    fig, ax = plt.subplots(figsize=(8, 4))
    bars = ax.barh(labels[::-1], vals[::-1], color=[GRAY, PURPLE, YELLOW, GRAY])
    for b, v in zip(bars, vals[::-1]):
        ax.text(v + 0.01, b.get_y() + b.get_height() / 2, pct(v), va="center")
    ax.set_xlim(0, 1.12)
    ax.set_xlabel("Share of needy districts picked (TPR)")
    ax.set_title(f"Needy districts picked by each method ({k} picks)")
    save(fig, "appB_baselines.png")


def other_budgets(base):
    rows = []
    for share in [0.10, 0.20, 0.30]:
        d, _ = add_targeting(base, share)
        d = add_province_groups(d)
        for group in [POOR, REST]:
            m = d["wealth"] == group
            rows.append({"share": share, "group": group, "TPR": round(rates(d.needy[m], d.pick_sat[m])["TPR"], 3)})
    t = pd.DataFrame(rows)

    # Figure A3
    fig, ax = plt.subplots(figsize=(8, 4.5))
    x, w = np.arange(3), 0.36
    for i, (group, color) in enumerate([(POOR, PURPLE), (REST, LIGHT_PURPLE)]):
        v = t[t.group == group].TPR.to_numpy()
        label_bars(ax, ax.bar(x + (i - 0.5) * w, v, w, color=color, label=group), [pct(a) for a in v])
    ax.set_xticks(x, ["Poorest 10%", "Poorest 20%", "Poorest 30%"])
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Share of needy districts the\nsatellite picks (TPR)")
    ax.set_title("Satellite TPR by province group at three budgets")
    ax.legend(frameon=False, loc="upper left", fontsize=11)
    save(fig, "appC_cutoff_check.png")
    print(t.to_string(index=False))
    save_table(t, "appC_other_budgets.csv")


def run():
    base = load_districts()
    replication(base)
    df, k = add_targeting(base)
    needy_and_baselines(df, k)
    other_budgets(base)


if __name__ == "__main__":
    run()

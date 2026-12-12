"""
Experiment 1 (Figure 1): Does the satellite help overall?

Compares the satellite estimate and the province average as targeting
scores across all budgets (ROC curve), and reports TPR and FPR at the
main 20% budget.
"""

import sys

sys.path.insert(0, "src")

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.metrics import roc_auc_score, roc_curve

from hdi_audit.targeting import add_targeting
from metrics.confusion import rates
from metrics.plots import GRAY, PURPLE, YELLOW, save
from utils.io import load_districts, save_table

METHODS = [("Province average", "hdi_province", "pick_prov", YELLOW),
           ("Satellite estimate", "hdi_sat", "pick_sat", PURPLE)]


def run():
    df, k = add_targeting(load_districts())
    rows = []
    fig, ax = plt.subplots(figsize=(6.5, 6))
    ax.plot([0, 1], [0, 1], color=GRAY, ls="--", lw=1.5, label="Random picks")
    for name, score, pick, color in METHODS:
        # lower score = poorer, so rank by -score
        fpr, tpr, _ = roc_curve(df["needy"], -df[score])
        auc = roc_auc_score(df["needy"], -df[score])
        r = rates(df["needy"], df[pick])
        rows.append({"method": name, "AUC": round(auc, 3), "TPR_20pct": round(r["TPR"], 3),
                     "FPR_20pct": round(r["FPR"], 3)})
        ax.plot(fpr, tpr, color=color, lw=2.5, label=f"{name} (area {auc:.2f})")
        ax.scatter([r["FPR"]], [r["TPR"]], s=70, color=color, edgecolor="black", zorder=5)
    ax.annotate("20% budget", (0.105, 0.58), xytext=(0.25, 0.42), fontsize=11,
                arrowprops=dict(arrowstyle="->", color="black"))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1.02)
    ax.set_xlabel("Share of non-needy districts picked (FPR)")
    ax.set_ylabel("Share of needy districts picked (TPR)")
    ax.set_title(f"ROC curve, all {len(df)} districts")
    ax.legend(frameon=False, loc="lower right", fontsize=11)
    save(fig, "fig1_roc.png")

    table = pd.DataFrame(rows)
    print(f"{len(df)} districts, {k} needy (bottom 20%)")
    print(table.to_string(index=False))
    save_table(table, "exp1_roc.csv")
    return table


if __name__ == "__main__":
    run()

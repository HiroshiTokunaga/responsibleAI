"""Confusion-matrix counts and rates, as in Lab 2."""

import numpy as np


def confusion(needy, picked):
    """Counts for the 2x2 table of truly needy vs. picked for aid."""
    needy, picked = np.asarray(needy, bool), np.asarray(picked, bool)
    return {
        "TP": int((picked & needy).sum()),    # needy and picked
        "FP": int((picked & ~needy).sum()),   # picked but not needy (wasted aid)
        "FN": int((~picked & needy).sum()),   # needy but missed
        "TN": int((~picked & ~needy).sum()),
    }


def rates(needy, picked):
    """TPR (share of needy picked) and FPR (share of non-needy picked)."""
    c = confusion(needy, picked)
    tpr = c["TP"] / (c["TP"] + c["FN"]) if c["TP"] + c["FN"] else np.nan
    fpr = c["FP"] / (c["FP"] + c["TN"]) if c["FP"] + c["TN"] else np.nan
    return {**c, "TPR": tpr, "FPR": fpr}

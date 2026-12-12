"""
Simulated aid targeting.

A district is "needy" if its official HDI is in the bottom share (20% by
default) of all districts. A targeting rule sorts districts by a score
(lower = looks poorer) and picks the k lowest. We compare two scores:
  - hdi_sat:      the satellite estimate for the district
  - hdi_province: the HDI of the district's whole province
"""

import numpy as np
import pandas as pd

POOR, REST = "Poor provinces", "Middle + better-off provinces"


def bottom_k(score, k, tiebreak=None):
    """True for the k districts with the lowest score.

    Districts in one province share a province score, so ties are ordered
    by `tiebreak` (we use the satellite estimate) when it is given.
    """
    score = np.asarray(score)
    if tiebreak is None:
        order = np.argsort(score, kind="stable")
    else:
        order = np.lexsort((np.asarray(tiebreak), score))  # score first, then tiebreak
    picked = np.zeros(len(score), dtype=bool)
    picked[order[:k]] = True
    return picked


def add_targeting(df, share=0.20):
    """Add needy and picked columns for both scores. Returns (df, k)."""
    k = int(round(share * len(df)))
    df = df.copy()
    df["needy"] = bottom_k(df["hdi_true"], k)
    df["pick_sat"] = bottom_k(df["hdi_sat"], k)
    df["pick_prov"] = bottom_k(df["hdi_province"], k, tiebreak=df["hdi_sat"])
    return df, k


def add_province_groups(df):
    """Label each district by its province's wealth and inequality.

    wealth:     rank the 29 provinces by province HDI and split them into
                thirds (10, 10, 9). The bottom third is "poor"; the other
                two are combined because they hold few needy districts.
    inequality: spread (standard deviation) of official HDI across the
                province's districts, split at the median province.
    """
    df = df.copy()
    prov_hdi = df.groupby("gdl_province")["hdi_province"].first().sort_values()
    third = pd.Series(pd.qcut(np.arange(len(prov_hdi)), 3, labels=False), index=prov_hdi.index)
    df["wealth"] = np.where(df["gdl_province"].map(third) == 0, POOR, REST)

    spread = df.groupby("gdl_province")["hdi_true"].std()
    high = df["gdl_province"].map(spread > spread.median())
    df["inequality"] = np.where(high, "High inequality", "Low inequality")
    return df


def group_cutoff_sweep(df, k):
    """Give each province group its own cutoff while keeping k picks in total.

    For every split (m picks to the middle + better-off group, k - m to poor
    provinces), each group picks its own lowest satellite scores. Returns
    the TPR of each group, the overall TPR and the wasted picks per split.
    """
    poor = (df["wealth"] == POOR).to_numpy()
    needy, score = df["needy"].to_numpy(), df["hdi_sat"].to_numpy()
    # needy flags of each group, sorted from lowest satellite score up
    sorted_poor = needy[poor][np.argsort(score[poor], kind="stable")]
    sorted_rest = needy[~poor][np.argsort(score[~poor], kind="stable")]

    rows = []
    for m in range(k + 1):
        if k - m > len(sorted_poor) or m > len(sorted_rest):
            continue
        tp_poor, tp_rest = sorted_poor[:k - m].sum(), sorted_rest[:m].sum()
        rows.append({
            "picks_rest": m,
            "TPR_poor": tp_poor / sorted_poor.sum(),
            "TPR_rest": tp_rest / sorted_rest.sum(),
            "TPR_all": (tp_poor + tp_rest) / needy.sum(),
            "wasted_picks": k - tp_poor - tp_rest,
        })
    return pd.DataFrame(rows), sorted_rest

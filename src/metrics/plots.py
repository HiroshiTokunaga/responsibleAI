"""Shared plotting style for all figures.

Purple = satellite estimate, yellow = province average,
dark/light purple = the two province groups, gray = reference.
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from utils.io import RESULTS_DIR

PURPLE, YELLOW, GRAY = "#6a4ce2", "#f2a600", "#9c9c9c"
LIGHT_PURPLE, DARK, LIGHT_GRAY = "#a996ee", "#4a4a4a", "#cfcfcf"

plt.rcParams.update({"font.size": 13, "axes.spines.top": False, "axes.spines.right": False})


def save(fig, name):
    """Save a figure to results/figures/ and close it."""
    out = os.path.join(RESULTS_DIR, "figures")
    os.makedirs(out, exist_ok=True)
    fig.tight_layout()
    fig.savefig(os.path.join(out, name), dpi=200, facecolor="white")
    plt.close(fig)


def pct(x):
    return f"{round(100 * x)}%"


def label_bars(ax, bars, texts, size=11):
    """Write a label above each bar."""
    for b, t in zip(bars, texts):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.02, t,
                ha="center", va="bottom", fontsize=size)

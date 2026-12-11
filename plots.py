"""The paper's figures, drawn at printed size for the Young Scientist template.

Single column 3.3 in max, double column 7.0 in max, all text 8 pt, 300 dpi.
Figures are drawn at final width so nothing is scaled on insertion.
"""

import os
import string

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import config as cfg

TEXT_WIDTH, COLUMN_WIDTH = 7.0, 3.3

# All figure text at 8 pt, matching the template's caption size.
plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "Nimbus Roman", "DejaVu Serif"],
    "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8,
    "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8,
})


def _save(fig, name):
    path = os.path.join(cfg.OUTPUT_DIR, "figures", name + ".png")
    fig.savefig(path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("  figure:", path)


def _note(ax, text):
    ax.text(0.03, 0.97, text, transform=ax.transAxes, va="top", color="black",
            bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="black", lw=0.6))


def _panel_label(ax, i):
    """A, B, ... above the panel's top-left corner, as the journal requires
    for multi-part figures."""
    ax.text(-0.02, 1.02, string.ascii_uppercase[i], transform=ax.transAxes,
            fontweight="bold", va="bottom", ha="left")


def _clean(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    ok = ~(np.isnan(x) | np.isnan(y))
    return x[ok], y[ok]


def paired_scatter(panels, xlabel, ylabel, name, rating_scale=True):
    """Two stacked scatter panels, original above fable, at single-column width,
    each with the equality line y = x. panels: [(title, x, y, note_or_None), ...].
    rating_scale fixes both axes to 1-6; otherwise both share data-fitted limits."""
    data = [(t, *_clean(x, y), note) for t, x, y, note in panels]
    if rating_scale:
        lo, hi = 0.5, 6.5
    else:
        allv = np.concatenate([np.concatenate([x, y]) for _, x, y, _ in data])
        lo, hi = allv.min() - 0.5, allv.max() + 0.5

    fig, axes = plt.subplots(2, 1, figsize=(COLUMN_WIDTH, COLUMN_WIDTH * 1.9),
                             sharex=True)
    rng = np.random.default_rng(0)
    jit = lambda a: a + rng.uniform(-cfg.JITTER, cfg.JITTER, len(a))
    for i, (ax, (title, x, y, note)) in enumerate(zip(axes, data)):
        ax.scatter(jit(x), jit(y), s=20, color=cfg.TEAL,
                   edgecolor="white", linewidth=0.4, zorder=3)
        ax.plot([lo, hi], [lo, hi], ls="--", lw=1.1, color=cfg.BROWN, zorder=2)
        ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)
        if rating_scale:
            ax.set_xticks(range(1, 7)); ax.set_yticks(range(1, 7))
        ax.set_aspect("equal")
        ax.set_title(title)
        ax.set_ylabel(ylabel)
        ax.grid(alpha=0.4, lw=0.5)
        if note:
            _note(ax, note)
        _panel_label(ax, i)
    axes[-1].set_xlabel(xlabel)
    fig.tight_layout()
    _save(fig, name)


def foundation_bars(taus, name):
    """Correlation of each foundation with the verdict, by version, one column wide.
    taus: {version: {foundation: tau}}"""
    xs, width = np.arange(len(cfg.FOUNDATIONS)), 0.38
    fig, ax = plt.subplots(figsize=(COLUMN_WIDTH, COLUMN_WIDTH * 0.7))
    for i, v in enumerate(cfg.VERSIONS):
        ax.bar(xs + (i - 0.5) * width, [taus[v][f] for f in cfg.FOUNDATIONS],
               width, label=v.capitalize(), color=[cfg.TEAL, cfg.BROWN][i])
    lowest = min(min(taus[v].values()) for v in cfg.VERSIONS)
    if lowest < 0:
        print(f"  warning: a foundation correlation is negative ({lowest:.2f}) "
              f"and falls below the 0-1 axis")
    ax.set_xticks(xs); ax.set_xticklabels([f.capitalize() for f in cfg.FOUNDATIONS])
    ax.set_ylabel("Correlation with verdict")
    ax.set_ylim(0, 1)
    ax.legend(frameon=False); ax.grid(axis="y", alpha=0.4, lw=0.5)
    fig.tight_layout()
    _save(fig, name)

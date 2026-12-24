"""Make the two figures. Run analysis.py first if you change the method."""

import matplotlib.pyplot as plt
import numpy as np
from nba_api.stats.static import teams

from analysis import load_shots, rate_teams, split_season

BLUE, INK, MUTED, GRID = "#257de0", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "Arial", "font.size": 10, "text.color": INK, "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": MUTED})
ABBR = {t["full_name"]: t["abbreviation"] for t in teams.get_teams()}
ABBR["LA Clippers"] = "LAC"


def clean(ax):
    for side in ax.spines.values():
        side.set_visible(False)
    ax.grid(color=GRID, lw=0.8)
    ax.axhline(0, color="#b0b0b0", lw=1)
    ax.axvline(0, color="#b0b0b0", lw=1)
    ax.tick_params(length=0)
    ax.set_axisbelow(True)


d = load_shots()
full = rate_teams(d, d.groupby("ZONE")["POINTS"].mean())
x, y = 100 * full["quality"], 100 * full["making"]

# Figure 1: where teams shoot vs how well they shoot
fig, ax = plt.subplots(figsize=(7, 10))
clean(ax)
ax.scatter(x, y, s=60, color=BLUE, edgecolor="white", lw=1.5, zorder=3)
NUDGE = {"NYK": (-6, -3, "right"), "MIN": (7, -4, "left"), "CLE": (5, 6, "left"), "CHA": (-6, 0, "right"),
         "ORL": (-6, 3, "right"), "PHI": (7, -2, "left"), "DEN": (6, 3, "left"), "LAL": (-6, -2, "right"),
         "MEM": (-6, -2, "right"), "PHX": (-2, 9, "center"), "TOR": (-6, 0, "right")}  # (dx, dy, ha) in points, for labels that would overlap
for team in full.index:
    dx, dy, ha = NUDGE.get(ABBR[team], (6, 0, "left"))
    ax.annotate(ABBR[team], (x[team], y[team]), xytext=(dx, dy), textcoords="offset points", fontsize=9,
                va="center", ha=ha, zorder=4)
ax.set_xlim(-5.5, 5.5)
ax.set_ylim(-8.3, 8.3)
ax.set_aspect("equal")  # same scale both ways, so the spreads compare fairly
ax.set_xlabel("Shot quality: points per 100 shots gained from where they shoot")
ax.set_ylabel("Shot making: points per 100 shots gained from how well they shoot")
corner = dict(fontsize=9, color=MUTED, style="italic")
ax.text(-5.4, 7.85, "Lower-value shots, strong shooting", va="top", **corner)
ax.text(5.4, 7.85, "Higher-value shots, strong shooting", va="top", ha="right", **corner)
ax.text(-5.4, -7.85, "Lower-value shots, weak shooting", **corner)
ax.text(5.4, -7.85, "Higher-value shots, weak shooting", ha="right", **corner)
fig.suptitle("NBA teams differ more in making shots than in choosing them", x=0.02, ha="left", fontsize=13,
             fontweight="bold")
fig.text(0.02, 0.945, "2025-26 regular season, compared with the league average. Free throws not included.",
         color=MUTED)
fig.tight_layout(rect=(0, 0, 1, 0.94))
fig.savefig("quality_vs_making.png", dpi=160)

# Figure 2: does each one carry over to the second half of the season?
first, second, _ = split_season(d)
value = first.groupby("ZONE")["POINTS"].mean()
a, b = rate_teams(first, value), rate_teams(second, value)
fig, axes = plt.subplots(1, 2, figsize=(9.5, 5.9), sharex=True, sharey=True)
for ax, col, title in zip(axes, ["quality", "making"], ["Shot quality", "Shot making"]):
    clean(ax)
    # center each half on its own league average so only team differences remain
    u, v = 100 * (a[col] - a[col].mean()), 100 * (b[col] - b[col].mean())
    ax.plot([-10, 10], [-10, 10], color="#b0b0b0", lw=1, ls=(0, (4, 4)))
    ax.scatter(u, v, s=50, color=BLUE, edgecolor="white", lw=1.5, zorder=3)
    ax.set_title(f"{title}: correlation {np.corrcoef(u, v)[0, 1]:.2f}", loc="left", fontsize=11, fontweight="bold")
    ax.set_xlabel("First half of the season")
    ax.set_xlim(-10, 10)
    ax.set_ylim(-10, 10)
    ax.set_xticks(range(-10, 11, 5))
    ax.set_yticks(range(-10, 11, 5))
    ax.set_aspect("equal")
axes[0].set_ylabel("Second half of the season")
axes[0].text(6.6, 8.6, "Same in both halves", color=MUTED, fontsize=8.5, ha="right", va="center")
fig.suptitle("Both carry over from one half of the season to the next", x=0.02, ha="left", fontsize=14,
             fontweight="bold")
fig.text(0.02, 0.905, "Each dot is a team. Points per 100 shots compared with the league average, 2025-26.",
         color=MUTED)
fig.tight_layout(rect=(0, 0, 1, 0.92))
fig.savefig("carry_over.png", dpi=160)
print(f"Full-season spread between teams: quality {x.std():.2f}, making {y.std():.2f} points per 100 shots")

"""Do the main findings survive other checks?

1. Repeat the test with odd vs even games instead of first vs second half.
2. Put intervals on the prediction errors, resampling teams.
3. Remove the small league-wide scoring change between halves.
"""

import numpy as np
import pandas as pd

from analysis import load_shots, rate_teams, rmse, split_season

d = load_shots()
full = rate_teams(d, d.groupby("ZONE")["POINTS"].mean())
print(f"Quality vs making across teams (full season): r = {np.corrcoef(full['quality'], full['making'])[0, 1]:.2f}")

first, second, _ = split_season(d)
games = np.sort(d["GAME_ID"].unique())
odd = d["GAME_ID"].isin(games[::2])
rng = np.random.default_rng(0)
for name, x, y in [("first -> second half", first, second), ("odd -> even games", d[odd], d[~odd]),
                   ("even -> odd games", d[~odd], d[odd])]:
    value = x.groupby("ZONE")["POINTS"].mean()
    a, b = rate_teams(x, value), rate_teams(y, value)
    truth = b["actual"] - y["POINTS"].mean()  # relative to that period's league average
    preds = {"league average": 0 * truth, "quality only": a["quality"], "making only": a["making"],
             "own scoring": a["quality"] + a["making"]}
    print(f"\n{name}: league average {x['POINTS'].mean():.3f} -> {y['POINTS'].mean():.3f}; "
          f"r quality {np.corrcoef(a['quality'], b['quality'])[0, 1]:.2f}, making {np.corrcoef(a['making'], b['making'])[0, 1]:.2f}; "
          f"quality vs making (test) {np.corrcoef(a['quality'], b['making'])[0, 1]:.2f}")
    for col in ["quality", "making"]:
        i = rng.integers(0, 30, (5000, 30))  # resample teams
        boot = [np.corrcoef(a[col].to_numpy()[k], b[col].to_numpy()[k])[0, 1] for k in i]
        lo, hi = np.percentile(boot, [2.5, 97.5])
        print(f"  {col} correlation, 95% interval: {lo:.2f} to {hi:.2f}")
    base = truth ** 2
    for label, p in preds.items():
        err = (truth - p) ** 2
        i = rng.integers(0, 30, (5000, 30))
        diffs = np.sqrt(err.to_numpy()[i].mean(axis=1)) - np.sqrt(base.to_numpy()[i].mean(axis=1))
        lo, hi = np.percentile(diffs, [2.5, 97.5])
        print(f"  {label:15s} error {rmse(p, truth):.4f}   vs league average: {lo:+.4f} to {hi:+.4f}")


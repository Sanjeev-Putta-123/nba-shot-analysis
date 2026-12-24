"""Shot quality vs shot making for all 30 NBA teams, 2025-26 regular season.

Shot quality = expected points per shot, using only WHERE a team shoots.
Shot making  = actual points per shot minus expected: how WELL it shoots.

Run:  .venv\\Scripts\\python analysis.py
"""

import numpy as np
import pandas as pd

ZONES = {
    "Restricted Area": "Rim",
    "In The Paint (Non-RA)": "Paint",
    "Mid-Range": "Mid-range",
    "Left Corner 3": "Corner 3",
    "Right Corner 3": "Corner 3",
    "Above the Break 3": "Other 3",
}


def load_shots(path="data/shots_2025-26.csv"):
    """One row per shot. SHOT_MADE_FLAG is 1 for a make and 0 for a miss."""
    cols = ["GAME_ID", "TEAM_NAME", "GAME_DATE", "SHOT_TYPE", "SHOT_ZONE_BASIC", "SHOT_MADE_FLAG"]
    d = pd.read_csv(path, usecols=cols, dtype={"GAME_ID": str})
    d["ZONE"] = d["SHOT_ZONE_BASIC"].map(ZONES)  # shots from beyond half court become missing
    d = d.dropna(subset=["ZONE"])

    # VALUE is what the shot is worth. POINTS is what it scored (0 for a miss).
    d["VALUE"] = np.where(d["SHOT_TYPE"] == "3PT Field Goal", 3, 2)
    d["POINTS"] = d["VALUE"] * d["SHOT_MADE_FLAG"]
    return d


def zone_values(shots):
    """Average points per shot from each zone."""
    return shots.groupby("ZONE")["POINTS"].mean()


def rate_teams(shots, zone_value):
    """Split each team's points per shot into quality and making."""
    # Give every shot the average value of its zone.
    s = shots.assign(EXPECTED=shots["ZONE"].map(zone_value))
    t = s.groupby("TEAM_NAME").agg(shots=("POINTS", "size"), actual=("POINTS", "mean"),
                                   expected=("EXPECTED", "mean"))
    league_expected = s["EXPECTED"].mean()

    t["quality"] = t["expected"] - league_expected
    t["making"] = t["actual"] - t["expected"]
    return t


def carry_over(first_half, second_half):
    """Correlation between the two halves: 1 = same order of teams, 0 = no link."""
    return np.corrcoef(first_half, second_half)[0, 1]


def split_season(d):
    """First half and second half of the season, by game date."""
    dates = d.drop_duplicates("GAME_ID")["GAME_DATE"].sort_values()
    cutoff = dates.iloc[len(dates) // 2]
    return d[d["GAME_DATE"] < cutoff], d[d["GAME_DATE"] >= cutoff], cutoff


def rmse(prediction, truth):
    """Typical size of the prediction error."""
    return float(np.sqrt(np.mean((prediction - truth) ** 2)))


def main():
    d = load_shots()
    first, second, cutoff = split_season(d)
    print(f"Shots used: {len(d):,}. First half: {len(first):,}. Second half (from {cutoff}): {len(second):,}")

    # Learn zone values on the first half only, then test on the second half
    zone_value = zone_values(first)
    print("\nPoints per shot by zone (first half)\n", zone_value.round(3).to_string())
    a, b = rate_teams(first, zone_value), rate_teams(second, zone_value)
    print("\nDoes it carry over to the second half? (correlation)")
    print(f"  quality: {carry_over(a['quality'], b['quality']):.2f}")
    print(f"  making:  {carry_over(a['making'], b['making']):.2f}")

    average = first["POINTS"].mean()
    print("\nError when predicting second-half points per shot (lower is better)")
    print(f"  same number for every team:  {rmse(average, b['actual']):.4f}")
    print(f"  shot quality only:           {rmse(average + a['quality'], b['actual']):.4f}")
    print(f"  own first-half scoring:      {rmse(a['actual'], b['actual']):.4f}")

    full = rate_teams(d, zone_values(d)).sort_values("actual", ascending=False)
    full["quality_per100"] = 100 * full["quality"]
    full["making_per100"] = 100 * full["making"]
    full.to_csv("team_ratings.csv")
    print("\nFull season, points per 100 shots vs league average")
    print(full[["actual", "quality_per100", "making_per100"]].round(3).to_string())


if __name__ == "__main__":
    main()

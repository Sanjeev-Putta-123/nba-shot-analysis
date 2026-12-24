"""Check that the downloaded shot data is complete and consistent."""

import pandas as pd

d = pd.read_csv("data/shots_2025-26.csv", dtype={"GAME_ID": str})
games = d.groupby("TEAM_NAME")["GAME_ID"].nunique()
print(f"Shots: {len(d):,}   Teams: {len(games)}   Games: {d['GAME_ID'].nunique():,}")
print(f"Games per team: {games.min()} to {games.max()}")
print(f"Dates: {d['GAME_DATE'].min()} to {d['GAME_DATE'].max()}")
print(f"Duplicate shots: {d.duplicated(['GAME_ID', 'GAME_EVENT_ID']).sum()}")
print(f"Missing values: {d.isna().sum().sum()}")

points = d["SHOT_TYPE"].str[0].astype(int)
d["POINTS"] = points * d["SHOT_MADE_FLAG"]
is3 = points == 3
print(f"League 2PT%: {d.loc[~is3, 'SHOT_MADE_FLAG'].mean():.3f}   3PT%: {d.loc[is3, 'SHOT_MADE_FLAG'].mean():.3f}")
print(d.groupby("SHOT_ZONE_BASIC").agg(shots=("POINTS", "size"), make_pct=("SHOT_MADE_FLAG", "mean"),
                                       points_per_shot=("POINTS", "mean")).round(3))

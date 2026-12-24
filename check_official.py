"""Compare our points per shot with the NBA's official team totals (needs internet)."""

import pandas as pd
from nba_api.stats.endpoints import leaguedashteamstats

from analysis import load_shots

d = load_shots()
t = leaguedashteamstats.LeagueDashTeamStats(season="2025-26", season_type_all_star="Regular Season",
                                            per_mode_detailed="Totals", timeout=30).get_data_frames()[0]
t = t.set_index("TEAM_NAME")
official = (2 * t["FGM"] + t["FG3M"]) / t["FGA"]
ours = d.groupby("TEAM_NAME")["POINTS"].mean()
gap = (ours - official).dropna()
print(f"Teams matched: {len(gap)}")
print(f"Shots: {len(d):,} ours, {t['FGA'].sum():,} official")
print(f"Makes: {d['SHOT_MADE_FLAG'].sum():,} ours, {t['FGM'].sum():,} official")
print(f"Gap in points per shot: average {gap.mean():+.4f}, largest {gap.abs().max():.4f}")
print(f"Rank agreement: {ours.rank().corr(official.rank()):.3f}")

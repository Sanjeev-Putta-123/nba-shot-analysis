"""Download every regular-season shot for one NBA season from stats.nba.com.

Saves one CSV per team in data/raw (so a stopped download can resume),
then combines them into data/shots_<season>.csv.

Run:  .venv\\Scripts\\python download_shots.py          (all 30 teams)
      .venv\\Scripts\\python download_shots.py UTA      (one team, as a test)
"""

import sys
import time
from pathlib import Path

import pandas as pd
from nba_api.stats.endpoints import shotchartdetail
from nba_api.stats.static import teams

SEASON = "2025-26"
RAW = Path("data/raw")
RAW.mkdir(parents=True, exist_ok=True)


def download_team(team):
    path = RAW / f"{SEASON}_{team['abbreviation']}.csv"
    if path.exists():
        return pd.read_csv(path, dtype={"GAME_ID": str})
    for attempt in range(3):
        try:
            shots = shotchartdetail.ShotChartDetail(
                team_id=team["id"],
                player_id=0,  # 0 = every player on the team
                season_nullable=SEASON,
                season_type_all_star="Regular Season",
                context_measure_simple="FGA",  # attempts, not only makes
                timeout=60,
            ).get_data_frames()[0]
            break
        except Exception as error:
            print(f"  {team['abbreviation']} attempt {attempt + 1} failed: {error}")
            if attempt == 2:
                raise
            time.sleep(10)
    shots.to_csv(path, index=False)
    time.sleep(2)  # be polite to the server
    return shots


wanted = sys.argv[1:]
all_teams = [t for t in teams.get_teams() if not wanted or t["abbreviation"] in wanted]
frames = []
for team in all_teams:
    shots = download_team(team)
    print(f"{team['abbreviation']}: {len(shots):,} shots, {shots['GAME_ID'].nunique()} games")
    frames.append(shots)

if not wanted:
    combined = pd.concat(frames, ignore_index=True)
    out = Path(f"data/shots_{SEASON}.csv")
    combined.to_csv(out, index=False)
    print(f"Saved {len(combined):,} shots to {out}")

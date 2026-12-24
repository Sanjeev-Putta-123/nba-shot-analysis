# NBA shot quality vs shot making

Do NBA teams score because of where they shoot, or because of how well they shoot? This project splits every team's scoring into those two parts, using all 219,131 shots from inside half court in the 2025-26 regular season.

![Shot quality and shot making for all 30 teams](quality_vs_making.png)

## Method

Each shot gets the average number of points scored from its zone:

| Zone | Share of shots | Points per shot |
|---|---|---|
| Rim | 28% | 1.34 |
| Corner 3 | 11% | 1.16 |
| Other 3 | 31% | 1.05 |
| Paint, outside the rim | 20% | 0.89 |
| Mid-range | 10% | 0.83 |

A team's points per shot then splits into two parts, both compared with the league:

- **Shot quality:** what an average team would score from the same spots, minus the league average.
- **Shot making:** what the team actually scored, minus what an average team would score from those spots.

## Results

**Teams differ about twice as much in making shots as in choosing them.** The spread between teams (standard deviation) is 3.5 points per 100 shots for making and 1.7 for quality.

**Better shots did not mean more points.** The Chicago Bulls had the best shot quality in the league, at 3.9 points per 100 shots above average, but were only about average in scoring. They took good shots but didn't make enough of them: their shot making was 3.6 below average. The Denver Nuggets were slightly below average in quality and still scored the most per shot, because their shot making was 7.0 above average.

## Testing on later games

I learned the zone values and team ratings from the first half of the season and tested them on the second half.

![First half against second half](carry_over.png)

Both parts carry over. The correlation between halves is 0.89 for quality (95% interval 0.76 to 0.95) and 0.75 for making (0.56 to 0.88).

Shot quality alone did not help predict which teams would score more:

| Prediction for the second half | Typical error (points per shot) |
|---|---|
| Same number for every team | 0.0326 |
| First-half shot quality only | 0.0375 |
| The team's own first-half scoring | 0.0276 |

With only 30 teams, the differences between these errors could be due to chance.

## Limitations

- The data has the location of each shot, but not how close the defender was. Shot making therefore includes anything the zones miss, such as how open the shots were.
- Five zones are coarse. A 24-foot three and a 30-foot three count the same.
- Free throws are not included, which understates shots at the rim, where players are fouled more.
- The 29 shots from beyond half court are left out.

## Checks

- The data has all 82 games for all 30 teams, with no duplicate shots.
- Points per shot match the NBA's official team totals to within 0.001 for every team (`check_official.py`).
- Comparing odd and even games instead of the two halves gives correlations of 0.89 to 0.90 for quality and 0.65 for making (`robustness.py`).

## Run it

On Windows:

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python download_shots.py
.venv\Scripts\python analysis.py
.venv\Scripts\python plots.py
```

| File | What it does |
|---|---|
| `download_shots.py` | Downloads the shots from stats.nba.com with `nba_api` |
| `analysis.py` | Calculates quality and making, and tests them on the second half |
| `plots.py` | Draws both figures |
| `check_data.py`, `check_official.py`, `robustness.py` | Check the data and the results |
| `team_ratings.csv` | Ratings for all 30 teams |

I built this project with help from Claude Code, which suggested the method and wrote the download, plotting and checking scripts and the outline of `analysis.py`. I chose to compare all 30 teams and, with its guidance, wrote the core calculations: the points on each shot, the zone values, quality and making, and the correlation between halves.

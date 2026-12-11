# Manchester United Performance Analytics

Four seasons of real Manchester United Premier League results, broken down by season, venue, opponent and half-time position, to see what separated the good years from the frustrating ones.

**Live case study:** https://jayd409.github.io/projects/manchester-united-analytics/

## Business question
What separated Manchester United's better Premier League seasons from the weaker ones between 2020-21 and 2023-24?

## Approach
- Extracts all 152 Manchester United league matches from openfootball's public-domain results (scripts/build_dataset.py).
- Loads them into SQLite and analyses season records, home vs away form, half-time position and opponents with SQL.
- Plots a rolling ten-match points-per-game form line across all four seasons.

## Key results
- Points by season: 74 (2020-21), 58 (2021-22), 75 (2022-23) and 60 (2023-24).
- Home win rate 57.9% versus 44.7% away.
- When leading at half-time, United won 40 of 50 matches; when trailing they won 8 of 38.
- Against Big Six rivals they averaged 1.13 points per game, against 1.98 versus the rest of the league.

## Data
Real match results from openfootball (https://github.com/openfootball/england), public domain. Eleven matches have no half-time score in the source and are excluded from the half-time analysis.

## How to run
Requires Python 3.9 or newer.

```bash
git clone https://github.com/jayd409/manchester-united-analytics.git
cd manchester-united-analytics
pip install -r requirements.txt
python main.py
```

Then open `outputs/manutd_dashboard.html` in a browser.

## Outputs
- `outputs/manutd_dashboard.html`
- `outputs/match_log.csv`
- `outputs/data.db` (SQLite database)

## Project structure
```
.gitignore
data/man_united_matches.csv
main.py
requirements.txt
scripts/build_dataset.py
src/charts.py
src/database.py
src/utils.py
```

## Tech stack
Python, pandas, SQLite, Matplotlib, Seaborn

## Author
Jay Desai · [desai.p.jay@gmail.com](mailto:desai.p.jay@gmail.com) · [Portfolio](https://jayd409.github.io) · [GitHub](https://github.com/jayd409)

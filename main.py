"""Manchester United Premier League performance, 2020-21 to 2023-24.

Uses real match results (openfootball, public domain) stored in data/.
"""
import os
import sys

sys.path.insert(0, 'src')
os.makedirs('outputs', exist_ok=True)

import pandas as pd
from database import save_to_db, query
from charts import build_dashboard

matches = pd.read_csv('data/man_united_matches.csv', parse_dates=['date'])
save_to_db(matches, 'matches')

print('=' * 60)
print('  Manchester United — Premier League 2020-21 to 2023-24')
print('=' * 60)
print(f'  Matches: {len(matches)}  |  Seasons: {matches.season.nunique()}  |  '
      f'Opponents: {matches.opponent.nunique()}')

seasons = query("""
    SELECT season,
           SUM(result = 'W') AS wins, SUM(result = 'D') AS draws, SUM(result = 'L') AS losses,
           SUM(goals_for) AS goals_for, SUM(goals_against) AS goals_against,
           SUM(goals_for) - SUM(goals_against) AS goal_diff,
           SUM(points) AS points,
           ROUND(1.0 * SUM(points) / COUNT(*), 2) AS points_per_game
    FROM matches GROUP BY season ORDER BY season
""")
print('\n--- Season record ---')
print(seasons.to_string(index=False))

venue = query("""
    SELECT venue, COUNT(*) AS played,
           ROUND(100.0 * SUM(result = 'W') / COUNT(*), 1) AS win_pct,
           ROUND(AVG(goals_for), 2) AS goals_scored_pg,
           ROUND(AVG(goals_against), 2) AS goals_conceded_pg,
           ROUND(1.0 * SUM(points) / COUNT(*), 2) AS points_per_game
    FROM matches GROUP BY venue ORDER BY venue DESC
""")
print('\n--- Home vs away ---')
print(venue.to_string(index=False))

halftime = query("""
    SELECT CASE WHEN ht_goals_for > ht_goals_against THEN 'Leading'
                WHEN ht_goals_for = ht_goals_against THEN 'Level'
                ELSE 'Trailing' END AS at_half_time,
           COUNT(*) AS matches,
           SUM(result = 'W') AS won, SUM(result = 'D') AS drew, SUM(result = 'L') AS lost,
           ROUND(1.0 * SUM(points) / COUNT(*), 2) AS points_per_game
    FROM matches
    WHERE ht_goals_for IS NOT NULL
    GROUP BY at_half_time ORDER BY points_per_game DESC
""")
n_ht = int(halftime['matches'].sum())
print(f'\n--- Half-time position vs final result ({n_ht} matches with a recorded half-time score) ---')
print(halftime.to_string(index=False))

opponents = query("""
    SELECT opponent, COUNT(*) AS played, SUM(result = 'W') AS wins,
           SUM(result = 'L') AS losses, SUM(points) AS points,
           ROUND(1.0 * SUM(points) / COUNT(*), 2) AS points_per_game
    FROM matches GROUP BY opponent HAVING played >= 8
    ORDER BY points_per_game DESC, opponent
""")
print('\n--- Opponents faced in all four seasons (8 matches each), by points per game ---')
print(opponents.to_string(index=False))

big_six = query("""
    SELECT CASE WHEN opponent IN ('Arsenal', 'Chelsea', 'Liverpool', 'Manchester City',
                                  'Tottenham Hotspur') THEN 'Big Six rivals' ELSE 'Rest of league' END AS opposition,
           COUNT(*) AS played, ROUND(1.0 * SUM(points) / COUNT(*), 2) AS points_per_game,
           SUM(goals_for) AS goals_for, SUM(goals_against) AS goals_against
    FROM matches GROUP BY opposition
""")
print('\n--- Big Six rivals vs rest of the league ---')
print(big_six.to_string(index=False))

matches.to_csv('outputs/match_log.csv', index=False)
build_dashboard(matches, seasons, venue, halftime, opponents, big_six)
print('\nDone — open outputs/manutd_dashboard.html')

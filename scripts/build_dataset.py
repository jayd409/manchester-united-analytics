"""Build data/man_united_matches.csv from openfootball's Premier League results.

Source: https://github.com/openfootball/england (public domain, CC0).

Usage:
    git clone --depth 1 https://github.com/openfootball/england
    python scripts/build_dataset.py path/to/england
"""
import csv
import os
import re
import sys
from datetime import date

SEASONS = ['2020-21', '2021-22', '2022-23', '2023-24']
TEAM = 'Manchester United FC'
MONTHS = {m: i for i, m in enumerate(
    ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'], 1)}

DATE_RE = re.compile(r'^\s*\[?(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun) (\w{3}) (\d{1,2})\]?\s*$')
MATCHDAY_RE = re.compile(r'Matchday (\d+)')
MATCH_RE = re.compile(
    r'^\s*(?:\d{1,2}[.:]\d{2})?\s*(?P<home>.+?)\s{2,}(?P<hg>\d+)-(?P<ag>\d+)'
    r'(?:\s*\((?P<hhg>\d+)-(?P<hag>\d+)\))?\s{2,}(?P<away>.+?)\s*$')


def short(name):
    """'Brighton & Hove Albion FC' -> 'Brighton & Hove Albion'."""
    return re.sub(r'^AFC |\s+(FC|AFC)$', '', name).strip()


def parse_season(path, season):
    start_year = int(season[:4])
    rows, current, matchday = [], None, None
    for line in open(path, encoding='utf-8'):
        m = MATCHDAY_RE.search(line)
        if m:
            matchday = int(m.group(1))
            continue
        m = DATE_RE.match(line)
        if m:
            month = MONTHS[m.group(1)]
            year = start_year if month >= 7 else start_year + 1
            current = date(year, month, int(m.group(2)))
            continue
        m = MATCH_RE.match(line)
        if not m or TEAM not in (m.group('home'), m.group('away')):
            continue
        home = m.group('home') == TEAM
        hg, ag = int(m.group('hg')), int(m.group('ag'))
        hhg, hag = m.group('hhg'), m.group('hag')
        gf, ga = (hg, ag) if home else (ag, hg)
        ht_gf, ht_ga = ((int(hhg), int(hag)) if home else (int(hag), int(hhg))) if hhg else (None, None)
        result = 'W' if gf > ga else 'D' if gf == ga else 'L'
        rows.append({
            'season': season, 'date': current.isoformat(), 'matchday': matchday,
            'venue': 'Home' if home else 'Away',
            'opponent': short(m.group('away') if home else m.group('home')),
            'goals_for': gf, 'goals_against': ga, 'ht_goals_for': ht_gf, 'ht_goals_against': ht_ga,
            'result': result, 'points': {'W': 3, 'D': 1, 'L': 0}[result],
        })
    return rows


def main(src):
    rows = []
    for season in SEASONS:
        season_rows = parse_season(os.path.join(src, season, '1-premierleague.txt'), season)
        assert len(season_rows) == 38, (season, len(season_rows))
        rows += season_rows
    rows.sort(key=lambda r: r['date'])
    os.makedirs('data', exist_ok=True)
    with open('data/man_united_matches.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f'Wrote {len(rows)} matches to data/man_united_matches.csv')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'england')

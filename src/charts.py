import matplotlib.pyplot as plt
import numpy as np
from utils import make_html

RED, GOLD, GREY, DARK = '#DA291C', '#FBE122', '#9CA3AF', '#1F2937'


def build_dashboard(matches, seasons, venue, halftime, opponents, big_six):
    charts = []

    # 1. Points per season with W/D/L split
    fig, ax = plt.subplots(figsize=(8, 4.5))
    x = np.arange(len(seasons))
    ax.bar(x, seasons['wins'] * 3, color=RED, label='Points from wins')
    ax.bar(x, seasons['draws'], bottom=seasons['wins'] * 3, color=GREY, label='Points from draws')
    for i, p in enumerate(seasons['points']):
        ax.text(i, p + 1.5, str(p), ha='center', fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(seasons['season'])
    ax.set_ylabel('League points')
    ax.set_ylim(0, seasons['points'].max() * 1.18)
    ax.legend(loc='lower right')
    ax.set_title('League Points by Season')
    charts.append(('Points by Season', fig))

    # 2. Goals for vs against per season
    fig, ax = plt.subplots(figsize=(8, 4.5))
    w = 0.38
    ax.bar(x - w / 2, seasons['goals_for'], w, color=RED, label='Scored')
    ax.bar(x + w / 2, seasons['goals_against'], w, color=DARK, label='Conceded')
    ax.set_xticks(x)
    ax.set_xticklabels(seasons['season'])
    ax.set_ylabel('Goals')
    ax.legend()
    ax.set_title('Goals Scored vs Conceded')
    charts.append(('Goals Scored vs Conceded', fig))

    # 3. Rolling form (points per game, 10-match window) across all four seasons
    fig, ax = plt.subplots(figsize=(10, 4.2))
    m = matches.sort_values('date').reset_index(drop=True)
    roll = m['points'].rolling(10).mean()
    ax.plot(m.index + 1, roll, color=RED, linewidth=2)
    for b in m.index[m['season'] != m['season'].shift()][1:]:
        ax.axvline(b + 0.5, color=GREY, linestyle='--', linewidth=1)
    for s, grp in m.groupby('season'):
        ax.text(grp.index.min() + 19, 2.85, s, ha='center', color=DARK, fontsize=9)
    ax.set_ylim(0, 3)
    ax.set_xlabel('Match number (Sep 2020 → May 2024)')
    ax.set_ylabel('Points per game')
    ax.set_title('Form: Rolling 10-Match Points per Game')
    charts.append(('Rolling Form', fig))

    # 4. Home vs away
    fig, ax = plt.subplots(figsize=(8, 4.5))
    metrics = ['win_pct', 'points_per_game', 'goals_scored_pg', 'goals_conceded_pg']
    labels = ['Win %', 'Points / game', 'Scored / game', 'Conceded / game']
    home = venue.set_index('venue').loc['Home', metrics].values.astype(float)
    away = venue.set_index('venue').loc['Away', metrics].values.astype(float)
    # Win % on its own scale: show as fraction so all bars share an axis
    home[0] /= 100
    away[0] /= 100
    xi = np.arange(len(metrics))
    ax.bar(xi - w / 2, home, w, color=RED, label='Home')
    ax.bar(xi + w / 2, away, w, color=DARK, label='Away')
    ax.set_xticks(xi)
    ax.set_xticklabels(['Win rate'] + labels[1:])
    ax.legend()
    ax.set_title('Home vs Away (win rate shown as a fraction)')
    charts.append(('Home vs Away', fig))

    # 5. Half-time state vs final outcome
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ht = halftime.set_index('at_half_time').reindex(['Leading', 'Level', 'Trailing'])
    tot = ht[['won', 'drew', 'lost']].sum(axis=1)
    left = np.zeros(len(ht))
    for col, colr, lab in [('won', RED, 'Won'), ('drew', GREY, 'Drew'), ('lost', DARK, 'Lost')]:
        share = ht[col] / tot * 100
        ax.barh(ht.index, share, left=left, color=colr, label=lab)
        left += share
    ax.invert_yaxis()
    ax.set_xlabel('% of matches')
    ax.legend(loc='lower right')
    ax.set_title('Final Result by Half-Time Position')
    charts.append(('Half-Time vs Full-Time', fig))

    # 6. Opponents faced in all four seasons
    fig, ax = plt.subplots(figsize=(8, 5))
    o = opponents.sort_values('points_per_game')
    ax.barh(o['opponent'], o['points_per_game'], color=[RED if v >= 1.5 else GREY for v in o['points_per_game']])
    ax.set_xlabel('Points per game (8 matches each)')
    ax.set_title('Record vs Ever-Present Opponents')
    charts.append(('Record by Opponent', fig))

    s = seasons.set_index('season')
    ppg = matches['points'].mean()
    lead = halftime.set_index('at_half_time').loc['Leading']
    kpis = [
        ('Matches Analysed', f"{len(matches)}"),
        ('Best Season', f"{s['points'].idxmax()} ({s['points'].max()} pts)"),
        ('Points per Game', f"{ppg:.2f}"),
        ('Won After Leading at Half-Time', f"{lead['won'] / lead['matches']:.0%}"),
    ]
    html = make_html(charts, 'Manchester United — Premier League 2020-24', kpis)
    with open('outputs/manutd_dashboard.html', 'w') as f:
        f.write(html)

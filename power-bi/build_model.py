"""Prepare the match-spacing tables from the existing project exports."""
import csv
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path
import argparse
import math

ROOT = Path(__file__).resolve().parent

def read_csv(path):
    with path.open(newline='', encoding='utf-8-sig') as file:
        return list(csv.DictReader(file))

def write_csv(path, rows):
    with path.open('w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def optional_int(value):
    return int(value) if value else None

def build(source, reference, destination):
    rows = read_csv(source)
    assert len(rows) == 760
    matches = defaultdict(list)
    for r in rows:
        matches[int(r['id'])].append(r)
    assert len(matches) == 380 and all(len(g) == 2 for g in matches.values())
    teams = sorted({r['team'] for r in rows})
    assert len(teams) == 20 and Counter(r['team'] for r in rows) == dict.fromkeys(teams, 38)
    facts = []
    for match_id, pair in sorted(matches.items()):
        a, b = pair
        assert a['team'] == b['opponent'] and b['team'] == a['opponent']
        assert a['date'] == b['date'] and {a['venue'], b['venue']} == {'Home', 'Away'}
        assert a['goals_for'] == b['goals_against'] and b['goals_for'] == a['goals_against']
        for r, opp in ((a, b), (b, a)):
            own, other = optional_int(r['days_since_league_game']), optional_int(opp['days_since_league_game'])
            category = ('Not comparable' if own is None or other is None else
                        'Fewer days' if own < other else 'More days' if own > other else 'Same days')
            gf, ga, points = map(int, (r['goals_for'], r['goals_against'], r['points']))
            assert points == (3 if gf > ga else 1 if gf == ga else 0)
            assert own is None or own > 0
            facts.append(dict(MatchID=match_id, Date=r['date'], Team=r['team'], Opponent=opp['team'],
                              Venue=r['venue'], GoalsFor=gf, GoalsAgainst=ga, Points=points,
                              Won=int(gf > ga), DaysSinceLeagueGame=own, OpponentDays=other,
                              GapCategory=category, PriorGames=int(r['prior_games']),
                              PriorFivePPG=r['prior_five_ppg'] or None))
    assert len({(f['MatchID'], f['Team']) for f in facts}) == 760
    summary = defaultdict(list)
    for f in facts:
        if f['GapCategory'] != 'Not comparable':
            summary[(f['GapCategory'], f['Venue'])].append(f)
    assert len(summary) == 6
    ref = read_csv(reference)
    assert len(ref) == 6
    for r in ref:
        group = summary[(r['day_gap'], r['venue'])]
        assert len(group) == int(r['team_games'])
        assert math.isclose(sum(f['Points'] for f in group)/len(group), float(r['points_per_game']), abs_tol=.000501)
        assert math.isclose(100*sum(f['Won'] for f in group)/len(group), float(r['win_pct']), abs_tol=.050001)
    counts = Counter(f['GapCategory'] for f in facts)
    assert counts['Not comparable'] == 20
    start = date.fromisoformat(min(f['Date'] for f in facts))
    end = date.fromisoformat(max(f['Date'] for f in facts))
    dates = []
    for offset in range((end-start).days+1):
        day = start+timedelta(days=offset)
        dates.append(dict(Date=day.isoformat(), Year=day.year, Month=day.strftime('%b %Y'), MonthSort=day.year*100+day.month))
    destination.mkdir(parents=True, exist_ok=True)
    write_csv(destination/'TeamGames.csv', facts)
    write_csv(destination/'Teams.csv', [dict(Team=t) for t in teams])
    write_csv(destination/'Dates.csv', dates)
    write_csv(destination/'GapCategories.csv', [dict(GapCategory=c, SortOrder=i) for i,c in enumerate(['Fewer days','Same days','More days','Not comparable'],1)])
    print('PASS: 380 paired matches, 760 unique team-games, 20 teams, 740 comparable rows, 20 excluded rows.')
    print('PASS: all six original group counts, points averages and win percentages reproduced.')
    return facts

if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--source', type=Path, default=ROOT.parent/'team_games.csv')
    parser.add_argument('--reference', type=Path, default=ROOT.parent/'results_by_gap.csv')
    parser.add_argument('--destination', type=Path, default=ROOT/'data')
    args=parser.parse_args()
    build(args.source, args.reference, args.destination)

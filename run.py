"""Build a local SQLite database and export the analysis. Uses Python's standard library."""
import csv
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "premier_league_2023_24.json"

def build(connection, raw):
    matches = raw["matches"]
    rows = []
    seen = set()
    for i, m in enumerate(matches, 1):
        home, away = m["team1"], m["team2"]
        key = (home, away)
        assert key not in seen and home != away
        seen.add(key)
        score = m["score"]["ft"]
        assert len(score) == 2 and all(type(s) is int and s >= 0 for s in score)
        rows.append((i, m["date"], home, away, *score))
    connection.execute("""CREATE TABLE matches (
        id INTEGER PRIMARY KEY, date TEXT NOT NULL, home TEXT NOT NULL,
        away TEXT NOT NULL, home_goals INTEGER NOT NULL, away_goals INTEGER NOT NULL
    )""")
    connection.executemany("INSERT INTO matches VALUES (?,?,?,?,?,?)", rows)
    connection.executescript((ROOT / "analysis.sql").read_text())
    connection.commit()

def export(connection, view, filename):
    cur = connection.execute("SELECT * FROM " + view)
    with (ROOT / filename).open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([c[0] for c in cur.description])
        writer.writerows(cur)

def check(connection):
    assert connection.execute("SELECT COUNT(*) FROM matches").fetchone()[0] == 380
    assert connection.execute("SELECT COUNT(*) FROM team_games").fetchone()[0] == 760
    assert connection.execute("SELECT COUNT(DISTINCT team) FROM team_games").fetchone()[0] == 20
    assert connection.execute("SELECT COUNT(*) FROM (SELECT team FROM team_games GROUP BY team HAVING COUNT(*) != 38)").fetchone()[0] == 0
    assert connection.execute("SELECT COUNT(*) FROM team_games WHERE days_since_league_game IS NULL").fetchone()[0] == 20
    assert connection.execute("SELECT COUNT(*) FROM team_games WHERE days_since_league_game <= 0").fetchone()[0] == 0
    assert connection.execute("SELECT COUNT(*) FROM team_games WHERE prior_games=0 AND prior_five_ppg IS NOT NULL").fetchone()[0] == 0
    assert connection.execute("SELECT COUNT(*) FROM rest_comparison").fetchone()[0] == 760
    assert connection.execute("SELECT COUNT(*) FROM rest_comparison WHERE day_gap='More days'").fetchone()[0] == connection.execute("SELECT COUNT(*) FROM rest_comparison WHERE day_gap='Fewer days'").fetchone()[0]
    print("All nine data checks passed.")

def main():
    with sqlite3.connect(":memory:") as con:
        build(con, json.loads(DATA.read_text()))
        check(con)
        for view, name in [("team_games","team_games.csv"),("results_by_gap","results_by_gap.csv"),("results_by_form","results_by_form.csv")]:
            export(con,view,name)
        print("\nDays since previous league match by venue")
        for row in con.execute("SELECT * FROM results_by_gap ORDER BY venue,day_gap"):
            print(*row, sep=" | ")

if __name__ == "__main__":
    main()

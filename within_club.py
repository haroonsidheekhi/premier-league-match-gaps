"""Compare league-match gaps within the same club and venue.

Run from any directory with Python 3. No third-party packages required.
"""
import csv
import json
import sqlite3
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from statistics import mean

from run import DATA, build, check

ROOT = Path(__file__).resolve().parent
MIN_GAMES = 3


@dataclass(frozen=True)
class Group:
    team: str
    venue: str
    fewer_games: int
    fewer_points: int
    more_games: int
    more_points: int

    @property
    def difference(self):
        if not self.fewer_games or not self.more_games:
            return None
        return Fraction(self.fewer_points, self.fewer_games) - Fraction(
            self.more_points, self.more_games
        )

    def eligible(self, minimum):
        return min(self.fewer_games, self.more_games) >= minimum


def groups(connection):
    query = (ROOT / "within_club.sql").read_text()
    return [Group(*row) for row in connection.execute(query)]


def summarize(rows, minimum, venue="All"):
    selected = [
        row for row in rows if row.eligible(minimum)
        and (venue == "All" or row.venue == venue)
    ]
    deltas = [row.difference for row in selected]
    return {
        "minimum": minimum,
        "venue": venue,
        "groups": len(selected),
        "team_games": sum(r.fewer_games + r.more_games for r in selected),
        "positive": sum(d > 0 for d in deltas),
        "negative": sum(d < 0 for d in deltas),
        "equal": sum(d == 0 for d in deltas),
        "difference": mean(deltas) if deltas else None,
    }


def number(value):
    return "" if value is None else f"{float(value):.6f}"


def write_csv(path, header, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)


def export(rows, out):
    write_csv(out / "within_club_groups.csv",
              ["team", "venue", "fewer_games", "fewer_points", "more_games",
               "more_points", "fewer_ppg", "more_ppg", "difference_ppg",
               "included_min_3"],
              ([r.team, r.venue, r.fewer_games, r.fewer_points, r.more_games,
                r.more_points,
                number(Fraction(r.fewer_points, r.fewer_games)) if r.fewer_games else "",
                number(Fraction(r.more_points, r.more_games)) if r.more_games else "",
                number(r.difference), int(r.eligible(MIN_GAMES))] for r in rows))
    summaries = [summarize(rows, m, venue) for m in range(1, 6)
                 for venue in ("Home", "Away", "All")]
    write_csv(out / "within_club_sensitivity.csv",
              ["minimum_matches_per_side", "venue", "club_venue_groups",
               "team_games", "positive", "negative", "equal",
               "mean_difference_ppg"],
              ([s["minimum"], s["venue"], s["groups"], s["team_games"],
                s["positive"], s["negative"], s["equal"],
                number(s["difference"])] for s in summaries))
    (out / "within_club.svg").write_text(render_chart(summaries), encoding="utf-8")


def render_chart(summaries):
    """A deterministic SVG with summary bars and sample-size sensitivity."""
    s = { (row["minimum"], row["venue"]): row for row in summaries }
    home, away, total = (s[MIN_GAMES, v] for v in ("Home", "Away", "All"))
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="710" viewBox="0 0 1000 710" role="img" aria-label="Within-club fixture gap comparison">',
             '<rect width="1000" height="710" fill="#f5f7f4"/>',
             '<g font-family="Arial, sans-serif" fill="#18373a">']
    def txt(x, y, value, size=17, weight="normal", color="#18373a", anchor="start"):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{value}</text>')
    def line(x1,y1,x2,y2,color="#d2dfdc",width=1):
        parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"/>')
    def rect(x,y,width,height,color,rx=0):
        parts.append(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{rx}" fill="{color}"/>')
    txt(48,45,"PREMIER LEAGUE 2023/24  /  FOLLOW-UP",15,"bold","#087e78")
    txt(48,87,"Does the pattern hold within clubs?",31,"bold")
    txt(48,119,"Same club, same venue; fewer vs more days than its opponent.",18)
    rect(48,145,904,113,"#e5efeb",12)
    txt(76,182,f'{float(total["difference"]):+.2f}',39,"bold","#087e78")
    txt(76,213,"points per game",17,"bold")
    txt(293,180,f'{total["positive"]} of {total["groups"]} groups',26,"bold")
    txt(293,212,"earned more points with fewer days",16)
    txt(677,180,f'{total["team_games"]} team-games',26,"bold")
    txt(677,212,"3+ matches in each category",16)
    txt(48,298,"01   Difference in points per game",22,"bold")
    txt(48,322,"Equal weight per eligible club-venue group",15,color="#52696b")
    bar_zero=338; bar_scale=405 / max(0.6, abs(float(home["difference"])), abs(float(away["difference"])))
    for y,row,col in [(367,home,"#087e78"),(415,away,"#c86831")]:
        val=float(row["difference"])
        txt(48,y+8,row["venue"],20,"bold")
        txt(146,y+8,f'{row["groups"]} groups',16,color="#52696b")
        line(bar_zero,y-13,bar_zero,y+20,"#61797b",2)
        length=abs(val)*bar_scale
        rect(bar_zero if val>=0 else bar_zero-length,y-11,length,24,col,4)
        txt(bar_zero+length+13 if val>=0 else bar_zero-length-13,y+8,f'{val:+.2f}',20,"bold",col,"start" if val>=0 else "end")
    line(48,457,952,457)
    txt(48,492,"02   How much does the sample rule matter?",22,"bold")
    txt(48,518,"Minimum games in each category: all club-venue groups",15,color="#52696b")
    values=[s[m,"All"] for m in range(1,6)]
    for j,row in enumerate(values):
        x=139+j*178
        txt(x,556,f'{row["minimum"]}+',20,"bold",anchor="middle")
        txt(x,591,f'{float(row["difference"]):+.2f}',26,"bold","#087e78" if row["minimum"]==MIN_GAMES else "#18373a","middle")
        txt(x,617,f'{row["groups"]} groups',15,color="#52696b",anchor="middle")
    line(48,640,952,640)
    txt(48,666,"Calendar-day gaps between league matches, not actual recovery. Not a causal estimate.",15,color="#52696b")
    txt(48,690,"Data: OpenFootball (CC0). Equal-day fixtures excluded. Small samples remain.",14,color="#52696b")
    parts.append("</g></svg>")
    return "\n".join(parts)+"\n"


def main():
    with sqlite3.connect(":memory:") as connection:
        build(connection, json.loads(DATA.read_text()))
        check(connection)
        rows = groups(connection)
    export(rows, ROOT)
    for venue in ("Home", "Away", "All"):
        result = summarize(rows, MIN_GAMES, venue)
        print(f'{venue}: {result["groups"]} groups, '
              f'{result["team_games"]} team-games, '
              f'{float(result["difference"]):+.3f} points per game')


if __name__ == "__main__":
    main()

import json
import sqlite3
import tempfile
import unittest
from collections import defaultdict
from datetime import date
from fractions import Fraction
from pathlib import Path

import run
import within_club as wc


class WithinClubTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = json.loads(run.DATA.read_text())
        cls.con = sqlite3.connect(":memory:")
        run.build(cls.con, cls.raw)
        cls.rows = wc.groups(cls.con)

    @classmethod
    def tearDownClass(cls):
        cls.con.close()

    def test_raw_independent_recalculation_of_every_group(self):
        last = {}
        result = defaultdict(lambda: [0, 0, 0, 0])
        matches = sorted(enumerate(self.raw["matches"]),
                         key=lambda row: (row[1]["date"], row[0]))
        for _, m in matches:
            home, away = m["team1"], m["team2"]
            day = date.fromisoformat(m["date"])
            hg, ag = m["score"]["ft"]
            if home in last and away in last:
                home_gap, away_gap = (day-last[home]).days, (day-last[away]).days
                if home_gap != away_gap:
                    for team, venue, gap, opp_gap, goals, opp_goals in [
                        (home,"Home",home_gap,away_gap,hg,ag),
                        (away,"Away",away_gap,home_gap,ag,hg)]:
                        base = 0 if gap < opp_gap else 2
                        result[team,venue][base] += 1
                        result[team,venue][base+1] += 3 if goals>opp_goals else 1 if goals==opp_goals else 0
            last[home], last[away] = day, day
        self.assertEqual(result,{(r.team,r.venue):[r.fewer_games,r.fewer_points,r.more_games,r.more_points] for r in self.rows})

    def test_coverage_and_consistency(self):
        self.assertEqual(len(self.rows),40)
        self.assertEqual(sum(r.fewer_games for r in self.rows),210)
        self.assertEqual(sum(r.more_games for r in self.rows),210)
        self.assertEqual(sum(r.fewer_games+r.more_games for r in self.rows),420)

    def test_primary_minimum(self):
        s=wc.summarize(self.rows,3)
        self.assertEqual((s["groups"],s["team_games"],s["positive"],s["negative"],s["equal"]),(31,343,22,9,0))
        self.assertAlmostEqual(float(s["difference"]),0.29398361495135683)
        self.assertEqual(wc.summarize(self.rows,3,"Home")["groups"],15)
        self.assertEqual(wc.summarize(self.rows,3,"Away")["groups"],16)

    def test_equal_weight_and_threshold(self):
        a=wc.Group("A","Home",3,9,3,0)
        b=wc.Group("B","Home",9,0,9,9)
        c=wc.Group("C","Away",2,6,9,0)
        self.assertEqual(wc.summarize([a,b,c],3)["difference"],Fraction(1))
        self.assertEqual(wc.summarize([a,b,c],4)["difference"],Fraction(-1))
        self.assertEqual(wc.summarize([a,b,c],10)["difference"],None)

    def test_no_one_sided_comparison(self):
        row=wc.Group("A","Home",2,6,0,0)
        self.assertIsNone(row.difference)
        self.assertEqual(wc.summarize([row],1)["groups"],0)

    def test_exact_ties(self):
        row=wc.Group("A","Home",3,2,6,4)
        self.assertEqual(row.difference,Fraction(0))
        self.assertEqual(wc.summarize([row],3)["equal"],1)

    def test_sensitivity_coverage(self):
        expected=[40,39,31,21,12]
        self.assertEqual([wc.summarize(self.rows,m)["groups"] for m in range(1,6)],expected)
        for m in range(1,6):
            all_=wc.summarize(self.rows,m)
            home,away=(wc.summarize(self.rows,m,v) for v in ("Home","Away"))
            self.assertEqual(all_["groups"],home["groups"]+away["groups"])
            self.assertEqual(all_["difference"],(home["difference"]*home["groups"]+away["difference"]*away["groups"])/all_["groups"])

    def test_export_repeatable(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            wc.export(self.rows,Path(a));wc.export(self.rows,Path(b))
            files={p.name for p in Path(a).iterdir()}
            self.assertEqual(files,{"within_club_groups.csv","within_club_sensitivity.csv","within_club.svg"})
            for filename in files:
                self.assertEqual((Path(a)/filename).read_bytes(),(Path(b)/filename).read_bytes())

if __name__=="__main__":
    unittest.main()

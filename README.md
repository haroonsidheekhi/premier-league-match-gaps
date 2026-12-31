# Does more time between matches lead to more points?

When a team plays two league matches just a few days apart, it's easy to assume that the opponent has an advantage. I wanted to see whether the results of a full season actually support that idea.

This project looks at all 380 matches in the 2023/24 Premier League. For each team, I calculated the number of calendar days since its previous league match, then compared that figure with the opponent's. I also checked each team's points from its last five league matches, using only games that took place before the match being analysed.

Power BI: [View the report preview](power-bi/report-preview.png) or [build the report](power-bi/README.md) using the included data and measures. The preview is a static image; no PBIX file is included.

## What the results show

| Days compared with opponent | Home matches | Home points per game | Away matches | Away points per game |
|---|---:|---:|---:|---:|
| Fewer | 97 | 1.94 | 113 | 1.40 |
| Same | 160 | 1.56 | 160 | 1.22 |
| More | 113 | 1.37 | 97 | 0.89 |

The interesting result is that teams with fewer days between league matches earned more points on average, both home and away. This does **not** prove that shorter breaks improve performance. The fixture schedule, differences in team strength and other competitions could affect the results. The project measures gaps between league games, not actual rest. It does not account for injuries, minutes played, travel or cup and European matches.

The extra table in `results_by_form.csv` splits matches by the teams' previous five league games. It is a simple starting point for further investigation, not a full adjustment for team strength.

![Average points for home and away teams according to days since their previous league match](points_by_days.svg)

## A follow-up: compare the same club

The first comparison mixes clubs of different strengths. To check whether the pattern is still visible when comparing the same club, I split each club's games into home and away matches. In each group, I compared points per game when the club had fewer league-match days than its opponent against games when it had more.

With at least three matches in each category, 31 of the 40 club-venue groups qualify (343 team-games). In 22 of those 31 groups, the club earned more points per game with fewer league-match days. Giving each qualifying group equal weight, the difference is **+0.29 points per game** (home +0.25; away +0.34).

![Within-club fixture gap comparison and sample-size sensitivity](within_club.svg)

The difference remains positive when the minimum is varied from one to five matches per category, but the groups included also change. This is a descriptive check, not evidence that short breaks help performance. Opponent strength, scheduling, other competitions and small samples still matter. Equal-gap matches are not included, and league-match days are not the same as actual rest.

Run the follow-up and its tests:

```bash
python within_club.py
python -m unittest discover -s tests -v
```

- `within_club_groups.csv`: complete club-venue groups, sample sizes, points and differences.
- `within_club_sensitivity.csv`: comparison at each minimum from one to five, split by venue and overall.

## Run the project

You only need Python 3 with SQLite support. No external packages are required.

```bash
python run.py
```

The script loads the match data, turns each match into two team records, runs the SQL in `analysis.sql` and checks the results before writing three CSVs.

- `team_games.csv`: each team's game, score, points, gap since its last league match and previous form.
- `results_by_gap.csv`: average points and win rate by venue and days compared with the opponent.
- `results_by_form.csv`: the same comparison grouped by previous five-match form.

The first league game for each team has no previous league date. Matches where either team is missing a previous date are excluded from comparisons. The project contains only the completed 2023/24 league season.

## Data and credit

[OpenFootball football.json](https://github.com/openfootball/football.json), [2023/24 English Premier League fixture file](https://github.com/openfootball/football.json/blob/master/2023-24/en.1.json), public-domain CC0 data. Retrieved on 23 December 2026. The source file's SHA-256 checksum is included in SHA256.txt. Code and analysis prepared with AI assistance and checked against the source data.

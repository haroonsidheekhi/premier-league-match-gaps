-- One row per team per game, with previous games only.
CREATE VIEW team_games AS
WITH sides AS (
  SELECT id, date, home AS team, away AS opponent, 'Home' AS venue,
         home_goals AS goals_for, away_goals AS goals_against FROM matches
  UNION ALL
  SELECT id, date, away, home, 'Away', away_goals, home_goals FROM matches
), points AS (
  SELECT *, CASE WHEN goals_for > goals_against THEN 3
                 WHEN goals_for = goals_against THEN 1 ELSE 0 END AS points
  FROM sides
)
SELECT *,
       CAST(julianday(date) - julianday(LAG(date) OVER
            (PARTITION BY team ORDER BY date,id)) AS INTEGER) AS days_since_league_game,
       AVG(points) OVER (PARTITION BY team ORDER BY date,id
         ROWS BETWEEN 5 PRECEDING AND 1 PRECEDING) AS prior_five_ppg,
       COUNT(*) OVER (PARTITION BY team ORDER BY date,id
         ROWS BETWEEN 5 PRECEDING AND 1 PRECEDING) AS prior_games
FROM points;

-- Compare teams with their actual opponent in the same match.
CREATE VIEW rest_comparison AS
SELECT t.*, o.days_since_league_game AS opponent_days,
       CASE WHEN t.days_since_league_game IS NULL OR o.days_since_league_game IS NULL THEN NULL
            WHEN t.days_since_league_game > o.days_since_league_game THEN 'More days'
            WHEN t.days_since_league_game < o.days_since_league_game THEN 'Fewer days'
            ELSE 'Same days' END AS day_gap
FROM team_games t JOIN team_games o ON t.id=o.id AND t.opponent=o.team;

-- Both teams have played at least one league match.
CREATE VIEW results_by_gap AS
SELECT day_gap, venue, COUNT(*) AS team_games,
       ROUND(AVG(points), 3) AS points_per_game,
       ROUND(100.0 * AVG(points=3), 1) AS win_pct
FROM rest_comparison WHERE day_gap IS NOT NULL
GROUP BY day_gap, venue;

-- Comparisons after both teams have a five-match history and with venue split.
CREATE VIEW results_by_form AS
WITH paired AS (
  SELECT t.*, o.prior_five_ppg AS opponent_prior_ppg,
         o.prior_games AS opponent_prior_games
  FROM rest_comparison t JOIN team_games o ON t.id=o.id AND t.opponent=o.team
)
SELECT day_gap, venue,
       CASE WHEN prior_five_ppg > opponent_prior_ppg THEN 'Higher prior points'
            WHEN prior_five_ppg < opponent_prior_ppg THEN 'Lower prior points'
            ELSE 'Equal prior points' END AS form_group,
       COUNT(*) AS team_games, ROUND(AVG(points), 3) AS points_per_game
FROM paired
WHERE day_gap IS NOT NULL AND prior_games=5 AND opponent_prior_games=5
GROUP BY day_gap, venue, form_group;

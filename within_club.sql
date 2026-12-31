-- Compare the same club at the same venue (home or away).
-- Equal-gap and unknown-gap matches are outside the comparison.
SELECT team, venue,
       SUM(CASE WHEN day_gap = 'Fewer days' THEN 1 ELSE 0 END) AS fewer_games,
       SUM(CASE WHEN day_gap = 'Fewer days' THEN points ELSE 0 END) AS fewer_points,
       SUM(CASE WHEN day_gap = 'More days' THEN 1 ELSE 0 END) AS more_games,
       SUM(CASE WHEN day_gap = 'More days' THEN points ELSE 0 END) AS more_points
FROM rest_comparison
WHERE day_gap IN ('Fewer days', 'More days')
GROUP BY team, venue
ORDER BY venue, team;

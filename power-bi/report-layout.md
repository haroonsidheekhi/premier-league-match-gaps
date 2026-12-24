# Report: Match gaps and points

Use a 16:9 page, pale grey-green background, white cards and the teal/amber theme.

- Page filter: GapCategories[GapCategory] excludes Not comparable. This keeps all comparison charts consistent.
- Three slicers across the top: Teams[Team], TeamGames[Venue] and Dates[Month]. Use dropdowns and enable multi-select.
- Top cards: Comparable Team Games, Points per Game, Win Rate and Average Gap (Days).
- Main clustered column chart: GapCategories[GapCategory] on X, [Points per Game] on Y, TeamGames[Venue] as legend. Turn on labels and start the Y axis at zero.
- Secondary clustered bar chart: Teams[Team] on Y, [Points per Game] on X, GapCategories[GapCategory] as legend. Use a team slicer to compare a few clubs; keep sample counts visible through tooltips. If no clubs are selected, show all teams and allow scrolling.
- Bottom matrix: rows GapCategory, columns Venue, values Team Games, Points per Game, Win Rate. Leave totals on to make the denominator easy to check.
- Footer: 2023/24 Premier League. Calendar days between league fixtures, not total rest. Descriptive comparison only; not evidence of causation.

The attached preview shows the league-wide opening view. KPI and chart values should respond to slicers when created in Power BI. In the displayed preview the club chart uses the six clubs with the most points (across the comparison set); for a matching view select them manually.

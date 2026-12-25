# Exploring match gaps in Power BI

The Python and SQL analysis in this repository already compares league match gaps and results. This folder turns that analysis into a report that lets you explore the same numbers by club, venue and time period.

The preview is a static example generated from the data, not a screenshot of Power BI. A PBIX file is not included; this setup is designed to be built in Power BI Desktop.

## Build the report

1. Run `python run.py` from the parent repository, then `python power-bi/build_model.py`. The included CSVs in `data/` are the verified output for 2023/24, so you can also start directly from them.
2. In Power BI Desktop, use Get data > Text/CSV to load the four tables. Keep names exactly as the CSV filenames without the extension. Set Date to Date in both tables, numeric count fields and SortOrder to Whole number, PriorFivePPG to Decimal number, and names/categories to Text. Keep empty values blank (do not fill them with zero).
3. In Model view, make these one-to-many, single-direction relationships, all filtering towards TeamGames:
   - Teams[Team] → TeamGames[Team]
   - Dates[Date] → TeamGames[Date]
   - GapCategories[GapCategory] → TeamGames[GapCategory]

   Set GapCategories[GapCategory] to Sort by column > SortOrder, and Dates[Month] to Sort by column > MonthSort. Use date values, not the automatic date hierarchy.
4. Create each measure individually from `measures.dax`. Format Win Rate as a percentage, Points per Game to two decimal places and Average Gap to one decimal place.
5. Import `match-gaps-theme.json` using the View > Themes menu. Refer to `report-layout.md` and `report-preview.png` for the visual arrangement.

## What I would check

The dataset includes 380 fixtures, represented by 760 team-games. Twenty team-game rows lack comparable previous league dates; the comparison excludes them. The report's opening view should therefore show 740 team-games. The validation script checks the pairing of opponents, scores, points and six groups against the original SQL output. The DAX expressions have not been executed in Power BI Desktop.

After building the report, check that the opening view shows 740 team-games across 370 matches. With Home selected, it should show 370 team-games. For Home and Fewer days, expect 97 team-games and 1.94 points per game.

Each row is one team's perspective, so 740 team-games are not 740 separate fixtures. Club and venue filters affect the denominator: a measure uses the rows that are in view. Match gaps here are calendar days between league games, not actual recovery time. Cup matches, travel and team strength may explain differences.

Data: [OpenFootball football.json](https://github.com/openfootball/football.json), public-domain CC0, through the existing repository exports. This is an optional report extension; the original Python, SQL and source files do not change. Prepared with AI assistance and checked against the original exports.

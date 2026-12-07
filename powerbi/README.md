# IPL Power BI report

Open `IPL.pbip` using a current Windows Power BI Desktop release supporting PBIP and enhanced PBIR. The report uses four pages and 24 visual definitions and 16 DAX measures, with 1,243 matches, 2,486 team appearances, and 1,234 player awards embedded in an Import-mode semantic model. No local CSV path is needed. Refresh in Desktop after opening. The three CSV tables in `data/` can also be imported separately.

**Validation boundary:** All 34 schema-declared files and all 24 visual field bindings were validated programmatically. Power BI Desktop is not available in this Linux workspace, so opening/rendering/refreshing in Desktop and saving a PBIX have not been verified. It is an editable Power BI project, not a published Power BI Service dashboard.

- Matches (one row per match) -> TeamMatches (two rows per match) and Awards (one row per award recipient). Both are one-to-many, single direction on match_id. Match-table slicers filter related data. The team slicer filters team measures; it does not back-filter the match table because relationships are single-direction.
- Win percentage uses wins + losses, excluding no results.
- Winning margins by runs and wickets are separate.
- Match forecasts and historical in-match simulations are in the web app, with actual model metrics.

Rebuild with `python build_analytics.py && python build_powerbi.py` from repository root. Regenerating uses the current archive snapshot, so it replaces report definitions; keep a copy of custom Desktop edits before rebuilding.
Official documentation: https://learn.microsoft.com/power-bi/developer/projects/projects-overview

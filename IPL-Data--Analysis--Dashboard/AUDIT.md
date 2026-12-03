# Audit and verification

Source repository commit 337fa5ba0950c7185fed7c0fbe4b842cd8676c0c. Original dataset: 950 matches, 15 seasons, 2008–2022; zero duplicate match IDs.

| Finding | Resolution |
|---|---|
| Split season labels mapped to first year, merging 2009 and 2009/10 | Calendar year from actual match date |
| Franchise name changes split statistics | Explicit alias mapping |
| No-result matches counted as losses and failed toss conversions | Separate no-result count, decided-only denominators |
| Mixed runs and wickets in average margin chart | Separate means and sample counts |
| Margin and venue transformations sometimes stored in temporary variables | Validated normalized records |
| Day/night claim unsupported by data | Actual weekday distribution |
| HTML written to .png path | Real self-contained index.html |
| Tracked notebook checkpoint duplicates | Removed generated checkpoints, ignore added |
| Notebook-only user experience | Offline searchable/filterable interactive dashboard |

## Verified dataset results
- 950 records, 946 decided, 4 no-results.
- Toss winner also won 489/946 decided matches (51.69%).
- Mumbai Indians: 131 wins in 231 games (56.71%).
- Chennai Super Kings: 121 wins in 208 games (58.17%).
- Kolkata Knight Riders: 114 wins in 223 games (51.12%).
- Mean run margin: 30.07 (423 matches); mean wicket margin: 6.24 (509 matches).
- AB de Villiers: 25 Player of the Match awards.
- Eden Gardens: 77 matches under that exact venue name.
- MI vs CSK: 34 matches in the dataset.

Python tests and JavaScript regression checks validate the match totals, outcomes, season counts, franchise aliases, margins, head-to-head filter and deterministic build. Legacy images are organized in `charts/` as historical material; not re-executed or endorsed as corrected calculations.

UI script regression tests: `node tests/test_ui.js` (simulated DOM; full visual browser verification unavailable in the test environment).

## Repository cleanup
The previous upload nested the entire updated project inside an older project. Verified identical CSV, notebook and PNG copies. Moved the dashboard, source, tests and documentation to the root; retained one CSV and one set of eleven charts, removed both obsolete notebook copies, and removed redundant nested files.

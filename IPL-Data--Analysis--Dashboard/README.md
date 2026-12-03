# IPL Match Analytics Dashboard
**Ankit Raj | B.Tech Data Science**

Interactive historical cricket analytics covering the supplied 2008–2022 IPL match dataset. The dashboard works offline without an account, API key, JavaScript framework or external CDN.

## Run
Open `index.html` in a modern browser. No installation is needed.

To regenerate the dashboard from the CSV, use Python 3.9+:
```bash
python3 build_dashboard.py
python3 -m http.server 8000
```
Then visit http://localhost:8000. Stop the server with Ctrl+C.

## Features
- Season, franchise, opponent (head-to-head) and venue filters.
- Match count, decided matches, no results, toss success and franchise KPIs.
- Team wins, win rates, losses, venue frequency, player-of-the-match awards.
- Season finals, weekday distribution, outcomes and separate run/wicket margins.
- Filtered match table and CSV export.
- Responsive design; all calculations are performed on the selected records.

## Methodology
Calendar year of the recorded match date is used as the season year for this dataset (the raw season label remains available in the embedded data). Delhi Daredevils/Delhi Capitals, Kings XI Punjab/Punjab Kings and the two Rising Pune Supergiant spellings are consolidated; unrelated franchises remain separate. No-results are not losses; win and toss-success rates use decided matches only. Runs and wickets are never mixed into one mean. Venue names are preserved as recorded; aliases may still split venue totals. Finals are identified from MatchNumber.

## Verification
```bash
python3 -m unittest discover -s tests -v
node tests/test_analytics.js
node tests/test_ui.js
```
Node.js is needed only for the JavaScript tests, not dashboard use. The Python builder uses the standard library only. See [AUDIT.md](AUDIT.md).

## Files
- `index.html`: generated self-contained dashboard and dataset.
- `dashboard.template.html`, `analytics.js`: dashboard source and calculations.
- `build_dashboard.py`: validates and embeds CSV records.
- `ipl-matches.csv`: original supplied match-level data.
- `charts/`: original historical PNG snapshots (one copy each), retained for portfolio reference. Some use legacy calculations; use the corrected dashboard for current statistics.
- The obsolete notebook and duplicated project folder were removed; previous versions remain in Git history.
- `tests/`: reproducibility and calculation tests.

## Deployment
Enable GitHub Pages for the repository: Settings → Pages → Deploy from a branch → main / (root). The generated index.html is ready for static hosting. No backend is required.

## Scope and limitations
This is a historical snapshot, not current IPL scores or standings. The original repository does not document the dataset source URL or license; confirm provenance and redistribution rights before publication. Only match-level information is available, so batting/bowling averages and player scoring statistics cannot be calculated. Toss analysis is descriptive, not causal; no predictive model is claimed.

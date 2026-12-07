# 🏏 IPL Data Analysis Dashboard

> An end-to-end Exploratory Data Analysis (EDA) project on the Indian Premier League (IPL) dataset using Python, Pandas, Matplotlib, and Plotly. This project analyzes historical IPL matches to uncover trends, team performances, venue statistics, toss decisions, and player achievements through informative visualizations.

![Python](https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-150458?style=for-the-badge&logo=pandas)
![NumPy](https://img.shields.io/badge/NumPy-Scientific%20Computing-013243?style=for-the-badge&logo=numpy)
![Matplotlib](https://img.shields.io/badge/Matplotlib-Visualization-orange?style=for-the-badge)
![Plotly](https://img.shields.io/badge/Plotly-Interactive%20Charts-3F4F75?style=for-the-badge&logo=plotly)
![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-F37626?style=for-the-badge&logo=jupyter)

---

# 📌 Project Overview

The Indian Premier League (IPL) is one of the world's most popular T20 cricket leagues. This project performs Exploratory Data Analysis (EDA) on IPL historical match data to discover meaningful insights about:

- 📅 Season-wise match trends
- 🏆 Team performance
- 🎯 Toss impact on match results
- 🏟️ Venue statistics
- ⭐ Player of the Match awards
- 📈 Winning margins
- 🔥 Head-to-head analysis

The project demonstrates practical data analysis skills using Python and visualization libraries.

---

## IPL Intelligence v3 — updated portfolio project

**Live dashboard:** https://ipl-intelligence-ankit-raj.ceruleansandpiper8.chatgpt.site

The original notebook and original dataset remain preserved. The new snapshot covers **1,243 matches, 19 seasons (2008–2026), 15 normalized franchises and 40 archive venue labels**, ending on 31 May 2026. 1,234 matches were decisive. Source: [Cricsheet IPL JSON archive](https://cricsheet.org/downloads/ipl_json.zip), [ODC Attribution License](docs/DATA_LICENSE.txt). Map outlines: [Natural Earth public domain](https://www.naturalearthdata.com/about/terms-of-use/); city points are approximate centers, not stadium coordinates.

### Features
- Reference-inspired dark dashboard: seven slicers, five KPI cards, season trends, top winners, outcomes, toss, venues, regional city map, team trends, separate run/wicket margins, player awards and dynamic insights.
- All original EDA themes retained, including missing data, weekday/month, head-to-head and player award analysis. Updated notebook and 12 plots generated from the same match archive.
- SQL: three tables, ten analytics views and actual query results in the web dashboard.
- Power BI: editable PBIP with four report pages, 24 visual definitions and 16 DAX measures; embedded data, no absolute local CSV paths. Desktop rendering and refresh require Windows Power BI Desktop.
- Future-match scenarios: pre-toss and post-toss probability modes, rolling chronological validation, feature contributions, baseline comparison.
- In-match manual chase probability and first innings score projection, historical chase replays. No live score feed.

### Evaluation (2026 retrospective)
| Model | Sample | Result |
|---|---:|---|
| Before toss | 73 decisive matches | 50/50 baseline selected in rolling validation (Brier 0.250) |
| After toss | 73 decisive matches | 61.64% accuracy, Brier 0.24686 |
| In-match chase | 1,232 over-end states | 81.33% accuracy, Brier 0.12136 |
| First innings projection | 1,255 over-end states | 18.32 runs MAE |

Rolling candidate selection uses 2019–2025 with past-only features; 2026 metrics are retrospective and not prospective guarantees. Over-end states are correlated within matches. Inference coefficients are refitted on all available records. No verified 2027 schedule, current playing XI, roster or score feed is connected; future scenarios are hypothetical and conditional on a decisive result. Results support modest rather than high pre-match confidence. Original audit: [AUDIT.md](AUDIT.md).

### Run and update

```bash
pip install -r requirements.txt
python -m http.server 8000 --directory docs
# Visit http://localhost:8000
# Rebuild data, charts, SQL, ML, and Power BI from the latest archive:
python refresh.py
# Or use a specific downloaded snapshot:
python refresh.py /path/to/ipl_json.zip
```

The refresh creates a new local snapshot; review the metrics and republish docs/ manually. The forecast models split by the latest available year, and scenarios model the start of the subsequent season. During an ongoing season the latest available year may be partial. No automatic refresh or live feed is configured.

### Repository structure

| Path | Purpose |
|---|---|
| IPL.ipynb, ipl-matches.csv | Original 2008–2022 EDA |
| IPL_Analysis_2026.ipynb, analysis.py | Reproducible updated EDA |
| matches_cricsheet.csv | Attributed updated match snapshot |
| visualizations/original, visualizations/updated | Original and regenerated charts |
| docs/ | Self-contained browser dashboard |
| sql/ | SQLite database and analytics queries |
| powerbi/ | Editable PBIP project and CSV tables |
| refresh.py, update_data.py, train.py | Data extraction and build orchestration |
| forecast.py, ball_models.py | Chronological prediction and evaluation |
| build_analytics.py, build_powerbi.py | SQL and report generators |

### Future work
Add licensed current roster / playing XI, venue conditions and fixture feed; evaluate player-level features on rolling seasons and hold a new season untouched for prospective evaluation. Add a permitted score provider, automated refresh with data checks, monitoring and deployment. Validate the PBIP in Desktop and publish to Power BI Service if access is available.

### Author
Ankit Raj — B.Tech Data Science Undergraduate. [GitHub](https://github.com/Ankit04raj) · [LinkedIn](https://www.linkedin.com/in/ankit04raj/)

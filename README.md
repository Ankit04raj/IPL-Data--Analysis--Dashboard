
# 🏏 IPL Data Analysis Dashboard

An interactive sports analytics dashboard exploring 950 IPL matches across 15 seasons (2008–2022).

![Python](https://img.shields.io/badge/Python-3.9+-blue)
![JavaScript](https://img.shields.io/badge/JavaScript-ES6-yellow)
![HTML](https://img.shields.io/badge/HTML5-orange)
![CSS](https://img.shields.io/badge/CSS3-blue)

## Project Overview

This project performs exploratory data analysis on historical IPL match records through an interactive dashboard, helping users understand team performance, match outcomes, toss decisions, venue statistics and historical trends.

## Key Features

- Season-wise match analysis
- Franchise performance and win rates
- Head-to-head comparisons
- Toss decision and outcome analysis
- Venue-wise match statistics
- Player of the Match rankings
- Winning margin analysis
- Season champions
- Interactive filters
- Filtered CSV export
- Responsive dashboard

## Dataset Overview

| Metric | Value |
|---|---:|
| Total matches | 950 |
| Seasons | 15 |
| Dataset period | 2008–2022 |
| Decided matches | 946 |
| No-result matches | 4 |
| Toss winner success rate | 51.69% |

## Technologies Used

- Python
- JavaScript
- HTML5
- CSS3
- CSV
- Git and GitHub

## Dashboard Visualizations

The original visualizations are organized in the [charts folder](IPL-Data--Analysis--Dashboard/charts/).

### Matches Per Season
![Season Analysis](IPL-Data--Analysis--Dashboard/charts/02_matches_per_season.png)

### Team Performance
![Team Wins](IPL-Data--Analysis--Dashboard/charts/03_team_wins.png)

### Toss Analysis
![Toss Analysis](IPL-Data--Analysis--Dashboard/charts/04_toss_analysis.png)

### Head-to-Head Analysis
![Head-to-Head](IPL-Data--Analysis--Dashboard/charts/11_h2h_heatmap.png)

These images are historical snapshots. Use the interactive dashboard for corrected statistical calculations.

## Installation and Usage

```bash
git clone https://github.com/Ankit04raj/IPL-Data--Analysis--Dashboard.git

cd IPL-Data--Analysis--Dashboard/IPL-Data--Analysis--Dashboard

python3 -m http.server 8000
```

Open http://localhost:8000 in your browser.

To regenerate the dashboard:

```bash
python3 build_dashboard.py
```

## Testing

```bash
python3 -m unittest discover -s tests -v
node tests/test_analytics.js
node tests/test_ui.js
```

## Key Insights

- Mumbai Indians recorded 131 wins.
- Chennai Super Kings recorded 121 wins.
- Kolkata Knight Riders recorded 114 wins.
- Toss winners won approximately 51.69% of decided matches.
- AB de Villiers received 25 Player of the Match awards.

## Limitations

The project analyzes historical match-level data from 2008–2022. It does not provide live scores or match predictions.

## Author

**Ankit Raj**

B.Tech Data Science Undergraduate

- [GitHub](https://github.com/Ankit04raj)
- [LinkedIn](https://www.linkedin.com/in/ankit04raj/)

---

Turning cricket data into meaningful analytical insights.

# Repository audit and roadmap
Baseline: 8741335f8fb9749f6532e838c3be4cbfec0d8602.
- 950 matches, 2008-04-18 through 2022-05-29; 946 winners, four no-results, no duplicate IDs. 20 columns. Source/license unspecified in original README.
- Original notebook is retained. It mixes runs and wickets in average margin, counts no-results as losses and toss failures, splits franchise aliases, writes HTML to a PNG filename, and labels a weekday chart as day/night in README. Some plot labels mismatch traces. Notebook has not been fully executed.
- New dashboard normalizes franchise aliases, excludes no-results from outcome/toss ratios, separates historical analytics from forecasts, and labels data age. The forecast uses no toss or post-match inputs.
- Chronological holdout 2021–2022: 58/134 correct (43.28%); Elo baseline 59/134 (44.03%). The model is experimental and not suitable for reliable predictions. Brier 0.25784 vs constant 0.25: insufficient evidence of predictive skill. Do not advertise accuracy as high.
- Next: obtain and attribute recent match/ball-by-ball data (Cricsheet), build date-aware player/roster and venue features, use rolling validation, calibrate probabilities and compare with 50% and Elo baselines, then lock the latest season as a final untouched holdout. Integrate official/permitted fixture and live score provider separately. No live data feed currently.

## Refreshed data and evaluation
The new, separately attributed Cricsheet dataset contains 1,243 matches through 2026-05-31, of which 1,234 have winners. Final-year holdout: 34/73 correct (46.58%), Elo 39/73 (53.42%), Brier 0.24859 vs 0.25 constant probability. No reliable predictive advantage established.

## V2 implementation
All original EDA themes now appear in the standalone website. SQL views and Power BI PBIP source were generated from the same 1,243-match snapshot. No-result handling is correct (9 no-results). Verified 10 SQL outputs and 18 Power BI field bindings; Power BI Desktop rendering remains unverified. The in-match models train on 2008–2025 and evaluate on 2026. Chase classifier: 81.33% over-end state accuracy (1,232 states), Brier 0.12136. First innings MAE: 18.32 runs (1,255 states). These states are correlated within matches. The pre-match model remains weaker than Elo. The browser runs exported coefficients; it is not a live score feed. Historical replay uses refitted coefficients, not the held-out evaluation model.

## V3 implementation
The reference screenshot is now implemented in the browser with seven slicers, KPI strip, nine overview panels, regional map and calculated insights. Updated analysis plots and notebook preserve the original work separately. Power BI source now has 4 pages, 24 visual definitions and 16 measures; Desktop rendering is still not verified.
- Before toss: 50/50 baseline selected using Brier score on rolling validation 2019–2025.
- After toss: regularized logistic model selected over Elo and 50/50; 45/73 correct (61.64%) in 2026 retrospective evaluation, Brier 0.24686. The improvement is modest; no promise of future accuracy.
- Latest data covers 2008–2026; archive date 2026-05-31. 2027 scenarios based on historical teams only, not an official schedule or roster.
- Refresh script builds all data products from one archive; deployment remains a separate step.
- QA: full refresh executed from downloaded archive; SQLite integrity check passed, all ten views executed. 34 Power BI schema files and all 24 visual bindings passed programmatic checks. Browser smoke test confirmed overview rendering, season filtering (74 matches in 2026) and pre/post-toss calculation.

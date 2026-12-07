# IPL SQLite analytics
`ipl.sqlite` contains the matches, team_matches and awards tables, indexes, and 10 SQL views. Run `python build_analytics.py` to rebuild from the normalized Cricsheet match summary. Use Python sqlite3, SQLite CLI or DB Browser for SQLite to query.

```sql
SELECT * FROM season_summary ORDER BY season;
SELECT team, SUM(wins) AS wins, SUM(losses) AS losses FROM team_performance GROUP BY team ORDER BY wins DESC;
SELECT * FROM toss_analysis WHERE season = 2026;
SELECT * FROM separate_margins WHERE season = 2026;
SELECT * FROM head_to_head WHERE team = 'Kolkata Knight Riders';
```
The web SQL lab shows actual results computed by these SQLite queries during build; it is not an unrestricted SQL execution service.

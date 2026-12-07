-- SQLite: original EDA and dashboard queries. Season = calendar starting year of matches.
CREATE VIEW IF NOT EXISTS team_performance AS
SELECT season, team, COUNT(*) AS played,
 SUM(CASE WHEN winner=team THEN 1 ELSE 0 END) AS wins,
 SUM(CASE WHEN winner IS NOT NULL AND winner<>team THEN 1 ELSE 0 END) AS losses,
 SUM(CASE WHEN winner IS NULL THEN 1 ELSE 0 END) AS no_results,
 ROUND(100.0*SUM(CASE WHEN winner=team THEN 1 ELSE 0 END)/NULLIF(SUM(CASE WHEN winner IS NOT NULL THEN 1 ELSE 0 END),0),2) AS win_pct
FROM team_matches GROUP BY season,team;

CREATE VIEW IF NOT EXISTS season_summary AS
SELECT season,COUNT(*) AS matches,COUNT(winner) AS decisive,COUNT(*)-COUNT(winner) AS no_results FROM matches GROUP BY season;

CREATE VIEW IF NOT EXISTS toss_analysis AS
SELECT season,toss_decision,COUNT(*) AS decisive_matches,
 SUM(CASE WHEN winner=toss_winner THEN 1 ELSE 0 END) AS toss_winner_wins,
 ROUND(100.0*SUM(CASE WHEN winner=toss_winner THEN 1 ELSE 0 END)/COUNT(*),2) AS win_pct
FROM matches WHERE winner IS NOT NULL AND toss_winner IS NOT NULL GROUP BY season,toss_decision;

CREATE VIEW IF NOT EXISTS venue_analysis AS
SELECT venue,COUNT(*) AS matches,COUNT(winner) AS decisive FROM matches GROUP BY venue;

CREATE VIEW IF NOT EXISTS separate_margins AS
SELECT season,win_type,ROUND(AVG(margin),2) AS average_margin,COUNT(margin) AS matches
FROM matches WHERE win_type IN ('runs','wickets') GROUP BY season,win_type;

CREATE VIEW IF NOT EXISTS player_awards AS
SELECT player,COUNT(*) AS awards FROM awards GROUP BY player;

CREATE VIEW IF NOT EXISTS weekday_analysis AS
SELECT weekday,COUNT(*) AS matches FROM matches GROUP BY weekday;

CREATE VIEW IF NOT EXISTS head_to_head AS
SELECT team,opponent,COUNT(*) AS played,SUM(CASE WHEN winner=team THEN 1 ELSE 0 END) AS wins,
 SUM(CASE WHEN winner IS NULL THEN 1 ELSE 0 END) AS no_results
FROM team_matches GROUP BY team,opponent;

CREATE VIEW IF NOT EXISTS city_analysis AS
SELECT COALESCE(city,'Unknown') AS city,COUNT(*) AS matches FROM matches GROUP BY city;

CREATE VIEW IF NOT EXISTS win_type_analysis AS
SELECT win_type,COUNT(*) AS matches FROM matches GROUP BY win_type;

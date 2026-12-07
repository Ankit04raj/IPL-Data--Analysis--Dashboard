"""Build SQLite database, Power BI CSV tables, and verified SQL outputs."""
from pathlib import Path
import sqlite3,json
import pandas as pd
from train import load
ROOT=Path(__file__).parent
def build():
    d=load(); d['season']=d.Date.dt.year; d['weekday']=d.Date.dt.day_name();d['month']=d.Date.dt.month
    names={'ID':'match_id','Date':'date','Team1':'team_a','Team2':'team_b','WinningTeam':'winner','Venue':'venue','City':'city','TossWinner':'toss_winner','TossDecision':'toss_decision','WonBy':'win_type','Margin':'margin'}
    m=d.rename(columns=names)[list(names.values())+['season','weekday','month']].copy()
    m.date=m.date.dt.strftime('%Y-%m-%d');m.win_type=m.win_type.str.lower();m['super_over']=m.win_type.map(lambda x:'Yes' if x=='superover' else 'No')
    a=m[['match_id','season','team_a','team_b','winner']].rename(columns={'team_a':'team','team_b':'opponent'})
    b=m[['match_id','season','team_b','team_a','winner']].rename(columns={'team_b':'team','team_a':'opponent'})
    t=pd.concat([a,b],ignore_index=True);t['win']=(t.team==t.winner).astype(int);t['loss']=(t.winner.notna()&(t.team!=t.winner)).astype(int);t['no_result']=t.winner.isna().astype(int)
    awards=d[['ID','Player_of_Match']].dropna().assign(Player_of_Match=lambda x:x.Player_of_Match.str.split('; ')).explode('Player_of_Match').rename(columns={'ID':'match_id','Player_of_Match':'player'})
    out=ROOT/'powerbi'/'data';out.mkdir(parents=True,exist_ok=True)
    db=ROOT/'sql'/'ipl.sqlite';db.unlink(missing_ok=True)
    queries={
       'Season summary':'SELECT * FROM season_summary ORDER BY season',
       'Team performance':'SELECT team,SUM(played) played,SUM(wins) wins,SUM(losses) losses,SUM(no_results) no_results,ROUND(100.0*SUM(wins)/NULLIF(SUM(wins+losses),0),2) win_pct FROM team_performance GROUP BY team ORDER BY wins DESC',
       'Toss analysis':'SELECT * FROM toss_analysis ORDER BY season DESC,toss_decision',
       'Venue analysis':'SELECT * FROM venue_analysis ORDER BY matches DESC',
       'Separate winning margins':'SELECT * FROM separate_margins ORDER BY season DESC,win_type',
       'Player awards':'SELECT * FROM player_awards ORDER BY awards DESC',
       'Weekday analysis':'SELECT * FROM weekday_analysis ORDER BY matches DESC',
       'Head to head':'SELECT * FROM head_to_head ORDER BY played DESC',
       'City analysis':'SELECT * FROM city_analysis ORDER BY matches DESC',
       'Win type analysis':'SELECT * FROM win_type_analysis ORDER BY matches DESC'}
    with sqlite3.connect(db) as con:
        for name,frame in [('matches',m),('team_matches',t),('awards',awards)]:
            frame.to_sql(name,con,index=False);frame.to_csv(out/f'{name}.csv',index=False)
        con.executescript('CREATE UNIQUE INDEX match_id_idx ON matches(match_id); CREATE INDEX team_match_id_idx ON team_matches(match_id); CREATE INDEX awards_match_id_idx ON awards(match_id); CREATE INDEX team_season_idx ON team_matches(team,season);')
        con.executescript((ROOT/'sql'/'queries.sql').read_text())
        results={name:{'sql':query,'rows':json.loads(pd.read_sql_query(query,con).to_json(orient='records'))} for name,query in queries.items()}
        assert con.execute('SELECT COUNT(*) FROM matches').fetchone()[0]==len(m)
        assert con.execute('SELECT SUM(win), SUM(loss),SUM(no_result) FROM team_matches').fetchone()==(1234,1234,18) if len(m)==1243 else True
    (ROOT/'docs'/'analytics.js').write_text('window.IPL_SQL='+json.dumps(results,separators=(',',':'))+';\n')
    print('SQL queries executed:',len(results),'matches:',len(m),'team rows:',len(t),'awards:',len(awards))
if __name__=='__main__':build()

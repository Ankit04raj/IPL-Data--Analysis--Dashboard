"""Reproducible IPL EDA, preserving original analysis themes with corrected units."""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from train import load
ROOT=Path(__file__).parent; OUT=ROOT/'visualizations'/'updated'
def run():
    OUT.mkdir(parents=True,exist_ok=True)
    d=load();d['Year']=d.Date.dt.year;d['Weekday']=d.Date.dt.day_name()
    decisive=d[d.WinningTeam.notna()].copy()
    a=pd.concat([d[['Team1','WinningTeam']].rename(columns={'Team1':'Team'}),d[['Team2','WinningTeam']].rename(columns={'Team2':'Team'})])
    a['Win']=a.Team.eq(a.WinningTeam);a['Decisive']=a.WinningTeam.notna()
    summary=a.groupby('Team').agg(Played=('Team','size'),Wins=('Win','sum'),Decisive=('Decisive','sum'));summary['Losses']=summary.Decisive-summary.Wins;summary['NoResults']=summary.Played-summary.Decisive;summary['WinRate']=summary.Wins/summary.Decisive.replace(0,np.nan)
    plt.style.use('dark_background');plt.rcParams.update({'figure.facecolor':'#0b1931','axes.facecolor':'#0b1931','axes.grid':True,'grid.alpha':.18,'font.size':9})
    def save(name):plt.tight_layout();plt.savefig(OUT/f'{name}.png',dpi=140,bbox_inches='tight');plt.close()
    def bar(s,title,name,horizontal=False,color='#4086ff'):
        fig,ax=plt.subplots(figsize=(10,4.8));s.plot.barh(ax=ax,color=color) if horizontal else s.plot.bar(ax=ax,color=color);ax.set_title(title,color='#f3cc54');save(name)
    bar(d.isna().sum().sort_values(),'Missing values after venue-city inference','01_missing_values',True)
    bar(d.groupby('Year').size(),'Matches per season','02_matches_per_season')
    bar(summary.sort_values('Wins').Wins,'Team wins','03_team_wins',True,'#65d680')
    toss=decisive[decisive.TossWinner.notna()].assign(TossWonMatch=lambda x:x.TossWinner.eq(x.WinningTeam));bar(toss.groupby('TossDecision').TossWonMatch.mean()*100,'Toss winner also won (% of decisive matches)','04_toss_analysis')
    bar(d.WonBy.value_counts(),'Win type distribution','05_win_type')
    bar(d.Venue.value_counts().head(10).sort_values(),'Top 10 venues','06_venue_analysis',True,'#ab8df7')
    bar(d.Player_of_Match.dropna().str.split('; ').explode().value_counts().head(10).sort_values(),'Player of the Match awards','07_potm',True,'#f4c64f')
    fig,ax=plt.subplots(figsize=(10,4.5));top=summary.nlargest(6,'Wins').index;pd.crosstab(decisive.Year,decisive.WinningTeam).reindex(columns=top,fill_value=0).plot(ax=ax,marker='o',markersize=2);ax.set_title('Top franchises: wins per season');save('08_team_over_years')
    fig,axes=plt.subplots(2,1,figsize=(10,6))
    for ax,typ in zip(axes,['runs','wickets']):d[d.WonBy==typ].groupby('Year').Margin.mean().plot(ax=ax,marker='o');ax.set_ylabel(typ);ax.set_title('Mean winning margin: '+typ)
    save('09_separate_margins')
    bar(d.Weekday.value_counts().reindex(['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'],fill_value=0),'Matches by weekday','10_weekday_distribution')
    loser=np.where(decisive.WinningTeam.eq(decisive.Team1),decisive.Team2,decisive.Team1);h2h=pd.crosstab(decisive.WinningTeam,loser).reindex(index=summary.index,columns=summary.index,fill_value=0)
    fig,ax=plt.subplots(figsize=(10,9));im=ax.imshow(h2h,cmap='Blues');ax.set_xticks(range(len(h2h)),h2h.columns,rotation=90);ax.set_yticks(range(len(h2h)),h2h.index);ax.set_title('Head-to-head: winner (row), loser (column)');fig.colorbar(im);save('11_h2h_heatmap')
    bar(d.City.fillna('Unknown').value_counts().head(15).sort_values(),'Top 15 cities','12_city_matches',True)
    return d,summary,h2h
if __name__=='__main__':
    d,summary,h2h=run(); print(f'{len(d)} matches through {d.Date.max().date()}');print(summary.sort_values('Wins',ascending=False).to_string())

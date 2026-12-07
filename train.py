"""Chronological, pre-toss match prediction. No post-match features."""
from pathlib import Path
from collections import defaultdict
import json
import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, log_loss, brier_score_loss
ROOT=Path(__file__).parent
ALIASES={'Delhi Daredevils':'Delhi Capitals','Kings XI Punjab':'Punjab Kings','Royal Challengers Bangalore':'Royal Challengers Bengaluru','Rising Pune Supergiants':'Rising Pune Supergiant'}
def load():
    d=pd.read_csv(ROOT/'matches_cricsheet.csv')
    d['Date']=pd.to_datetime(d.Date)
    for c in ['Team1','Team2','WinningTeam','TossWinner']: d[c]=d[c].replace(ALIASES)
    d['Venue']=d.Venue.str.split(',').str[0].str.strip()
    d['City']=d.City.replace({'Bangalore':'Bengaluru'})
    city_by_venue=d.dropna(subset=['City']).groupby('Venue').City.agg(lambda x: x.iloc[0] if x.nunique()==1 else None)
    d['City']=d.City.fillna(d.Venue.map(city_by_venue))
    return d.sort_values(['Date','ID']).drop_duplicates('ID')
def build(d):
    elo=defaultdict(lambda:1500.); form=defaultdict(list); h2h=defaultdict(list); venue=defaultdict(list)
    def rate(v): return (sum(v)+2)/(len(v)+4)
    def features(a,b,v):
        return [(elo[a]-elo[b])/400,rate(form[a][-5:])-rate(form[b][-5:]),rate(h2h[a,b])-0.5,rate(venue[a,v])-rate(venue[b,v])]
    X=[]; y=[]; years=[]; records=[]
    for date,group in d.groupby('Date',sort=True):
        updates=[]
        for r in group.itertuples():
            a,b=sorted([r.Team1,r.Team2]); w=r.WinningTeam
            if w not in (a,b): continue
            target=int(w==a); x=features(a,b,r.Venue)
            X.append(x);y.append(target);years.append(date.year);updates.append((a,b,r.Venue,target))
        for a,b,v,t in updates:
            expected=1/(1+10**((elo[b]-elo[a])/400)); delta=24*(t-expected)
            elo[a]+=delta;elo[b]-=delta;form[a].append(t);form[b].append(1-t);h2h[a,b].append(t);h2h[b,a].append(1-t);venue[a,v].append(t);venue[b,v].append(1-t)
    teams=sorted(set(d.Team1)|set(d.Team2)); venues=sorted(d.Venue.dropna().unique())
    state={'elo':dict(elo),'form':{a:rate(form[a][-5:]) for a in teams},'h2h':{a:{b:rate(h2h[a,b]) for b in teams} for a in teams},'venue':{a:{v:rate(venue[a,v]) for v in venues} for a in teams}}
    return np.array(X),np.array(y),np.array(years),state
def main():
    d=load(); X,y,year,state=build(d); cut=year.max(); train=year<cut; test=~train
    def model(): return LogisticRegression(fit_intercept=False,C=1,max_iter=1000)
    m=model().fit(np.vstack([X[train],-X[train]]),np.r_[y[train],1-y[train]])
    p=m.predict_proba(X[test])[:,1]
    base=1/(1+10**(-X[test,0]))
    metrics={'train':int(train.sum()),'test':int(test.sum()),'test_period':f'{cut}–{year.max()}','accuracy':float(accuracy_score(y[test],p>=.5)),'brier':float(brier_score_loss(y[test],p)),'log_loss':float(log_loss(y[test],p)),'elo_accuracy':float(accuracy_score(y[test],base>=.5)),'elo_brier':float(brier_score_loss(y[test],base))}
    final=model().fit(np.vstack([X,-X]),np.r_[y,1-y])
    cols=['ID','Season','City','Method','Date','Team1','Team2','WinningTeam','Venue','TossWinner','TossDecision','WonBy','Margin','Player_of_Match']
    rows=d[cols].copy();rows.Date=rows.Date.dt.strftime('%Y-%m-%d')
    payload={'records':json.loads(rows.to_json(orient='records')),'state':state,'weights':final.coef_[0].tolist(),'metrics':metrics,'last_date':str(d.Date.max().date())}
    (ROOT/'docs'/'data.js').write_text('window.IPL_DATA='+json.dumps(payload,separators=(',',':'))+';\n')
    print(json.dumps(metrics,indent=2))
if __name__=='__main__': main()

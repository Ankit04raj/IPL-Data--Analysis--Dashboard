"""Leakage-aware future match scenario model with separate pre/post-toss modes.
Selection uses rolling 2019–2025 validation, latest 2026 evaluation is retrospective.
No live roster, lineup, weather, or fixture claims.
"""
import json,zipfile,sys,math,collections
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss,accuracy_score,log_loss
from train import load,ALIASES
ROOT=Path(__file__).parent
def normalize(s):return ALIASES.get(s,s)
def match_rates(path):
    rates={}
    with zipfile.ZipFile(path) as z:
        for n in z.namelist():
            if not n.endswith('.json'):continue
            j=json.loads(z.read(n)); info=j['info']; innings=j.get('innings',[])
            if info.get('overs')!=20 or info['outcome'].get('method') or len(innings)<2:continue
            hist={}
            for inn in innings[:2]:
                total=balls=0
                for over in inn['overs']:
                    for d in over['deliveries']:
                        total+=d['runs']['total'];e=d.get('extras',{});balls+=not(e.get('wides') or e.get('noballs'))
                if balls>=30:hist[normalize(inn['team'])]=total*6/balls
            if len(hist)==2:rates[int(Path(n).stem)]=hist
    return rates
def main(path):
    d=load();rates=match_rates(path); elo=collections.defaultdict(lambda:1500.);form=collections.defaultdict(list);h2h=collections.defaultdict(list);venue=collections.defaultdict(list);attack=collections.defaultdict(list);defense=collections.defaultdict(list);season=collections.defaultdict(list)
    def smooth(xs):return (sum(xs)+2)/(len(xs)+4)
    def avg(xs):return (sum(xs)+8*5)/(len(xs)+5)
    def feat(a,b,v):
        return [(elo[a]-elo[b])/400,smooth(form[a][-5:])-smooth(form[b][-5:]),smooth(form[a][-15:])-smooth(form[b][-15:]),smooth(h2h[a,b][-12:])-.5,smooth(venue[a,v][-12:])-smooth(venue[b,v][-12:]),(avg(attack[a][-10:])-avg(attack[b][-10:]))/3,(avg(defense[b][-10:])-avg(defense[a][-10:]))/3,smooth(season[a])-smooth(season[b])]
    X=[];Y=[];years=[];post=[];last=None
    for date,group in d.groupby('Date',sort=True):
        if date.year!=last:
            for team in list(elo):elo[team]=1500+.75*(elo[team]-1500)
            season.clear();last=date.year
        updates=[]
        for r in group.itertuples():
            a,b=sorted([r.Team1,r.Team2]);w=r.WinningTeam
            if w not in (a,b):continue
            y=int(w==a);x=feat(a,b,r.Venue)
            toss=1 if r.TossWinner==a else -1 if r.TossWinner==b else 0
            bat=toss*(1 if r.TossDecision=='bat' else -1 if r.TossDecision=='field' else 0)
            X.append(x);post.append(x+[toss,bat]);Y.append(y);years.append(date.year);updates.append((a,b,r.Venue,y,r.ID))
        for a,b,v,y,mid in updates:
            ex=1/(1+10**((elo[b]-elo[a])/400)); delta=24*(y-ex);elo[a]+=delta;elo[b]-=delta
            for t,opp,win in [(a,b,y),(b,a,1-y)]:
                form[t].append(win);h2h[t,opp].append(win);venue[t,v].append(win);season[t].append(win)
                if mid in rates:attack[t].append(rates[mid][t]);defense[t].append(rates[mid][opp])
    Y=np.array(Y);years=np.array(years);cut=int(years.max())
    def train(x,y,c):
        return LogisticRegression(C=c,fit_intercept=False,max_iter=1000).fit(np.vstack([x,-x]),np.r_[y,1-y])
    def evaluation(p,y):
        return {'accuracy':float(accuracy_score(y,p>=.5)),'brier':float(brier_score_loss(y,p)),'log_loss':float(log_loss(y,p))}
    def evaluate_all(x):
        configs=[('Logistic '+str(c),c) for c in (.001,.01,.1,1,10)]
        scores=[]
        for name,c in configs:
            pp=[];yy=[]
            for yr in range(2019,cut):
                tr=years<yr;va=years==yr
                pp.extend(train(x[tr],Y[tr],c).predict_proba(x[va])[:,1]);yy.extend(Y[va])
            scores.append({'name':name,'c':c,**evaluation(np.array(pp),np.array(yy))})
        # constant probability is a genuine candidate; do not force model if no validation skill.
        pp=[];yy=[]
        for yr in range(2019,cut):
            va=years==yr;pp.extend(1/(1+10**(-x[va,0])));yy.extend(Y[va])
        scores += [{'name':'Elo baseline','c':None,**evaluation(np.array(pp),np.array(yy))},{'name':'Even chance','c':None,**evaluation(np.full(len(yy),.5),np.array(yy))}]
        best=min(scores,key=lambda a:a['brier']);tr=years<cut;te=years==cut
        if best['c'] is not None:
            p=train(x[tr],Y[tr],best['c']).predict_proba(x[te])[:,1];coef=train(x,Y,best['c']).coef_[0].tolist()
        elif best['name']=='Elo baseline':
            p=1/(1+10**(-x[te,0]));coef=[math.log(10)]+[0.]*(x.shape[1]-1)
        else:p=np.full(te.sum(),.5);coef=[0.]*x.shape[1]
        return {'selected':best['name'],'validation':scores,'holdout':{'year':cut,'matches':int(te.sum()),**evaluation(p,Y[te])},'coef':coef,
                'elo_holdout':evaluation(1/(1+10**(-x[te,0])),Y[te]),'even_holdout':evaluation(np.full(te.sum(),.5),Y[te])}
    pre=evaluate_all(np.array(X));post_model=evaluate_all(np.array(post));teams=sorted(set(d[d.Date.dt.year==d.Date.dt.year.max()].Team1)|set(d[d.Date.dt.year==d.Date.dt.year.max()].Team2));venues=sorted(d.Venue.unique())
    # Simulate start of next season: same pre-season Elo shrink and empty season form as in validation.
    for t in list(elo):elo[t]=1500+.75*(elo[t]-1500)
    season.clear()
    state={'elo':{t:elo[t] for t in teams},'recent':{t:smooth(form[t][-5:]) for t in teams},'medium':{t:smooth(form[t][-15:]) for t in teams},'h2h':{t:{b:smooth(h2h[t,b][-12:]) for b in teams} for t in teams},'venue':{t:{v:smooth(venue[t,v][-12:]) for v in venues} for t in teams},'attack':{t:avg(attack[t][-10:]) for t in teams},'defense':{t:avg(defense[t][-10:]) for t in teams}}
    payload={'pre':pre,'post':post_model,'state':state,'teams':teams,'venues':venues,'as_of':str(d.Date.max().date()),'scenario_year':cut+1,'validation_start':2019,'validation_end':cut-1}
    (ROOT/'docs'/'forecast.js').write_text('window.IPL_FORECAST='+json.dumps(payload,separators=(',',':'))+';\n')
    print(json.dumps({k:{'selected':payload[k]['selected'],'holdout':payload[k]['holdout'],'validation':payload[k]['validation']} for k in ('pre','post')},indent=2))
if __name__=='__main__':main(sys.argv[1])

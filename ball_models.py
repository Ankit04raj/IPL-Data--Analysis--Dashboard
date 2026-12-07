"""Historical ball-level score and chase models. Train through 2025, validate on 2026.
Excludes rain-adjusted, tied, non-20-over and non-decisive matches.
"""
from pathlib import Path
import sys,zipfile,json,collections
import numpy as np
from sklearn.linear_model import LogisticRegression,Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score,brier_score_loss,mean_absolute_error,log_loss
ROOT=Path(__file__).parent
def features(r,b,w,t=0):
    remaining=120-b; rr=r*6/max(b,1)
    return [r,b,w,rr,remaining*w/120,remaining*rr/120] if not t else [t-r,remaining,w,(t-r)*6/max(remaining,1),rr,remaining*w/120,t]
def innings_states(inn):
    r=b=w=0; states=[]
    for over in inn['overs']:
        for ball in over['deliveries']:
            r+=ball['runs']['total']; ex=ball.get('extras',{})
            if not(ex.get('wides') or ex.get('noballs')): b+=1
            w+=sum(x['kind'] != 'retired hurt' for x in ball.get('wickets',[]))
            if b and b%6==0 and not(ex.get('wides') or ex.get('noballs')):states.append((r,b,w))
    return r,states
def main(path):
    score=[];chase=[];replays=[];bat=collections.defaultdict(lambda:[0,0,0]);bowl=collections.defaultdict(lambda:[0,0,0])
    with zipfile.ZipFile(path) as z:
        cut=max(int(json.loads(z.read(n))['info']['dates'][0][:4]) for n in z.namelist() if n.endswith('.json'))
        for name in z.namelist():
            if not name.endswith('.json'): continue
            match=json.loads(z.read(name));i=match['info'];o=i['outcome'];year=int(i['dates'][0][:4]);ins=match.get('innings',[])
            for inn in ins:
                if inn.get('super_over'):continue
                for over in inn['overs']:
                    for d in over['deliveries']:
                        ex=d.get('extras',{});tot=d['runs'];b=bat[d['batter']];b[0]+=tot['batter'];b[1]+=not bool(ex.get('wides'));b[2]+=tot['batter'] in (4,6) and not d.get('runs',{}).get('non_boundary',False)
                        bw=bowl[d['bowler']];bw[0]+=tot['total']-ex.get('byes',0)-ex.get('legbyes',0)-ex.get('penalty',0);bw[1]+=not bool(ex.get('wides') or ex.get('noballs'));bw[2]+=sum(w['kind'] in ('bowled','caught','caught and bowled','lbw','stumped','hit wicket') for w in d.get('wickets',[]))
            if i.get('overs')!=20 or len(ins)!=2 or o.get('method') or not o.get('winner') or o.get('eliminator'):continue
            first,fs=innings_states(ins[0]);second,ss=innings_states(ins[1]);tar=first+1
            if ins[1].get('target',{}).get('runs',tar)!=tar or ins[1].get('target',{}).get('overs',20)!=20:continue
            y=int(o['winner']==ins[1]['team'])
            score += [(year,features(r,b,w),first) for r,b,w in fs if 12<=b<120 and w<10]
            chase += [(year,features(r,b,w,tar),y) for r,b,w in ss if 6<=b<120 and w<10 and r<tar]
            if year==cut:replays.append({'id':Path(name).stem,'date':i['dates'][0],'batting':ins[1]['team'],'bowling':ins[0]['team'],'winner':o['winner'],'target':tar,'states':[list(x) for x in ss if x[1]<120 and x[2]<10 and x[0]<tar]})
    def fit(rows,classification):
        yr=np.array([x[0] for x in rows]);X=np.array([x[1] for x in rows]);y=np.array([x[2] for x in rows]);tr=yr<cut;te=~tr
        scaler=StandardScaler().fit(X[tr]); model=LogisticRegression(max_iter=1000) if classification else Ridge(alpha=10)
        model.fit(scaler.transform(X[tr]),y[tr]);p=model.predict_proba(scaler.transform(X[te]))[:,1] if classification else model.predict(scaler.transform(X[te]))
        metrics={'training_states':int(tr.sum()),'test_states':int(te.sum()),'holdout_year':cut}
        metrics.update({'accuracy':float(accuracy_score(y[te],p>=.5)),'brier':float(brier_score_loss(y[te],p)),'log_loss':float(log_loss(y[te],p))} if classification else {'mae':float(mean_absolute_error(y[te],p))})
        scaler=StandardScaler().fit(X);model.fit(scaler.transform(X),y)
        coef=model.coef_.ravel()/scaler.scale_;intercept=float(np.asarray(model.intercept_).ravel()[0]-np.dot(coef,scaler.mean_))
        return {'coef':coef.tolist(),'intercept':intercept,'metrics':metrics}
    payload={'score':fit(score,False),'chase':fit(chase,True),'replays':sorted(replays,key=lambda x:x['date'],reverse=True),'batting':sorted(([k,*v] for k,v in bat.items()),key=lambda v:v[1],reverse=True),'bowling':sorted(([k,*v] for k,v in bowl.items()),key=lambda v:v[3],reverse=True)}
    (ROOT/'docs'/'ball.js').write_text('window.IPL_BALL='+json.dumps(payload,separators=(',',':'))+';\n')
    print({k:payload[k]['metrics'] for k in ('score','chase')},'replay matches',len(replays))
if __name__=='__main__':main(sys.argv[1])

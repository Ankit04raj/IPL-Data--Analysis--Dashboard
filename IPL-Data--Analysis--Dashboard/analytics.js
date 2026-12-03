/* Pure analytics shared by the dashboard and Node regression tests. */
const pct = (n,d) => d ? 100*n/d : null;
const counts = (rows,key) => Object.entries(rows.reduce((acc,r)=>{
  const k=key(r); if(k) acc[k]=(acc[k]||0)+1; return acc;
},Object.create(null))).sort((a,b)=>b[1]-a[1] || a[0].localeCompare(b[0]));
function summarize(rows){
  const decided=rows.filter(r=>r.w), teams=new Map();
  for(const r of rows) for(const name of [r.a,r.b]){
    if(!teams.has(name)) teams.set(name,{name,played:0,wins:0,losses:0,noResult:0});
    const t=teams.get(name); t.played++;
    if(!r.w)t.noResult++;else if(r.w===name)t.wins++;else t.losses++;
  }
  return {total:rows.length,decided:decided.length,noResult:rows.length-decided.length,
    tossWins:decided.filter(r=>r.w===r.t).length,
    teams:[...teams.values()].map(t=>({...t,rate:pct(t.wins,t.wins+t.losses)})).sort((a,b)=>b.wins-a.wins||a.name.localeCompare(b.name)),
    years:counts(rows,r=>String(r.year)).sort((a,b)=>Number(a[0])-Number(b[0])),
    venues:counts(rows,r=>r.venue), players:counts(rows,r=>r.player), outcomes:counts(rows,r=>r.kind),
    weekdays:counts(rows,r=>new Date(r.date+'T00:00:00Z').toLocaleDateString('en-US',{weekday:'long',timeZone:'UTC'})),
    champions:rows.filter(r=>r.final&&r.w).sort((a,b)=>b.year-a.year),
    margins:['Runs','Wickets'].map(kind=>{const vals=rows.filter(r=>r.kind===kind&&r.margin!==null).map(r=>r.margin);return {kind,n:vals.length,mean:vals.length?vals.reduce((a,b)=>a+b,0)/vals.length:null};}),
    toss:['bat','field'].map(decision=>{const all=rows.filter(r=>r.decision===decision),eligible=all.filter(r=>r.w);return {decision,total:all.length,decided:eligible.length,wins:eligible.filter(r=>r.w===r.t).length};})
  };
}
function filterMatches(rows,{year='',team='',venue='',opponent=''}={}){
 return rows.filter(r=>(!year||String(r.year)===year)&&(!team||r.a===team||r.b===team)&&(!venue||r.venue===venue)&&(!opponent||r.a===opponent||r.b===opponent));
}
if(typeof module!=='undefined')module.exports={summarize,filterMatches,pct};

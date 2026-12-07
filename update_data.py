"""Build match summary from the official Cricsheet IPL JSON archive."""
import csv,io,json,sys,urllib.request,zipfile
from pathlib import Path
root=Path(__file__).parent
url='https://cricsheet.org/downloads/ipl_json.zip'
raw=Path(sys.argv[1]).read_bytes() if len(sys.argv)>1 else urllib.request.urlopen(url,timeout=60).read()
z=zipfile.ZipFile(io.BytesIO(raw))
rows=[]
for name in z.namelist():
    if not name.endswith('.json'): continue
    i=json.loads(z.read(name))['info']; o=i['outcome']; by=o.get('by',{}); t=i.get('toss',{})
    a,b=i['teams']; rows.append(dict(ID=Path(name).stem,Date=i['dates'][0],Season=i['season'],Team1=a,Team2=b,WinningTeam=o.get('winner') or o.get('eliminator',''),Venue=i['venue'],City=i.get('city',''),Method=o.get('method',''),TossWinner=t.get('winner',''),TossDecision=t.get('decision',''),WonBy=next(iter(by),'SuperOver' if o.get('eliminator') else o.get('result','Unknown')),Margin=next(iter(by.values()),''),Player_of_Match='; '.join(i.get('player_of_match',[]))))
with (root/'matches_cricsheet.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(sorted(rows,key=lambda r:(r['Date'],r['ID'])))
print(len(rows),'matches',max(r['Date'] for r in rows))

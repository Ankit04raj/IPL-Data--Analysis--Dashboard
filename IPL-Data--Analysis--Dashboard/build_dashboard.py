"""Validate the bundled IPL dataset and generate a portable offline dashboard."""
import argparse
import csv
import datetime
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ALIASES = {"Delhi Daredevils": "Delhi Capitals", "Kings XI Punjab": "Punjab Kings",
           "Rising Pune Supergiants": "Rising Pune Supergiant"}
REQUIRED = {"ID","Date","Season","Team1","Team2","WinningTeam","TossWinner","TossDecision",
            "WonBy","Margin","Venue","City","Player_of_Match","MatchNumber"}

def load_matches(path):
    result, seen = [], set()
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not REQUIRED <= set(reader.fieldnames or []):
            raise ValueError("Dataset is missing required columns")
        for row in reader:
            mid = row["ID"].strip()
            if not mid or mid in seen:
                raise ValueError(f"Missing or duplicate match ID: {mid}")
            seen.add(mid)
            date = datetime.date.fromisoformat(row["Date"])
            def team(key):
                name = row[key].strip()
                if name == "NA": name = ""
                return ALIASES.get(name, name)
            a,b,w,t = map(team, ("Team1","Team2","WinningTeam","TossWinner"))
            kind = row["WonBy"].strip()
            if a == b or not a or not b or t not in (a,b) or (w and w not in (a,b)):
                raise ValueError(f"Invalid team identity in {mid}")
            if (kind == "NoResults") != (not w) or kind not in ("Runs","Wickets","SuperOver","NoResults"):
                raise ValueError(f"Invalid result in {mid}")
            margin = float(row["Margin"]) if row["Margin"].strip() not in ("", "NA") and kind in ("Runs","Wickets") else None
            if margin is not None and (not 0 < margin or (kind == "Wickets" and margin > 10)):
                raise ValueError(f"Invalid margin in {mid}")
            decision = row["TossDecision"].strip().lower()
            if decision not in ("bat","field"):
                raise ValueError(f"Invalid toss decision in {mid}")
            result.append(dict(id=mid, date=date.isoformat(), year=date.year, season=row["Season"],
                               a=a,b=b,w=w,t=t,decision=decision,kind=kind,margin=margin,
                               venue=row["Venue"].strip(), city=row["City"].strip() if row["City"].strip() not in ("","NA") else "Unknown",
                               player=row["Player_of_Match"].strip() if row["Player_of_Match"].strip() != "NA" else "", final=row["MatchNumber"].strip()=="Final"))
    return result

def build(source, output):
    rows = load_matches(source)
    data = json.dumps(rows, ensure_ascii=True, separators=(",",":")).replace("<","\\u003c")
    template = (ROOT/"dashboard.template.html").read_text()
    output.write_text(template.replace("/* MATCH_DATA */", data).replace("/* ANALYTICS_JS */",(ROOT/"analytics.js").read_text()), encoding="utf-8")
    print(f"Generated {output} with {len(rows)} validated matches")

if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",type=Path,default=ROOT/"ipl-matches.csv")
    p.add_argument("--output",type=Path,default=ROOT/"index.html")
    a=p.parse_args()
    build(a.input,a.output)

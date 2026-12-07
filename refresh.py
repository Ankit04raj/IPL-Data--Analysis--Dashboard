"""Refresh the complete dashboard snapshot from Cricsheet, or a supplied IPL JSON zip."""
import argparse, subprocess, sys, tempfile, urllib.request, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
URL = 'https://cricsheet.org/downloads/ipl_json.zip'
def run(archive):
    with zipfile.ZipFile(archive) as z:
        if not any(n.endswith('.json') for n in z.namelist()) or z.testzip():
            raise ValueError('Invalid IPL archive')
    for script, args in [
        ('update_data.py', [archive]), ('train.py', []), ('analysis.py', []),
        ('build_analytics.py', []), ('ball_models.py', [archive]),
        ('forecast.py', [archive]), ('build_powerbi.py', [])
    ]:
        subprocess.run([sys.executable, script, *map(str, args)], cwd=ROOT, check=True)
    print('Snapshot rebuilt. Review metrics and publish docs/ to update the site.')
if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path, nargs='?')
    args=parser.parse_args()
    if args.archive:
        run(args.archive.resolve())
    else:
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'ipl_json.zip'
            urllib.request.urlretrieve(URL,path)
            run(path)

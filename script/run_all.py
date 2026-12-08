"""Reproduce the frozen-input pipeline through integration validation."""
import subprocess,sys,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(); p.add_argument('--sensitivity',action='store_true'); a=p.parse_args()
stages=[['check_integrity.py','--verify'],['data_quality.py'],['data_cleaning.py'],['validate_cleaning.py'],['inspect_camera_keys.py'],['data_integration.py'],['data_integration.py','--grain','grid-month'],['validate_integration.py']]
if a.sensitivity: stages.append(['sensitivity_analysis.py'])
for stage in stages:
    subprocess.run([sys.executable,str(ROOT/'script'/stage[0]),*stage[1:]],cwd=ROOT,check=True)
    if stage[0]=='validate_cleaning.py':
        import csv
        with (ROOT/'reports/cleaning/post_cleaning_report.csv').open() as f:
            if any(r['Validation Status']!='PASS' for r in csv.DictReader(f)): raise SystemExit('Cleaning validation failed')
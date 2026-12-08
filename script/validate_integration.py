"""Independently validate integrated CSVs against their integration reports."""
import argparse, csv, json, math, hashlib
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def validate(root, label, grain):
    p=root/'data'/f'integrated_{label}.csv'
    r=json.loads((root/'reports/integration'/f'integration_quality_{label}.json').read_text())
    keys=set(); patterns=Counter(); totals=Counter(); months=set(); errors=Counter()
    def check(ok, name):
        if not ok: errors[name]+=1
    with p.open(newline='',encoding='utf-8-sig') as f:
        reader=csv.DictReader(f)
        for row in reader:
            loc=('grid_x','grid_y') if grain=='grid-month' else ('street_name','street_block')
            k=tuple(row[x] for x in (*loc,'month'))
            check(k not in keys,'duplicate_key'); keys.add(k); months.add(row['month'])
            check(row['month'] in {f'{y}-{m:02}' for y in range(2019,2024) for m in range(1,13)},'invalid_month')
            flags=''.join(row[x+'_observed'] for x in ('crash','camera','request'))
            check(flags in ('100','010','001','110','101','011','111'),'invalid_flags'); patterns[flags]+=1
            for flag,cols in zip(flags,[('crashes','known_injury_status'),('camera_records','violations'),('road_requests',)]):
                for col in cols:
                    v=row[col]; check(bool(v)==(flag=='1'),'presence_mismatch')
                    if v:
                        n=int(v); check(n>=0,'negative_count'); totals[col]+=n
            a=row['crashes']; b=row['known_injury_status']; c=row['injury_crashes']; d=row['injury_share']
            if a:
                check(0<=int(b)<=int(a),'injury_denominator')
                if int(b):
                    check(bool(c) and bool(d),'missing_injury_measure')
                    if c and d:
                        check(0<=int(c)<=int(b) and math.isclose(float(d),int(c)/int(b),abs_tol=1e-12),'injury_share'); totals['injury_crashes']+=int(c)
                else: check(not c and not d,'unknown_injury_measure')
            else: check(not c and not d,'absent_crash_measure')
    check(len(keys)==r['union_keys'],'union_count'); check(dict(patterns)==r['overlap_patterns'],'overlap_counts'); check(patterns['111']==r['all_three_keys'],'complete_count')
    for i,(source,col) in enumerate(zip(('crash','camera','request'),('crashes','camera_records','road_requests'))):
        s=r[source]; check(totals[col]==s['retained'],'retained_'+source); check(sum(n for k,n in patterns.items() if k[i]=='1')==s['unique_keys'],'source_keys_'+source)
        excluded=sum(s.get(x,0) for x in ('outside_period','invalid_date','non_cdot','flagged_duplicate','other_request_type','invalid_location','invalid_violations','missing_id','duplicate_key'))
        check(s['input_rows']==s['retained']+excluded,'row_accounting_'+source)
    check(totals['violations']==r['camera']['violations'],'violation_total'); check(sum(r['retained_request_types'].values())==totals['road_requests'],'request_types')
    result={'dataset':p.name,'status':'FAIL' if errors else 'PASS','errors':dict(errors),'unique_keys':len(keys),'months':sorted(months),'totals':dict(totals),'overlap_patterns':dict(patterns)}
    (root/'reports/validation').mkdir(parents=True,exist_ok=True)
    (root/'reports/validation'/f'validation_{label}.json').write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result,indent=2)); return not errors
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--root',type=Path,default=ROOT); p.add_argument('--label'); p.add_argument('--grain',choices=['grid-month','block-month']); a=p.parse_args()
    pairs=[(a.label,a.grain or 'grid-month')] if a.label else [('block-month','block-month'),('grid-month','grid-month')]
    raise SystemExit(0 if all([validate(a.root,*pair) for pair in pairs]) else 1)

"""Integrate Sophia's cleaned CSVs; standard library only."""
import argparse, csv, json, math, re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
SOURCES = {'crash': ('traffic_crashes.csv','CRASH_DATE','CRASH_RECORD_ID'), 'camera': ('speed_camera_violations.csv','VIOLATION DATE','CAMERA ID'), 'request': ('service_requests.csv','CREATED_DATE','SR_NUMBER')}
DIR = {'NORTH':'N','SOUTH':'S','EAST':'E','WEST':'W','N':'N','S':'S','E':'E','W':'W'}
SUFFIX = set('ST STREET AVE AVENUE BLVD BOULEVARD RD ROAD DR DRIVE CT COURT PL PLACE PKWY PARKWAY LN LANE TER TERRACE WAY'.split())

def date(s):
    try: return datetime.fromisoformat(s.strip())
    except ValueError: pass
    for fmt in ('%m/%d/%Y %I:%M:%S %p','%m/%d/%Y','%m/%d/%Y %H:%M:%S'):
        try: return datetime.strptime(s.strip(),fmt)
        except ValueError: pass
    return None

def number(s):
    try:
        n=float(s.replace(',','')); return int(n) if math.isfinite(n) and n>=0 and n.is_integer() else None
    except (ValueError,AttributeError): return None

def address(row, source):
    if source=='camera':
        m=re.fullmatch(r'(\d+)\s+(NORTH|SOUTH|EAST|WEST|N|S|E|W)\.?\s+(.+)',row['ADDRESS'].strip().upper())
        if not m: return None
        no,d,name=m.groups()
    else:
        no=row['STREET_NO' if source=='crash' else 'STREET_NUMBER']; d=row['STREET_DIRECTION']; name=row['STREET_NAME']
    n=number(no); d=DIR.get(d.strip().upper().rstrip('.')); tokens=re.sub(r'[^A-Z0-9 ]',' ',name.upper()).split()
    if len(tokens)>1 and tokens[-1] in SUFFIX: tokens.pop()
    if n is None or n<=0 or not d or not tokens or '/' in name: return None
    return d+' '+' '.join(tokens),n//100*100

def grid(row, meters):
    try: lat,lon=float(row['LATITUDE']),float(row['LONGITUDE'])
    except ValueError: return None
    if not (41.6<=lat<=42.1 and -88<=lon<=-87.4): return None
    # Local equirectangular approximation, fixed origin and scale for all sources.
    return math.floor((lon+88)*111320*math.cos(math.radians(41.85))/meters),math.floor((lat-41.6)*111320/meters)

def integrate(root, grain, meters):
    tables={s:defaultdict(Counter) for s in SOURCES}; report={}; types=Counter()
    for source,(filename,dc,ic) in SOURCES.items():
        stats=Counter(); seen=set(); table=tables[source]
        with (root/'cleaned_data'/filename).open(encoding='utf-8-sig',newline='') as f:
            reader=csv.DictReader(f)
            required={dc,ic,'LATITUDE','LONGITUDE'} if grain=='grid-month' else {dc,ic}|({'ADDRESS'} if source=='camera' else {'STREET_DIRECTION','STREET_NAME','STREET_NO' if source=='crash' else 'STREET_NUMBER'})
            required|={'INJURIES_TOTAL'} if source=='crash' else {'VIOLATIONS'} if source=='camera' else {'SR_TYPE','DUPLICATE','OWNER_DEPARTMENT'}
            if not required.issubset(reader.fieldnames or []): raise ValueError(f'{filename}: missing {required-set(reader.fieldnames or [])}')
            for row in reader:
                stats['input_rows']+=1; dt=date(row[dc]); ident=row[ic].strip()
                if dt is None: stats['invalid_date']+=1; continue
                if not 2019<=dt.year<=2023: stats['outside_period']+=1; continue
                if source=='request':
                    if row['OWNER_DEPARTMENT']!='CDOT - Department of Transportation': stats['non_cdot']+=1; continue
                    if row['DUPLICATE'].strip().upper() in {'Y','YES','TRUE','1'}: stats['flagged_duplicate']+=1; continue
                    # Explicit road-infrastructure scope, report retained labels.
                    if not re.search(r'POTHOLE|STREET LIGHT|ALLEY LIGHT|TRAFFIC SIGNAL|TRAFFIC LIGHT|STREET SIGN|TRAFFIC SIGN|PAVEMENT|CAVE.IN|ROAD REPAIR',row['SR_TYPE'],re.I): stats['other_request_type']+=1; continue
                loc=grid(row,meters) if grain=='grid-month' else address(row,source)
                if loc is None: stats['invalid_location']+=1; continue
                if source=='camera':
                    v=number(row['VIOLATIONS'])
                    if v is None: stats['invalid_violations']+=1; continue
                    # Preserve distinct counts for repeated camera-day keys; remove exact analytical duplicates only.
                    key=(ident,dt.date(),loc,v)
                    if not ident: stats['missing_camera_id_retained']+=1; key=None
                else:
                    if not ident: stats['missing_id']+=1; continue
                    key=ident
                if key is not None:
                    if key in seen: stats['duplicate_key']+=1; continue
                    seen.add(key)
                k=(*loc,dt.strftime('%Y-%m')); c=table[k]; c['rows']+=1; stats['retained']+=1
                if source=='camera': c['violations']+=v; stats['violations']+=v
                elif source=='crash':
                    n=number(row['INJURIES_TOTAL'])
                    if n is not None: c['known']+=1; c['injury']+=int(n>0)
                else: types[row['SR_TYPE']]+=1
        report[source]=dict(stats,unique_keys=len(table))
        assert sum(c['rows'] for c in table.values())==stats['retained']
        if source=='camera': assert sum(c['violations'] for c in table.values())==stats['violations']
    keys=set().union(*(set(t) for t in tables.values())); overlap=Counter()
    out=root/'data'/f'integrated_{grain}.csv'; out.parent.mkdir(exist_ok=True)
    fields=['grid_x','grid_y'] if grain=='grid-month' else ['street_name','street_block']
    with out.open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(fields+['month','crashes','known_injury_status','injury_crashes','injury_share','camera_records','violations','road_requests','crash_observed','camera_observed','request_observed'])
        for k in sorted(keys):
            a,b,c=(tables[s].get(k) for s in SOURCES); flags=[int(x is not None) for x in (a,b,c)]; overlap[''.join(map(str,flags))]+=1
            w.writerow([*k,a['rows'] if a else '',a['known'] if a else '',a['injury'] if a and a['known'] else '',a['injury']/a['known'] if a and a['known'] else '',b['rows'] if b else '',b['violations'] if b else '',c['rows'] if c else '',*flags])
    report.update(grain=grain,grid_meters=meters if grain=='grid-month' else None,union_keys=len(keys),all_three_keys=overlap['111'],overlap_patterns=dict(overlap),retained_request_types=dict(types))
    (root/'reports/integration').mkdir(parents=True,exist_ok=True); (root/'reports/integration'/f'integration_quality_{grain}.json').write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report,indent=2))

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--root',type=Path,default=ROOT); p.add_argument('--grain',choices=['block-month','grid-month'],default='block-month'); p.add_argument('--meters',type=int,default=500); a=p.parse_args();
    if a.meters<=0: p.error('--meters must be positive')
    integrate(a.root,a.grain,a.meters)
if __name__=='__main__': main()
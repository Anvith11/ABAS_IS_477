"""Run alternative grids in isolated temporary roots, preserving baseline outputs."""
import csv,json,subprocess,sys,tempfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def main():
    reports=[json.loads((ROOT/'reports/integration/integration_quality_grid-month.json').read_text())]
    for meters in (250,1000):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); (root/'cleaned_data').symlink_to(ROOT/'cleaned_data',target_is_directory=True)
            subprocess.run([sys.executable,str(ROOT/'script/data_integration.py'),'--root',tmp,'--grain','grid-month','--meters',str(meters)],check=True)
            subprocess.run([sys.executable,str(ROOT/'script/validate_integration.py'),'--root',tmp,'--label','grid-month'],check=True)
            for folder,name in [('data','integrated_grid-month.csv'),('reports/integration','integration_quality_grid-month.json'),('reports/validation','validation_grid-month.json')]:
                src=root/folder/name; (ROOT/folder).mkdir(parents=True,exist_ok=True); shutil.copy2(src,ROOT/folder/name.replace('grid-month',f'grid-{meters}m-month'))
            reports.append(json.loads((root/'reports/integration/integration_quality_grid-month.json').read_text()))
    (ROOT/'reports/sensitivity').mkdir(parents=True,exist_ok=True)
    with (ROOT/'reports/sensitivity/grid_sensitivity.csv').open('w',newline='') as f:
        w=csv.writer(f); w.writerow(['meters','union_keys','all_three_keys','camera_keys','complete_share_of_camera_keys','crashes','camera_records','violations','road_requests'])
        for r in sorted(reports,key=lambda r:r['grid_meters']):
            w.writerow([r['grid_meters'],r['union_keys'],r['all_three_keys'],r['camera']['unique_keys'],r['all_three_keys']/r['camera']['unique_keys'],r['crash']['retained'],r['camera']['retained'],r['camera']['violations'],r['request']['retained']])
if __name__=='__main__': main()
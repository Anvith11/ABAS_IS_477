"""Compare analytical findings across spatial resolutions.

Inputs : data/integrated_grid-250m-month.csv, data/integrated_grid-month.csv (500 m),
         data/integrated_grid-1000m-month.csv, data/integrated_block-month.csv
         (alternatives are produced by `script/run_all.py --sensitivity`; missing
         files are skipped with a note rather than failing).
Outputs: results/tables/resolution_comparison.csv
         results/tables/resolution_priority_agreement.csv

Reuses the definitions in analysis.py so every resolution is measured the same
way. Blank source values stay missing; camera measures use camera-observed rows.
"""
from pathlib import Path

import pandas as pd

from analysis import ROOT, load, cell_table, priority, spearman, within_cell

GRIDS = {250: "integrated_grid-250m-month.csv", 500: "integrated_grid-month.csv", 1000: "integrated_grid-1000m-month.csv"}


def block_cells(d):
    d = d.rename(columns={"street_name": "grid_x", "street_block": "grid_y"})  # reuse the cell aggregator keys
    c = cell_table(d, None)
    return d, c


def metrics(label, d, c):
    cam = d[d.camera_observed == 1]
    camcells = c[c.has_camera]
    pr = priority(c)
    ic = c.injury_crashes.dropna().sort_values(ascending=False)
    k = max(1, int(round(len(c) * 0.05)))
    rows = {
        "resolution": label, "cell_months": len(d), "cells": len(c), "camera_cells": int(c.has_camera.sum()),
        "all_three_cell_months": int(((d.crash_observed + d.camera_observed + d.request_observed) == 3).sum()),
        "rho_requests_crashes_cellmonth": spearman(d, "road_requests", "crashes", "")["spearman_rho"],
        "rho_requests_crashes_celltotal": spearman(c, "road_requests", "crashes", "")["spearman_rho"],
        "rho_requests_injury_share_celltotal": spearman(c, "road_requests", "injury_share", "")["spearman_rho"],
        "rho_requests_crashes_withincell": within_cell(d, "road_requests", "crashes", "")["spearman_rho"],
        "rho_violations_crashes_cellmonth": spearman(cam, "violations", "crashes", "")["spearman_rho"],
        "rho_violations_injury_share_cellmonth": spearman(cam, "violations", "injury_share", "")["spearman_rho"],
        "rho_violations_crashes_cameracells": spearman(camcells, "violations_per_camera_month", "crashes", "")["spearman_rho"],
        "n_camera_cells_for_cell_rho": len(camcells),
        "top5pct_share_of_injury_crashes": ic.head(k).sum() / ic.sum(),
        "pooled_injury_share": d.injury_crashes.sum() / d.known_injury_status.sum(),
    }
    return rows, pr


def main():
    out = ROOT / "results/tables"
    out.mkdir(parents=True, exist_ok=True)
    rows, priorities = [], {}
    for meters, name in GRIDS.items():
        path = ROOT / "data" / name
        if not path.exists():
            print(f"skip {name}: run script/run_all.py --sensitivity to create it")
            continue
        d = load(path)
        c = cell_table(d, meters)
        r, pr = metrics(f"grid {meters} m", d, c)
        rows.append(r)
        priorities[meters] = pr
    bpath = ROOT / "data/integrated_block-month.csv"
    if bpath.exists():
        d, c = block_cells(load(bpath))
        r, _ = metrics("address block (100s)", d, c)
        rows.append(r)
    res = pd.DataFrame(rows)
    res.to_csv(out / "resolution_comparison.csv", index=False)
    print(res.T.to_string())

    # Spatial agreement of priority areas. Grids share one origin and 1000 = 2 x 500
    # = 4 x 250, so cells nest exactly (index // 2). Each resolution flags the same
    # land area (top 10% of 500 m cells), and agreement is the share of that area
    # flagged by both resolutions.
    if 500 in priorities:
        base = priorities[500]
        n500 = int(round(len(base) * 0.10))
        top500 = set(zip(base.head(n500).grid_x, base.head(n500).grid_y))
        agree = []
        for meters, pr in priorities.items():
            if meters == 500:
                continue
            n = int(round(n500 * (500 / meters) ** 2))  # equal flagged area
            t = set(zip(pr.head(n).grid_x, pr.head(n).grid_y))
            if meters == 250:
                both = sum((x // 2, y // 2) in top500 for x, y in t) / n
            else:
                both = sum((x // 2, y // 2) in t for x, y in top500) / n500
            agree.append(dict(compared_with=f"grid {meters} m", flagged_cells_500m=n500, flagged_cells_other=n,
                              area_overlap=both,
                              definition="share of the flagged area (top 10% of 500 m area) flagged at both resolutions"))
        pd.DataFrame(agree).to_csv(out / "resolution_priority_agreement.csv", index=False)
        print(pd.DataFrame(agree).to_string())

if __name__ == "__main__":
    main()

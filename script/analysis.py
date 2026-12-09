"""Analyze the integrated 500 m grid-month dataset.

Inputs : data/integrated_grid-month.csv (primary analytical unit)
Outputs: results/tables/*.csv and results/tables/analysis_summary.json

Missing-data rule: a blank source value means "no retained observation" and is
never converted to zero. Speed-camera measures are analyzed only where
camera_observed == 1; crash and 311 relationships use pairwise-complete rows.
Counts are not exposure-adjusted rates and associations are not causal.
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
# Grid definition copied from script/data_integration.py (origin -88, 41.6; scale cos 41.85 deg).
M_PER_DEG_LAT = 111320
M_PER_DEG_LON = 111320 * math.cos(math.radians(41.85))
WEIGHTS = {"injury_crashes": 0.5, "crashes": 0.3, "road_requests": 0.2}
MEASURES = ["crashes", "injury_crashes", "injury_share", "road_requests", "violations"]


def load(path):
    d = pd.read_csv(path, dtype={"month": str})
    d["year"] = d["month"].str[:4].astype(int)
    return d


def centroid(gx, gy, meters):
    lon = -88 + (gx + 0.5) * meters / M_PER_DEG_LON
    lat = 41.6 + (gy + 0.5) * meters / M_PER_DEG_LAT
    return lat, lon


def spearman(d, x, y, label):
    """Spearman rank correlation on rows where both measures are observed."""
    s = d[[x, y]].dropna()
    if len(s) < 10:
        return dict(analysis=label, x=x, y=y, n=len(s), spearman_rho=np.nan, p_value=np.nan)
    r, p = stats.spearmanr(s[x], s[y])
    return dict(analysis=label, x=x, y=y, n=len(s), spearman_rho=r, p_value=p)


def cell_table(d, meters):
    """Aggregate each grid cell over 2019-2023, keeping observation counts so
    missing months are visible rather than silently treated as zero."""
    g = d.groupby(["grid_x", "grid_y"])
    c = pd.DataFrame({
        "months_with_crashes": g["crash_observed"].sum(),
        "months_with_camera": g["camera_observed"].sum(),
        "months_with_requests": g["request_observed"].sum(),
        "crashes": g["crashes"].sum(min_count=1),
        "known_injury_status": g["known_injury_status"].sum(min_count=1),
        "injury_crashes": g["injury_crashes"].sum(min_count=1),
        "road_requests": g["road_requests"].sum(min_count=1),
        "violations": g["violations"].sum(min_count=1),
        "camera_records": g["camera_records"].sum(min_count=1),
    }).reset_index()
    c["injury_share"] = c["injury_crashes"] / c["known_injury_status"]
    # Violations per observed camera month: unobserved months are excluded, not zero.
    c["violations_per_camera_month"] = c["violations"] / c["months_with_camera"].where(c["months_with_camera"] > 0)
    c["has_camera"] = c["months_with_camera"] > 0
    if meters:  # address blocks (meters=None) have no grid coordinates
        c["lat"], c["lon"] = centroid(c["grid_x"], c["grid_y"], meters)
    return c


def priority(c, weights=WEIGHTS):
    """Composite priority = weighted percentile ranks of crash harm and 311 demand.
    Speed-camera data is excluded from the score (only ~5% of cells are observed)
    and is instead reported as a flag so unmonitored cells are not penalized or
    rewarded for missing data. Missing components rank at the bottom only
    because the cell recorded no such events in any month."""
    p = c.copy()
    score = 0
    for col, w in weights.items():
        pct = p[col].rank(pct=True, method="average")
        p[f"pct_{col}"] = pct
        score = score + w * pct.fillna(0)
    p["priority_score"] = score
    p["priority_rank"] = p["priority_score"].rank(ascending=False, method="min").astype(int)
    q75_req = p["road_requests"].quantile(0.75)
    cam = p[p["has_camera"]]
    q75_vpm = cam["violations_per_camera_month"].quantile(0.75)
    p["high_road_requests"] = p["road_requests"] >= q75_req
    p["speed_data"] = np.where(~p["has_camera"], "no camera (unknown)",
                               np.where(p["violations_per_camera_month"] >= q75_vpm,
                                        "high recorded speeding", "camera, not top quartile"))

    def action(r):
        acts = []
        if r.high_road_requests:
            acts.append("infrastructure repair/inspection")
        if r.speed_data == "high recorded speeding":
            acts.append("speed management/traffic calming")
        elif r.speed_data == "no camera (unknown)":
            acts.append("assess speeding (no camera data)")
        return "; ".join(acts) if acts else "crash-pattern review"
    p["suggested_focus"] = p.apply(action, axis=1)
    if "lat" in p:
        p["map_link"] = "https://www.google.com/maps?q=" + p["lat"].round(5).astype(str) + "," + p["lon"].round(5).astype(str)
    return p.sort_values("priority_rank")


def within_cell(d, x, y, label):
    """Correlation of month-to-month deviations from each cell's own mean.
    Removing the cell mean controls for stable differences in size, traffic
    volume and camera siting that the counts cannot measure directly."""
    s = d[["grid_x", "grid_y", x, y]].dropna()
    for col in (x, y):
        s[col] = s[col] - s.groupby(["grid_x", "grid_y"])[col].transform("mean")
    r, p = stats.spearmanr(s[x], s[y])
    return dict(analysis=label, x=x, y=y, n=len(s), spearman_rho=r, p_value=p)


def quartile_profile(c, by, label):
    s = c.dropna(subset=[by]).copy()
    s["quartile"] = pd.qcut(s[by].rank(method="first"), 4, labels=["Q1 (lowest)", "Q2", "Q3", "Q4 (highest)"])
    t = s.groupby("quartile", observed=True).agg(
        cells=("crashes", "size"), median_crashes=("crashes", "median"),
        total_crashes=("crashes", "sum"), total_injury_crashes=("injury_crashes", "sum"),
        known_injury_status=("known_injury_status", "sum"),
        by_min=(by, "min"), by_max=(by, "max")).reset_index()
    t["pooled_injury_share"] = t["total_injury_crashes"] / t["known_injury_status"]
    t.insert(0, "grouping", label)
    return t.rename(columns={"by_min": f"{by}_min", "by_max": f"{by}_max"})


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", type=Path, default=ROOT / "data/integrated_grid-month.csv")
    ap.add_argument("--meters", type=int, default=500)
    ap.add_argument("--top", type=int, default=25)
    a = ap.parse_args()
    out = ROOT / "results/tables"
    out.mkdir(parents=True, exist_ok=True)
    d = load(a.input)

    # 1. Coverage and missingness (blank != zero).
    cov = pd.DataFrame([{
        "measure": m, "observed_cell_months": int(d[m].notna().sum()),
        "missing_cell_months": int(d[m].isna().sum()),
        "share_observed": d[m].notna().mean(), "total": d[m].sum(), "median_when_observed": d[m].median()}
        for m in MEASURES + ["camera_records", "known_injury_status"]])
    cov.to_csv(out / "coverage_summary.csv", index=False)

    # 2. Monthly citywide trends.
    mon = d.groupby("month").agg(crashes=("crashes", "sum"), injury_crashes=("injury_crashes", "sum"),
                                 known_injury_status=("known_injury_status", "sum"),
                                 road_requests=("road_requests", "sum"), violations=("violations", "sum"),
                                 camera_records=("camera_records", "sum"),
                                 camera_cells=("camera_observed", "sum")).reset_index()
    mon["injury_share"] = mon["injury_crashes"] / mon["known_injury_status"]
    mon["violations_per_camera_record"] = mon["violations"] / mon["camera_records"]
    mon.to_csv(out / "monthly_trends.csv", index=False)
    yr = d.groupby("year").agg(crashes=("crashes", "sum"), injury_crashes=("injury_crashes", "sum"),
                               known_injury_status=("known_injury_status", "sum"),
                               road_requests=("road_requests", "sum"), violations=("violations", "sum"),
                               camera_records=("camera_records", "sum")).reset_index()
    yr["injury_share"] = yr["injury_crashes"] / yr["known_injury_status"]
    yr["violations_per_camera_record"] = yr["violations"] / yr["camera_records"]
    yr.to_csv(out / "yearly_trends.csv", index=False)

    # 3. Correlations: cell-month, cell (5-year totals), within-cell over time.
    cells = cell_table(d, a.meters)
    cam = d[d["camera_observed"] == 1]
    camcells = cells[cells["has_camera"]]
    rows = [
        spearman(d, "road_requests", "crashes", "cell-month, both observed"),
        spearman(d, "road_requests", "injury_crashes", "cell-month, both observed"),
        spearman(d, "road_requests", "injury_share", "cell-month, both observed"),
        spearman(cam, "violations", "crashes", "cell-month, camera observed"),
        spearman(cam, "violations", "injury_crashes", "cell-month, camera observed"),
        spearman(cam, "violations", "injury_share", "cell-month, camera observed"),
        spearman(cam, "violations", "road_requests", "cell-month, camera observed"),
        spearman(cells, "road_requests", "crashes", "cell 2019-2023 totals"),
        spearman(cells, "road_requests", "injury_crashes", "cell 2019-2023 totals"),
        spearman(cells, "road_requests", "injury_share", "cell 2019-2023 totals"),
        spearman(camcells, "violations_per_camera_month", "crashes", "camera cells 2019-2023"),
        spearman(camcells, "violations_per_camera_month", "injury_crashes", "camera cells 2019-2023"),
        spearman(camcells, "violations_per_camera_month", "injury_share", "camera cells 2019-2023"),
        within_cell(d, "road_requests", "crashes", "within-cell monthly deviations"),
        within_cell(d, "road_requests", "injury_crashes", "within-cell monthly deviations"),
        within_cell(cam, "violations", "crashes", "within-cell monthly deviations, camera observed"),
        within_cell(cam, "violations", "injury_crashes", "within-cell monthly deviations, camera observed"),
    ]
    corr = pd.DataFrame(rows)
    corr.to_csv(out / "correlations.csv", index=False)

    # 4. Camera vs non-camera cells (descriptive; cameras are not randomly sited).
    cmp_rows = []
    for col in ["crashes", "injury_crashes", "road_requests", "injury_share"]:
        a1 = cells.loc[cells.has_camera, col].dropna()
        b1 = cells.loc[~cells.has_camera, col].dropna()
        u, p = stats.mannwhitneyu(a1, b1)
        cmp_rows.append(dict(measure=col, camera_cells=len(a1), camera_median=a1.median(),
                             no_camera_cells=len(b1), no_camera_median=b1.median(),
                             mann_whitney_u=u, p_value=p))
    pd.DataFrame(cmp_rows).to_csv(out / "camera_vs_noncamera_cells.csv", index=False)

    # 5. Severity by 311 and speeding quartiles.
    qp = pd.concat([quartile_profile(cells, "road_requests", "311 road requests (all cells)"),
                    quartile_profile(camcells, "violations_per_camera_month", "violations per camera month (camera cells)")])
    qp.to_csv(out / "severity_by_quartile.csv", index=False)

    # 6. Priority ranking.
    pr = priority(cells)
    pr.to_csv(out / "priority_cells_all.csv", index=False)
    keep = ["priority_rank", "grid_x", "grid_y", "lat", "lon", "crashes", "injury_crashes", "injury_share",
            "road_requests", "violations_per_camera_month", "speed_data", "suggested_focus", "priority_score", "map_link"]
    pr.head(a.top)[keep].to_csv(out / "priority_cells_top25.csv", index=False)
    # Weight sensitivity: does the top list depend on our chosen weights?
    alt = priority(cells, {"injury_crashes": 1 / 3, "crashes": 1 / 3, "road_requests": 1 / 3})
    harm = priority(cells, {"injury_crashes": 0.5, "crashes": 0.5})
    top = set(zip(pr.head(a.top).grid_x, pr.head(a.top).grid_y))
    wsens = pd.DataFrame([
        dict(weights="equal thirds", top_overlap=len(top & set(zip(alt.head(a.top).grid_x, alt.head(a.top).grid_y))) / a.top),
        dict(weights="crash outcomes only (no 311)", top_overlap=len(top & set(zip(harm.head(a.top).grid_x, harm.head(a.top).grid_y))) / a.top)])
    wsens.to_csv(out / "priority_weight_sensitivity.csv", index=False)

    # 7. Severity hotspots: cells where crashes are unusually likely to injure,
    # independent of traffic volume. Empirical-Bayes shrinkage toward the city
    # share keeps low-count cells from ranking high by chance; a one-sided
    # binomial test with Benjamini-Hochberg correction flags significant excess.
    p0 = d.injury_crashes.sum() / d.known_injury_status.sum()
    sv = cells[cells["known_injury_status"] >= 100].copy()
    k_prior = 100
    sv["city_injury_share"] = p0
    sv["shrunk_injury_share"] = (sv.injury_crashes + k_prior * p0) / (sv.known_injury_status + k_prior)
    sv["excess_injury_crashes"] = sv.injury_crashes - p0 * sv.known_injury_status
    sv["p_value"] = [stats.binomtest(int(i), int(n), p0, alternative="greater").pvalue
                     for i, n in zip(sv.injury_crashes, sv.known_injury_status)]
    sv["q_value_bh"] = stats.false_discovery_control(sv["p_value"])
    sv = sv.merge(pr[["grid_x", "grid_y", "priority_rank", "speed_data", "high_road_requests", "map_link"]], on=["grid_x", "grid_y"])
    sv = sv.sort_values("shrunk_injury_share", ascending=False)
    sv["severity_rank"] = range(1, len(sv) + 1)
    sv[["severity_rank", "grid_x", "grid_y", "lat", "lon", "crashes", "injury_crashes", "injury_share",
        "shrunk_injury_share", "excess_injury_crashes", "p_value", "q_value_bh", "road_requests",
        "high_road_requests", "violations_per_camera_month", "speed_data", "priority_rank", "map_link"]
       ].head(a.top).to_csv(out / "severity_hotspots_top25.csv", index=False)
    n_sig = int((sv.q_value_bh < 0.05).sum())

    # Concentration: share of injury crashes in the top 5% of cells by injury crashes.
    ic = cells["injury_crashes"].dropna().sort_values(ascending=False)
    k = max(1, int(round(len(cells) * 0.05)))
    summary = dict(
        input=str(a.input.relative_to(ROOT)), cell_months=len(d), cells=len(cells),
        camera_cells=int(cells.has_camera.sum()), all_three_cell_months=int(((d.crash_observed + d.camera_observed + d.request_observed) == 3).sum()),
        total_crashes=int(d.crashes.sum()), total_injury_crashes=int(d.injury_crashes.sum()),
        pooled_injury_share=float(d.injury_crashes.sum() / d.known_injury_status.sum()),
        total_violations=int(d.violations.sum()), total_road_requests=int(d.road_requests.sum()),
        top5pct_cells=k, top5pct_share_of_injury_crashes=float(ic.head(k).sum() / ic.sum()),
        top25_cells_share_of_crashes=float(pr.head(a.top).crashes.sum() / d.crashes.sum()),
        top25_cells_share_of_injury_crashes=float(pr.head(a.top).injury_crashes.sum() / d.injury_crashes.sum()),
        top25_focus_counts=pr.head(a.top).suggested_focus.value_counts().to_dict(),
        priority_weights=WEIGHTS,
        severity_cells_tested=len(sv), severity_cells_significant_fdr05=n_sig,
        severity_top25_overlap_with_priority_top25=int((sv.head(a.top).priority_rank <= a.top).sum()),
        priority_top25_downtown_cells=int(((pr.head(a.top).lat.between(41.86, 41.91)) & (pr.head(a.top).lon.between(-87.65, -87.61))).sum()))
    (out / "analysis_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    print(corr.round(3).to_string())


if __name__ == "__main__":
    main()

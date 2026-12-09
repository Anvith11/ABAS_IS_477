# Analysis and visualization methods

The analysis stage reads the validated integrated outputs and never modifies them. It runs as three single-purpose scripts, called in order by [`script/run_all.py`](../script/run_all.py):

| Script | Input | Output |
|---|---|---|
| [`analysis.py`](../script/analysis.py) | [`data/integrated_grid-month.csv`](../data/integrated_grid-month.csv) | Tables in [`results/tables/`](../results/tables/) and [`analysis_summary.json`](../results/tables/analysis_summary.json) |
| [`resolution_comparison.py`](../script/resolution_comparison.py) | 250 m, 500 m and 1000 m grid files and the address-block file | [`resolution_comparison.csv`](../results/tables/resolution_comparison.csv), [`resolution_priority_agreement.csv`](../results/tables/resolution_priority_agreement.csv) |
| [`visualization.py`](../script/visualization.py) | Integrated 500 m file and the tables above | Figures in [`results/figures/`](../results/figures/) |

Run them individually from the repository root with `python script/analysis.py`, `python script/resolution_comparison.py` and `python script/visualization.py`.

## Unit of analysis

The primary unit is a 500 m grid cell by calendar month (2019–2023), chosen during integration (see [integration.md](integration.md)). Some analyses also total each cell over all 60 months ("cell totals").

## Missing data

A blank source value means that no record from that source was retained for the corresponding cell and month. Missing values remain unfilled in the integrated datasets and correlation analyses. The composite priority ranking separately assigns zero score contributions to unavailable crash or road-request percentile ranks as a scoring convention. Missing camera observations are never interpreted as zero speeding.

- **Speed-camera measures** are analyzed only where `camera_observed == 1`. Cell-level speeding is *violations per observed camera month*, so months without a camera are left out of the denominator rather than counted as zero.
- **Crash and 311 relationships** use pairwise-complete rows: both measures must be observed.
- **Injury share** uses crashes with known injury status as the denominator (`known_injury_status`).
- Cell totals use `sum(min_count=1)`, so a cell with no observations stays blank instead of becoming 0. Each cell also stores how many months each source was observed.

## Statistical methods

- **Spearman rank correlation** because counts are heavily right-skewed. Correlations are calculated at three levels:
  1. cell-month
  2. cell totals (2019–2023)
  3. within-cell monthly deviations (each cell's mean is subtracted first)

  The within-cell version reduces the influence of stable differences between locations by centering observations around their respective cell means. It does not provide a direct adjustment for traffic exposure.
- **Mann–Whitney U tests** compare cells with and without cameras. This is descriptive: cameras are placed in Children's Safety Zones, not at random.
- **Severity by quartile**: pooled injury share within quartiles of 311 requests (all cells) and of violations per camera month (camera cells).

## Priority ranking

`priority_score = 0.5 × pct(injury crashes) + 0.3 × pct(crashes) + 0.2 × pct(311 road requests)`, where `pct` is the percentile rank across cells. A cell with no events from a source gets 0 for that part because it recorded no events in any month. This is different from an unobserved camera.

Speed-camera data covers only 123 of 2,409 cells, so it is *not* part of the score. Instead it becomes a flag:

- **high recorded speeding**: top quartile among camera cells
- **camera, not top quartile**
- **no camera (unknown)**

The flags suggest a focus for each cell:

- infrastructure repair or inspection (top-quartile 311 requests)
- speed management (high recorded speeding)
- a speeding assessment (no camera data)

Weight sensitivity is reported in [`priority_weight_sensitivity.csv`](../results/tables/priority_weight_sensitivity.csv).

## Severity Hotspots

The raw number of crashes can be impacted by the amount of traffic and the downtown areas seem to dominate the composite ranking. The second ranking looks at what percent of the crashes have an injury when there is information on injury.

This analysis uses cells that have at least 100 crashes of known injury status and shrinks each cell’s % towards the average % using a prior of 100 crashes to lessen the effect of small numbers.

A one tailed binomial test is done vs. the average percentage and the Benjamini-Hochberg False Discovery Rate is used to correct for the multiple comparisons.

These results should be seen as a screen – they do not provide an estimate of the injury risk adjusted for exposure and they do not consider the spatial correlation between adjacent cells.

## Resolution comparison

The same measures are recalculated for 250 m, 500 m and 1000 m grids and for address blocks. All three grids share the same origin and 1000 = 2 × 500 = 4 × 250, so cells nest exactly. Agreement between priority maps is the share of land area flagged at both resolutions, with each resolution flagging the same area (the top 10% of 500 m cells).

## Interpretation Limits

Counts are not adjusted for traffic volume or population. Camera locations, reporting behavior, and the March 2021 change in the ticketing threshold all affect what is recorded.

Within-cell monthly deviations reduce the influence of stable differences between locations but do not control for changing traffic exposure, seasonal patterns, enforcement changes, or other time-varying factors.

Correlation analyses use available observations and may be affected by spatial and temporal dependence. Consequently, conventional statistical significance values should be interpreted cautiously.

Injury proportions measure the share of reported crashes involving injuries among crashes with known injury status. They are not population-adjusted or traffic-exposure-adjusted injury risk estimates.

The severity hotspot analysis uses a minimum sample threshold, shrinkage, and false discovery rate correction to identify locations with elevated observed injury proportions. These locations should be considered candidates for further investigation rather than definitive intervention sites.

Priority scores depend on the selected weighting scheme, geographic resolution, and observed source coverage. Sensitivity comparisons help characterize this uncertainty but do not establish a uniquely correct ranking.

All results describe associations rather than causal relationships.

# Integrated dataset dictionary

One row per spatial key and calendar month; all four integrated CSVs are full outer joins of independently aggregated sources.

| Field | Meaning |
|---|---|
| grid_x, grid_y | Integer approximate grid indices; grid output only; see integration.md for origin and scale |
| street_name | Normalized directional street name, common suffix removed; block output only |
| street_block | House number rounded down to nearest 100; block output only |
| month | YYYY-MM, 2019–2023 |
| crashes | Number of retained crash records |
| known_injury_status | Crashes with valid nonnegative integer INJURIES_TOTAL |
| injury_crashes | Known-status crashes with INJURIES_TOTAL > 0 |
| injury_share | injury_crashes / known_injury_status; blank if denominator zero |
| camera_records | Retained camera observation rows |
| violations | Sum of VIOLATIONS across retained camera rows |
| road_requests | Count of retained eligible 311 requests |
| crash_observed, camera_observed, request_observed | 1 if corresponding source has a retained record at this key, otherwise 0 |

Blank counts mean no retained source observation; blank injury measures can also mean unknown injury status. Counts are not exposure-adjusted rates.

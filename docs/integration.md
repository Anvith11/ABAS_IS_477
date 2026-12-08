# Integration and post-integration quality

The frozen November 15 inputs are verified using SHA-256 and cleaned by `script/data_cleaning.py`. Integration reads `cleaned_data/` without modifying those files. The study covers January 2019–December 2023. Each source is aggregated separately, then joined by the union of spatial and monthly keys to prevent many-to-many multiplication.

## Geographic methods

The address comparison uses direction, normalized street name (common suffixes removed), and the house number rounded down to a multiple of 100. Suffix removal can conflate distinct streets; address blocks are not verified road segments. The primary candidate uses 500 m approximate grid cells, with origin longitude -88, latitude 41.6, and longitude scaling by cos(41.85 degrees). Coordinates must lie within latitude 41.6–42.1 and longitude -88–-87.4; this rectangle is not a city boundary. Grid indices are floors of scaled distances divided by cell size. Grid boundaries can separate nearby events or combine different streets.

## Filtering and measures

Dates outside the study period are excluded. 311 records must belong to CDOT, not be flagged duplicate, and match the road-infrastructure type filter in the script. The nine retained categories are recorded in each quality JSON. Crash and request identifiers are deduplicated; camera records are deduplicated on camera ID, day, spatial key and violation count, with missing camera IDs retained if otherwise eligible. This is an analytical duplicate rule, not proof of identical source records. Camera counts are summed, not counted as individual rows. Injury share is injury crashes divided by crashes with known injury counts. Blank source values indicate no retained observation, not verified zero activity.

## Observed comparison

| Metric | Block-month | 500 m grid-month |
|---|---:|---:|
| Crashes retained | 537789 | 533496 |
| Camera records retained | 195872 | 195872 |
| Violations | 9761362 | 9761362 |
| Road requests retained | 563760 | 564225 |
| Union keys | 633950 | 127358 |
| All three sources | 1161 | 5056 |
| Camera keys | 6427 | 5847 |
| Complete / camera keys | 18.06% | 86.47% |

Sources: [block report](../reports/integration/integration_quality_block-month.json), [grid report](../reports/integration/integration_quality_grid-month.json). The grid offers more complete observations, but larger spatial units mechanically increase overlap. It is the selected primary grain, not proof of superior spatial accuracy. Grid location retention is 99.20% for eligible crashes, 100% for cameras and 99.50% for eligible requests. The reports reconcile input rows with exclusions and retained records. All four independent validation reports passed with no reported errors and all 60 months represented.

## Validation and interpretation

Run `python script/validate_integration.py` to check unique keys, dates, source flags, count reconciliation and injury denominators. Run `python script/sensitivity_analysis.py` for 250 m and 1000 m comparisons without overwriting the baseline. Compare analytical relationships as well as overlap across resolutions. Complete cases select locations with recorded activity in all sources and are not representative of all Chicago roads. Camera enforcement, reporting behavior and traffic exposure differ by location. No population denominator is available at this grain; counts are not risk rates, and associations do not establish causation.

## Geographic sensitivity results

| Grid size | Union keys | All-three keys | Complete / camera keys |
|---|---:|---:|---:|
| 250 m | 351240 | 2797 | 44.08% |
| 500 m | 127358 | 5056 | 86.47% |
| 1000 m | 37357 | 4725 | 99.79% |

All grid sizes retained 533496 crashes, 195872 camera records, 9761362 violations and 564225 requests. The 500 m grid maximizes complete keys among tested sizes while avoiding the coarser 1000 m cells. This is a coverage comparison, not proof of geographic accuracy or robust statistical associations. See [sensitivity results](../reports/sensitivity/grid_sensitivity.csv) and [validation reports](../reports/validation/).

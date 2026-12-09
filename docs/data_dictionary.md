# Project Data Dictionary

## Overview

This project uses three original City of Chicago datasets and four derived integrated datasets.

The original datasets are frozen snapshots acquired on November 15, 2026. The integrated datasets contain observations from January 2019 through December 2023.

| Dataset | Records | Columns | Unit of Observation |
|---|---:|---:|---|
| Traffic Crashes | 1,113,658 | 49 | Reported traffic crash |
| Speed Camera Violations | 504,853 | 9 | Camera-date violation observation |
| 311 Service Requests | 1,683,568 | 39 | Service request |
| Primary 500-meter integration | 127,358 | 13 | Geographic grid cell and calendar month |

Source field names are preserved as they appear in the original CSV files.

## 1. Traffic Crashes – Crashes

- File: [traffic_crashes.csv](../data/traffic_crashes.csv)
- Publisher: City of Chicago
- Source: https://data.cityofchicago.org/d/85ca-t3if
- Record identifier: `CRASH_RECORD_ID`

| Field | Description |
|---|---|
| CRASH_RECORD_ID | Identifier associated with an individual crash record |
| CRASH_DATE_EST_I | Indicator that the crash date or time was estimated |
| CRASH_DATE | Reported crash date and time |
| POSTED_SPEED_LIMIT | Posted roadway speed limit in miles per hour |
| TRAFFIC_CONTROL_DEVICE | Traffic control device present at the crash location |
| DEVICE_CONDITION | Reported condition of the traffic control device |
| WEATHER_CONDITION | Reported weather conditions |
| LIGHTING_CONDITION | Reported lighting conditions |
| FIRST_CRASH_TYPE | Classification of the initial crash event |
| TRAFFICWAY_TYPE | Classification of the roadway configuration |
| LANE_CNT | Reported number of traffic lanes |
| ALIGNMENT | Roadway alignment |
| ROADWAY_SURFACE_COND | Reported roadway surface condition |
| ROAD_DEFECT | Reported roadway defect classification |
| REPORT_TYPE | Classification of the crash report |
| CRASH_TYPE | General crash classification |
| INTERSECTION_RELATED_I | Indicator of an intersection-related crash |
| NOT_RIGHT_OF_WAY_I | Indicator that the crash occurred outside the public right-of-way |
| HIT_AND_RUN_I | Hit-and-run indicator |
| DAMAGE | Reported property damage category |
| DATE_POLICE_NOTIFIED | Date and time police were notified |
| PRIM_CONTRIBUTORY_CAUSE | Reported primary contributing cause |
| SEC_CONTRIBUTORY_CAUSE | Reported secondary contributing cause |
| STREET_NO | Street address number |
| STREET_DIRECTION | Directional street prefix |
| STREET_NAME | Street name |
| BEAT_OF_OCCURRENCE | Police beat associated with the crash |
| PHOTOS_TAKEN_I | Indicator that photographs were taken |
| STATEMENTS_TAKEN_I | Indicator that statements were collected |
| DOORING_I | Indicator of a dooring-related crash |
| WORK_ZONE_I | Work zone indicator |
| WORK_ZONE_TYPE | Classification of the work zone |
| WORKERS_PRESENT_I | Indicator of workers being present |
| NUM_UNITS | Number of units involved in the crash |
| CRASH_MONTH | Calendar month of the crash |
| MOST_SEVERE_INJURY | Most severe reported injury classification |
| INJURIES_TOTAL | Total reported injuries |
| INJURIES_FATAL | Number of fatal injuries |
| INJURIES_INCAPACITATING | Number of incapacitating injuries |
| INJURIES_NON_INCAPACITATING | Number of non-incapacitating injuries |
| INJURIES_REPORTED_NOT_EVIDENT | Number of reported injuries without evident physical injury |
| INJURIES_NO_INDICATION | Number of persons with no indication of injury |
| INJURIES_UNKNOWN | Number of persons with unknown injury status |
| CRASH_HOUR | Hour of the crash |
| CRASH_DAY_OF_WEEK | Encoded day of the week |
| IDOT_CONTROL_NO | Illinois Department of Transportation control number |
| LATITUDE | Geographic latitude |
| LONGITUDE | Geographic longitude |
| LOCATION | Combined geographic location representation |

### Fields Used in Integration

- `CRASH_RECORD_ID`: record identification and duplicate checks.
- `CRASH_DATE`: temporal filtering and monthly aggregation.
- `STREET_NO`, `STREET_DIRECTION`, `STREET_NAME`: address-block integration.
- `LATITUDE`, `LONGITUDE`: geographic grid integration.
- `INJURIES_TOTAL`: injury-status classification and injury proportions.

Missing injury counts are preserved as unknown rather than interpreted as zero injuries.

## 2. Speed Camera Violations

- File: [speed_camera_violations.csv](../data/speed_camera_violations.csv)
- Publisher: City of Chicago
- Source: https://data.cityofchicago.org/d/hhkd-xvj4
- Candidate observation key: `CAMERA ID` and `VIOLATION DATE`

| Field | Description |
|---|---|
| ADDRESS | Street address associated with the camera |
| CAMERA ID | Camera identifier |
| VIOLATION DATE | Date associated with the recorded violations |
| VIOLATIONS | Number of recorded violations |
| X COORDINATE | Source projected horizontal coordinate |
| Y COORDINATE | Source projected vertical coordinate |
| LATITUDE | Geographic latitude |
| LONGITUDE | Geographic longitude |
| LOCATION | Combined geographic location representation |

### Fields Used in Integration

- `CAMERA ID`: camera identification and duplicate inspection.
- `VIOLATION DATE`: temporal filtering and monthly aggregation.
- `ADDRESS`: address-block integration.
- `LATITUDE`, `LONGITUDE`: geographic grid integration.
- `VIOLATIONS`: summed violation counts.

A single row may represent multiple violations. Therefore, the number of violations is calculated by summing `VIOLATIONS`, not counting rows.

Missing camera observations do not establish an absence of speeding activity.

## 3. 311 Service Requests

- File: [service_requests.csv](../data/service_requests.csv)
- Publisher: City of Chicago
- Source: https://data.cityofchicago.org/d/v6vf-nfxy
- Record identifier: `SR_NUMBER`

The original project snapshot was manually filtered to requests assigned to the Chicago Department of Transportation.

| Field | Description |
|---|---|
| SR_NUMBER | Service request identifier |
| SR_TYPE | Service request category |
| SR_SHORT_CODE | Abbreviated service request type code |
| CREATED_DEPARTMENT | Department associated with request creation |
| OWNER_DEPARTMENT | Department responsible for the request |
| STATUS | Current request status |
| ORIGIN | Request submission origin or channel |
| CREATED_DATE | Request creation date and time |
| LAST_MODIFIED_DATE | Most recent modification date and time |
| CLOSED_DATE | Request closure date and time |
| STREET_ADDRESS | Complete street address |
| CITY | City associated with the address |
| STATE | State associated with the address |
| ZIP_CODE | Postal ZIP code |
| STREET_NUMBER | Street address number |
| STREET_DIRECTION | Directional street prefix |
| STREET_NAME | Street name |
| STREET_TYPE | Street suffix or classification |
| DUPLICATE | Indicator that the request is a duplicate |
| LEGACY_RECORD | Indicator of a legacy system record |
| LEGACY_SR_NUMBER | Service request identifier from a legacy system |
| PARENT_SR_NUMBER | Identifier of an associated parent request |
| COMMUNITY_AREA | Chicago community area identifier |
| WARD | Chicago ward identifier |
| ELECTRICAL_DISTRICT | Electrical service district |
| ELECTRICITY_GRID | Source electrical grid designation |
| POLICE_SECTOR | Police sector identifier |
| POLICE_DISTRICT | Police district identifier |
| POLICE_BEAT | Police beat identifier |
| PRECINCT | Precinct identifier |
| SANITATION_DIVISION_DAYS | Source sanitation scheduling information |
| CREATED_HOUR | Hour of request creation |
| CREATED_DAY_OF_WEEK | Encoded day of request creation |
| CREATED_MONTH | Month of request creation |
| X_COORDINATE | Source projected horizontal coordinate |
| Y_COORDINATE | Source projected vertical coordinate |
| LATITUDE | Geographic latitude |
| LONGITUDE | Geographic longitude |
| LOCATION | Combined geographic location representation |

### Fields Used in Integration

- `SR_NUMBER`: record identification and duplicate checks.
- `SR_TYPE`: filtering to relevant infrastructure request categories.
- `OWNER_DEPARTMENT`: confirmation of CDOT ownership.
- `DUPLICATE`: exclusion of requests flagged as duplicates.
- `CREATED_DATE`: temporal filtering and monthly aggregation.
- `STREET_NUMBER`, `STREET_DIRECTION`, `STREET_NAME`: address-block integration.
- `LATITUDE`, `LONGITUDE`: geographic grid integration.

Service requests represent reported concerns rather than independent confirmation of infrastructure defects.

## 4. Integrated Datasets

| File | Spatial Resolution | Integrated Rows |
|---|---|---:|
| [integrated_grid-month.csv](../data/integrated_grid-month.csv) | 500 meters | 127,358 |
| [integrated_grid-250m-month.csv](../data/integrated_grid-250m-month.csv) | 250 meters | 351,240 |
| [integrated_grid-1000m-month.csv](../data/integrated_grid-1000m-month.csv) | 1,000 meters | 37,357 |
| [integrated_block-month.csv](../data/integrated_block-month.csv) | Address block | 633,950 |

Each row represents one observed spatial key and calendar month. The integrated datasets are full outer joins of independently aggregated sources.

### Spatial and Temporal Fields

| Field | Type | Description |
|---|---|---|
| grid_x | Integer | Horizontal geographic grid index |
| grid_y | Integer | Vertical geographic grid index |
| street_name | String | Normalized directional street name with common suffix removed |
| street_block | Integer | Street number rounded down to the nearest 100 |
| month | String | Calendar month in YYYY-MM format |

The grid fields occur only in geographic grid datasets. The street fields occur only in the address-block dataset.

Grid indices depend on the selected resolution and fixed geographic origin. See [integration.md](integration.md) for the coordinate transformation.

### Integrated Measures

| Field | Type | Description |
|---|---|---|
| crashes | Integer | Number of retained reported crashes |
| known_injury_status | Integer | Crashes with valid nonnegative integer injury counts |
| injury_crashes | Integer | Crashes with INJURIES_TOTAL greater than zero |
| injury_share | Decimal | Injury crashes divided by crashes with known injury status |
| camera_records | Integer | Number of retained camera observation records |
| violations | Integer | Sum of recorded camera violations |
| road_requests | Integer | Number of retained eligible infrastructure requests |

### Source-Presence Indicators

| Field | Type | Description |
|---|---|---|
| crash_observed | Binary integer | 1 if crash observations are present; otherwise 0 |
| camera_observed | Binary integer | 1 if camera observations are present; otherwise 0 |
| request_observed | Binary integer | 1 if eligible request observations are present; otherwise 0 |

### Missing-Value Interpretation

Blank integrated counts indicate that no retained observation from the corresponding source was present for the spatial and temporal key.

A blank injury proportion may also indicate that no crashes with known injury status were available.

A missing camera observation must not be interpreted as zero speeding.

## 5. Derived Analytical Measures

The analysis scripts generate additional measures from the integrated datasets.

| Measure | Description |
|---|---|
| violations_per_camera_month | Total recorded violations divided by the number of camera-observed months |
| priority_score | Weighted percentile ranking of injury crashes, total crashes, and road requests |
| priority_rank | Rank based on the composite priority score |
| speed_data | Classification of recorded speeding coverage and relative violation activity |
| suggested_focus | Suggested area of further safety assessment |
| Pooled injury share | Total injury crashes divided by total crashes with known injury status |
| Adjusted injury share | Cell injury proportion shrunk toward the overall injury proportion |
| Spearman rho | Rank-based measure of association between two variables |

Detailed analytical definitions are available in [analysis.md](analysis.md).

## 6. Interpretation and Limitations

The datasets contain reported events and recorded enforcement observations rather than complete measurements of underlying traffic activity.

Counts are not adjusted for population, vehicle miles traveled, or traffic volume.

The field descriptions above summarize the project-relevant meanings of source variables. Official category definitions and source-specific coding conventions are available through the original City of Chicago dataset pages.

## Supporting Documentation

- [Acquisition and reproducibility](DATA_REPRODUCIBILITY.md)
- [Integration methodology](integration.md)
- [Analysis methodology](analysis.md)
- [Source completeness report](../reports/quality/completeness_report.csv)
- [Integration reports](../reports/integration/)
- [Validation reports](../reports/validation/)
- [Machine-readable metadata](../metadata.json)
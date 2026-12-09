# ABAS_IS_477
## IS 477 Group Semester Project

## **Title:** Speed, Streets, and Safety: Integrating Crash, Speed-Camera, and 311 Data to Prioritize Traffic Safety in Chicago (2019–2023)
## Team Contributions

| Contributor | Primary Contributions |
|---|---|
| Brady Johnson | Dataset acquisition, source research, data profiling, Git LFS storage, SHA-256 integrity verification, acquisition documentation, and project challenges. |
| Sophia Kostov | Data quality assessment, completeness and accuracy checks, data cleaning, post-cleaning validation, and documentation of identified quality issues. |
| Ariston Liu | Research direction, statistical analysis, geographic prioritization, analytical sensitivity comparisons, research visualizations, findings, future work, and references. |
| Anvith Mulpuri | Project workflow and timeline, spatial and temporal integration, geographic sensitivity analysis, post-integration quality assessment, integrated data dictionary, repository organization, automated workflow development, and reproducibility documentation. |

All contributors participated in project planning, methodological decisions, interpretation of results, and preparation of the final submission.
## **Summary:**

Traffic crashes are a major public safety concern in Chicago. From 2019 to 2023, the city recorded approximately 16,000 crashes involving injuries annually within our primary analytical dataset. Because the City has limited resources for infrastructure repairs, traffic calming, and enforcement, identifying locations that warrant further safety assessment is important. Our project investigates whether recorded speed-camera violations and resident-reported road infrastructure problems are associated with the frequency and severity of reported traffic crashes.

Our research question is: **Across Chicago from 2019 to 2023, how are speeding violations and resident-reported road problems related to how often crashes happen and how severe they are, and which areas should the City prioritize for traffic safety improvements?**

We used three datasets from the City of Chicago Data Portal: [Traffic Crashes – Crashes](data/traffic_crashes.csv), [Speed Camera Violations](data/speed_camera_violations.csv), and [311 Service Requests](data/service_requests.csv), filtered to the Department of Transportation. Because each dataset represents a different type of event, we cleaned and aggregated each source independently before integrating them by geographic location and calendar month. We evaluated address-block integration and geographic grids of approximately 250, 500, and 1,000 meters. The 500-meter grid was selected because it provided the largest number of observations containing all three sources among the tested grid resolutions while maintaining finer spatial detail than the 1,000-meter alternative.

The primary [integrated dataset](data/integrated_grid-month.csv) contains 127,358 observed grid-month combinations across 2,409 geographic cells and 60 calendar months. It includes 533,496 reported crashes, 9,761,362 recorded speeding violations, and 564,225 road infrastructure requests. Missing source observations were preserved rather than automatically replaced with zeros. This distinction is particularly important for speed-camera data, which contains observations in only 123 geographic cells. An area without recorded camera observations cannot be assumed to have no speeding activity.

Our analysis produced four principal findings:

1. Areas with more 311 road infrastructure requests generally recorded more crashes (Spearman ρ = 0.67). However, the association was substantially weaker when examining monthly deviations within the same geographic cells (ρ = 0.03). Shared differences in traffic exposure and other location characteristics may help explain this pattern.
2. Recorded violations per observed camera month showed little association with total crash frequency across camera-observed cells (ρ = −0.04). The relationship with injury proportions was weak and did not reach conventional statistical significance (ρ = 0.166, p = 0.067).
3. Geographic priorities depended on the outcome being measured. The composite priority ranking identified 22 of its top 25 cells within the defined downtown region, while the injury-severity analysis identified 157 cells with elevated injury proportions under the implemented statistical screening procedure, many on the South and West Sides.
4. Statistical relationships were sensitive to geographic resolution. The association between road infrastructure requests and crashes ranged from approximately 0.40 to 0.78 across the tested spatial definitions, while the association between recorded speeding violations and crashes changed direction.

Overall, the findings demonstrate the importance of considering both crash frequency and injury proportions when identifying locations for further safety assessment. Geographic sensitivity analysis also highlights how methodological decisions influence research conclusions. Because the datasets lack consistent traffic-exposure measures and are affected by reporting and enforcement coverage, our findings describe observed associations rather than causal relationships or definitive estimates of traffic safety risk.
  
## **Data profile:**
Our project uses three datasets from the City of Chicago Data Portal to investigate whether recorded speeding violations and resident-reported road infrastructure problems are associated with traffic crash frequency and severity. The datasets are Traffic Crashes – Crashes, Speed Camera Violations, and 311 Service Requests. We focus on records from 2019 through 2023 and use location and date as the common fields for comparison. Although the sources describe different activities, together they provide measures of reported crashes, automated speeding enforcement, and public reports of transportation infrastructure problems. The original files are stored in our GitHub repository and maintained as fixed project snapshots so other researchers can work with the same records.

Traffic Crashes – Crashes

Source: City of Chicago Data Portal

Repository: data/traffic_crashes.csv

Traffic Crashes is the foundation of our analysis because it documents individual reported crashes, including when they occurred, where they occurred, and how serious their outcomes were. Important fields include crash date and time, posted speed limit, roadway conditions, crash type, primary contributing cause, injuries, and geographic location. During data profiling, we noticed that its street address is already divided into components such as street number, direction, and name. That structure is useful for standardizing locations and comparing them with the other datasets. The crash date supports grouping observations by month, while injury-related fields help us evaluate severity instead of relying only on the total number of crashes. The main data-quality concern is that some records have missing or invalid coordinates, including possible locations reported as (0,0). These cannot be assigned reliably to a geographic area without correction or exclusion. Crash descriptions and contributing causes may also reflect the limitations of incident reporting, and minor incidents might not be reported at all. For that reason, we treat this dataset as a record of reported crashes, not a complete measure of every traffic incident. After standardizing dates and locations, we use it to calculate crash frequency and injury-related measures across common geographic areas and months.

Speed Camera Violations

Source: City of Chicago Data Portal

Repository: data/speed_camera_violations.csv

Speed Camera Violations measures violations recorded at Chicago's automated enforcement cameras. Its main fields include the camera identifier, location or address, violation date, and number of violations. Unlike the crash data, a row can represent multiple violations recorded at a camera on a date, so counting rows would underestimate the number of violations. We must sum the violation counts when aggregating the data by location and month. In our initial profile, we found that camera addresses are not separated into the same street components used by the crash dataset, although the available geographic information provides another way to match locations. This dataset gives us a measure of recorded speeding enforcement activity, which we can compare with crash counts and severity in nearby areas. However, an important limitation is the geographic coverage of the cameras. Cameras operate only at selected sites, and differences in camera placement or operation can affect the number of observed violations. A location with no recorded camera violations is therefore not necessarily a location with no speeding. The dataset also does not provide the speed of every driver on Chicago roads; it records violations detected by the enforcement system. We account for these differences when interpreting geographic patterns and avoid presenting violation counts as a citywide measure of all speeding activity.

311 Service Requests

Source: City of Chicago Data Portal

Repository: data/service_requests.csv

The 311 Service Requests dataset provides information about concerns reported to the City of Chicago, including request dates, request types, responsible departments, street addresses, and geographic information. The original source contained approximately 14 million requests across many unrelated service categories, from aviation noise complaints to waste and leaf removal. To keep the data relevant to our research, we manually filtered the City of Chicago portal to requests assigned to CDOT – Department of Transportation and exported that subset as a CSV. It includes transportation-related concerns such as potholes, road repairs, and sign repairs. We stored that original filtered file at data/service_requests.csv rather than requiring someone else to repeat a very large download. During profiling, we found that the dataset contains both a complete street address field and separate street number, direction, name, and type fields. However, missing address components and formatting differences required consideration when matching records across datasets. Dates and locations also required standardization before matching requests with crashes and camera observations. Some requests may have missing coordinates or be marked as duplicates; additionally, not every CDOT request necessarily represents a road defect relevant to traffic crashes. These issues motivate further checks and request-type filtering during cleaning. Just as importantly, 311 data reflects residents' willingness and ability to report problems, not an independent inspection of every street. Higher request totals may indicate infrastructure concerns, higher reporting activity, or both.

Data Integration and Characteristics

The datasets have different units of observation: a crash record describes an incident, a speed-camera record reports violations at a camera on a date, and a 311 record describes a service request. Joining their raw rows could multiply observations and overstate totals, so our approach is to clean and aggregate each source before integrating them by geography and month. Our project plan initially proposed community areas and population-adjusted rates per 10,000 residents. The later integration work explored address-based matching and geographic grids, with an approximately 500-meter grid by month used as the primary comparison unit. Without a reliable population or traffic-exposure measure for each grid, the resulting counts should not be interpreted as population-adjusted crash risk. The integration process also requires us to account for differences in date formats, missing locations, duplicate requests, and geographic coverage across the three datasets.

Data Reproducibility and Ethical Considerations

We retained the original CSV snapshots using Git Large File Storage because the datasets are too large for standard GitHub uploads. We also generated SHA-256 checksums, which allow another user to confirm that the downloaded files are identical to our saved inputs. Our integrity-checking script checks all three files, while the download script retrieves current Traffic Crashes and Speed Camera Violations data only. The reproducibility documentation explains the manually filtered 311 file and the steps for obtaining and verifying the project inputs. Updated online datasets may differ from the saved snapshots, so reproducing our original results requires the committed versions. All three sources are publicly distributed through the City of Chicago Data Portal, but public access does not eliminate ethical concerns. Street-level locations can be sensitive, and reporting or enforcement patterns may vary by neighborhood. We therefore emphasize aggregated comparisons and acknowledge that recorded violations, crashes, and resident requests are imperfect measures of underlying conditions. The findings can identify areas worth investigating, but they cannot establish that speeding or reported infrastructure problems caused specific crashes.

## Data quality:

We assessed the three original datasets across four quality dimensions: accuracy, completeness, timeliness, and consistency. Our [data quality assessment script](script/data_quality.py) examined 3,302,079 records and generated reports documenting potential issues affecting integration and analysis.

### Completeness

We calculated missing-value counts and percentages for every column, treating blank and whitespace-only values as missing. Detailed results are available in the [completeness report](reports/quality/completeness_report.csv).

| Dataset | Records | Columns |
|---|---:|---:|
| Traffic Crashes | 1,113,658 | 49 |
| Speed Camera Violations | 504,853 | 9 |
| 311 Service Requests | 1,683,568 | 39 |

Traffic Crashes contained complete crash identifiers, crash dates, and posted speed limits. However, latitude and longitude each had 8,740 missing values (0.78%), while 2,391 records (0.21%) lacked total injury counts. Specialized fields such as worker presence, work zone type, and lane count had substantially higher missingness, although some fields may not apply to every crash.

Speed Camera Violations was the most complete dataset. Only five records lacked camera identifiers, while all records contained addresses, violation dates, violation counts, and geographic coordinates.

All 311 records contained request identifiers, request types, and creation dates. Street addresses were missing in 4,370 records (0.26%), and latitude and longitude were each missing in 4,899 records (0.29%). City and state fields each had 68.96% missingness. Closure dates were missing in 45,829 records (2.72%), potentially reflecting requests that remained open.

### Accuracy

Our [accuracy assessment](reports/quality/accuracy_report.csv) examined geographic coordinate ranges, nonnegative integer counts, posted speed limits, and department classifications.

All nonmissing geographic coordinates passed basic latitude and longitude range checks. Posted speed limits and nonmissing injury counts also passed their numerical validity checks.

However, 38 speed-camera violation counts initially failed numerical validation because they contained thousands separators, such as `1,114`. These represented formatting issues rather than confirmed inaccuracies in the underlying counts.

All 1,683,568 service requests passed the CDOT department classification check, confirming that the manually filtered dataset contained the intended department records.

These checks establish basic validity but cannot independently verify the real-world accuracy of reported events or geographic coordinates.

### Timeliness

We examined date ranges, missing or unparseable dates, and dates occurring after the November 15, 2026 acquisition date. Results are documented in the [timeliness report](reports/quality/timeliness_report.csv).

| Dataset | Earliest Date | Latest Date |
|---|---|---|
| Traffic Crashes | March 3, 2013 | November 15, 2026 |
| Speed Camera Violations | July 1, 2014 | September 24, 2026 |
| 311 Service Requests | July 1, 2018 | November 15, 2026 |

All primary date fields were populated and parseable, with no dates occurring after acquisition. The datasets have different temporal coverage, and their overlapping date ranges do not necessarily establish continuous observation. We therefore restricted integration to the common study period of January 2019 through December 2023.

### Consistency

Our [consistency assessment](reports/quality/consistency_report.csv) examined record identifiers, address capitalization, and whitespace.

No missing or repeated primary identifiers were identified in the crash or 311 datasets. The camera dataset contained five missing identifiers and two repeated camera-date keys involving four records.

The [camera inspection script](script/inspect_camera_keys.py) and [inspection report](reports/cleaning/camera_key_issues.csv) showed that repeated keys had different violation counts. They could not confidently be classified as identical duplicates. Possible identifiers for missing camera values were identified through addresses but were not independently verified.

Inconsistent capitalization affected 10,324 camera records and 4,169 service requests. Unnecessary whitespace affected one crash record and 4,060 service requests.

These findings informed our [cleaning operations](script/data_cleaning.py). The [post-cleaning validation](reports/cleaning/post_cleaning_report.csv) confirmed that targeted formatting problems were resolved while preserving all 3,302,079 original records.

### Post-Integration Quality Assessment

We evaluated all four integrated datasets using a separate [integration validation script](script/validate_integration.py).

**Accuracy:** Retained record counts and aggregated measures were reconciled against integration reports. The primary 500-meter dataset contains 533,496 crashes, 195,872 camera observation records representing 9,761,362 violations, and 564,225 road infrastructure requests. Injury proportions were validated using crashes with known injury status as the denominator. These checks establish computational consistency but do not independently verify source coordinate accuracy.

**Completeness:** The primary dataset contains 127,358 unique grid-month observations, including 5,056 containing all three sources. Approximately 86.47% of camera-observed grid-months also contain crash and infrastructure request observations. Missing source observations were preserved instead of automatically assigning zeros.

**Timeliness:** All four integrated datasets contain observations from all 60 calendar months between January 2019 and December 2023. Records outside the study period were excluded.

**Consistency:** Independent source aggregation followed by a full outer join prevented many-to-many record multiplication. Validation confirmed unique integration keys, consistent source-presence indicators, reconciled totals, and valid injury proportions. All four integrated datasets passed the implemented checks without reported errors.

We also evaluated address-block integration and geographic grids of 250, 500, and 1,000 meters. The selected 500-meter grid produced the largest number of observations containing all three sources among the tested grid resolutions while retaining finer spatial detail than the 1,000-meter alternative.

Additional evidence is available in our [integration methodology](docs/integration.md), [integration reports](reports/integration/), [validation reports](reports/validation/), and [geographic sensitivity results](reports/sensitivity/grid_sensitivity.csv).

## Data cleaning:

Following our pre-integration data quality assessment, we implemented several data cleaning operations to improve the consistency and usability of our three datasets. Our cleaning process focused on addressing the specific issues identified during the quality assessment while preserving as much original information as possible. We performed all cleaning operations programmatically using Python to ensure that our methods were transparent and reproducible.

Our [data cleaning script](script/data_cleaning.py) reads the original datasets from the `data/` directory and generates cleaned versions in a separate `cleaned_data/` directory. This approach preserves the original datasets and their SHA-256 checksums while allowing the cleaned datasets to be regenerated independently.

### Standardization of Capitalization

The consistency assessment identified differences in capitalization across street address fields. These differences could interfere with comparisons and integration because addresses representing the same location might be treated as different strings.

To address this issue, we converted the relevant address fields to uppercase across all three datasets. These fields included `STREET_NAME` in the Traffic Crashes dataset, `ADDRESS` in the Speed Camera Violations dataset, and `STREET_ADDRESS` in the 311 Service Requests dataset.

This operation corrected 10,324 records in the Speed Camera Violations dataset and 4,169 records in the 311 Service Requests dataset, resulting in 14,493 capitalization corrections. The Traffic Crashes dataset did not require capitalization corrections.

### Removal of Unnecessary Whitespace

The consistency assessment also identified unnecessary whitespace within address fields. Leading spaces, trailing spaces, and repeated spaces between words can prevent otherwise equivalent addresses from matching correctly.

We standardized whitespace by removing unnecessary spaces and ensuring that words were separated by a single space. This operation corrected one record in the Traffic Crashes dataset and 4,060 records in the 311 Service Requests dataset, resulting in 4,061 whitespace corrections.

These two address standardization operations improved syntactic consistency and prepared the datasets for integration. However, they did not resolve every possible difference in address representation, such as street abbreviations or alternate descriptions of the same location.

### Numerical Formatting

During the accuracy assessment, we identified 38 values in the `VIOLATIONS` column of the Speed Camera Violations dataset that failed our numerical validity check.

Further investigation revealed that these values contained commas as thousands separators. For example, a value recorded as `1,114` could not be directly interpreted as a number by our initial Python validation method.

We used a regular expression to identify properly formatted thousands separators and removed the commas from those values. This converted values such as `1,114` to `1114` without changing their numerical meaning.

All 38 formatting issues were successfully corrected. This operation improved the usability of the violation counts for numerical calculations and aggregation.

### Handling Missing Values and Repeated Records

We evaluated missing values based on their context rather than automatically removing records containing incomplete information.

For example, the Traffic Crashes dataset contained 2,391 missing total injury counts. We preserved these missing values because replacing them with zero would incorrectly imply that no injuries occurred. Similarly, the 311 Service Requests dataset contained 45,829 missing closure dates, which may represent requests that had not yet been closed.

Records with missing geographic coordinates or street addresses were also preserved. Although these records may not be suitable for certain geographic joins, they could remain useful for other analyses.

We conducted an additional investigation of missing camera identifiers and repeated camera-date combinations using our [camera key inspection script](script/inspect_camera_keys.py). The [investigation results](reports/cleaning/camera_key_issues.csv) identified five missing camera identifiers and two repeated camera-date keys involving four records.

Although possible camera identifiers were identified through matching addresses, we did not assign them because the matches could not be independently confirmed. The repeated camera-date records were also retained because their violation counts differed, meaning they could not confidently be classified as identical duplicates.

These decisions minimized unnecessary information loss and avoided introducing unsupported assumptions into the datasets.

### Cleaning Results and Validation

After completing the cleaning operations, we used a separate [validation script](script/validate_cleaning.py) to verify that the identified formatting issues had been resolved and that the original record counts were preserved.

| Cleaning Operation | Traffic Crashes | Speed Camera Violations | 311 Service Requests |
|---|---:|---:|---:|
| Capitalization corrections | 0 | 10,324 | 4,169 |
| Whitespace corrections | 1 | 0 | 4,060 |
| Numerical formatting corrections | 0 | 38 | 0 |
| Records removed | 0 | 0 | 0 |
| Records retained | 1,113,658 | 504,853 | 1,683,568 |

The complete results are available in our [cleaning report](reports/cleaning/cleaning_report.csv) and [post-cleaning validation report](reports/cleaning/post_cleaning_report.csv).

All three datasets passed the validation checks, with zero remaining targeted capitalization issues, whitespace issues, or invalid violation count formatting. Across the three datasets, all 3,302,079 original records were retained.

The cleaning process improved the consistency and usability of our datasets while maintaining their original information. By preserving uncertain values and documenting unresolved issues, we avoided introducing potentially inaccurate information. The cleaned datasets serve as inputs for subsequent data integration, where geographic compatibility and differences in temporal coverage must also be considered.

## **Findings:**

Statistical analysis was performed using [analysis.py](script/analysis.py) and [resolution_comparison.py](script/resolution_comparison.py). Research visualizations were generated using [visualization.py](script/visualization.py). All numerical outputs are available in [results/tables/](results/tables/), and figures are available in [results/figures/](results/figures/). Missing speed-camera observations were not treated as zero speeding.

![Priority and severity maps](results/figures/fig1_priority_and_severity_maps.png)

**Figure 1.** Map A presents a composite ranking based on crash counts, injury crashes, and road infrastructure requests. Map B presents injury proportions among eligible cells with at least 100 crashes of known injury status. Outlined squares identify the top 25 locations in each ranking.

### 311 Road Reports and Crashes

Geographic cells with more road infrastructure requests generally recorded more crashes (Spearman ρ = 0.67) and injury crashes (ρ = 0.61) across the study period ([correlations.csv](results/tables/correlations.csv), [Figure 4](results/figures/fig4_relationships.png)). However, the association between road requests and crashes was much weaker when examining monthly deviations within the same cells (ρ = 0.03). Shared differences in traffic exposure and other geographic characteristics may help explain the stronger association between cell totals. Injury proportions ranged from approximately 14.3% to 15.6% across road-request quartiles ([severity_by_quartile.csv](results/tables/severity_by_quartile.csv)).

### Speeding Violations and Crashes

Across 123 cells with recorded camera observations, violations per observed camera month showed little association with total crashes (ρ = −0.04). The highest speeding quartile had a pooled injury share of 16.4%, compared with 13.8% in the lowest quartile. The cell-level correlation between violations per observed camera month and injury share was weak (ρ = 0.166, p = 0.067), and did not reach conventional statistical significance. This correlation does not directly test the difference between quartiles.

Camera-observed cells had higher median crash counts than other cells (288 compared with 163), potentially reflecting differences in camera placement and traffic exposure ([camera_vs_noncamera_cells.csv](results/tables/camera_vs_noncamera_cells.csv)).

### Trends Over Time

Recorded crashes declined from 116,852 in 2019 to 91,512 in 2020, coinciding with the COVID-19 pandemic. The injury share increased from 13.9% to 15.4% and remained near 15% through 2023 ([yearly_trends.csv](results/tables/yearly_trends.csv), [Figure 3](results/figures/fig3_monthly_trends.png)). Recorded speeding violations increased substantially following Chicago's March 2021 enforcement threshold change, limiting direct comparisons across that policy transition.

### Areas to Prioritize

The composite ranking identified 22 of its top 25 cells within the analysis's defined downtown region ([priority_cells_top25.csv](results/tables/priority_cells_top25.csv)). The severity screening identified 157 cells with elevated injury proportions after false discovery rate correction, many on the South and West Sides. Only three of the top 25 severity hotspots had recorded camera observations ([severity_hotspots_top25.csv](results/tables/severity_hotspots_top25.csv)).

The rankings identify candidates for infrastructure inspection and further traffic safety assessment, including evaluation of potential speed-management interventions. They should not be interpreted as definitive funding or camera placement decisions.

### Geographic Sensitivity

The cell-total correlation between road requests and crashes ranged from 0.40 for address blocks to 0.78 for 1,000-meter grids. The association between recorded speeding and crashes changed direction across resolutions ([resolution_comparison.csv](results/tables/resolution_comparison.csv), [Figure 5](results/figures/fig5_resolution_comparison.png)). Priority areas showed partial geographic agreement ([resolution_priority_agreement.csv](results/tables/resolution_priority_agreement.csv)), demonstrating that individual rankings remain sensitive to spatial resolution.

Overall, the findings describe associations among recorded events rather than causal relationships or exposure-adjusted traffic safety risks.

## **Future work:**
Our biggest lesson was that the way we combined the datasets affected our results. Using the same data, the relationship between road reports and crashes ranged from 0.40 to 0.78 depending only on the size of the location units. The relationship between speeding and crashes even changed direction. If we had tested only one grid size, we could have reported a misleading result. Testing several grid sizes helped us decide which findings we could trust.

We also learned how important it is to handle missing data carefully. It would have been easy to fill blank values with zeros, especially for speed cameras. However, cameras only cover about 5% of our grid cells, so filling blanks with zeros would have treated most of the city as having no speeding. Leaving those values blank made our results more accurate and showed that most high-injury areas do not have speed cameras.

Another lesson was that crash counts mostly show where traffic is heaviest. Our first ranking was almost entirely downtown. When we also looked at the share of crashes that caused injuries, the focus moved to the South and West Sides. This showed us that using only crash counts could lead the City to overlook neighborhoods where crashes are more dangerous.

Finally, our project plan changed several times. We removed the congestion dataset, planned to use population by community area, and later switched to grid cells. Recording these changes in our [project plan](ProjectPlan.md), [status report](StatusReport.md), and [integration notes](docs/integration.md) helped us explain our final decisions.

1. **Adjust for traffic and population.** Our biggest limitation is that we could not adjust for traffic volume or population in each grid cell. Future work could add traffic count data and census population data so that crash rates can be compared fairly between busy and quiet areas.
2. **Use community areas.** Matching each grid cell to one of Chicago's 77 community areas would make our results easier for the City to use. It would also let us calculate rates per 10,000 residents as we originally planned.
3. **Measure severity in more detail.** We only measured whether a crash caused any injury. Future work could separate fatal and serious injuries and look at crashes involving pedestrians and cyclists.
4. **Study the effect of speed cameras.** The March 2021 ticketing change could be used to compare areas with and without cameras before and after the change. This could help show whether speed cameras reduce serious crashes.
5. **Improve the 311 data.** 311 reports depend on whether residents choose to report problems. Future work could analyze each request type separately and compare 311 reports with the City's road inspection records.
6. **Use stronger statistical models.** Regression models designed for count data could account for differences between locations and months better than correlations.
7. **Match events to streets.** Grid cells can split streets or combine different streets. Matching crashes, cameras, and reports to specific road segments could give more precise results.
8. **Update the analysis.** Our workflow uses fixed data snapshots so it can be reproduced. A future version could download new data each year to see whether the priority areas change.


## **Challenges:**
One of our biggest challenges was acquiring and storing very large datasets. The original 311 Service Requests source contained approximately 14 million rows, many unrelated to transportation safety. We manually filtered it on the Chicago Data Portal to include requests assigned to CDOT – Department of Transportation, such as pothole and road repair reports. Even after filtering, the file was substantial. Traffic Crashes and Speed Camera Violations were also large enough to complicate uploading and sharing. We solved the repository storage problem by using Git Large File Storage (LFS), which lets our team keep the original CSV files under version control without relying on ordinary Git uploads for files over its size limits.

A related challenge was making data acquisition reproducible without asking the professor to repeat an unnecessarily long download. We developed a Python script to retrieve the Chicago datasets automatically. The crash and speed-camera downloads worked, but retrieving CDOT-filtered 311 requests in batches was slow and produced server errors. We tried improving the process with smaller requests and resumable downloads, but the full acquisition still took too long. After discussing the issue with our professor, we removed 311 from the automated script and documented the manual filtering procedure and the file's location at data/service_requests.csv. The acquisition script now handles only the other two datasets. To preserve exact reproducibility, we also recorded SHA-256 checksums and created a verification script that confirms all three original files match the project snapshots. New live downloads are kept separate because Chicago's source data changes over time.

Integrating the datasets introduced a different set of problems. Each source records a different kind of event and stores addresses or coordinates differently. Crash addresses have separate street components, while camera and 311 addresses require additional standardization. Missing coordinates, possible (0,0) locations, duplicates, and inconsistent dates also complicate matching. Our initial plan was to combine records by community area and month, but subsequent work explored address blocks and geographic grid cells. Aggregating each dataset before joining helps prevent duplicate rows from inflating counts, although geographic grouping still affects how patterns appear.

Finally, we had to consider bias and limits on interpretation. Speed cameras cover only certain roads, residents do not report every infrastructure problem, and some crashes may go unreported. As a result, high counts can reflect monitoring and reporting patterns as well as actual safety concerns. Because we lack consistent population or traffic-exposure measures at the chosen grid level, we cannot treat the final counts as comparable risk rates or claim causation. These challenges reinforced the importance of documenting our decisions and qualifying our findings.

## **Reproducing:**

The project uses frozen City of Chicago dataset snapshots stored through Git Large File Storage (Git LFS). Current online exports are not required to reproduce the original findings.

### Software Requirements

- Git
- Git LFS
- Python 3.10 or newer
- Python packages specified in [requirements.txt](requirements.txt)

### Reproduction Instructions

1. Clone the repository and check out the final project release:

   ```bash
   git clone https://github.com/Anvith11/ABAS_IS_477.git
   cd ABAS_IS_477
   git checkout final-project
   git lfs install
   git lfs pull
   ```

2. Install the required Python packages:

   ```bash
   python -m pip install -r requirements.txt
   ```

3. Verify the integrity of the original datasets:

   ```bash
   python script/check_integrity.py --verify
   ```

4. Execute the complete workflow, including geographic sensitivity analysis:

   ```bash
   python script/run_all.py --sensitivity
   ```

The automated workflow performs integrity verification, data quality assessment, cleaning, cleaning validation, integration, post-integration validation, geographic sensitivity analysis, statistical analysis, cross-resolution comparison, and visualization.

### Generated Outputs

- [Integrated datasets](data/)
- [Quality and validation reports](reports/)
- [Statistical result tables](results/tables/)
- [Research visualizations](results/figures/)

The original datasets are preserved, while intermediate cleaned files are generated locally.

Additional details are available in our [acquisition and reproducibility documentation](docs/DATA_REPRODUCIBILITY.md), [workflow documentation](docs/workflow.md), [integration methodology](docs/integration.md), and [analysis methodology](docs/analysis.md).

## **References:** 
**Datasets**
- City of Chicago. (2026). *Traffic Crashes – Crashes* [Data set]. Chicago Data Portal. https://data.cityofchicago.org/d/85ca-t3if (snapshot accessed November 15, 2026)
- City of Chicago. (2026). *Speed Camera Violations* [Data set]. Chicago Data Portal. https://data.cityofchicago.org/d/hhkd-xvj4 (snapshot accessed November 15, 2026)
- City of Chicago. (2026). *311 Service Requests* [Data set; filtered to CDOT – Department of Transportation]. Chicago Data Portal. https://data.cityofchicago.org/d/v6vf-nfxy (snapshot accessed November 15, 2026)
- Chicago Department of Transportation. (n.d.). *Children's Safety Zone Program & Automated Speed Enforcement*. City of Chicago. https://www.chicago.gov/city/en/depts/cdot/supp_info/children_s_safetyzoneporgramautomaticspeedenforcement.html


**Software**
- Python Software Foundation. *Python* (Version 3.10+) [Computer software]. https://www.python.org/
- McKinney, W. (2010). Data structures for statistical computing in Python. *Proceedings of the 9th Python in Science Conference*, 56–61. https://doi.org/10.25080/Majora-92bf1922-00a
- Harris, C. R., et al. (2020). Array programming with NumPy. *Nature, 585*, 357–362. https://doi.org/10.1038/s41586-020-2649-2
- Virtanen, P., et al. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods, 17*, 261–272. https://doi.org/10.1038/s41592-019-0686-2
- Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering, 9*(3), 90–95. https://doi.org/10.1109/MCSE.2007.55
- Reitz, K., et al. *Requests* (Version 2.32.3) [Computer software]. https://requests.readthedocs.io/
- GitHub. *Git Large File Storage* [Computer software]. https://git-lfs.com/


## Repository navigation

- [Documentation index](docs/README.md)
- [Generated reports](reports/)
- [Pipeline scripts](script/)
- [Data](data/)
- [Analysis results](results/tables/)
- [Research visualizations](results/figures/)
- [Dataset metadata](metadata.json)
- [Data licensing and ethical use](docs/data_licensing.md)
- [Software license](LICENSE)

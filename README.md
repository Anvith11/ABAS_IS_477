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
Traffic crashes are a major safety problem in Chicago. From 2019 to 2023, the city recorded about 16,000 crashes with injuries each year. The City has limited money for safety projects like speed cameras, traffic calming, and road repairs, so it needs to know where to focus. Our project looks at whether two kinds of data the City already collects, speed camera violations and 311 reports of road problems, can help explain where crashes happen and how serious they are.

Our research question is: **Across Chicago from 2019 to 2023, how are speeding violations and resident-reported road problems related to how often crashes happen and how severe they are, and which areas should the City prioritize for traffic safety improvements?**

We used three datasets from the City of Chicago Data Portal: [Traffic Crashes – Crashes](data/traffic_crashes.csv), [Speed Camera Violations](data/speed_camera_violations.csv), and [311 Service Requests](data/service_requests.csv) filtered to the Department of Transportation. Each dataset records a different kind of event, so we cleaned and summarized each one separately before combining them. We matched the datasets by location and month. To define location, we tested address blocks and grid cells of 250, 500, and 1000 meters. We chose the 500-meter grid because it had the best balance between detail and overlap across the three datasets.

The final [integrated dataset](data/integrated_grid-month.csv) covers 2,409 grid cells over 60 months. It includes 533,496 crashes, 9,761,362 speed camera violations, and 564,225 road problem reports. When a dataset had no record for a cell and month, we left the value blank instead of entering zero. This was especially important for speed cameras, which only exist in 123 of the 2,409 cells. A cell without a camera has unknown speeding, not zero speeding.

We found four main results:

1. Areas with more 311 road reports also have more crashes (Spearman ρ = 0.67). However, this is mostly because both happen more in busy areas. When we looked at the same cell from month to month, the relationship almost disappeared (ρ = 0.03). Road reports also did not predict whether crashes caused injuries.
2. Speeding violations were not related to the number of crashes near cameras (ρ = −0.04). Cells with the most violations had a slightly higher share of injury crashes (16.4% compared with 13.8%), but this difference was not statistically significant.
3. The areas we would prioritize depend on what we measure. Ranking by crash counts mostly points to downtown, where traffic is heaviest (22 of the top 25 cells). Ranking by the share of crashes that cause injuries points to 157 cells with significantly higher injury rates, mostly on the South and West Sides. Most of these areas have no speed cameras.
4. Our results depend on how we define location. The relationship between road reports and crashes ranged from 0.40 to 0.78 depending on the grid size, and the relationship between speeding and crashes changed direction.

Overall, crash counts mainly show where traffic is heavy, while injury rates show where crashes are most dangerous. We recommend the City use both. Our results show associations, not causes, and they are not adjusted for traffic volume or population.
  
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

The 311 Service Requests dataset provides information about concerns reported to the City of Chicago, including request dates, request types, responsible departments, street addresses, and geographic information. The original source contained approximately 14 million requests across many unrelated service categories, from aviation noise complaints to waste and leaf removal. To keep the data relevant to our research, we manually filtered the City of Chicago portal to requests assigned to CDOT – Department of Transportation and exported that subset as a CSV. It includes transportation-related concerns such as potholes, road repairs, and sign repairs. We stored that original filtered file at data/service_requests.csv rather than requiring someone else to repeat a very large download. During profiling, we found that street address information was available but was not separated into consistent number, direction, and street-name fields. Dates and locations also required standardization before matching requests with crashes and camera observations. Some requests may have missing coordinates or be marked as duplicates; additionally, not every CDOT request necessarily represents a road defect relevant to traffic crashes. These issues motivate further checks and request-type filtering during cleaning. Just as importantly, 311 data reflects residents' willingness and ability to report problems, not an independent inspection of every street. Higher request totals may indicate infrastructure concerns, higher reporting activity, or both.

Data Integration and Characteristics

The datasets have different units of observation: a crash record describes an incident, a speed-camera record reports violations at a camera on a date, and a 311 record describes a service request. Joining their raw rows could multiply observations and overstate totals, so our approach is to clean and aggregate each source before integrating them by geography and month. Our project plan initially proposed community areas and population-adjusted rates per 10,000 residents. The later integration work explored address-based matching and geographic grids, with an approximately 500-meter grid by month used as the primary comparison unit. Without a reliable population or traffic-exposure measure for each grid, the resulting counts should not be interpreted as population-adjusted crash risk. The integration process also requires us to account for differences in date formats, missing locations, duplicate requests, and geographic coverage across the three datasets.

Data Reproducibility and Ethical Considerations

We retained the original CSV snapshots using Git Large File Storage because the datasets are too large for standard GitHub uploads. We also generated SHA-256 checksums, which allow another user to confirm that the downloaded files are identical to our saved inputs. Our integrity-checking script checks all three files, while the download script retrieves current Traffic Crashes and Speed Camera Violations data only. The reproducibility documentation explains the manually filtered 311 file and the steps for obtaining and verifying the project inputs. Updated online datasets may differ from the saved snapshots, so reproducing our original results requires the committed versions. All three sources are publicly distributed through the City of Chicago Data Portal, but public access does not eliminate ethical concerns. Street-level locations can be sensitive, and reporting or enforcement patterns may vary by neighborhood. We therefore emphasize aggregated comparisons and acknowledge that recorded violations, crashes, and resident requests are imperfect measures of underlying conditions. The findings can identify areas worth investigating, but they cannot establish that speeding or reported infrastructure problems caused specific crashes.

## Data quality:

Before integrating our three datasets, we conducted a data quality assessment to identify potential issues that could affect the reliability of our analysis. We evaluated each dataset across four dimensions: accuracy, completeness, timeliness, and consistency. The assessment was performed using Python through our [data quality assessment script](script/data_quality.py), which processes the original CSV files and generates reports documenting the results. Across the three datasets, we assessed a combined total of 3,302,079 records.

### Completeness

We assessed completeness by calculating the number and percentage of missing values in every column across the three datasets. Blank and whitespace-only values were classified as missing. The full results are available in our [completeness report](reports/quality/completeness_report.csv).

The Traffic Crashes dataset contained 1,113,658 records and 49 columns. Important fields, including crash record identifiers, crash dates, and posted speed limits, contained no missing values. However, latitude and longitude each had 8,740 missing values (0.78%), which could affect geographic integration. Additionally, 2,391 records (0.21%) were missing total injury counts. Several specialized fields had substantially higher percentages of missing values, including worker presence indicators (99.86%), work zone types (99.60%), and lane counts (82.13%). Some of these fields may not apply to every crash, so missing values do not necessarily indicate reporting errors.

The Speed Camera Violations dataset contained 504,853 records and nine columns. It was the most complete of the three datasets, with eight columns containing no missing values. Only five records were missing camera identifiers. All records contained addresses, violation dates, violation counts, and geographic coordinates.

The 311 Service Requests dataset contained 1,683,568 records and 39 columns. All records contained service request identifiers, request types, and creation dates. However, 4,370 records (0.26%) were missing street addresses, while latitude and longitude each had 4,899 missing values (0.29%). City and state fields each had 68.96% missing values. Additionally, 45,829 records (2.72%) were missing closure dates, potentially because some service requests remained open.

### Accuracy

We evaluated accuracy through validity checks on selected numerical and categorical fields. These checks included verifying that geographic coordinates fell within valid latitude and longitude ranges, that numerical counts were nonnegative whole numbers, and that all 311 service requests belonged to the Chicago Department of Transportation (CDOT). Detailed results are available in our [accuracy report](reports/quality/accuracy_report.csv).

All nonmissing geographic coordinates passed the basic range checks across the three datasets. Posted speed limits and nonmissing total injury counts also passed their numerical validity checks.

However, 38 speed camera violation counts failed the initial numerical check. Further investigation revealed that these values contained commas as thousands separators, such as `1,114` instead of `1114`. This represented a formatting issue rather than evidence of incorrect violation counts.

All 1,683,568 service requests passed the department classification check, confirming that the dataset was successfully filtered to CDOT-related requests.

Although these checks established basic data validity, they could not independently confirm the real-world accuracy of every reported location, crash, or service request.

### Timeliness

We assessed timeliness by examining the earliest and latest dates in each dataset, identifying missing or unparseable dates, and checking for dates occurring after our original data collection date of November 15, 2026. The results are available in our [timeliness report](reports/quality/timeliness_report.csv).

| Dataset | Earliest Date | Latest Date |
|---|---|---|
| Traffic Crashes | March 3, 2013 | November 15, 2026 |
| Speed Camera Violations | July 1, 2014 | September 24, 2026 |
| 311 Service Requests | July 1, 2018 | November 15, 2026 |

All three datasets contained valid, populated primary date fields, and no primary dates occurred after the collection date.

However, the datasets differed in their temporal coverage. The speed camera dataset ended 52 days before the collection date. Based on the minimum and maximum dates, the three datasets share a potential overlapping period from July 1, 2018, through September 24, 2026. These differences must be considered during integration to avoid comparing records from incompatible time periods. The overlapping range does not necessarily establish continuous coverage throughout that period.

### Consistency

We assessed consistency by examining record identifiers, address capitalization, and unnecessary whitespace. The results are documented in our [consistency report](reports/quality/consistency_report.csv).

No repeated or missing record identifiers were identified in the Traffic Crashes or 311 Service Requests datasets. However, the Speed Camera Violations dataset contained five missing camera identifiers and two repeated camera-date keys involving four records.

Further investigation through our [camera identifier inspection script](script/inspect_camera_keys.py) and [camera key report](reports/cleaning/camera_key_issues.csv) showed that the repeated keys contained different violation counts. Therefore, these records could not confidently be classified as identical duplicates. Possible camera identifiers were identified for the five missing values using corresponding addresses, but these matches could not be conclusively verified.

We also identified inconsistent address capitalization in 10,324 speed camera records and 4,169 service requests. Unnecessary address whitespace was identified in one traffic crash record and 4,060 service requests.

### Overall Assessment and Integration Feasibility

The assessment demonstrated that the three datasets contain complementary geographic and temporal attributes that make integration feasible. However, differences in address formatting, missing geographic information, temporal coverage, and record identifiers require consideration before integration.

The identified formatting problems informed our [data cleaning script](script/data_cleaning.py). Subsequent [cleaning validation results](reports/cleaning/post_cleaning_report.csv) confirmed that all targeted capitalization, whitespace, and numerical formatting issues were resolved while preserving all 3,302,079 original records.

### Post-Integration Quality Assessment

Following data integration, we conducted an independent quality assessment of all four integrated datasets using our [integration validation script](script/validate_integration.py). The assessment evaluated the same four quality dimensions applied to the original datasets.

**Accuracy:** We reconciled retained record counts and aggregated measures against the integration reports. The primary 500-meter dataset contains 533,496 crashes, 195,872 camera observation records representing 9,761,362 speeding violations, and 564,225 road infrastructure requests. Injury proportions were validated using crashes with known injury status as the denominator. These checks establish computational accuracy and consistency, but do not independently verify the real-world accuracy of reported coordinates.

**Completeness:** The primary dataset contains 127,358 unique grid-month observations, including 5,056 observations with records from all three sources. Approximately 86.47% of grid-month observations containing camera records also contain crash and infrastructure request records. Missing source observations were preserved rather than replaced with zeros, particularly because missing camera observations do not establish the absence of speeding.

**Timeliness:** All four integrated datasets contain observations from all 60 calendar months between January 2019 and December 2023. Records outside the study period were excluded to establish a consistent temporal scope.

**Consistency:** Each source was aggregated independently before performing a full outer join using shared geographic and monthly keys. Validation confirmed unique integration keys, consistent source-presence indicators, reconciled record counts, and valid injury proportions. All four integrated datasets passed the implemented validation checks with no reported errors.

We also evaluated geographic sensitivity using 250-meter, 500-meter, and 1,000-meter grid cells, alongside address-block integration. The 500-meter grid produced the largest number of observations containing all three sources among the tested grid resolutions while maintaining finer spatial detail than the 1,000-meter alternative.

Detailed methods and results are available in our [integration documentation](docs/integration.md), [integration quality reports](reports/integration/), [post-integration validation reports](reports/validation/), and [geographic sensitivity results](reports/sensitivity/grid_sensitivity.csv).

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
Our analysis was done with [`script/analysis.py`](script/analysis.py) and [`script/resolution_comparison.py`](script/resolution_comparison.py), and the figures were made with [`script/visualization.py`](script/visualization.py). All result tables are in [`results/tables/`](results/tables/) and all figures are in [`results/figures/`](results/figures/). We did not treat missing speed camera data as zero.

![Priority and severity maps](results/figures/fig1_priority_and_severity_maps.png)

**Figure 1.** Map A ranks areas by crashes, injury crashes, and 311 road reports. Map B shows the share of crashes that caused injuries in areas with at least 100 crashes. The outlined squares are the top 25 areas in each map.

### 311 road reports and crashes
Areas with more 311 road reports also had more crashes (Spearman ρ = 0.67) and more injury crashes (ρ = 0.61) from 2019 to 2023 ([correlations.csv](results/tables/correlations.csv), [Figure 4](results/figures/fig4_relationships.png)). However, when we compared months within the same area, the relationship almost disappeared (ρ = 0.03). This suggests that road reports and crashes are both high in busy areas, but more reports in a month do not lead to more crashes. Road reports were also not related to crash severity. The share of crashes with injuries stayed between 14.3% and 15.6% across all levels of road reports ([severity_by_quartile.csv](results/tables/severity_by_quartile.csv)).

### Speeding violations and crashes
In the 123 areas with speed cameras, the number of violations was not related to the number of crashes (ρ = −0.04). Areas with the most violations had a slightly higher share of injury crashes than areas with the fewest (16.4% compared with 13.8%), but this difference was not statistically significant (p = 0.07). Areas with cameras had more crashes than areas without cameras (median 288 compared with 163) ([camera_vs_noncamera_cells.csv](results/tables/camera_vs_noncamera_cells.csv)). This is likely because cameras are placed on busy roads near parks and schools.

### Trends over time
Crashes dropped from 116,852 in 2019 to 91,512 in 2020 during COVID-19, but the share of crashes with injuries rose from 13.9% to 15.4% and stayed near 15% through 2023 ([yearly_trends.csv](results/tables/yearly_trends.csv), [Figure 3](results/figures/fig3_monthly_trends.png)). Speed camera violations more than tripled after March 2021, when Chicago started ticketing drivers going 6 to 10 mph over the limit. Because of this rule change, violation counts before and after 2021 should not be compared directly.

### Areas to prioritize
When we ranked areas by crashes and road reports, 22 of the top 25 areas were downtown, where traffic is heaviest ([priority_cells_top25.csv](results/tables/priority_cells_top25.csv)). When we ranked areas by the share of crashes that caused injuries, we found 157 areas with significantly higher injury rates than the city average of 14.9%, mostly on the South and West Sides ([severity_hotspots_top25.csv](results/tables/severity_hotspots_top25.csv)). Only 3 of the top 25 high-injury areas have a speed camera. We recommend that the City use the first list for road repairs in busy areas and the second list for speed reduction efforts and new speed cameras.

### Effect of location size
Our results changed depending on how we defined location ([Figure 5](results/figures/fig5_resolution_comparison.png), [resolution_comparison.csv](results/tables/resolution_comparison.csv)). The relationship between road reports and crashes was 0.40 for address blocks and 0.78 for 1000-meter grid cells. The relationship between speeding and crashes changed from negative to positive. About half of the top-priority areas stayed the same across grid sizes ([resolution_priority_agreement.csv](results/tables/resolution_priority_agreement.csv)). This means the general regions are reliable, but the exact rankings of individual areas are less certain.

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
1. Install [Git](https://git-scm.com/), [Git LFS](https://git-lfs.com/), and Python 3.10 or newer.
2. Clone the repository and download the data:
   ```bash
   git clone https://github.com/Anvith11/ABAS_IS_477.git
   cd ABAS_IS_477
   git lfs install
   git lfs pull
   ```
3. Install the dependencies listed in [requirements.txt](requirements.txt):
   ```bash
   python -m pip install -r requirements.txt
   ```
4. Run the full workflow with [`script/run_all.py`](script/run_all.py):
   ```bash
   python script/run_all.py --sensitivity
   ```
   This checks the data with SHA-256 checksums, assesses quality, cleans, integrates, validates, runs the grid sensitivity analysis, analyzes the data, and creates the figures. It stops if any step fails.
5. Results are saved to [`reports/`](reports/), [`data/`](data/), [`results/tables/`](results/tables/), and [`results/figures/`](results/figures/).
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

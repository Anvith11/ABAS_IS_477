# ABAS_IS_477
## IS 477 Group Semester Project

- Brady Johnson
- Ariston Liu
- Sophia Kostov
- Anvith Mulpuri


## **Title:** Title of your project
## **Contributors:** Bulleted list of contributors (with optional ORCIDs2).
## **Summary:** [500-600 words] Description of your project, motivation, research question(s), and
any findings. Ariston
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
## **Data quality:** [500-1000 words] Summary of the quality assessment. Address all four quality
dimensions used in grading: accuracy, completeness, timeliness, and consistency. Sophia
## **Data cleaning:** [max 1000 words] Summarize the data cleaning operations you performed and
explain how each operation addressed specific data quality issues in your datasets. Sophia
## **Findings:** [~500 words] Description of any findings including numeric results and at least one
visualization (a visualization is required). Anvith and Ariston
## **Future work:** [~500-1000 words] Brief discussion of any lessons learned and potential future
work. Ariston
## **Challenges:** [~500 words] Discuss the main challenges you encountered while working on the
project. Brady + any other issues
## **Reproducing:** Sequence of steps required for someone else to reproduce your results.  Ariston
## **References:** Formatted citations for any papers, datasets, or software used in your project. Ariston 

## Repository navigation

- [Documentation index](docs/README.md)
- [Generated reports](reports/)
- [Pipeline scripts](script/)
- [Data](data/)

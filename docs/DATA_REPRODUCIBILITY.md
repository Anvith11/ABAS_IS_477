# Chicago Data Acquisition and Reproducibility

## Source Datasets and Acquisition Methods

Our IS 477 project uses three datasets from the [City of Chicago Data Portal](https://data.cityofchicago.org/). The original project inputs are the frozen CSV files stored in `data/`, not the current exports produced by the optional download script.

| Frozen File | City of Chicago Source | Dataset ID | Acquisition Method |
|---|---|---|---|
| `traffic_crashes.csv` | [Traffic Crashes – Crashes](https://data.cityofchicago.org/d/85ca-t3if) | `85ca-t3if` | Original CSV manually exported; programmatic retrieval of current data supported by `script/download_data.py` |
| `speed_camera_violations.csv` | [Speed Camera Violations](https://data.cityofchicago.org/d/hhkd-xvj4) | `hhkd-xvj4` | Original CSV manually exported; programmatic retrieval of current data supported by `script/download_data.py` |
| `service_requests.csv` | [311 Service Requests](https://data.cityofchicago.org/d/v6vf-nfxy) | `v6vf-nfxy` | Manually downloaded after filtering to CDOT requests; intentionally excluded from the automated download script |

The original files were downloaded on **November 15, 2026**. The group stores these exact snapshots using Git Large File Storage (Git LFS). These files should not be overwritten with later exports.

Although the original datasets contain records outside the project's study period, the integration script restricts the analytical datasets to January 2019 through December 2023.

## Manual Acquisition of the 311 Service Requests Dataset

The unfiltered City of Chicago 311 dataset includes many types of service requests unrelated to this project, such as aviation noise, leaf removal, and waste complaints. We filtered the dataset to requests belonging to **CDOT – Department of Transportation** to focus on transportation-related infrastructure issues, such as potholes, street lighting, traffic signals, and road repairs.

The procedure used was:

1. Open the City's [311 Service Requests dataset](https://data.cityofchicago.org/d/v6vf-nfxy).
2. Filter the `OWNER_DEPARTMENT` field to `CDOT - Department of Transportation`.
3. Export the filtered result as a CSV file.
4. Store the resulting file in the repository at `data/service_requests.csv`.

The dataset contains street addresses, individual address components, geographic coordinates, request identifiers, request types, and creation dates. These fields support the subsequent spatial and temporal integration process.

The 311 file is provided directly in the repository because exporting this large filtered dataset through an API script was slow and unreliable. As agreed with the instructor, the automated acquisition script does not attempt to download 311 requests. The procedure above documents the manual collection and filtering process.

Additional filtering for relevant road infrastructure request types and duplicate requests is performed during integration.

A new export from the live City of Chicago website may not match the November snapshot because the underlying dataset changes. To retrieve the exact dataset used in this project, obtain the Git LFS version of `data/service_requests.csv` and verify its checksum.

## Reproduce the Exact Project Inputs

### Software Requirements

- Git
- Git Large File Storage (Git LFS)
- Python 3.10 or newer
- Python dependencies listed in [requirements.txt](../requirements.txt)

From a terminal, execute:

```bash
git clone https://github.com/Anvith11/ABAS_IS_477.git
cd ABAS_IS_477
git lfs install
git lfs pull
python -m pip install -r requirements.txt
python script/check_integrity.py --verify
```

The integrity script checks all three original datasets, including the manually filtered 311 CSV, against SHA-256 fingerprints stored in [checksums.sha256](../checksums.sha256).

The script must report `OK` for:

- `data/traffic_crashes.csv`
- `data/speed_camera_violations.csv`
- `data/service_requests.csv`

SHA-256 verification ensures that the retrieved input files are identical to the original project snapshots at the byte level.

**Do not run `--record` when reproducing the project.** That option creates the baseline checksum file and is not needed by reviewers.

## Optional: Acquire Current Traffic Crashes and Speed Camera Violations Data

The [download_data.py](../script/download_data.py) script automatically downloads only the Traffic Crashes and Speed Camera Violations datasets from the City's export API.

```bash
python -m pip install -r requirements.txt
python script/download_data.py
```

The script saves current exports to:

- `downloads/traffic_crashes_current.csv`
- `downloads/speed_camera_violations_current.csv`
- `downloads/download_manifest.json`

The download manifest records source information, file sizes, and SHA-256 hashes. The script retains existing completed downloads unless called with `--overwrite`.

The `downloads/` directory is excluded from Git through `.gitignore`.

**This optional script does not retrieve 311 Service Requests and does not overwrite any original files in `data/`.** Downloading current datasets may take considerable time, and the resulting records will not necessarily match the historical project snapshots.

Current exports are not required to reproduce the project's original results.

## Reproducing Data Processing, Integration, and Analysis

After retrieving and verifying the original datasets, the project's processing pipeline can be executed using [run_all.py](../script/run_all.py).

```bash
python script/run_all.py
```

The automated workflow performs the following stages:

1. Verify the integrity of the three original datasets.
2. Conduct the initial data quality assessment.
3. Clean the original datasets.
4. Validate the cleaned datasets and inspect camera identifier issues.
5. Integrate the datasets using address-block and monthly keys.
6. Integrate the datasets using 500-meter geographic grid and monthly keys.
7. Independently validate the integrated datasets.
8. Optionally regenerate the 250-meter and 1,000-meter integrated datasets and their validation reports.
9. Perform statistical analysis of the primary integrated dataset.
10. Compare analytical findings across geographic resolutions.
11. Generate research visualizations and numerical result tables.

To additionally reproduce the geographic sensitivity analysis using 250-meter and 1,000-meter grid resolutions, execute:

```bash
python script/run_all.py --sensitivity
```

The cleaned datasets are generated locally in `cleaned_data/`. This directory is excluded from Git because its contents can be regenerated from the original datasets.

The automated workflow reproduces the project from frozen input verification through data quality assessment, cleaning, integration, validation, statistical analysis, and visualization.

For complete reproduction, including regeneration of alternative geographic resolutions, execute:

```bash
python script/run_all.py --sensitivity

Additional workflow details are available in [workflow.md](workflow.md).

## Integrated Datasets

The integration process independently aggregates the three source datasets before performing a full outer join using shared spatial and temporal keys. This prevents the multiplication of records that could result from directly joining individual events.

The selected primary analytical dataset uses approximately 500-meter geographic grid cells and calendar months.

| Integrated Dataset | Geographic Resolution | Purpose |
|---|---|---|
| [integrated_grid-month.csv](../data/integrated_grid-month.csv) | 500-meter grid | Primary analytical dataset |
| [integrated_block-month.csv](../data/integrated_block-month.csv) | Address block | Alternative spatial integration method |
| [integrated_grid-250m-month.csv](../data/integrated_grid-250m-month.csv) | 250-meter grid | Geographic sensitivity comparison |
| [integrated_grid-1000m-month.csv](../data/integrated_grid-1000m-month.csv) | 1,000-meter grid | Geographic sensitivity comparison |

All four integrated datasets cover January 2019 through December 2023 and passed the implemented independent post-integration validation checks.

The 500-meter grid was selected because it produced the largest number of integration keys containing observations from all three datasets among the tested grid resolutions, while maintaining greater spatial precision than the 1,000-meter alternative.

For additional information, see:

- [Integration methodology](integration.md)
- [Integrated data dictionary](data_dictionary.md)
- [Integration quality reports](../reports/integration/)
- [Post-integration validation reports](../reports/validation/)
- [Geographic sensitivity results](../reports/sensitivity/grid_sensitivity.csv)

## Repository Organization

The repository separates original and processed datasets, executable scripts, human-readable documentation, generated quality reports, and analytical results.

```text
ABAS_IS_477/
├── data/
├── script/
├── docs/
├── reports/
│   ├── quality/
│   ├── cleaning/
│   ├── integration/
│   ├── validation/
│   └── sensitivity/
├── results/
│   ├── figures/
│   └── tables/
├── README.md
├── ProjectPlan.md
├── StatusReport.md
├── checksums.sha256
├── requirements.txt
├── .gitattributes
└── .gitignore
```

| Location | Description |
|---|---|
| [`data/`](../data/) | Three frozen original datasets and four integrated datasets stored using Git LFS |
| `cleaned_data/` | Locally generated intermediate datasets; excluded from Git |
| [`script/`](../script/) | Data acquisition, integrity verification, quality assessment, cleaning, integration, validation, sensitivity analysis, and workflow execution scripts |
| [`docs/`](README.md) | Human-readable methodology, reproducibility instructions, workflow documentation, and data dictionary |
| [`reports/quality/`](../reports/quality/) | Initial accuracy, completeness, consistency, and timeliness assessment reports |
| [`reports/cleaning/`](../reports/cleaning/) | Cleaning summaries, post-cleaning validation, and camera identifier inspection reports |
| [`reports/integration/`](../reports/integration/) | Integration statistics, filtering summaries, retained record counts, and source overlap reports |
| [`reports/validation/`](../reports/validation/) | Independent validation results for the four integrated datasets |
| [`reports/sensitivity/`](../reports/sensitivity/) | Geographic resolution comparison results |
| [`results/tables/`](../results/tables/) | Directory designated for statistical analysis tables and numerical findings |
| [`results/figures/`](../results/figures/) | Directory designated for research visualizations |
| `downloads/` | Optional current API exports; excluded from Git |
| [`checksums.sha256`](../checksums.sha256) | SHA-256 fingerprints for the three frozen original datasets |
| [`requirements.txt`](../requirements.txt) | Python package dependencies |
| [`.gitattributes`](../.gitattributes) | Git LFS tracking configuration |
| [`.gitignore`](../.gitignore) | Excludes locally generated intermediate datasets and optional current downloads |
| [`README.md`](../README.md) | Main project report and repository entry point |
| [`ProjectPlan.md`](../ProjectPlan.md) | Historical project planning deliverable |
| [`StatusReport.md`](../StatusReport.md) | Historical project status report |

## Reproducibility and Data Limitations

SHA-256 checks verify that the original CSV files remain unchanged at the byte level. They do not establish whether the City of Chicago's underlying data is accurate, complete, or free from reporting bias.

The source datasets are updated over time. Consequently, the frozen Git LFS files, recorded checksums, and corresponding repository version are authoritative for reproducing the project's analysis.

The integration and validation procedures assess temporal validity, key uniqueness, source overlap, retained record counts, injury proportions, and consistency between integrated datasets and their quality reports. However, successful validation does not independently establish the accuracy of source coordinates or eliminate geographic aggregation bias.

Missing source observations are preserved rather than automatically interpreted as zero activity. This is particularly important for speed-camera violations because the absence of a recorded camera observation does not establish the absence of speeding.

The integrated datasets contain observed event counts rather than exposure-adjusted traffic risk rates. Geographic overlap and statistical associations should therefore not be interpreted as evidence of causal relationships.

The project's reproducibility approach preserves the original inputs, documents all processing stages, separates generated artifacts from source data, and provides executable scripts for regenerating the integrated datasets and supporting quality reports.
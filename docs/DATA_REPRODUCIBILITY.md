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

| Original Dataset | Records | Columns |
|---|---:|---:|
| Traffic Crashes | 1,113,658 | 49 |
| Speed Camera Violations | 504,853 | 9 |
| 311 Service Requests | 1,683,568 | 39 |
| **Total** | **3,302,079** | **97** |

Additional information about the source variables is available in the [data dictionary](data_dictionary.md). Source attribution and applicable usage conditions are documented in [data_licensing.md](data_licensing.md).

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

The following software is required:

- Git
- Git Large File Storage (Git LFS)
- Python 3.10 or newer
- Python dependencies listed in [requirements.txt](../requirements.txt)
- Sufficient available disk space for the original datasets, generated intermediate files, and analytical outputs

The project's Python dependencies are pinned to specific versions in `requirements.txt` to reduce differences between execution environments.

| Package | Version | Purpose |
|---|---|---|
| requests | 2.32.3 | Optional programmatic data acquisition |
| pandas | 2.2.3 | Data manipulation and statistical analysis |
| numpy | 2.1.3 | Numerical operations |
| scipy | 1.14.1 | Statistical tests and correlation analysis |
| matplotlib | 3.9.2 | Research visualization generation |

### Step 1: Clone the Repository

From a terminal, execute:

```bash
git clone https://github.com/Anvith11/ABAS_IS_477.git
cd ABAS_IS_477
git checkout final-project
```

The `final-project` tag identifies the repository version submitted for the final IS 477 project. Using this version ensures that the source files, scripts, documentation, and committed results correspond to the submitted project.

### Step 2: Retrieve the Original Datasets

Initialize Git LFS and retrieve the actual CSV files:

```bash
git lfs install
git lfs pull
```

Git LFS stores large datasets separately from ordinary Git objects. Retrieving these files is necessary because the repository's Git objects may otherwise contain only LFS pointer files rather than the actual CSV contents.

The three original datasets require approximately 1.55 GB of storage. Additional disk space is required for the integrated datasets, intermediate cleaned files, and generated results.

### Step 3: Install Python Dependencies

We recommend using an isolated Python virtual environment to avoid conflicts with packages installed for other projects.

Create the environment:

```bash
python -m venv .venv
```

Activate the environment on macOS or Linux:

```bash
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

### Step 4: Verify Dataset Integrity

Execute:

```bash
python script/check_integrity.py --verify
```

The integrity script checks all three original datasets, including the manually filtered 311 CSV, against SHA-256 fingerprints stored in [checksums.sha256](../checksums.sha256).

The script must report `OK` for:

- `data/traffic_crashes.csv`
- `data/speed_camera_violations.csv`
- `data/service_requests.csv`

SHA-256 verification ensures that the retrieved input files are identical to the original project snapshots at the byte level.

If verification fails, confirm that Git LFS has successfully retrieved the original files before proceeding.

**Do not run `--record` when reproducing the project.** That option creates the baseline checksum file and is not needed by reviewers. Replacing the recorded checksums would undermine verification against the original project inputs.

## Optional: Acquire Current Traffic Crashes and Speed Camera Violations Data

The [download_data.py](../script/download_data.py) script automatically downloads only the Traffic Crashes and Speed Camera Violations datasets from the City's export API.

To acquire current versions of these datasets, execute:

```bash
python -m pip install -r requirements.txt
python script/download_data.py
```

The script saves current exports to:

- `downloads/traffic_crashes_current.csv`
- `downloads/speed_camera_violations_current.csv`
- `downloads/download_manifest.json`

The download manifest records source information, file sizes, and SHA-256 hashes. The script retains existing completed downloads unless called with `--overwrite`.

To replace previously downloaded current exports, execute:

```bash
python script/download_data.py --overwrite
```

The `downloads/` directory is excluded from Git through `.gitignore`.

**This optional script does not retrieve 311 Service Requests and does not overwrite any original files in `data/`.**

Downloading current datasets may take considerable time, and the resulting records will not necessarily match the historical project snapshots.

Current exports are not required to reproduce the project's original results. The frozen Git LFS datasets remain the authoritative inputs for the submitted analysis.

## Reproducing Data Processing, Integration, and Analysis

After retrieving and verifying the original datasets, execute the complete project workflow using [run_all.py](../script/run_all.py).

From the repository root, run:

```bash
python script/run_all.py --sensitivity
```

The automated workflow performs the following stages:

1. Verify the SHA-256 integrity of all three original datasets.
2. Conduct the initial data quality assessment.
3. Clean the original datasets.
4. Validate the cleaned datasets and inspect camera identifier issues.
5. Integrate the datasets using address-block and monthly keys.
6. Integrate the datasets using 500-meter geographic grid and monthly keys.
7. Independently validate the integrated datasets.
8. Regenerate the 250-meter and 1,000-meter integrated datasets and their validation reports.
9. Perform statistical analysis of the primary integrated dataset.
10. Compare analytical findings across geographic resolutions.
11. Generate research visualizations.

The `--sensitivity` option ensures that the alternative geographic datasets are regenerated rather than relying on previously committed copies.

The workflow may also be executed without this option:

```bash
python script/run_all.py
```

However, this shorter execution relies on the previously committed alternative-resolution datasets for the cross-resolution analytical comparison. For complete reproduction of the final project, the `--sensitivity` option is recommended.

The cleaned datasets are generated locally in `cleaned_data/`. This directory is excluded from Git because its contents can be regenerated from the original datasets.

The workflow preserves the original input files while regenerating the intermediate datasets, integrated datasets, quality reports, statistical results, and visualizations.

### Workflow Scripts

| Script | Purpose |
|---|---|
| [download_data.py](../script/download_data.py) | Optional acquisition of current crash and speed-camera datasets |
| [check_integrity.py](../script/check_integrity.py) | SHA-256 verification of frozen original datasets |
| [data_quality.py](../script/data_quality.py) | Initial accuracy, completeness, timeliness, and consistency assessment |
| [data_cleaning.py](../script/data_cleaning.py) | Address standardization and numerical formatting corrections |
| [validate_cleaning.py](../script/validate_cleaning.py) | Validation of cleaning operations and retained record counts |
| [inspect_camera_keys.py](../script/inspect_camera_keys.py) | Investigation of missing camera identifiers and repeated camera-date keys |
| [data_integration.py](../script/data_integration.py) | Spatial and temporal aggregation and integration |
| [validate_integration.py](../script/validate_integration.py) | Post-integration quality assessment and validation |
| [sensitivity_analysis.py](../script/sensitivity_analysis.py) | Regeneration and comparison of alternative geographic resolutions |
| [analysis.py](../script/analysis.py) | Statistical analysis, temporal trends, geographic prioritization, and severity screening |
| [resolution_comparison.py](../script/resolution_comparison.py) | Comparison of statistical relationships and geographic priorities across resolutions |
| [visualization.py](../script/visualization.py) | Generation of research figures |
| [run_all.py](../script/run_all.py) | Automated execution of the complete project workflow |

Each script performs a distinct processing or analytical task. The workflow runner executes these scripts in the required order, supporting modularity, transparency, and reproducibility.

Additional workflow details are available in [workflow.md](workflow.md).

## Integrated Datasets

The integration process independently aggregates the three source datasets before performing a full outer join using shared spatial and temporal keys. This prevents the multiplication of records that could result from directly joining individual events.

The selected primary analytical dataset uses approximately 500-meter geographic grid cells and calendar months.

| Integrated Dataset | Geographic Resolution | Integrated Rows | Purpose |
|---|---|---:|---|
| [integrated_grid-month.csv](../data/integrated_grid-month.csv) | 500-meter grid | 127,358 | Primary analytical dataset |
| [integrated_block-month.csv](../data/integrated_block-month.csv) | Address block | 633,950 | Alternative spatial integration method |
| [integrated_grid-250m-month.csv](../data/integrated_grid-250m-month.csv) | 250-meter grid | 351,240 | Geographic sensitivity comparison |
| [integrated_grid-1000m-month.csv](../data/integrated_grid-1000m-month.csv) | 1,000-meter grid | 37,357 | Geographic sensitivity comparison |

All four integrated datasets cover January 2019 through December 2023 and passed the implemented independent post-integration validation checks.

The 500-meter grid was selected because it produced the largest number of integration keys containing observations from all three datasets among the tested grid resolutions, while maintaining greater spatial precision than the 1,000-meter alternative.

### Geographic Sensitivity Results

| Spatial Resolution | Integrated Keys | Keys Containing All Three Sources | Camera-Observed Keys Containing All Three Sources |
|---|---:|---:|---:|
| Address block | 633,950 | 1,161 | 18.06% |
| 250 meters | 351,240 | 2,797 | 44.08% |
| 500 meters | 127,358 | 5,056 | 86.47% |
| 1,000 meters | 37,357 | 4,725 | 99.79% |

The geographic sensitivity assessment demonstrates how the selected spatial resolution affects source overlap and the number of integrated observations.

Higher overlap does not necessarily establish greater geographic accuracy. Larger grid cells may combine observations from different roads or intersections, while smaller grid cells may separate nearby events.

For additional information, see:

- [Integration methodology](integration.md)
- [Data dictionary](data_dictionary.md)
- [Integration quality reports](../reports/integration/)
- [Post-integration validation reports](../reports/validation/)
- [Geographic sensitivity results](../reports/sensitivity/grid_sensitivity.csv)

## Statistical Analysis and Visualization

The statistical analysis uses the validated 500-meter integrated dataset as its primary input.

The analysis examines:

- Associations between road infrastructure requests and crash frequency.
- Associations between recorded speeding violations and crash frequency.
- Relationships between recorded events and injury proportions.
- Monthly and annual trends.
- Geographic prioritization based on crash counts, injury crashes, and infrastructure requests.
- Geographic screening for elevated injury proportions.
- Sensitivity of statistical relationships and geographic priorities to spatial resolution.

Missing camera observations are not interpreted as zero speeding. Injury proportions are calculated using crashes with known injury status as the denominator.

The analysis and visualization scripts can also be executed individually from the repository root:

```bash
python script/analysis.py
python script/resolution_comparison.py
python script/visualization.py
```

These commands require the relevant integrated datasets to have already been generated or retrieved.

Detailed statistical methods, priority scoring procedures, missing-value handling, and interpretation limitations are documented in [analysis.md](analysis.md).

## Generated Outputs

### Data Quality and Validation Reports

| Directory | Contents |
|---|---|
| [reports/quality/](../reports/quality/) | Original dataset accuracy, completeness, consistency, and timeliness reports |
| [reports/cleaning/](../reports/cleaning/) | Cleaning summaries, post-cleaning validation, and camera identifier inspection |
| [reports/integration/](../reports/integration/) | Integration statistics, retained record counts, filtering summaries, and source overlap |
| [reports/validation/](../reports/validation/) | Independent validation results for all four integrated datasets |
| [reports/sensitivity/](../reports/sensitivity/) | Geographic resolution comparison results |

### Statistical Results

The statistical analysis generates the following files in [results/tables/](../results/tables/):

| File | Description |
|---|---|
| [analysis_summary.json](../results/tables/analysis_summary.json) | Summary of principal analytical results |
| [correlations.csv](../results/tables/correlations.csv) | Statistical relationships between project variables |
| [coverage_summary.csv](../results/tables/coverage_summary.csv) | Source observation coverage |
| [camera_vs_noncamera_cells.csv](../results/tables/camera_vs_noncamera_cells.csv) | Comparison of cells with and without recorded camera observations |
| [monthly_trends.csv](../results/tables/monthly_trends.csv) | Monthly event counts and injury proportions |
| [yearly_trends.csv](../results/tables/yearly_trends.csv) | Annual event counts and injury proportions |
| [severity_by_quartile.csv](../results/tables/severity_by_quartile.csv) | Injury proportions across infrastructure request and recorded speeding quartiles |
| [priority_cells_top25.csv](../results/tables/priority_cells_top25.csv) | Highest-ranked geographic cells under the composite priority score |
| [priority_weight_sensitivity.csv](../results/tables/priority_weight_sensitivity.csv) | Sensitivity of geographic priorities to alternative scoring weights |
| [severity_hotspots_top25.csv](../results/tables/severity_hotspots_top25.csv) | Highest-ranked injury-severity hotspots |
| [resolution_comparison.csv](../results/tables/resolution_comparison.csv) | Statistical relationships across spatial resolutions |
| [resolution_priority_agreement.csv](../results/tables/resolution_priority_agreement.csv) | Geographic agreement between priority areas across resolutions |
| [priority_cells_all.csv](../results/tables/priority_cells_all.csv) | Complete geographic priority ranking across all analytical cells |

### Research Visualizations

The visualization script generates five figures in [results/figures/](../results/figures/):

| Figure | Description |
|---|---|
| [Figure 1](../results/figures/fig1_priority_and_severity_maps.png) | Geographic priority and injury-severity maps |
| [Figure 2](../results/figures/fig2_source_maps.png) | Geographic distributions of source observations |
| [Figure 3](../results/figures/fig3_monthly_trends.png) | Monthly trends across the study period |
| [Figure 4](../results/figures/fig4_relationships.png) | Statistical relationships between project variables |
| [Figure 5](../results/figures/fig5_resolution_comparison.png) | Comparison of findings across geographic resolutions |

The principal findings and their interpretations are presented in the [main project report](../README.md).

## Verifying Reproduced Results

After the complete workflow finishes, reviewers should verify that:

1. All three original datasets pass SHA-256 integrity verification.
2. The cleaning validation reports indicate successful validation.
3. All four integrated datasets pass post-integration validation.
4. The regenerated integrated datasets contain the expected record counts.
5. Statistical result tables are generated successfully.
6. All five research visualizations are generated successfully.
7. The reproduced numerical findings agree with the committed results.

The primary 500-meter integrated dataset should contain the following totals:

| Measure | Expected Result |
|---|---:|
| Geographic cells | 2,409 |
| Calendar months represented | 60 |
| Integrated grid-month observations | 127,358 |
| Observations containing all three sources | 5,056 |
| Retained traffic crashes | 533,496 |
| Crashes with known injury status | 532,206 |
| Crashes involving injuries | 79,093 |
| Overall injury share | Approximately 14.86% |
| Camera observation records | 195,872 |
| Recorded speeding violations | 9,761,362 |
| Road infrastructure requests | 564,225 |
| Cells with recorded camera observations | 123 |

The expected results are documented in the following files:

- [Primary integration quality report](../reports/integration/integration_quality_grid-month.json)
- [Primary integration validation report](../reports/validation/validation_grid-month.json)
- [Geographic sensitivity results](../reports/sensitivity/grid_sensitivity.csv)
- [Statistical analysis summary](../results/tables/analysis_summary.json)

Minor differences in figure rendering or numerical precision may occur across operating systems and software environments. Substantive differences in record counts, validation results, or statistical findings should be investigated before accepting a reproduction as successful.

## Fresh-Clone Reproducibility Verification

On December 9, 2026, the complete project workflow was successfully executed from a fresh GitHub clone using Python 3.12 on an ARM64 macOS environment.

All seven original and integrated datasets were retrieved through Git LFS, and the required Python dependencies were installed in an isolated virtual environment.

The complete workflow was executed using:

`python script/run_all.py --sensitivity`

All three original datasets passed SHA-256 integrity verification. All cleaning validation checks and all four post-integration validation assessments passed.

The regenerated integrated datasets, data quality reports, validation reports, geographic sensitivity results, and principal analytical summary matched the committed outputs.

The primary analytical dataset reproduced 127,358 grid-month observations, 2,409 geographic cells, 533,496 crashes, 79,093 injury crashes, 9,761,362 recorded speeding violations, and 564,225 road infrastructure requests.

All statistical analysis stages completed successfully, and all five research figures were regenerated.

Minor differences were observed in the binary representation of regenerated figures and in three statistical CSV files. Exact byte-level equivalence of these analytical outputs was not established.

The successful fresh-clone execution demonstrates that the project's principal findings can be reproduced from the committed source datasets, documented dependencies, and automated workflow.

## Repository Organization

The repository separates original and integrated datasets, executable scripts, human-readable documentation, generated quality reports, and analytical results.

```text
ABAS_IS_477/
├── data/
│   ├── traffic_crashes.csv
│   ├── speed_camera_violations.csv
│   ├── service_requests.csv
│   ├── integrated_block-month.csv
│   ├── integrated_grid-month.csv
│   ├── integrated_grid-250m-month.csv
│   └── integrated_grid-1000m-month.csv
├── script/
│   ├── download_data.py
│   ├── check_integrity.py
│   ├── data_quality.py
│   ├── data_cleaning.py
│   ├── validate_cleaning.py
│   ├── inspect_camera_keys.py
│   ├── data_integration.py
│   ├── validate_integration.py
│   ├── sensitivity_analysis.py
│   ├── analysis.py
│   ├── resolution_comparison.py
│   ├── visualization.py
│   └── run_all.py
├── docs/
│   ├── README.md
│   ├── DATA_REPRODUCIBILITY.md
│   ├── data_dictionary.md
│   ├── data_licensing.md
│   ├── integration.md
│   ├── analysis.md
│   └── workflow.md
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
├── metadata.json
├── LICENSE
├── checksums.sha256
├── requirements.txt
├── .gitattributes
└── .gitignore
```

| Location | Description |
|---|---|
| [`data/`](../data/) | Three frozen original datasets and four integrated datasets stored using Git LFS |
| `cleaned_data/` | Locally generated intermediate datasets; excluded from Git |
| [`script/`](../script/) | Data acquisition, integrity verification, quality assessment, cleaning, integration, validation, sensitivity analysis, statistical analysis, visualization, and workflow execution scripts |
| [`docs/`](README.md) | Human-readable methodology, reproducibility instructions, workflow documentation, data dictionary, and licensing information |
| [`reports/quality/`](../reports/quality/) | Initial accuracy, completeness, consistency, and timeliness assessment reports |
| [`reports/cleaning/`](../reports/cleaning/) | Cleaning summaries, post-cleaning validation, and camera identifier inspection reports |
| [`reports/integration/`](../reports/integration/) | Integration statistics, filtering summaries, retained record counts, and source overlap reports |
| [`reports/validation/`](../reports/validation/) | Independent validation results for the four integrated datasets |
| [`reports/sensitivity/`](../reports/sensitivity/) | Geographic resolution comparison results |
| [`results/tables/`](../results/tables/) | Generated statistical analysis tables and numerical findings |
| [`results/figures/`](../results/figures/) | Generated research visualizations |
| `downloads/` | Optional current API exports; excluded from Git |
| `.venv/` | Optional local Python virtual environment; excluded from Git |
| [`checksums.sha256`](../checksums.sha256) | SHA-256 fingerprints for the three frozen original datasets |
| [`requirements.txt`](../requirements.txt) | Version-pinned Python package dependencies |
| [`metadata.json`](../metadata.json) | Machine-readable Schema.org Dataset metadata |
| [`LICENSE`](../LICENSE) | License governing the project's original software |
| [`.gitattributes`](../.gitattributes) | Git LFS tracking configuration |
| [`.gitignore`](../.gitignore) | Excludes generated intermediate datasets, optional downloads, virtual environments, and temporary files |
| [`README.md`](../README.md) | Main project report and repository entry point |
| [`ProjectPlan.md`](../ProjectPlan.md) | Historical project planning deliverable |
| [`StatusReport.md`](../StatusReport.md) | Historical project status report |

## Metadata, Licensing, and Attribution

The project provides machine-readable dataset metadata in [metadata.json](../metadata.json), using the Schema.org Dataset vocabulary.

The metadata documents:

- Dataset title and description.
- Project contributors.
- Original data sources.
- Geographic and temporal coverage.
- Research keywords.
- Integrated dataset distributions.
- Integration methodology.
- Measured variables.
- Citation and usage information.

The original datasets remain subject to the applicable City of Chicago Data Portal terms and dataset-specific conditions.

The project's original software is governed by the repository's [LICENSE](../LICENSE). This software license does not replace or extend the terms governing the original City of Chicago datasets.

Additional information concerning source attribution, data modifications, licensing, and ethical considerations is available in [data_licensing.md](data_licensing.md).

## Reproducibility and Data Limitations

SHA-256 checks verify that the original CSV files remain unchanged at the byte level. They do not establish whether the City of Chicago's underlying data is accurate, complete, or free from reporting bias.

The source datasets are updated over time. Consequently, the frozen Git LFS files, recorded checksums, and corresponding repository version are authoritative for reproducing the project's analysis.

The integration and validation procedures assess temporal validity, key uniqueness, source overlap, retained record counts, injury proportions, and consistency between integrated datasets and their quality reports. However, successful validation does not independently establish the accuracy of source coordinates or eliminate geographic aggregation bias.

Missing source observations are preserved in the integrated datasets rather than automatically interpreted as zero activity. This is particularly important for speed-camera violations because the absence of a recorded camera observation does not establish the absence of speeding.

The composite priority ranking separately assigns zero contributions to unavailable crash or infrastructure request percentile ranks as a scoring convention. This convention does not establish that underlying events were absent.

The integrated datasets contain observed event counts rather than exposure-adjusted traffic risk rates. Geographic overlap and statistical associations should therefore not be interpreted as evidence of causal relationships.

The geographic sensitivity analysis demonstrates that spatial resolution affects source overlap, statistical relationships, and geographic priority rankings. Although alternative resolutions provide useful methodological comparisons, they do not establish a uniquely correct geographic representation.

Statistical significance results should also be interpreted cautiously because geographic and temporal observations may not be fully independent.

The project's reproducibility approach preserves the original inputs, documents all processing stages, separates generated artifacts from source data, provides machine-readable metadata, and supplies executable scripts for regenerating the integrated datasets, supporting quality reports, statistical findings, and research visualizations.

## Additional Documentation

- [Main project report](../README.md)
- [Documentation index](README.md)
- [Workflow documentation](workflow.md)
- [Integration methodology](integration.md)
- [Data dictionary](data_dictionary.md)
- [Statistical analysis and visualization methodology](analysis.md)
- [Data licensing and ethical use](data_licensing.md)
- [Machine-readable dataset metadata](../metadata.json)
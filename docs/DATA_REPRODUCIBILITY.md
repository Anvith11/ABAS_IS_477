# Chicago data acquisition and reproducibility

## Source datasets and acquisition methods

Our IS 477 project uses three datasets from the [City of Chicago Data Portal](https://data.cityofchicago.org/). The **original project inputs are the CSVs in `data/`**, not the current exports produced by the optional download script.

| Frozen file in `data/` | City of Chicago source | Dataset ID | Acquisition method |
|---|---|---|---|
| `traffic_crashes.csv` | [Traffic Crashes – Crashes](https://data.cityofchicago.org/d/85ca-t3if) | `85ca-t3if` | Original CSV manually exported; programmatic retrieval of current data supported by `script/download_data.py` |
| `speed_camera_violations.csv` | [Speed Camera Violations](https://data.cityofchicago.org/d/hhkd-xvj4) | `hhkd-xvj4` | Original CSV manually exported; programmatic retrieval of current data supported by `script/download_data.py` |
| `service_requests.csv` | [311 Service Requests](https://data.cityofchicago.org/d/v6vf-nfxy) | `v6vf-nfxy` | **Manually downloaded after filtering to CDOT requests; intentionally excluded from the automated download script** |

The original files were downloaded on **November 15, 2026**. The group stores these exact snapshots with Git Large File Storage (Git LFS). Do **not** overwrite them with later exports.

## Manual acquisition of the 311 Service Requests dataset

The unfiltered City of Chicago 311 dataset includes many types of service requests unrelated to this project, such as aviation noise, leaf removal, and waste complaints. We filtered the dataset to requests belonging to **CDOT – Department of Transportation**, to focus on transportation-related issues such as potholes, street signs, and road repairs.

The procedure used was:

1. Open the City's [311 Service Requests dataset](https://data.cityofchicago.org/d/v6vf-nfxy).
2. Filter the **`OWNER_DEPARTMENT`** field to **`CDOT - Department of Transportation`**.
3. Export the filtered result as CSV.
4. Store the resulting file in this repository at **`data/service_requests.csv`**.

The dataset includes street addresses, although the street number, direction, and name are not necessarily separate fields. **The 311 file is provided directly in the repository** because exporting this very large filtered dataset through an API script was slow and unreliable. As agreed with the instructor, the automated acquisition script does not attempt to download 311 requests. The procedure above documents the manual collection and filter.

A new export from the live City of Chicago website may not match the November snapshot because the underlying dataset changes. For the **exact dataset used for our project**, retrieve the Git LFS version in `data/service_requests.csv` and verify its checksum.

## Reproduce the exact project inputs

Requirements: Git, Git LFS, and Python 3.10 or newer. From a terminal:

```powershell
git clone https://github.com/Anvith11/ABAS_IS_477.git
cd ABAS_IS_477
git lfs install
git lfs pull
python script/check_integrity.py --verify
```

The integrity script checks **all three original datasets**, including the manually filtered 311 CSV, against SHA-256 fingerprints stored in `checksums.sha256`. It must print `OK` for:

- `data/traffic_crashes.csv`
- `data/speed_camera_violations.csv`
- `data/service_requests.csv`

**Do not run `--record` when reproducing the project.** That option creates the baseline checksum file and is not needed by reviewers.

## Optional: acquire *current* Traffic Crashes and Speed Camera Violations data

`script/download_data.py` automatically downloads **only the first two datasets** from the City's export API:

```powershell
python -m pip install -r requirements.txt
python script/download_data.py
```

The script saves new files at `downloads/traffic_crashes_current.csv` and `downloads/speed_camera_violations_current.csv` and writes `downloads/download_manifest.json` with source information, file sizes, and SHA-256 hashes. It keeps existing completed downloads unless called with `--overwrite`. The `downloads/` folder is excluded from Git by `.gitignore`.

**This optional script does not retrieve 311 Service Requests** and does not overwrite any original `data/` files. It may take time to transfer large current CSVs, and the resulting records will not necessarily match the historical project snapshots.

## Repository organization and limitations

- `data/` — Original project CSVs, including the manually filtered `service_requests.csv` (stored using Git LFS)
- `script/` — Automated acquisition for two datasets, SHA-256 integrity checking for all three, and other group scripts
- `docs/` — Methodology and reproducibility instructions
- `checksums.sha256` — Recorded SHA-256 fingerprints for the three frozen project CSVs
- `requirements.txt` — Python dependency for the optional download script
- `.gitignore` — Prevents accidental commits of new files in `downloads/`
- `downloads/` — Optional current API exports; not part of the committed historical project inputs

SHA-256 checks verify that the original CSVs are unchanged at the byte level; they do not establish whether the City of Chicago's underlying data is accurate. The source data is updated over time, so the Git LFS files and corresponding repository commit are authoritative for reproducing this project's analysis.

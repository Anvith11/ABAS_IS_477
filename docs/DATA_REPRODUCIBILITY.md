# Chicago data acquisition and reproducibility

## Source datasets

Our IS 477 project uses three CSV datasets obtained from the [City of Chicago Data Portal](https://data.cityofchicago.org/):

| File in `data/` | Source | Dataset ID | Scope |
|---|---|---|---|
| `traffic_crashes.csv` | https://data.cityofchicago.org/d/85ca-t3if | `85ca-t3if` | Chicago traffic crashes |
| `speed_camera_violations.csv` | https://data.cityofchicago.org/d/hhkd-xvj4 | `hhkd-xvj4` | Speed camera violations |
| `service_requests.csv` | https://data.cityofchicago.org/d/v6vf-nfxy | `v6vf-nfxy` | Only requests where `owner_department = 'CDOT - Department of Transportation'` |

The project files in `data/` are frozen copies of the original November 15, 2026 exports. The 311 Service Requests dataset was filtered to **CDOT - Department of Transportation** requests, such as potholes, signage issues, and road repairs, rather than using all 311 service requests. The source records include street address information, but the address components are not necessarily separated into distinct columns.

These three original CSV files are versioned with **Git Large File Storage (Git LFS)**. They should not be overwritten by future downloads.

## Requirements

- Git and Git LFS
- Python 3.10 or newer
- Python packages listed in `requirements.txt`

## Reproduce the original project inputs

From a terminal, clone the repository and obtain its stored datasets:

```powershell
git clone https://github.com/Anvith11/ABAS_IS_477.git
cd ABAS_IS_477
git lfs install
git lfs pull
```

Verify that the datasets match the original files:

```powershell
python script/check_integrity.py --verify
```

The script should report `OK` for each of these files:

- `data/traffic_crashes.csv`
- `data/speed_camera_violations.csv`
- `data/service_requests.csv`

It compares each file's SHA-256 checksum with the values committed in `checksums.sha256`. A successful check means the bytes match the recorded project snapshot. It does not establish that the city's underlying records are error-free.

**Do not run `--record` when reproducing the original snapshot.** That command creates or replaces the reference checksums and is intended only for the person initially establishing the baseline.

## Optional: acquire current data from the City of Chicago

To demonstrate the data acquisition procedure or obtain current records, install the Python dependency and run:

```powershell
python -m pip install -r requirements.txt
python script/download_data.py
```

The script fetches the current Traffic Crashes and Speed Camera Violations datasets from the City of Chicago export APIs. For 311 Service Requests, it uses the official API with the filter `owner_department = 'CDOT - Department of Transportation'`, retrieves the matching rows in batches, and saves its progress so an interrupted download can resume. The default page size for 311 is 10,000 rows.

The live files go into the **`downloads/`** directory; they do not replace the original files in `data/`. After a complete download, the script writes `downloads/download_manifest.json` containing file source information, sizes, SHA-256 hashes, and retrieval metadata. Running the script again keeps completed files unless `--overwrite` is specified.

For a limited test that downloads a single page of CDOT service requests and saves its progress:

```powershell
python script/download_data.py --test-311
```

**The full CDOT 311 download is large and may be slow or encounter temporary server errors.** It is not required to recreate the original project inputs, because those files are already stored through Git LFS. The optional API download is for repeating the *acquisition process* or obtaining newer data.

## Reproducibility limitations

- **Exact original input reproduction:** Clone the repository at the relevant Git commit, pull the Git LFS files, and run `python script/check_integrity.py --verify`.
- **Acquisition procedure reproduction:** Run `python script/download_data.py` to request current data from the same official Chicago sources, including the CDOT filter for 311 requests.
- **Historical differences:** The city updates its datasets. A new download may contain different records, columns, ordering, or formatting, and is **not expected** to match the SHA-256 checksums of the frozen November 2026 files. Queries performed while the source is changing may also not represent an immutable point-in-time snapshot.
- **Redistribution:** The source datasets are publicly listed on the City of Chicago Data Portal. Review any applicable data-use terms and privacy considerations before redistributing original data.

## Repository organization

- `data/` — Original project CSV inputs, stored using Git LFS
- `script/` — Data acquisition, integrity checking, and the group's other scripts
- `docs/` — Methodology and reproducibility instructions
- `checksums.sha256` — SHA-256 hashes of the original three CSV inputs
- `requirements.txt` — Python package dependencies for acquisition
- `.gitignore` — Excludes newly downloaded files under `downloads/` from Git
- `downloads/` — Current, regenerable API downloads (not committed)

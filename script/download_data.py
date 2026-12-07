"""Reproducibly acquire Chicago traffic data and CDOT-only 311 requests.

From the ABAS_IS_477 repository root:
    python -m pip install -r requirements.txt
    python script/download_data.py --test-311
    python script/download_data.py

Live data goes into downloads/ and NEVER overwrites the frozen data/ CSVs.
The CDOT 311 file is retrieved in resumable keyset pages, not slow OFFSET pages.
"""

import argparse
import csv
import hashlib
import io
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT / "downloads"
BASE_URL = "https://data.cityofchicago.org"
DEPARTMENT = "CDOT - Department of Transportation"
DATASETS = [
    ("traffic_crashes_current.csv", "Traffic Crashes - Crashes", "85ca-t3if"),
    ("speed_camera_violations_current.csv", "Speed Camera Violations", "hhkd-xvj4"),
    ("311_service_requests_current.csv", "311 Service Requests (CDOT only)", "v6vf-nfxy"),
]


def make_session():
    session = requests.Session()
    retries = Retry(
        total=4,
        backoff_factor=2,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
        respect_retry_after_header=True,
    )
    session.mount("https://", HTTPAdapter(max_retries=retries))
    session.headers.update({"User-Agent": "IS477-Chicago-data-reproducibility/1.2"})
    return session


def sha256_file(path):
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(4 * 1024 * 1024), b""):
            digest.update(chunk)
            size += len(chunk)
    return digest.hexdigest(), size


def download_full_csv(session, target, dataset_id):
    url = f"{BASE_URL}/api/v3/views/{dataset_id}/export.csv"
    partial = target.with_name(target.name + ".part")
    try:
        print(f"Downloading {target.name} ...", flush=True)
        with session.get(url, params={"accessType": "DOWNLOAD"}, stream=True,
                         timeout=(30, 180)) as response:
            response.raise_for_status()
            content_type = response.headers.get("Content-Type", "").lower()
            if "text/html" in content_type or "application/json" in content_type:
                raise ValueError(f"Unexpected response type: {content_type}")
            with partial.open("wb") as output:
                for chunk in response.iter_content(chunk_size=4 * 1024 * 1024):
                    if chunk:
                        output.write(chunk)
        if partial.stat().st_size == 0:
            raise ValueError("Download returned an empty file")
        with partial.open("rb") as source:
            prefix = source.read(128).lstrip().lower()
        if prefix.startswith((b"<!doctype html", b"<html", b'{"error"')):
            raise ValueError("Server returned an error message instead of a CSV file")
        os.replace(partial, target)
    except Exception:
        partial.unlink(missing_ok=True)
        raise
    return url + "?accessType=DOWNLOAD", None


def save_progress(progress_file, state):
    temp = progress_file.with_suffix(progress_file.suffix + ".tmp")
    temp.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    os.replace(temp, progress_file)


def get_cdot_page(session, url, page_size, cursor):
    """Return raw CSV for the next page; sr_number must be a unique, stable key."""
    where = f"owner_department = '{DEPARTMENT}'"
    if cursor is not None:
        # Escape quotes for safe Socrata string literals.
        safe_cursor = cursor.replace("'", "''")
        where += f" AND sr_number > '{safe_cursor}'"
    params = {"$where": where, "$order": "sr_number ASC", "$limit": page_size}
    with session.get(url, params=params, timeout=(30, 180)) as response:
        response.raise_for_status()
        content_type = response.headers.get("Content-Type", "").lower()
        if "text/html" in content_type or "application/json" in content_type:
            raise ValueError(f"311 API returned {content_type}, not CSV")
        return response.content.decode("utf-8-sig")


def download_cdot_csv(session, target, page_size, max_pages=None):
    """Keyset pagination + saved checkpoint: no OFFSET and no lost completed pages."""
    url = f"{BASE_URL}/resource/v6vf-nfxy.csv"
    partial = target.with_name(target.name + ".part")
    progress_file = target.with_name(target.name + ".progress.json")

    if progress_file.exists():
        if not partial.exists():
            raise ValueError(f"Missing {partial.name} for saved progress; restore it or delete {progress_file.name}")
        state = json.loads(progress_file.read_text(encoding="utf-8"))
        if state.get("dataset_id") != "v6vf-nfxy" or state.get("department") != DEPARTMENT:
            raise ValueError("311 saved progress does not match this dataset/filter")
        recorded_bytes = state["byte_length"]
        if partial.stat().st_size < recorded_bytes:
            raise ValueError("Partial 311 file is smaller than its saved checkpoint")
        # If a prior run stopped in the middle of appending a page, rewind to its last checkpoint.
        with partial.open("r+b") as saved_file:
            saved_file.truncate(recorded_bytes)
        print(f"Resuming 311 download at {state['rows']:,} saved records", flush=True)
    else:
        if partial.exists():
            raise ValueError(f"Found {partial.name} without a checkpoint; do not overwrite it automatically")
        state = {
            "dataset_id": "v6vf-nfxy", "department": DEPARTMENT,
            "header": None, "cursor": None, "rows": 0, "byte_length": 0,
        }
        print(f"Downloading CDOT 311 requests ({page_size:,} records per page; resumable) ...", flush=True)

    pages = 0
    while True:
        data = get_cdot_page(session, url, page_size, state["cursor"])
        reader = csv.reader(io.StringIO(data, newline=""))
        header = next(reader, None)
        if header is None:
            if state["rows"] == 0:
                raise ValueError("311 API returned no header or records")
            records = []
        else:
            fields = [column.strip().lower() for column in header]
            if "owner_department" not in fields or "sr_number" not in fields:
                raise ValueError("311 response lacks OWNER_DEPARTMENT or SR_NUMBER")
            if state["header"] is not None and header != state["header"]:
                raise ValueError("311 column names changed during the download")
            owner_index = fields.index("owner_department")
            number_index = fields.index("sr_number")
            records = []
            last = state["cursor"]
            for row in reader:
                if not row:
                    continue
                if len(row) != len(header):
                    raise ValueError("Malformed 311 CSV row")
                if row[owner_index] != DEPARTMENT:
                    raise ValueError(f"Expected CDOT, got {row[owner_index]!r}")
                new_cursor = row[number_index]
                if not new_cursor or (last is not None and new_cursor <= last):
                    raise ValueError("SR_NUMBER must be nonempty and strictly increasing; stopped to avoid skipping rows")
                last = new_cursor
                records.append(row)
        if len(records) > page_size:
            raise ValueError("311 API returned more records than requested")

        # Build one complete page in memory; append it only once it has fully passed validation.
        page_buffer = io.StringIO(newline="")
        writer = csv.writer(page_buffer, lineterminator="\n")
        if state["header"] is None and header is not None:
            writer.writerow(header)
        writer.writerows(records)
        payload = page_buffer.getvalue().encode("utf-8")
        with partial.open("ab") as output:
            output.write(payload)
            output.flush()
            os.fsync(output.fileno())

        state["byte_length"] += len(payload)
        if state["header"] is None:
            state["header"] = header
        if records:
            state["cursor"] = records[-1][number_index]
        state["rows"] += len(records)
        save_progress(progress_file, state)
        pages += 1
        print(f"  Saved {state['rows']:,} CDOT records (resumable)", flush=True)

        if len(records) < page_size:
            if state["rows"] == 0:
                raise ValueError("311 query returned no CDOT records; check the filter")
            os.replace(partial, target)
            progress_file.unlink(missing_ok=True)
            print(f"Completed 311 download: {state['rows']:,} records", flush=True)
            return url, state["rows"], True
        if max_pages is not None and pages >= max_pages:
            print("Test successful: saved one page. Run without --test-311 to resume.", flush=True)
            return url, state["rows"], False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--overwrite", action="store_true", help="Re-download completed files from scratch")
    parser.add_argument("--page-size", type=int, default=10_000,
                        help="CDOT 311 records per request (default: 10000)")
    parser.add_argument("--test-311", action="store_true",
                        help="Download one CDOT 311 page, save it, and pause so you can test safely")
    args = parser.parse_args()
    if args.page_size < 1 or args.page_size > 50_000:
        parser.error("--page-size must be between 1 and 50000")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    session = make_session()
    metadata = []
    try:
        for filename, title, dataset_id in DATASETS:
            target = OUTPUT_DIR / filename
            if args.test_311 and dataset_id != "v6vf-nfxy":
                continue
            if target.exists() and not args.overwrite:
                print(f"Already downloaded; keeping {filename}", flush=True)
                url = (f"{BASE_URL}/resource/v6vf-nfxy.csv" if dataset_id == "v6vf-nfxy"
                       else f"{BASE_URL}/api/v3/views/{dataset_id}/export.csv?accessType=DOWNLOAD")
                rows = None
                downloaded_now = False
            else:
                if dataset_id == "v6vf-nfxy":
                    if args.overwrite:
                        # Intentionally reset a previous download when user explicitly requests it.
                        target.unlink(missing_ok=True)
                        target.with_name(target.name + ".part").unlink(missing_ok=True)
                        target.with_name(target.name + ".progress.json").unlink(missing_ok=True)
                    url, rows, complete = download_cdot_csv(
                        session, target, args.page_size, max_pages=1 if args.test_311 else None
                    )
                    if not complete:
                        return 0  # A test page is saved; the full download has not finished.
                else:
                    url, rows = download_full_csv(session, target, dataset_id)
                downloaded_now = True

            sha256, size = sha256_file(target)
            print(f"Saved/verified downloads/{filename} ({size:,} bytes)", flush=True)
            metadata.append({
                "dataset": title,
                "dataset_id": dataset_id,
                "source_url": f"{BASE_URL}/d/{dataset_id}",
                "api_url": url,
                "filter": f"owner_department = '{DEPARTMENT}'" if dataset_id == "v6vf-nfxy" else None,
                "local_file": f"downloads/{filename}",
                "downloaded_in_this_run": downloaded_now,
                "retrieved_at_utc": datetime.now(timezone.utc).isoformat() if downloaded_now else None,
                "size_bytes": size,
                "row_count_in_this_run": rows,
                "sha256": sha256,
            })
    except (requests.RequestException, OSError, ValueError, csv.Error, UnicodeError) as error:
        print(f"Download failed: {error}", file=sys.stderr)
        print("Completed 311 pages remain saved. Re-run the same command to resume.", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nInterrupted. Previously saved 311 pages will be reused next time.", file=sys.stderr)
        return 130
    finally:
        session.close()

    manifest = OUTPUT_DIR / "download_manifest.json"
    manifest.write_text(json.dumps({
        "note": "Live Chicago records change; this run is NOT an immutable historical snapshot.",
        "files": metadata,
    }, indent=2) + "\n", encoding="utf-8")
    print("Success: three files available. Wrote downloads/download_manifest.json.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

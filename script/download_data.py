"""Download current City of Chicago Traffic Crashes and Speed Camera Violations data.

Run from the ABAS_IS_477 project root:
    python -m pip install -r requirements.txt
    python script/download_data.py

The project's CDOT-filtered 311 Service Requests data was manually exported
from the City of Chicago Data Portal. It is already committed as the frozen
Git LFS file data/service_requests.csv and is intentionally NOT downloaded
by this script. See docs/DATA_REPRODUCIBILITY.md for the acquisition method.

Live downloads go to downloads/; the original data/ files are never modified.
"""

import argparse
import hashlib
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

# Only these two sources are acquired programmatically. 311 is documented manual data.
DATASETS = [
    ("traffic_crashes_current.csv", "Traffic Crashes - Crashes", "85ca-t3if"),
    ("speed_camera_violations_current.csv", "Speed Camera Violations", "hhkd-xvj4"),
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
    session.headers.update({"User-Agent": "IS477-Chicago-data-reproducibility/1.3"})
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
        with session.get(
            url, params={"accessType": "DOWNLOAD"}, stream=True, timeout=(30, 180)
        ) as response:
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
            raise ValueError("Server returned an error page instead of CSV")
        os.replace(partial, target)
    except Exception:
        partial.unlink(missing_ok=True)
        raise
    return url + "?accessType=DOWNLOAD"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--overwrite", action="store_true", help="Re-download the two current CSVs"
    )
    args = parser.parse_args()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    session = make_session()
    metadata = []
    try:
        for filename, title, dataset_id in DATASETS:
            target = OUTPUT_DIR / filename
            api_url = f"{BASE_URL}/api/v3/views/{dataset_id}/export.csv?accessType=DOWNLOAD"
            downloaded_now = not target.exists() or args.overwrite
            if downloaded_now:
                api_url = download_full_csv(session, target, dataset_id)
            else:
                print(f"Already downloaded; keeping {filename}", flush=True)
            sha256, size = sha256_file(target)
            print(f"Saved/verified downloads/{filename} ({size:,} bytes)", flush=True)
            metadata.append({
                "dataset": title,
                "dataset_id": dataset_id,
                "source_url": f"{BASE_URL}/d/{dataset_id}",
                "api_url": api_url,
                "local_file": f"downloads/{filename}",
                "downloaded_in_this_run": downloaded_now,
                "retrieved_at_utc": (
                    datetime.now(timezone.utc).isoformat() if downloaded_now else None
                ),
                "size_bytes": size,
                "sha256": sha256,
            })
    except (requests.RequestException, OSError, ValueError) as error:
        print(f"Download failed: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nDownload interrupted. Original data/ files are unchanged.", file=sys.stderr)
        return 130
    finally:
        session.close()

    manifest = OUTPUT_DIR / "download_manifest.json"
    manifest.write_text(
        json.dumps({
            "note": "These are current Chicago exports, not the original November 2026 snapshots.",
            "manual_311_snapshot": "data/service_requests.csv (not downloaded by this script)",
            "files": metadata,
        }, indent=2) + "\n", encoding="utf-8",
    )
    print("Success: two current CSVs available. Wrote downloads/download_manifest.json.")
    print("CDOT 311 remains in data/service_requests.csv (manual original; not downloaded).")
    return 0


if __name__ == "__main__":
    sys.exit(main())

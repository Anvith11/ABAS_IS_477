"""Create or verify SHA-256 checksums for the project's frozen CSV snapshots.

Usage (from repository root):
  python scripts/check_integrity.py --record   # run ONCE and commit checksums.sha256
  python scripts/check_integrity.py --verify   # anyone can verify their clone

No third-party packages required.
"""

import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "checksums.sha256"
FILES = [
    "data/service_requests.csv",
    "data/speed_camera_violations.csv",
    "data/traffic_crashes.csv",
]


def sha256_file(path: Path) -> str:
    sha = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(4 * 1024 * 1024), b""):
            sha.update(block)
    return sha.hexdigest()


def find_file(relative_path: str) -> Path:
    path = ROOT / relative_path
    if not path.is_file():
        raise FileNotFoundError(f"Missing {relative_path}. Clone repository and run 'git lfs pull'.")
    with path.open("rb") as file:
        if file.read(50).startswith(b"version https://git-lfs.github.com/spec/v1"):
            raise ValueError(f"{relative_path} is a Git LFS pointer, not the real CSV. Run 'git lfs pull'.")
    return path


def record():
    if MANIFEST.exists():
        raise FileExistsError("checksums.sha256 already exists. Do not overwrite the original baseline.")
    records = []
    for filename in FILES:
        path = find_file(filename)
        sha = sha256_file(path)
        print(f"{sha}  {filename} ({path.stat().st_size:,} bytes)")
        records.append(f"{sha}  {filename}\n")
    MANIFEST.write_text("".join(records), encoding="utf-8")
    print("Created checksums.sha256. Commit it alongside the data.")


def verify():
    if not MANIFEST.is_file():
        raise FileNotFoundError("checksums.sha256 missing. The original data owner must run --record and commit it.")
    expected = {}
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            digest, filename = line.split("  ", 1)
        except ValueError as error:
            raise ValueError(f"Malformed checksum entry: {line!r}") from error
        if len(digest) != 64 or any(ch not in "0123456789abcdef" for ch in digest):
            raise ValueError(f"Invalid SHA-256 in manifest for {filename}")
        if filename in expected:
            raise ValueError(f"Duplicate file in checksum manifest: {filename}")
        expected[filename] = digest
    if set(expected) != set(FILES):
        raise ValueError("Manifest file list does not match the project's three expected CSVs.")
    success = True
    for filename in FILES:
        actual = sha256_file(find_file(filename))
        matches = actual == expected[filename]
        print(f"{'OK' if matches else 'FAIL'}: {filename}")
        if not matches:
            print(f"  expected: {expected[filename]}\n  actual:   {actual}")
            success = False
    if not success:
        raise ValueError("Integrity check FAILED: at least one file differs from the committed snapshot.")
    print("All three datasets match the original committed snapshot.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--record", action="store_true", help="Record original snapshot hashes once")
    group.add_argument("--verify", action="store_true", help="Verify original snapshots against recorded hashes")
    args = parser.parse_args()
    try:
        if args.record:
            record()
        else:
            verify()
    except (OSError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

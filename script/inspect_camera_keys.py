import csv
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
(ROOT / "reports/cleaning").mkdir(parents=True, exist_ok=True)

source = ROOT / "cleaned_data" / "speed_camera_violations.csv"

keys = Counter()
address_ids = defaultdict(set)

with open(source, encoding="utf-8", newline="") as file:
    for row in csv.DictReader(file):
        camera = row["CAMERA ID"].strip()
        address = row["ADDRESS"].strip()
        date = row["VIOLATION DATE"].strip()

        if camera:
            keys[(camera, date)] += 1
            address_ids[address].add(camera)

results = []

with open(source, encoding="utf-8", newline="") as file:
    for row in csv.DictReader(file):
        camera = row["CAMERA ID"].strip()
        address = row["ADDRESS"].strip()
        date = row["VIOLATION DATE"].strip()

        if not camera:
            issue = "Missing camera ID"
        elif keys[(camera, date)] > 1:
            issue = "Repeated camera-date key"
        else:
            continue

        results.append([
            issue,
            camera,
            address,
            date,
            row["VIOLATIONS"],
            row["LATITUDE"],
            row["LONGITUDE"],
            "; ".join(sorted(address_ids[address]))
        ])

output = ROOT / 'reports/cleaning/camera_key_issues.csv'

with open(output, "w", encoding="utf-8", newline="") as file:
    writer = csv.writer(file)

    writer.writerow([
        "Issue",
        "Camera ID",
        "Address",
        "Violation Date",
        "Violations",
        "Latitude",
        "Longitude",
        "Possible Camera IDs"
    ])

    writer.writerows(results)

print("Records flagged:", len(results))
print("Results saved to reports/cleaning/camera_key_issues.csv")
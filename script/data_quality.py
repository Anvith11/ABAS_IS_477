import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
(ROOT / "reports/quality").mkdir(parents=True, exist_ok=True)

datasets = [
    "traffic_crashes.csv",
    "speed_camera_violations.csv",
    "service_requests.csv"
]

results = []


for dataset in datasets:
    file_path = ROOT / "data" / dataset

    print("\nAnalyzing:", dataset, flush=True)

    with open(file_path, encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)
        columns = next(reader)

        missing = [0] * len(columns)
        total_rows = 0

        for row in reader:
            if len(row) != len(columns):
                raise ValueError(f"Unexpected row length in {dataset}")

            total_rows += 1

            for i, value in enumerate(row):
                if not value.strip():
                    missing[i] += 1

        print("Total records:", total_rows)
        print("Total columns:", len(columns))

        for column, count in zip(columns, missing):
            percentage = count / total_rows * 100 if total_rows else 0

            results.append([
                dataset,
                column,
                total_rows,
                count,
                round(percentage, 2)
            ])

        print("Completeness assessment finished.")


output_path = ROOT / 'reports/quality/completeness_report.csv'

with open(output_path, "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)

    writer.writerow([
        "Dataset",
        "Column",
        "Total Records",
        "Missing Values",
        "Missing Percentage"
    ])

    writer.writerows(results)

print("\nResults saved to reports/quality/completeness_report.csv")



def valid_count(value):
    number = float(value)
    return number >= 0 and number.is_integer()


accuracy_results = []

for dataset in datasets:

    print("\nChecking accuracy:", dataset, flush=True)

    checks = {
        "LATITUDE": lambda x: -90 <= float(x) <= 90,
        "LONGITUDE": lambda x: -180 <= float(x) <= 180
    }

    if dataset == "traffic_crashes.csv":
        checks["POSTED_SPEED_LIMIT"] = valid_count
        checks["INJURIES_TOTAL"] = valid_count

    elif dataset == "speed_camera_violations.csv":
        checks["VIOLATIONS"] = valid_count

    elif dataset == "service_requests.csv":
        checks["OWNER_DEPARTMENT"] = (
            lambda x: x == "CDOT - Department of Transportation"
        )

    checked = {column: 0 for column in checks}
    invalid = {column: 0 for column in checks}

    file_path = ROOT / "data" / dataset

    with open(file_path, encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            for column, check in checks.items():
                value = row[column].strip()

                if not value:
                    continue

                checked[column] += 1

                try:
                    if not check(value):
                        invalid[column] += 1
                except ValueError:
                    invalid[column] += 1

    for column in checks:
        accuracy_results.append([
            dataset,
            column,
            checked[column],
            invalid[column]
        ])

        print(column, "- Invalid values:", invalid[column])


output_path = ROOT / 'reports/quality/accuracy_report.csv'

with open(output_path, "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)

    writer.writerow([
        "Dataset",
        "Column",
        "Nonmissing Values Checked",
        "Invalid Values"
    ])

    writer.writerows(accuracy_results)

print("\nResults saved to reports/quality/accuracy_report.csv")


from datetime import datetime, date

date_columns = {
    "traffic_crashes.csv": "CRASH_DATE",
    "speed_camera_violations.csv": "VIOLATION DATE",
    "service_requests.csv": "CREATED_DATE"
}

snapshot_date = date(2026, 11, 15)

def parse_date(value):
    try:
        return datetime.fromisoformat(value).date()
    except ValueError:
        pass

    formats = [
        "%m/%d/%Y %I:%M:%S %p",
        "%m/%d/%Y",
        "%m/%d/%Y %H:%M:%S",
        "%Y-%m-%d"
    ]

    for fmt in formats:
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue

    return None


timeliness_results = []

for dataset in datasets:

    print("\nChecking timeliness:", dataset, flush=True)

    column = date_columns[dataset]
    earliest = None
    latest = None
    missing = 0
    invalid = 0
    after_snapshot = 0
    total = 0

    file_path = ROOT / "data" / dataset

    with open(file_path, encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            total += 1
            value = row[column].strip()

            if not value:
                missing += 1
                continue

            parsed = parse_date(value)

            if parsed is None:
                invalid += 1
                continue

            if earliest is None or parsed < earliest:
                earliest = parsed

            if latest is None or parsed > latest:
                latest = parsed

            if parsed > snapshot_date:
                after_snapshot += 1

    timeliness_results.append([
        dataset,
        column,
        total,
        earliest,
        latest,
        missing,
        invalid,
        after_snapshot
    ])

    print("Earliest date:", earliest)
    print("Latest date:", latest)
    print("Missing dates:", missing)
    print("Invalid dates:", invalid)
    print("Dates after snapshot:", after_snapshot)


output_path = ROOT / 'reports/quality/timeliness_report.csv'

with open(output_path, "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)

    writer.writerow([
        "Dataset",
        "Date Column",
        "Total Records",
        "Earliest Date",
        "Latest Date",
        "Missing Dates",
        "Invalid Dates",
        "Dates After Snapshot"
    ])

    writer.writerows(timeliness_results)

print("\nResults saved to reports/quality/timeliness_report.csv")

from collections import Counter

consistency_results = []
invalid_violation_values = Counter()

address_columns = {
    "traffic_crashes.csv": "STREET_NAME",
    "speed_camera_violations.csv": "ADDRESS",
    "service_requests.csv": "STREET_ADDRESS"
}

for dataset in datasets:

    print("\nChecking consistency:", dataset, flush=True)

    seen = set()
    repeated = 0
    missing_keys = 0
    total = 0
    address_count = 0
    inconsistent_case = 0
    extra_whitespace = 0

    file_path = ROOT / "data" / dataset
    address_column = address_columns[dataset]

    with open(file_path, encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            total += 1

            if dataset == "traffic_crashes.csv":
                key = row["CRASH_RECORD_ID"].strip()

            elif dataset == "speed_camera_violations.csv":
                camera = row["CAMERA ID"].strip()
                violation_date = parse_date(
                    row["VIOLATION DATE"].strip()
                )

                key = (
                    (camera, violation_date)
                    if camera and violation_date else None
                )

                value = row["VIOLATIONS"].strip()

                if value:
                    try:
                        if not valid_count(value):
                            invalid_violation_values[value] += 1
                    except ValueError:
                        invalid_violation_values[value] += 1

            else:
                key = row["SR_NUMBER"].strip()

            if not key:
                missing_keys += 1
            elif key in seen:
                repeated += 1
            else:
                seen.add(key)

            address = row[address_column]

            if address.strip():
                address_count += 1

                if address != address.upper():
                    inconsistent_case += 1

                if address != " ".join(address.split()):
                    extra_whitespace += 1

    consistency_results.extend([
        [dataset, "Repeated record keys",
         total - missing_keys, repeated],

        [dataset, "Missing record keys",
         total, missing_keys],

        [dataset, "Non-uppercase addresses",
         address_count, inconsistent_case],

        [dataset, "Extra address whitespace",
         address_count, extra_whitespace]
    ])

    print("Repeated record keys:", repeated)
    print("Missing record keys:", missing_keys)
    print("Non-uppercase addresses:", inconsistent_case)
    print("Extra address whitespace:", extra_whitespace)

    del seen


output_path = ROOT / 'reports/quality/consistency_report.csv'

with open(output_path, "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)

    writer.writerow([
        "Dataset",
        "Quality Check",
        "Records Checked",
        "Flagged Records"
    ])

    writer.writerows(consistency_results)

print("\nInvalid speed camera violation values:")

for value, count in invalid_violation_values.items():
    print(repr(value), ":", count)

print("\nResults saved to reports/quality/consistency_report.csv")
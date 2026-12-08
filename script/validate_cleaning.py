import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
(ROOT / "reports/cleaning").mkdir(parents=True, exist_ok=True)
(ROOT / "reports/quality").mkdir(parents=True, exist_ok=True)

datasets = {
    "traffic_crashes.csv": "STREET_NAME",
    "speed_camera_violations.csv": "ADDRESS",
    "service_requests.csv": "STREET_ADDRESS"
}

original_counts = {}

with open(ROOT / 'reports/quality/completeness_report.csv',
          encoding="utf-8") as file:
    for row in csv.DictReader(file):
        original_counts[row["Dataset"]] = int(row["Total Records"])

results = []

for dataset, address_column in datasets.items():

    print("\nValidating:", dataset, flush=True)

    total = 0
    capitalization = 0
    whitespace = 0
    invalid_violations = 0

    file_path = ROOT / "cleaned_data" / dataset

    with open(file_path, encoding="utf-8-sig", newline="") as file:

        reader = csv.DictReader(file)

        for row in reader:

            total += 1
            address = row[address_column]

            if address != address.upper():
                capitalization += 1

            if address != " ".join(address.split()):
                whitespace += 1

            if dataset == "speed_camera_violations.csv":

                try:
                    number = float(row["VIOLATIONS"])

                    if not (number >= 0 and number.is_integer()):
                        invalid_violations += 1

                except ValueError:
                    invalid_violations += 1

    original = original_counts[dataset]

    passed = (
        total == original
        and capitalization == 0
        and whitespace == 0
        and invalid_violations == 0
    )

    results.append([
        dataset,
        original,
        total,
        capitalization,
        whitespace,
        invalid_violations,
        "PASS" if passed else "FAIL"
    ])

    print("Original records:", original)
    print("Cleaned records:", total)
    print("Capitalization issues remaining:", capitalization)
    print("Whitespace issues remaining:", whitespace)
    print("Invalid violation counts remaining:", invalid_violations)
    print("Validation:", "PASS" if passed else "FAIL")

with open(ROOT / 'reports/cleaning/post_cleaning_report.csv',
          "w", encoding="utf-8", newline="") as file:

    writer = csv.writer(file)

    writer.writerow([
        "Dataset",
        "Original Records",
        "Cleaned Records",
        "Remaining Capitalization Issues",
        "Remaining Whitespace Issues",
        "Remaining Invalid Violation Counts",
        "Validation Status"
    ])

    writer.writerows(results)

print("\nResults saved to reports/cleaning/post_cleaning_report.csv")
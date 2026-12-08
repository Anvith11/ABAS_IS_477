import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
(ROOT / "reports/cleaning").mkdir(parents=True, exist_ok=True)

output_folder = ROOT / "cleaned_data"
output_folder.mkdir(exist_ok=True)

datasets = {
    "traffic_crashes.csv": "STREET_NAME",
    "speed_camera_violations.csv": "ADDRESS",
    "service_requests.csv": "STREET_ADDRESS"
}

results = []

for dataset, address_column in datasets.items():

    print("\nCleaning:", dataset, flush=True)

    input_path = ROOT / "data" / dataset
    output_path = output_folder / dataset

    total_rows = 0
    capitalization_fixed = 0
    whitespace_fixed = 0
    violations_fixed = 0

    with open(input_path, encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)

        with open(output_path, "w", encoding="utf-8", newline="") as target:
            writer = csv.DictWriter(
                target,
                fieldnames=reader.fieldnames
            )

            writer.writeheader()

            for row in reader:
                total_rows += 1

                address = row[address_column]

                if address != address.upper():
                    capitalization_fixed += 1

                if address != " ".join(address.split()):
                    whitespace_fixed += 1

                row[address_column] = " ".join(
                    address.upper().split()
                )

                if dataset == "speed_camera_violations.csv":
                    value = row["VIOLATIONS"].strip()

                    if re.fullmatch(
                        r"[0-9]{1,3}(,[0-9]{3})+",
                        value
                    ):
                        row["VIOLATIONS"] = value.replace(",", "")
                        violations_fixed += 1

                writer.writerow(row)

    results.append([
        dataset,
        total_rows,
        capitalization_fixed,
        whitespace_fixed,
        violations_fixed
    ])

    print("Records retained:", total_rows)
    print("Capitalization fixed:", capitalization_fixed)
    print("Whitespace fixed:", whitespace_fixed)
    print("Violation counts fixed:", violations_fixed)

with open(
    ROOT / 'reports/cleaning/cleaning_report.csv',
    "w",
    encoding="utf-8",
    newline=""
) as file:

    writer = csv.writer(file)

    writer.writerow([
        "Dataset",
        "Records Retained",
        "Capitalization Fixed",
        "Whitespace Fixed",
        "Violation Counts Fixed"
    ])

    writer.writerows(results)

print("\nCleaning completed.")
print("Cleaned datasets saved in cleaned_data/")
print("Report saved in reports/cleaning/cleaning_report.csv")

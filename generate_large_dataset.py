import csv
import random
from pathlib import Path

BASE_DATASET = Path("data/schemes.csv")
OUTPUT_DATASET = Path("data/schemes_large.csv")
TARGET_ROWS = 100

STATE_VARIANTS = [
    "Maharashtra", "Uttar Pradesh", "Karnataka", "Tamil Nadu", "Gujarat",
    "Rajasthan", "Bihar", "West Bengal", "Kerala", "Andhra Pradesh",
    "Odisha", "Punjab", "Madhya Pradesh", "Telangana", "Assam", "All"
]

CATEGORY_VARIANTS = [
    "Agriculture", "Student", "Women", "Health", "Business", "Youth", "Labor",
    "Housing", "Elderly", "Energy", "Rural Development", "Employment", "Sanitation"
]


def read_rows(path: Path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def build_large_dataset(base_rows, target_rows):
    output = []
    base_count = len(base_rows)
    for i in range(target_rows):
        template = base_rows[i % base_count].copy()
        state = random.choice(STATE_VARIANTS)
        category = random.choice(CATEGORY_VARIANTS)
        variant_group = (i % 25) + 1
        batch = (i % 50) + 1

        # Keep all original fields and enhance them
        template["Scheme_Name"] = f"{template['Scheme_Name']} (Variant {variant_group})"
        template["Category"] = category
        template["States"] = state if state != "All" else "All"  # Use States from new format
        template["Eligibility"] = f"{template.get('Eligibility', '')}; Group {variant_group}"
        template["Benefits"] = template.get('Benefits', 'Government support')
        template["Application_Process"] = template.get('Application_Process', 'Contact local office')
        template["Official_Website"] = template.get('Official_Website', 'www.india.gov.in')
        template["Description"] = f"{template.get('Description', '')}; Batch {batch}"
        output.append(template)
    return output


def write_rows(path: Path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["Scheme_Name", "Category", "States", "Eligibility", "Benefits", "Application_Process", "Official_Website", "Description"]
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main():
    random.seed(42)
    base_rows = read_rows(BASE_DATASET)
    if not base_rows:
        raise ValueError("Base dataset is empty.")

    rows = build_large_dataset(base_rows, TARGET_ROWS)
    write_rows(OUTPUT_DATASET, rows)


if __name__ == "__main__":
    main()

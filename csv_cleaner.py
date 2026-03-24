"""CSV Cleaner — fix encoding, remove duplicates, validate data."""
import csv
import sys
from pathlib import Path
from collections import Counter

def clean_csv(input_path: str, output_path: str, dedup_column: str = None):
    """Clean a CSV file: fix encoding, remove empty rows, deduplicate."""
    rows = []
    seen = set()
    duplicates = 0
    empty_rows = 0

    with open(input_path, "r", encoding="utf-8", errors="replace") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames
        for row in reader:
            # Skip completely empty rows
            if all(not v.strip() for v in row.values()):
                empty_rows += 1
                continue
            # Deduplicate
            if dedup_column and dedup_column in row:
                key = row[dedup_column].strip().lower()
                if key in seen:
                    duplicates += 1
                    continue
                seen.add(key)
            # Clean whitespace
            cleaned = {k: v.strip() for k, v in row.items()}
            rows.append(cleaned)

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Input: {len(rows) + duplicates + empty_rows} rows")
    print(f"Output: {len(rows)} rows")
    print(f"Removed: {duplicates} duplicates, {empty_rows} empty rows")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--dedup", default=None, help="Column to deduplicate on")
    args = parser.parse_args()
    clean_csv(args.input, args.output, args.dedup)

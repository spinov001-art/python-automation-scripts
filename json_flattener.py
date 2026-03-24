"""JSON Flattener — convert nested JSON to flat CSV."""
import json
import csv
from pathlib import Path

def flatten(obj, prefix=""):
    """Recursively flatten a nested dict."""
    items = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            new_key = f"{prefix}.{k}" if prefix else k
            items.update(flatten(v, new_key))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            items.update(flatten(v, f"{prefix}[{i}]"))
    else:
        items[prefix] = obj
    return items

def json_to_csv(input_path: str, output_path: str):
    data = json.loads(Path(input_path).read_text())
    if isinstance(data, dict):
        data = [data]
    flat = [flatten(item) for item in data]
    all_keys = sorted(set().union(*[f.keys() for f in flat]))
    with open(output_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=all_keys)
        writer.writeheader()
        writer.writerows(flat)
    print(f"Flattened {len(flat)} records with {len(all_keys)} columns -> {output_path}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    json_to_csv(args.input, args.output)

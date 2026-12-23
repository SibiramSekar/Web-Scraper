import csv
import json
import os
from dataclasses import asdict


def to_rows(records):
    rows = []
    for record in records:
        row = asdict(record)
        row["text"] = row["text"][:500]  # short preview; full text is in the database
        rows.append(row)
    return rows


def export_json(records, folder):
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "results.json"), "w", encoding="utf-8") as file:
        json.dump(to_rows(records), file, indent=2, ensure_ascii=False)


def export_csv(records, folder):
    os.makedirs(folder, exist_ok=True)
    rows = to_rows(records)
    with open(os.path.join(folder, "results.csv"), "w", newline="", encoding="utf-8-sig") as file:
        if rows:
            writer = csv.DictWriter(file, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)

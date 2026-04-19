"""
Export the listings DB to CSV and JSON.

Usage:
    python export.py           # exports both CSV and JSON
    python export.py --csv     # CSV only
    python export.py --json    # JSON only
    python export.py --priced  # only listings with a price (training-ready set)
"""
import argparse
import csv
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

from src.storage.db import get_connection

OUT_DIR = Path("data/processed")
OUT_DIR.mkdir(parents=True, exist_ok=True)

COLUMNS = [
    "id", "title", "price", "price_unit", "price_type",
    "year_extracted", "km_extracted", "fuel", "transmission",
    "make", "model", "wilaya", "commune",
    "is_from_store", "photos_count", "like_count",
    "status", "created_at", "scraped_at",
    "description", "specs_json",
]


def fetch(conn, priced_only: bool) -> list[dict]:
    where = "WHERE price > 0 AND year_extracted IS NOT NULL" if priced_only else ""
    rows = conn.execute(f"SELECT {', '.join(COLUMNS)} FROM listings {where}").fetchall()
    return [dict(row) for row in rows]


def to_csv(rows: list[dict], path: Path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"CSV  → {path}  ({len(rows):,} rows)")


def to_json(rows: list[dict], path: Path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=None, separators=(",", ":"))
    print(f"JSON → {path}  ({len(rows):,} rows)")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", action="store_true")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--priced", action="store_true", help="Only export listings with a price")
    args = parser.parse_args()
    do_csv = args.csv or not (args.csv or args.json)
    do_json = args.json or not (args.csv or args.json)

    suffix = "_priced" if args.priced else "_all"
    conn = get_connection()
    rows = fetch(conn, priced_only=args.priced)
    conn.close()

    if do_csv:
        to_csv(rows, OUT_DIR / f"listings{suffix}.csv")
    if do_json:
        to_json(rows, OUT_DIR / f"listings{suffix}.json")


if __name__ == "__main__":
    main()

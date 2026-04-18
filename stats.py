"""
Print data quality stats on the SQLite DB.  Run after ingest.py.

Usage:
    python stats.py
"""
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

from src.storage.db import DB_PATH, get_connection


def pct(n, total):
    return f"{100 * n // total}%" if total else "—"


def main():
    if not DB_PATH.exists():
        print("No DB found. Run ingest.py first.")
        return

    conn = get_connection()
    total = conn.execute("SELECT COUNT(*) FROM listings").fetchone()[0]
    print(f"\nTotal listings: {total}")
    if total == 0:
        print("Empty — run ingest.py first.")
        return

    # --- Critical field coverage ---
    print("\nCRITICAL FIELD COVERAGE")
    fields = {
        "price > 0":   "price IS NOT NULL AND price > 0",
        "year":        "year_extracted IS NOT NULL",
        "km":          "km_extracted IS NOT NULL",
        "make":        "make IS NOT NULL",
        "model":       "model IS NOT NULL",
        "wilaya":      "wilaya IS NOT NULL",
        "fuel":        "fuel IS NOT NULL",
    }
    for label, where in fields.items():
        n = conn.execute(f"SELECT COUNT(*) FROM listings WHERE {where}").fetchone()[0]
        bar = "█" * (n * 20 // total) + "░" * (20 - n * 20 // total)
        print(f"  {label:<12} {bar} {n}/{total} ({pct(n, total)})")

    # --- Price sanity ---
    print("\nPRICE STATS (DZD, excluding outliers)")
    row = conn.execute(
        "SELECT MIN(price), MAX(price), AVG(price), COUNT(*) "
        "FROM listings WHERE price > 10000 AND price < 500000000"
    ).fetchone()
    print(f"  Min: {row[0]:>15,.0f}")
    print(f"  Max: {row[1]:>15,.0f}")
    print(f"  Avg: {row[2]:>15,.0f}")
    print(f"  N  : {row[3]:>15,}")

    # --- Top makes ---
    print("\nTOP 15 MAKES")
    for row in conn.execute(
        "SELECT make, COUNT(*) n FROM listings WHERE make IS NOT NULL "
        "GROUP BY make ORDER BY n DESC LIMIT 15"
    ):
        print(f"  {row['make']:<20} {row['n']:>5}")

    # --- Cohort sizes (make + model) ---
    print("\nTOP 20 COHORTS (make + model, ≥30 listings = modelable)")
    for row in conn.execute(
        "SELECT make, model, COUNT(*) n FROM listings "
        "WHERE make IS NOT NULL AND model IS NOT NULL "
        "GROUP BY make, model ORDER BY n DESC LIMIT 20"
    ):
        marker = " ✓" if row["n"] >= 30 else "  "
        print(f"  {row['make']:<15} {row['model']:<20} {row['n']:>5}{marker}")

    # --- Wilaya distribution ---
    print("\nTOP 10 WILAYAS")
    for row in conn.execute(
        "SELECT wilaya, COUNT(*) n FROM listings WHERE wilaya IS NOT NULL "
        "GROUP BY wilaya ORDER BY n DESC LIMIT 10"
    ):
        print(f"  {row['wilaya']:<25} {row['n']:>5}")

    # --- Kill-criteria check ---
    modelable_cohorts = conn.execute(
        "SELECT COUNT(*) FROM ("
        "  SELECT make, model FROM listings WHERE make IS NOT NULL AND model IS NOT NULL "
        "  GROUP BY make, model HAVING COUNT(*) >= 30"
        ")"
    ).fetchone()[0]
    usable = conn.execute(
        "SELECT COUNT(*) FROM listings WHERE price > 0 AND year_extracted IS NOT NULL"
    ).fetchone()[0]
    critical_null = conn.execute(
        "SELECT COUNT(*) FROM listings WHERE price IS NULL OR year_extracted IS NULL "
        "OR km_extracted IS NULL OR make IS NULL"
    ).fetchone()[0]
    critical_null_pct = 100 * critical_null // total

    print("\nKILL-CRITERIA CHECK")
    print(f"  Modelable cohorts (≥30 listings): {modelable_cohorts}  (need ≥20 for top models)")
    print(f"  Usable listings (price + year)  : {usable}/{total}")
    print(f"  Critical fields missing         : {critical_null_pct}%  (kill if >30%)")

    conn.close()


if __name__ == "__main__":
    main()

"""
Parse raw JSON pages into Postgres.  Run after scrape.py.

Usage:
    python ingest.py                # ingest today's raw pages
    python ingest.py 2026-04-18     # ingest a specific date
"""
import json
import logging
import sys
import time
from datetime import date
from pathlib import Path

from src.parsing.extract import extract_fuel, extract_km, extract_transmission, extract_year
from src.parsing.normalize import normalize_title
from src.parsing.schema import RawListing
from src.storage.db import get_connection, run_migrations, upsert_listing

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

RAW_DIR = Path("data/raw")


def _process_page(items: list, scraped_at: float) -> list[dict]:
    rows = []
    for raw in items:
        try:
            listing = RawListing.from_api(raw, scraped_at)
        except Exception as exc:
            logger.warning(f"Skip listing {raw.get('id')}: {exc}")
            continue

        make, model = normalize_title(listing.title or "")
        spec_map = {s.codename: s.value_text for s in listing.specs}
        desc = listing.description or ""

        year = extract_year(listing.title, spec_map.get("annee"), desc)
        km = extract_km(spec_map.get("kilometrage") or spec_map.get("km") or desc or "")
        fuel = extract_fuel(spec_map.get("energie") or spec_map.get("carburant") or desc or "")
        transmission = extract_transmission(spec_map.get("transmission") or desc or "")

        first_city = listing.cities[0] if listing.cities else None
        wilaya = first_city.region.name if first_city and first_city.region else None
        commune = first_city.name if first_city else None

        rows.append({
            "id": listing.id,
            "title": listing.title,
            "slug": listing.slug,
            "description": listing.description,
            "price": listing.price,
            "price_unit": listing.price_unit,
            "price_type": listing.price_type,
            "status": listing.status,
            "created_at": listing.created_at,
            "is_from_store": int(listing.is_from_store),
            "photos_count": listing.photos_count,
            "user_id": listing.user_id,
            "category_slug": listing.category_slug,
            "like_count": listing.like_count,
            "wilaya": wilaya,
            "commune": commune,
            "make": make,
            "model": model,
            "year_extracted": year,
            "km_extracted": km,
            "fuel": fuel,
            "transmission": transmission,
            "specs_json": json.dumps(spec_map, ensure_ascii=False),
            "scraped_at": listing.scraped_at.isoformat(),
            "raw_payload": json.dumps(listing.raw_payload, ensure_ascii=False),
        })
    return rows


def ingest(run_date: date):
    day_dir = RAW_DIR / run_date.isoformat()
    if not day_dir.exists():
        logger.error(f"No raw data at {day_dir}. Run scrape.py first.")
        return

    pages = sorted(day_dir.glob("page_*.json"))
    logger.info(f"Ingesting {len(pages)} pages from {day_dir}")

    conn = get_connection()
    run_migrations(conn)
    total = 0

    for page_path in pages:
        with open(page_path, encoding="utf-8") as f:
            payload = json.load(f)

        items = payload["data"]["search"]["announcements"]["data"]
        scraped_at = payload.get("scraped_at", time.time())
        rows = _process_page(items, scraped_at)

        with conn:
            for row in rows:
                upsert_listing(conn, row)

        total += len(rows)
        logger.info(f"{page_path.name}: +{len(rows)} listings (total: {total})")

    conn.close()
    logger.info(f"Done — {total} listings in DB. Run: python stats.py")


if __name__ == "__main__":
    d = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else date.today()
    ingest(d)

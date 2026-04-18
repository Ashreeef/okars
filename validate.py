"""
Quick API validation — hits page 1, prints sample listings and field coverage.
Run FIRST before anything else to confirm the API works and data looks sane.

Usage:
    python validate.py
"""
import logging
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

from src.parsing.extract import extract_fuel, extract_km, extract_year
from src.parsing.normalize import normalize_title
from src.parsing.schema import RawListing
from src.scraper.client import OuedknissClient
from src.scraper.queries import DEFAULT_FILTER, SEARCH_QUERY

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


def main():
    print("Fetching page 1 of automobiles_vehicules...")
    with OuedknissClient() as client:
        data = client.query(
            "SearchQuery",
            SEARCH_QUERY,
            {"q": None, "filter": {**DEFAULT_FILTER, "page": 1}},
        )

    announcements = data["search"]["announcements"]
    items = announcements["data"]
    paginator = announcements["paginatorInfo"]

    print(f"\nTotal pages available : {paginator['lastPage']}")
    print(f"Listings this page    : {len(items)}")
    print(f"Has more pages        : {paginator['hasMorePages']}")

    # --- Sample listings ---
    print("\n" + "=" * 65)
    print("SAMPLE LISTINGS (first 5)")
    print("=" * 65)
    now = time.time()
    for raw in items[:5]:
        listing = RawListing.from_api(raw, now)
        make, model = normalize_title(listing.title or "")
        desc = listing.description or ""

        # Specs from structured API fields take priority over description regex
        spec_map = {s.codename: s.value_text for s in listing.specs}
        year = extract_year(listing.title, spec_map.get("annee"), desc)
        km = extract_km(spec_map.get("kilometrage") or spec_map.get("km") or desc)
        fuel = extract_fuel(spec_map.get("energie") or spec_map.get("carburant") or desc)

        print(f"\n  ID       : {listing.id}")
        print(f"  Title    : {listing.title}")
        print(f"  Price    : {listing.price} {listing.price_unit}")
        print(f"  Make/Model: {make} / {model}")
        print(f"  Year     : {year}")
        print(f"  KM       : {km}")
        print(f"  Fuel     : {fuel}")
        print(f"  Wilaya   : {listing.cities[0].region.name if listing.cities and listing.cities[0].region else '—'}")
        print(f"  Specs    : {spec_map}")
        print(f"  Photos   : {listing.photos_count}")
        print(f"  Desc     : {desc[:120]}{'...' if len(desc) > 120 else ''}")

    # --- Field coverage ---
    print("\n" + "=" * 65)
    print("FIELD COVERAGE (page 1)")
    print("=" * 65)
    checks = {
        "price > 0": lambda x: (x.get("price") or 0) > 0,
        "description": lambda x: bool(x.get("description")),
        "cities": lambda x: bool(x.get("cities")),
        "smallDescription (specs)": lambda x: bool(x.get("smallDescription")),
        "status": lambda x: bool(x.get("status")),
        "medias (photos)": lambda x: bool(x.get("medias")),
    }
    n = len(items)
    for label, fn in checks.items():
        count = sum(1 for item in items if fn(item))
        bar = "█" * (count * 20 // n) + "░" * (20 - count * 20 // n)
        print(f"  {label:<30} {bar} {count}/{n} ({100 * count // n}%)")

    # --- Spec codenames seen ---
    codenames: dict[str, int] = {}
    for item in items:
        for s in (item.get("smallDescription") or []):
            code = s.get("specification", {}).get("codename", "?")
            codenames[code] = codenames.get(code, 0) + 1
    if codenames:
        print("\nSpec codenames found (from smallDescription):")
        for code, cnt in sorted(codenames.items(), key=lambda x: -x[1]):
            print(f"  {code:<30} {cnt}/{n}")

    print("\nDone. If coverage looks good, run: python scrape.py --max-pages 5")


if __name__ == "__main__":
    main()

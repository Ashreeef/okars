import json
import os
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

_DATABASE_URL = os.environ.get("DATABASE_URL", "")


def get_connection() -> psycopg.Connection:
    return psycopg.connect(_DATABASE_URL, row_factory=dict_row)


def run_migrations(conn: psycopg.Connection) -> None:
    migrations_dir = Path(__file__).parent / "migrations"
    sql_files = sorted(migrations_dir.glob("*.sql"))
    for path in sql_files:
        conn.execute(path.read_text(encoding="utf-8"))
    conn.commit()


def upsert_listing(conn: psycopg.Connection, row: dict) -> None:
    # Serialise any dict/list fields that must go into JSONB columns
    specs = row.get("specs_json")
    if isinstance(specs, (dict, list)):
        specs = json.dumps(specs)
    payload = row.get("raw_payload")
    if isinstance(payload, (dict, list)):
        payload = json.dumps(payload)

    conn.execute(
        """
        INSERT INTO listings (
            id, title, slug, description, price, price_unit, price_type, status,
            created_at, is_from_store, photos_count, user_id, category_slug, like_count,
            wilaya, commune, make, model, year_extracted, km_extracted, fuel, transmission,
            specs_json, scraped_at, raw_payload
        ) VALUES (
            %(id)s, %(title)s, %(slug)s, %(description)s, %(price)s, %(price_unit)s,
            %(price_type)s, %(status)s, %(created_at)s, %(is_from_store)s, %(photos_count)s,
            %(user_id)s, %(category_slug)s, %(like_count)s, %(wilaya)s, %(commune)s,
            %(make)s, %(model)s, %(year_extracted)s, %(km_extracted)s, %(fuel)s,
            %(transmission)s, %(specs_json)s, %(scraped_at)s, %(raw_payload)s
        )
        ON CONFLICT (id) DO UPDATE SET
            title           = EXCLUDED.title,
            slug            = EXCLUDED.slug,
            description     = EXCLUDED.description,
            price           = EXCLUDED.price,
            price_unit      = EXCLUDED.price_unit,
            price_type      = EXCLUDED.price_type,
            status          = EXCLUDED.status,
            is_from_store   = EXCLUDED.is_from_store,
            photos_count    = EXCLUDED.photos_count,
            category_slug   = EXCLUDED.category_slug,
            like_count      = EXCLUDED.like_count,
            wilaya          = EXCLUDED.wilaya,
            commune         = EXCLUDED.commune,
            make            = EXCLUDED.make,
            model           = EXCLUDED.model,
            year_extracted  = EXCLUDED.year_extracted,
            km_extracted    = EXCLUDED.km_extracted,
            fuel            = EXCLUDED.fuel,
            transmission    = EXCLUDED.transmission,
            specs_json      = EXCLUDED.specs_json,
            scraped_at      = EXCLUDED.scraped_at,
            raw_payload     = EXCLUDED.raw_payload
        """,
        {**row, "specs_json": specs, "raw_payload": payload},
    )


def record_price(conn: psycopg.Connection, listing_id: str, scraped_at, price) -> None:
    conn.execute(
        "INSERT INTO price_history (listing_id, scraped_at, price) VALUES (%s, %s, %s)",
        (listing_id, scraped_at, price),
    )

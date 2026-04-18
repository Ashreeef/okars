import sqlite3
from pathlib import Path

DB_PATH = Path("data/ouedkniss.db")


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db(conn: sqlite3.Connection):
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS listings (
            id              TEXT PRIMARY KEY,
            title           TEXT,
            slug            TEXT,
            description     TEXT,
            price           REAL,
            price_unit      TEXT,
            price_type      TEXT,
            status          TEXT,
            created_at      TEXT,
            is_from_store   INTEGER,
            photos_count    INTEGER,
            user_id         TEXT,
            category_slug   TEXT,
            like_count      INTEGER,
            wilaya          TEXT,
            commune         TEXT,
            make            TEXT,
            model           TEXT,
            year_extracted  INTEGER,
            km_extracted    INTEGER,
            fuel            TEXT,
            transmission    TEXT,
            specs_json      TEXT,
            scraped_at      TEXT,
            raw_payload     TEXT
        );

        CREATE INDEX IF NOT EXISTS idx_make_model   ON listings(make, model);
        CREATE INDEX IF NOT EXISTS idx_price        ON listings(price);
        CREATE INDEX IF NOT EXISTS idx_wilaya       ON listings(wilaya);
        CREATE INDEX IF NOT EXISTS idx_year         ON listings(year_extracted);
    """)
    conn.commit()


def upsert_listing(conn: sqlite3.Connection, row: dict):
    conn.execute(
        """
        INSERT OR REPLACE INTO listings (
            id, title, slug, description, price, price_unit, price_type, status,
            created_at, is_from_store, photos_count, user_id, category_slug, like_count,
            wilaya, commune, make, model, year_extracted, km_extracted, fuel, transmission,
            specs_json, scraped_at, raw_payload
        ) VALUES (
            :id, :title, :slug, :description, :price, :price_unit, :price_type, :status,
            :created_at, :is_from_store, :photos_count, :user_id, :category_slug, :like_count,
            :wilaya, :commune, :make, :model, :year_extracted, :km_extracted, :fuel, :transmission,
            :specs_json, :scraped_at, :raw_payload
        )
        """,
        row,
    )

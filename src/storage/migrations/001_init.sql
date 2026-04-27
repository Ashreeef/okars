-- Migration 001: initial schema
-- Replaces SQLite listings table with Postgres equivalent + price_history

CREATE TABLE IF NOT EXISTS listings (
    id              TEXT        PRIMARY KEY,
    title           TEXT,
    slug            TEXT,
    description     TEXT,
    price           NUMERIC,
    price_unit      TEXT,
    price_type      TEXT,
    status          TEXT,
    created_at      TIMESTAMPTZ,
    is_from_store   BOOLEAN     NOT NULL DEFAULT FALSE,
    photos_count    INTEGER     NOT NULL DEFAULT 0,
    user_id         TEXT,
    category_slug   TEXT,
    like_count      INTEGER     NOT NULL DEFAULT 0,
    wilaya          TEXT,
    commune         TEXT,
    make            TEXT,
    model           TEXT,
    year_extracted  SMALLINT,
    km_extracted    INTEGER,
    fuel            TEXT,
    transmission    TEXT,
    specs_json      JSONB,
    scraped_at      TIMESTAMPTZ NOT NULL,
    raw_payload     JSONB       NOT NULL DEFAULT '{}'
);

CREATE INDEX IF NOT EXISTS idx_listings_make_model   ON listings (make, model);
CREATE INDEX IF NOT EXISTS idx_listings_price        ON listings (price);
CREATE INDEX IF NOT EXISTS idx_listings_wilaya       ON listings (wilaya);
CREATE INDEX IF NOT EXISTS idx_listings_year         ON listings (year_extracted);
CREATE INDEX IF NOT EXISTS idx_listings_scraped_at   ON listings (scraped_at);

-- Separate price_history for re-scrape tracking (phase 2 continuous scraper)
CREATE TABLE IF NOT EXISTS price_history (
    id          BIGSERIAL   PRIMARY KEY,
    listing_id  TEXT        NOT NULL REFERENCES listings (id) ON DELETE CASCADE,
    scraped_at  TIMESTAMPTZ NOT NULL,
    price       NUMERIC
);

CREATE INDEX IF NOT EXISTS idx_price_history_listing ON price_history (listing_id, scraped_at);

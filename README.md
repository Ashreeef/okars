# OKARS — Algerian Car Price Intelligence

ML backbone for a car price estimation platform targeting the Algerian market.
Scrapes Ouedkniss listings, normalizes them, and trains quantile regression models
that produce P10/P50/P90 price estimates.

**Current phase: Phase 2 — continuous pipeline + MVP product**
Phase 1 (data validation) completed 2026-04-20.

## Results

| | |
|---|---|
| Listings collected → kept after cleaning | 238,336 → **83,041** |
| Train / test split | 66,432 / 16,609 listings |
| **MdAPE, top-20 car models** (LightGBM P50) | **8.7%** |
| MdAPE, all listings | 10.1% |
| Median-by-cohort baseline, top-20 models (no ML) | 10.2% |
| P10–P90 interval coverage | 77% |

![MdAPE per top-20 car model](docs/mdape_top20_cohorts.png)

MdAPE (median absolute percentage error) is used instead of MAPE because cheap, old cars
inflate the mean. The full analysis is in
[`notebooks/04_decision_report.ipynb`](notebooks/04_decision_report.ipynb), and the metrics
of the trained models are in [`models/metadata.json`](models/metadata.json).

## Data and privacy

- No listing data is committed to this repository: `data/`, `db/` and `.env` are gitignored.
- The scraper is rate-limited to one request every 2–3 seconds.
- The MIT license covers the code only, not the listing data.

---

## Setup

```bash
# 1. Clone and create virtual environment
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Mac/Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. Copy and fill in environment variables
cp .env.example .env
# Edit .env — set DATABASE_URL and PHONE_HASH_SALT at minimum
```

---

## Environment variables

See `.env.example` for the full list. Required:

| Variable | Description |
|---|---|
| `DATABASE_URL` | Postgres connection string |
| `PHONE_HASH_SALT` | HMAC salt for phone hashing (generate once, never change) |

Generate a salt: `python -c "import secrets; print(secrets.token_hex(32))"`

---

## Running the pipeline

```bash
# 1. Scrape listings from Ouedkniss (saves to data/raw/YYYY-MM-DD/)
python scrape.py
python scrape.py --max-pages 5     # quick test run

# 2. Parse raw JSON into Postgres
python ingest.py
python ingest.py 2026-04-18        # specific date

# 3. Check data quality
python stats.py

# 4. Export to CSV/JSON (for notebooks or sharing)
python export.py
python export.py --priced          # training-ready set only
```

---

## Inference microservice

The FastAPI app that loads the trained models and serves price estimates.
Required by the `okars-web` frontend.

```bash
cd inference
pip install -r requirements.txt
uvicorn main:app --port 8000 --reload
```

API: `POST http://localhost:8000/estimate` — see [MODEL_CONTRACT.md](MODEL_CONTRACT.md) for the full schema.

Health check: `GET http://localhost:8000/health`

---

## Running tests

```bash
pytest tests/
```

Tests cover normalization rules (`tests/test_normalize.py`) and extraction logic.
Scraper code is not tested (it's tied to external state).

---

## Repo layout

```
OKARS/
├── src/
│   ├── scraper/          # GraphQL client, rate limiter, runner
│   ├── parsing/          # pydantic schemas, normalization, extraction
│   │   └── dictionaries/ # makes.yaml, models.yaml, conditions.yaml
│   ├── storage/          # Postgres connection, migrations
│   │   └── migrations/   # 001_init.sql, applied in order
│   ├── features/         # feature engineering pipeline
│   └── models/           # baseline, LightGBM, evaluation
├── inference/            # FastAPI microservice (serves trained models)
├── notebooks/            # exploration and reporting only
├── docs/                 # figures used in this README
├── tests/                # pytest — normalization + extraction
├── models/               # trained artifacts (gitignored except metadata)
│   ├── metadata.json     # version, metrics, feature schema
│   └── cat_levels.json   # valid categorical values
├── scrape.py             # entry point: scrape Ouedkniss
├── ingest.py             # entry point: parse raw JSON → Postgres
├── export.py             # entry point: export DB → CSV/JSON
├── stats.py              # entry point: data quality report
├── validate.py           # entry point: quick API sanity check
└── MODEL_CONTRACT.md     # interface contract with okars-web
```

---

## Key constraints

- **Rate limit:** 1 req / 2–3s. Never increase without explicit reason.
- **Raw payload persistence:** every API response is saved to `data/raw/` before parsing.
- **Privacy:** phone numbers are HMAC-hashed at scrape time. Raw phones never touch disk.
- **No data committed:** `data/`, `db/`, and `.env` are gitignored.
- **Notebooks committed with outputs cleared**, except `04_decision_report.ipynb`, kept as the readable report. Use `nbstripout`.

---

## License

MIT. See [LICENSE](LICENSE).

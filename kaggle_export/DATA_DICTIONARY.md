# Data Dictionary — Algerian Car Listings

All monetary values are in **Algerian Dinar (DZD)**. At time of data collection,
1 USD ≈ 135 DZD, 1 EUR ≈ 145 DZD.

---

## listings_clean.csv

| Column | Type | Range / Possible Values | Missing % | Notes |
|--------|------|------------------------|-----------|-------|
| `id` | integer | positive int | 0% | Ouedkniss listing ID. Unique per listing. |
| `title` | string | free text | 0% | Raw listing title exactly as typed by the seller. Mix of French, Arabic (MSA and darja), and sometimes English. |
| `description` | string | free text | ~40% | Full listing description. Same language mix as title. Rich source for NLP — contains condition flags, negotiation hints, contact instructions. |
| `make` | string | Renault, Volkswagen, Peugeot, … (40+ values) | 0% | Canonical manufacturer name. Normalized from title via rule-based lookup. See note on model null rate. |
| `model` | string | Clio 4, Golf 7, 208, … (200+ values) | **32%** | Canonical model name. Null when the model could not be resolved from the title — common for rare imports, commercial vehicles, and older cars. |
| `year` | integer | 1995 – 2026 | 0% | Vehicle model year. Extracted from title and structured specs. |
| `km` | integer | 0 – 600,000 | 0% | Odometer reading in km. **0 = brand new / undriven** (not missing). Cleaned: sentinel values ≥1,000,000 were nulled; values above 600,000 were removed. |
| `fuel` | string | `essence` `diesel` `gpl` `hybride` `electrique` | 3.2% | Fuel type. ~70% diesel, ~28% essence in this dataset. |
| `transmission` | string | `manuelle` `automatique` | 1.9% | Gearbox type. |
| `wilaya` | string | Arabic name, e.g. الجزائر, وهران | 0% | Algerian province (wilaya) where the car is listed. Algeria has 58 wilayas. |
| `wilaya_tier` | integer | 1 / 2 / 3 | 0% | Market liquidity proxy. **1** = Algiers (الجزائر). **2** = Oran (وهران), Constantine (قسنطينة), Annaba (عنابة). **3** = all other wilayas. |
| `price` | integer | 500,000 – 150,000,000 DZD | 0% | Listed asking price. This is the seller's ask, not a transaction price. Range was enforced during cleaning — see README for rationale. |
| `age` | integer | 0 – 31 years | 0% | Vehicle age at time of data export: `2026 - year`. |
| `km_bucket` | string | `new` `0-50k` `50-150k` `150-300k` `300k+` | 0% | Ordinal mileage bucket. `new` = km is 0. Useful as a categorical feature. |
| `photos_count` | integer | 0 – 20+ | 0% | Number of photos attached to the listing. Proxy for seller effort; higher count correlates with more serious listings. |
| `is_from_store` | integer | 0 / 1 | 0% | **0** = private individual seller. **1** = registered dealer / store account on Ouedkniss. |
| `like_count` | integer | 0 – 500+ | 0% | Ouedkniss "like" count on the listing. Proxy for buyer interest / visibility. |
| `created_at` | datetime | 2020-12-23 to 2026-04-18 | 0% | Date and time the listing was originally posted on Ouedkniss. |
| `data_export_date` | date | 2026-04-20 | 0% | Date this CSV was generated. All rows share the same value — useful for reproducibility. |

---

## listings_raw.csv

Contains all columns from the API before filtering. Additional columns vs clean:

| Column | Type | Notes |
|--------|------|-------|
| `price_unit` | string | Always `DZD` for car listings |
| `price_type` | string | `NEGOTIABLE` or `FIXED` — seller's declared stance |
| `status` | string | Listing status at scrape time (`ACTIVE`, `SOLD`, etc.) |
| `scraped_at` | datetime | When our scraper collected this row |
| `commune` | string | Sub-wilaya commune — more granular than wilaya but higher null rate |

Columns present in raw but **not** in clean (intentionally dropped):

| Column | Reason dropped |
|--------|---------------|
| `specs_json` | Nested JSON blob — not readable as a flat CSV column |
| `log_price` | Derivable: `log10(price)` |
| `log_km` | Derivable: `log10(km)` when km > 0 |
| `km_per_year` | Derivable: `km / max(age, 1)` |

---

## cohort reference

A **cohort** in this context means a `(make, model)` pair with at least 30 listings.
There are 112 such cohorts in the clean dataset. The top 10 by listing count:

| Make | Model | Listings |
|------|-------|----------|
| Livan | X3 | 2,337 |
| Seat | Ibiza | 2,079 |
| Renault | Clio 4 | 2,018 |
| Kia | Picanto | 1,966 |
| Renault | Symbol | 1,966 |
| Peugeot | 208 | 1,960 |
| Renault | Clio 5 | 1,936 |
| Volkswagen | T-Roc | 1,784 |
| Dacia | Sandero | 1,668 |
| Seat | León | 1,580 |

---

## Value encoding notes

**Wilaya names** are in Arabic script. Common ones you will encounter:

| Arabic | Transliteration | Tier |
|--------|----------------|------|
| الجزائر | Algiers | 1 |
| وهران | Oran | 2 |
| قسنطينة | Constantine | 2 |
| عنابة | Annaba | 2 |
| سطيف | Sétif | 3 |
| بجاية | Béjaïa | 3 |
| تلمسان | Tlemcen | 3 |

**Fuel type French→English:**
- `essence` = petrol / gasoline
- `diesel` = diesel
- `gpl` = LPG (liquefied petroleum gas)
- `hybride` = hybrid
- `electrique` = electric

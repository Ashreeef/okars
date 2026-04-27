# Algerian Car Listings — Ouedkniss 2020–2026

**83,041 cleaned car listings** scraped from [Ouedkniss](https://www.ouedkniss.com),
Algeria's largest classifieds platform, covering listings posted between December 2020
and April 2026 across all 58 Algerian wilayas (provinces).

This is the first structured, publicly available dataset of the Algerian used car market.

---

## Why this market is interesting

Algeria's car market has structural properties not found in Western datasets:

**The import ban effect.** Algeria banned new car imports from 2015 to 2022. This
created a used-car market where a 2015 Clio can cost *more* than it did brand new.
Depreciation curves are inverted for many models during that period.

**Price opacity.** There is no Carfax equivalent, no standardized pricing guide, no
auction data. Sellers set prices based on WhatsApp group rumors and gut feel. This
dataset exists precisely because that opacity is a problem worth solving.

**Currency.** All prices are in **Algerian Dinar (DZD)**. At time of data collection,
1 USD ≈ 135 DZD. Keep this in mind when comparing to other markets.

**Language.** Listing titles and descriptions mix French, Arabic (Modern Standard and
Algerian dialect / darja), and sometimes English. This makes the text columns
interesting for multilingual NLP tasks.

---

## Files

| File | Rows | Size | Description |
|------|------|------|-------------|
| `listings_raw.csv` | 238,336 | ~35 MB | All listings from the API, minimally processed |
| `listings_clean.csv` | 83,041 | ~8 MB | Filtered, normalized, ready for analysis |
| `listings_raw.parquet` | 238,336 | ~10 MB | Same as raw CSV, faster to load |
| `listings_clean.parquet` | 83,041 | ~3 MB | Same as clean CSV, faster to load |

**Which file should I use?**
- Start with `listings_clean.csv` — it's the one you want for modelling and analysis.
- Use `listings_raw.csv` if you want to study the full distribution including
  data-entry errors, sentinel values, and unresolved make/model fields.

---

## What changed between raw and clean

Cleaning was applied in this order:

| Step | Rule | Rows removed |
|------|------|-------------|
| Price sentinel | ≥ 1×10¹³ DZD → null (API artifact) | 344 |
| KM sentinel | ≥ 1,000,000 km → null (parse error) | 1,006 |
| Price floor | < 500,000 DZD removed | ~131,000 |
| Price ceiling | > 150,000,000 DZD removed | included above |
| Year range | outside 1995–2026 | ~4,600 |
| KM range | outside 0–600,000 km | ~10,800 |
| Make unresolved | title normalization returned null | ~8,600 |

**On the 500,000 DZD floor:** Sub-500k listings are almost exclusively data-entry errors
(sellers who typed "500" meaning "500 million centimes" but the API stored it as 500,000 DZD),
bait prices (deposits / acomptes listed as full prices to attract inquiries), or parts
listings that slipped through the car category. No running car in Algeria genuinely sells
for less than 500,000 DZD.

---

## Data schema

### listings_clean.csv

| Column | Type | Range / Values | Missing % | Notes |
|--------|------|----------------|-----------|-------|
| `id` | int | — | 0% | Ouedkniss listing ID, unique per listing |
| `title` | string | — | 0% | Raw title as typed by seller (FR/AR/darja) |
| `description` | string | — | ~40% | Full listing text; multilingual |
| `make` | string | 40+ makes | 0% | Normalized from title via rule-based lookup |
| `model` | string | 200+ models | 32% | Null when model could not be resolved |
| `year` | int | 1995–2026 | 0% | Model year |
| `km` | int | 0–600,000 | 0% | Odometer; 0 = new/undriven |
| `fuel` | string | essence/diesel/gpl/hybride/electrique | 3.2% | |
| `transmission` | string | manuelle/automatique | 1.9% | |
| `wilaya` | string | 58 wilayas | 0% | Arabic name of province |
| `wilaya_tier` | int | 1/2/3 | 0% | 1=Algiers, 2=Oran/Constantine/Annaba, 3=other |
| `price` | int | 500k–150M DZD | 0% | Listed asking price |
| `age` | int | 0–31 | 0% | 2026 minus year |
| `km_bucket` | string | new/0-50k/50-150k/150-300k/300k+ | 0% | Ordinal mileage category |
| `photos_count` | int | 0–20+ | 0% | Number of photos on listing |
| `is_from_store` | int | 0/1 | 0% | 0=private seller, 1=registered dealer |
| `like_count` | int | 0–500+ | 0% | Ouedkniss likes (proxy for interest) |
| `created_at` | datetime | 2020-12 to 2026-04 | 0% | When listing was posted |
| `data_export_date` | date | — | 0% | When this CSV was generated |

### listings_raw.csv

Same columns as above plus the original unfiltered fields:
`price_unit`, `price_type`, `status`, `scraped_at` — and without the derived columns
`age`, `km_bucket`, `wilaya_tier`.

---

## Known limitations and biases

**Ouedkniss-specific bias.** This data only captures listings on Ouedkniss. Cars sold
privately through word of mouth, at dealerships not on Ouedkniss, or through other
platforms (Facebook Marketplace, etc.) are not represented.

**Listing ≠ transaction.** A listing is an asking price. We don't know if the car
actually sold, at what price, or how long it sat. Prices are aspirational, not
transactional.

**Bait prices survive.** Approximately 3–4% of clean listings are "acompte" listings —
dealers who post the deposit amount (typically 500k–1.5M DZD) as the listed price to
attract inquiries. The real price is 5–15x higher. These are left in intentionally
because they are real listings; a flag column would require ground-truth transaction data
we don't have.

**Model null rate (32%).** The `model` column is null for 32% of listings because the
title normalization only covers ~70 common models. Long-tail makes and models (rare
imports, commercial vehicles, older cars) are not resolved.

**Geographic bias.** Algiers (wilaya_tier=1) is heavily over-represented in listings
relative to its share of the national car fleet, because Ouedkniss users skew urban.

**Temporal snapshot.** This is a scrape of what was listed, not what was sold. The
dataset reflects a market snapshot, not historical transaction data. Prices visible
in 2024–2026 listings reflect post-import-ban market normalization.

---

## Suggested tasks

- **Price prediction:** given make, model, year, km, wilaya — predict price.
  The `listings_clean.csv` file is set up for this out of the box.
- **Depreciation modelling:** how does price decay with age and km per make/model?
  The post-import-ban distortion makes this especially interesting.
- **Regional price analysis:** do Algiers listings command a premium vs other wilayas?
- **Dealer vs private:** do registered dealers price differently than private sellers
  for equivalent cars?
- **Multilingual NLP:** extract condition signals from `description`:
  "première main" (first owner), "sans accident" (no accident history),
  "dédouané" (customs cleared), "papiers en règle" (documents in order).
- **Bait price detection:** identify listings where price is implausibly low
  relative to comparable cars.
- **Market anomaly detection:** find listings that are priced inconsistently
  with their cohort.

---

## Data collection

Listings were collected via the **Ouedkniss GraphQL API** between December 2020 and
April 2026. Scraping was done at approximately 1 request per 2–3 seconds to avoid
server load. No authentication was bypassed; only publicly visible listings were
collected.

Make/model normalization (`make` and `model` columns) was done with a hand-built
rule-based lookup table covering the ~70 most common models in the Algerian market.

---

## Citation

If you use this dataset in published work, please cite:

```
Berbaoui, A. (2026). Algerian Car Listings — Ouedkniss 2020-2026 [Data set].
Kaggle. https://www.kaggle.com/datasets/ashrefberbaoui/algerian-car-listings
```

---

## License

[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)

Free to use for research and non-commercial purposes with attribution.
Commercial use requires separate permission from the author.

---

*Last updated: 2026-04-20*

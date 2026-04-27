# MODEL_CONTRACT.md

This document defines the interface between the OKARS ML repo and `autoprix-web`.
`autoprix-web` must never import OKARS source code directly — it only loads the
artifact files described here and follows this contract.

Last updated: 2026-04-20 | Model version: 1.0.0

---

## 1. Artifact files

All files live in `models/` at the root of this repo.

| File | Description |
|---|---|
| `lgbm_q10.pkl` | LightGBM model for P10 (low estimate), serialised with `pickle` |
| `lgbm_q50.pkl` | LightGBM model for P50 (fair price), serialised with `pickle` |
| `lgbm_q90.pkl` | LightGBM model for P90 (high estimate), serialised with `pickle` |
| `cat_levels.json` | Valid category levels for all categorical features |
| `metadata.json` | Version, training date, metrics, feature schema |

Load with:
```python
import pickle, json
with open("models/lgbm_q50.pkl", "rb") as f:
    model_q50 = pickle.load(f)
with open("models/cat_levels.json") as f:
    cat_levels = json.load(f)
```

---

## 2. Input schema

The valuation endpoint receives one car description. All fields required unless marked optional.

```json
{
  "make":         "Renault",
  "model":        "Clio 4",
  "year":         2019,
  "km":           85000,
  "fuel":         "diesel",
  "transmission": "manual",
  "wilaya":       "الجزائر"
}
```

### Field constraints

| Field | Type | Valid values |
|---|---|---|
| `make` | string | Values in `cat_levels.make` |
| `model` | string | Values in `cat_levels.model` |
| `year` | int | 1995 – 2026 |
| `km` | int | 0 – 600,000 |
| `fuel` | string | `"essence"`, `"diesel"`, `"gpl"`, `"hybrid"`, `"electric"`, `"Unknown"` |
| `transmission` | string | `"manual"`, `"automatic"`, `"Unknown"` |
| `wilaya` | string | Values in `cat_levels.wilaya` (Arabic names) |

If `make` or `model` is not in `cat_levels`, pass `"Unknown"` — the model handles it.
If `km` is 0, pass 0 (valid — brand new or undisclosed).

---

## 3. Feature engineering (must replicate exactly)

`autoprix-web` must apply these transformations before calling `model.predict()`.
The order of columns must match exactly.

```python
import math
from datetime import datetime

CURRENT_YEAR = datetime.utcnow().year  # used at inference time, not training time

def build_features(input: dict) -> dict:
    year    = input["year"]
    km      = input["km"]
    wilaya  = input["wilaya"]

    age         = CURRENT_YEAR - year
    log_km      = math.log10(km) if km > 0 else -1
    km_per_year = km / max(age, 1)

    if wilaya == "الجزائر":
        wilaya_tier = 1
    elif wilaya in ("وهران", "قسنطينة", "عنابة"):
        wilaya_tier = 2
    else:
        wilaya_tier = 3

    now = datetime.utcnow()

    return {
        # numeric — must appear in this order
        "age":           age,
        "km_extracted":  km,
        "log_km":        log_km,
        "km_per_year":   km_per_year,
        "photos_count":  0,       # unknown at inference time
        "is_from_store": 0,       # unknown at inference time
        "wilaya_tier":   wilaya_tier,
        "listing_year":  now.year,
        "listing_month": now.month,
        # categorical
        "make":          input["make"],
        "model":         input["model"],
        "fuel":          input["fuel"],
        "transmission":  input["transmission"],
        "wilaya":        wilaya,
    }
```

Build a pandas DataFrame with one row and these exact column names, then call
`model.predict(df)`.

---

## 4. Output schema

Run all three models and return:

```json
{
  "p10": 1850000,
  "p50": 2200000,
  "p90": 2550000,
  "currency": "DZD",
  "model_version": "1.0.0",
  "confidence": "high"
}
```

`confidence` is derived from the cohort MdAPE in `metadata.json`:

| MdAPE for this make+model | confidence |
|---|---|
| ≤ 10% | `"high"` |
| 10–20% | `"medium"` |
| > 20% or make/model = "Unknown" | `"low"` |

The raw model output is `log10(price)` — convert back with:
```python
price = round(10 ** model.predict(df)[0] / 1000) * 1000  # round to nearest 1000 DZD
```

Clamp output to `[500_000, 150_000_000]` DZD before returning.

---

## 5. Model performance summary

| Metric | Value |
|---|---|
| MdAPE overall | 10.1% |
| Avg MdAPE top-20 cohorts | 8.7% |
| P10–P90 coverage | 77% |
| Training rows | 66,432 |
| Training date | 2026-04-20 |

Best cohorts: Livan X3 (1.9%), VW T-Roc (4.0%), Fiat 500 (4.9%)
Hardest cohorts: Renault Kangoo (14.8%), Renault Mégane (14.9%)

---

## 6. Versioning

- Increment `version` in `metadata.json` on every retrain.
- `autoprix-web` should read `metadata.json` at startup and log the version.
- Breaking changes to the input schema or feature engineering increment the major version (e.g. `1.0.0` → `2.0.0`) and require a coordinated deploy of both repos.

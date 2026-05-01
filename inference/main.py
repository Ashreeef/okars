import json
import math
import os
import pickle
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, field_validator

MODELS_DIR = Path(__file__).parent.parent / "models"

app = FastAPI(title="OKARS Inference", version="1.0.0")

# CORS origins: development (localhost) + production (Vercel frontend URL from env)
allowed_origins = ["http://localhost:3000", "http://localhost:3001"]
frontend_url = os.environ.get("FRONTEND_URL", "").strip()
if frontend_url:
    allowed_origins.append(frontend_url)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)


def _load(name: str):
    with open(MODELS_DIR / name, "rb") as f:
        return pickle.load(f)


q10 = _load("lgbm_q10.pkl")
q50 = _load("lgbm_q50.pkl")
q90 = _load("lgbm_q90.pkl")
metadata: dict = json.loads((MODELS_DIR / "metadata.json").read_text(encoding="utf-8"))
cat_levels: dict = json.loads((MODELS_DIR / "cat_levels.json").read_text(encoding="utf-8"))

WILAYA_TIER = {
    "الجزائر": 1,
    "وهران": 2,
    "قسنطينة": 2,
    "عنابة": 2,
}

FEATURE_COLS = [
    "age", "km_extracted", "log_km", "km_per_year",
    "photos_count", "is_from_store", "wilaya_tier",
    "listing_year", "listing_month",
    "make", "model", "fuel", "transmission", "wilaya",
]


class CarInput(BaseModel):
    make: str
    model: str
    year: int
    km: int
    fuel: str
    transmission: str
    wilaya: str

    @field_validator("year")
    @classmethod
    def validate_year(cls, v: int) -> int:
        if not (1995 <= v <= 2026):
            raise ValueError("year must be between 1995 and 2026")
        return v

    @field_validator("km")
    @classmethod
    def validate_km(cls, v: int) -> int:
        if not (0 <= v <= 600_000):
            raise ValueError("km must be between 0 and 600,000")
        return v


@app.get("/health")
@app.get("/api/health")
def health():
    return {"status": "ok", "model_version": metadata["version"]}


@app.post("/estimate")
@app.post("/api/estimate")
def estimate(car: CarInput):
    now = datetime.now(timezone.utc)
    age = max(now.year - car.year, 0)
    log_km = math.log10(car.km) if car.km > 0 else -1
    km_per_year = car.km / max(age, 1)
    wilaya_tier = WILAYA_TIER.get(car.wilaya, 3)

    make = car.make if car.make in cat_levels["make"] else "Unknown"
    model = car.model if car.model in cat_levels["model"] else "Unknown"
    fuel = car.fuel if car.fuel in cat_levels["fuel"] else "Unknown"
    transmission = car.transmission if car.transmission in cat_levels["transmission"] else "Unknown"
    wilaya = car.wilaya if car.wilaya in cat_levels["wilaya"] else "Unknown"

    row = {
        "age": age,
        "km_extracted": car.km,
        "log_km": log_km,
        "km_per_year": km_per_year,
        "photos_count": 0,
        "is_from_store": 0,
        "wilaya_tier": wilaya_tier,
        "listing_year": now.year,
        "listing_month": now.month,
        "make": make,
        "model": model,
        "fuel": fuel,
        "transmission": transmission,
        "wilaya": wilaya,
    }
    df = pd.DataFrame([row])[FEATURE_COLS]

    # Cast categorical columns to Categorical dtype with the same levels used at training time
    for col in ["make", "model", "fuel", "transmission", "wilaya"]:
        df[col] = pd.Categorical(df[col], categories=cat_levels[col])

    def predict_price(model) -> int:
        raw = model.predict(df)[0]
        price = round((10 ** raw) / 1000) * 1000
        return int(max(500_000, min(price, 150_000_000)))

    p10 = predict_price(q10)
    p50 = predict_price(q50)
    p90 = predict_price(q90)

    cohort_key = f"{make} {model}"
    mdape = metadata["top20_cohort_mdapes"].get(cohort_key)
    if make == "Unknown" or model == "Unknown":
        confidence = "low"
    elif mdape is None or mdape > 20:
        confidence = "low"
    elif mdape > 10:
        confidence = "medium"
    else:
        confidence = "high"

    return {
        "p10": p10,
        "p50": p50,
        "p90": p90,
        "currency": "DZD",
        "model_version": metadata["version"],
        "confidence": confidence,
        "mdape": mdape,
    }

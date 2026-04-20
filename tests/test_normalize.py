"""Tests for normalize_title(). Add a test case before fixing any new edge case."""
import pytest
from src.parsing.normalize import normalize_title


# ── Peugeot number-model vs year disambiguation ───────────────────────────────

@pytest.mark.parametrize("title,expected_make,expected_model", [
    # Real Peugeot 2008 SUV — must match
    ("Peugeot 2008 2023 GT", "Peugeot", "2008"),
    ("Peugeot 2008 2025 Allure Pack", "Peugeot", "2008"),
    ("Peugeot 2008 2024 Style", "Peugeot", "2008"),
    # Year-2008 cars of OTHER makes — must NOT become "Peugeot 2008"
    ("Volkswagen Golf 5 2008 GT sport", "Volkswagen", "Golf 5"),
    ("Toyota Corolla 2008", "Toyota", "Corolla"),
    ("Hyundai H1 2008 Vtree", "Hyundai", None),
    ("Seat Leon 2008 FR", "Seat", "León"),
    # Non-car listing with "2008" — must not match any car
    ("Windows Server 2008", None, None),
    ("Phare 208 2008 côté gauche", None, None),
    # Peugeot Partner 2008 (year) — model is Partner, not 2008
    ("Peugeot Partner 2008 Origin", "Peugeot", "Partner"),
    # Peugeot 208 (model) vs year fragment
    ("Peugeot 208 2020 Active", "Peugeot", "208"),
    ("Renault Clio 4 2018", "Renault", "Clio 4"),  # "208" not in title
    # 308, 3008 etc.
    ("Peugeot 308 2015 Allure", "Peugeot", "308"),
    ("Peugeot 3008 2022 GT Line", "Peugeot", "3008"),
])
def test_peugeot_number_models(title, expected_make, expected_model):
    make, model = normalize_title(title)
    assert make == expected_make, f"make mismatch for '{title}': got {make!r}"
    assert model == expected_model, f"model mismatch for '{title}': got {model!r}"


# ── Livan X3 vs BMW X3 disambiguation ────────────────────────────────────────

@pytest.mark.parametrize("title,expected_make,expected_model", [
    ("Livan X3 2023", "Livan", "X3"),
    ("BMW X3 2022 xDrive", "BMW", "X3"),
])
def test_x3_disambiguation(title, expected_make, expected_model):
    make, model = normalize_title(title)
    assert make == expected_make
    assert model == expected_model


# ── Basic make-only fallback ──────────────────────────────────────────────────

def test_make_only_fallback():
    make, model = normalize_title("Renault Mégane 2015")
    assert make == "Renault"
    assert model == "Mégane"


def test_unknown_title():
    make, model = normalize_title("Tracteur agricole 2019")
    assert make is None
    assert model is None


# ── Leoncino must not match Seat León ─────────────────────────────────────────

def test_leoncino_not_leon():
    make, model = normalize_title("Iveco Leoncino 2018")
    assert make != "Seat", "Iveco Leoncino must not be classified as Seat León"
    assert model != "León"


def test_seat_leon_standalone():
    make, model = normalize_title("Leon 2020 FR")
    assert make == "Seat"
    assert model == "León"

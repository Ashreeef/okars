import re

_YEAR_RE = re.compile(r'\b(199\d|20[012]\d)\b')

# Handles Latin: "150 000 km", "150.000km", "150,000 kilo"
# Handles Arabic suffix: "18000كم", "150 000كم"
_KM_RE = re.compile(
    r'(\d[\d\s.,]*)(?:\s*(?:km|kilo(?:m[eè]tres?)?)|كم)\b',
    re.IGNORECASE,
)

_FUEL_MAP = {
    # French
    "diesel": "diesel",
    "essence": "essence",
    "gpl": "gpl",
    "hybride": "hybrid",
    "électrique": "electric",
    "electrique": "electric",
    # Arabic
    "مازوت": "diesel",
    "ديزل": "diesel",
    "بنزين": "essence",
    "غاز": "gpl",
    "كهرباء": "electric",
    "هجين": "hybrid",
}

_TRANSMISSION_MAP = {
    # French
    "boite auto": "automatic",
    "automatique": "automatic",
    "manuelle": "manual",
    # Arabic
    "أوتوكانيكية": "automatic",
    "أوتوماتيك": "automatic",
    "عادية": "manual",
    "يدوية": "manual",
}

# Order matters: longer/more specific phrases first
_CONDITION_PHRASES: list[tuple[str, str, bool]] = [
    ("jamais accidenté", "accident", False),
    ("jamais accidentée", "accident", False),
    ("accidentée", "accident", True),
    ("accidenté", "accident", True),
    ("première main", "first_hand", True),
    ("1ère main", "first_hand", True),
    ("non dédouané", "cleared_customs", False),
    ("dédouané", "cleared_customs", True),
    ("importée", "imported", True),
    ("importé", "imported", True),
    ("clé en main", "cle_en_main", True),
]


def extract_year(*texts: str | None) -> int | None:
    """Try each text in order, return first year found."""
    for text in texts:
        if text:
            m = _YEAR_RE.search(text)
            if m:
                return int(m.group(1))
    return None


def extract_km(text: str) -> int | None:
    if not text:
        return None
    m = _KM_RE.search(text)
    if not m:
        return None
    raw = re.sub(r"[\s.,]", "", m.group(1))
    try:
        val = int(raw)
        return val if 0 <= val < 2_000_000 else None
    except ValueError:
        return None


def extract_fuel(text: str) -> str | None:
    if not text:
        return None
    lower = text.lower()
    for keyword, value in _FUEL_MAP.items():
        if keyword in lower:
            return value
    return None


def extract_transmission(text: str) -> str | None:
    if not text:
        return None
    lower = text.lower()
    for keyword, value in _TRANSMISSION_MAP.items():
        if keyword in lower:
            return value
    return None


def extract_conditions(text: str) -> dict[str, bool]:
    if not text:
        return {}
    lower = text.lower()
    result: dict[str, bool] = {}
    for phrase, flag, value in _CONDITION_PHRASES:
        if flag not in result and phrase in lower:
            result[flag] = value
    return result

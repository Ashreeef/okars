# Canonical make/model lookup for the Algerian car market.
#
# Rules:
#   1. Chinese brands come FIRST — their model names (X3, X5, etc.) clash with European ones.
#   2. Use composite "make model" keys for ambiguous model names (x3, x5, polo, rio...).
#   3. Standalone model keys (clio 4, duster) are fine when the name is unique.
#   4. More specific entries before shorter/ambiguous ones.

_MODEL_MAP: list[tuple[str, str, str]] = [
    # ── Chinese brands (must come before European to avoid "X3" → BMW misclassification) ──
    ("livan x3", "Livan", "X3"),
    ("livan x5", "Livan", "X5"),
    ("livan", "Livan", None),
    ("chery tiggo 4", "Chery", "Tiggo 4"),
    ("chery tiggo 7", "Chery", "Tiggo 7"),
    ("chery tiggo 8", "Chery", "Tiggo 8"),
    ("chery tiggo", "Chery", "Tiggo"),
    ("chery", "Chery", None),
    ("haval h6", "Haval", "H6"),
    ("haval jolion", "Haval", "Jolion"),
    ("haval", "Haval", None),
    ("jetour x70", "Jetour", "X70"),
    ("jetour x90", "Jetour", "X90"),
    ("jetour", "Jetour", None),
    ("byd atto", "BYD", "Atto 3"),
    ("byd han", "BYD", "Han"),
    ("byd", "BYD", None),
    ("jac s3", "JAC", "S3"),
    ("jac j7", "JAC", "J7"),
    ("jac", "JAC", None),
    ("omoda c5", "Omoda", "C5"),
    ("omoda", "Omoda", None),
    ("exeed tx", "Exeed", "TX"),
    ("exeed", "Exeed", None),
    ("maxus t60", "Maxus", "T60"),
    ("maxus", "Maxus", None),

    # ── BMW (composite keys to avoid matching "x3" in "Livan X3") ──
    ("bmw x1", "BMW", "X1"),
    ("bmw x3", "BMW", "X3"),
    ("bmw x5", "BMW", "X5"),
    ("bmw x6", "BMW", "X6"),
    ("bmw x7", "BMW", "X7"),
    ("bmw série 3", "BMW", "Série 3"),
    ("bmw serie 3", "BMW", "Série 3"),
    ("bmw série 5", "BMW", "Série 5"),
    ("bmw serie 5", "BMW", "Série 5"),
    ("bmw série 1", "BMW", "Série 1"),
    ("bmw serie 1", "BMW", "Série 1"),
    ("bmw série 7", "BMW", "Série 7"),
    ("bmw serie 7", "BMW", "Série 7"),

    # ── Mercedes (composite keys to avoid clashing model letters) ──
    ("mercedes glc", "Mercedes-Benz", "GLC"),
    ("mercedes gle", "Mercedes-Benz", "GLE"),
    ("mercedes gla", "Mercedes-Benz", "GLA"),
    ("mercedes glb", "Mercedes-Benz", "GLB"),
    ("mercedes gls", "Mercedes-Benz", "GLS"),
    ("mercedes classe c", "Mercedes-Benz", "Classe C"),
    ("mercedes classe e", "Mercedes-Benz", "Classe E"),
    ("mercedes classe a", "Mercedes-Benz", "Classe A"),
    ("mercedes cla", "Mercedes-Benz", "CLA"),
    ("mercedes sprinter", "Mercedes-Benz", "Sprinter"),
    ("classe c", "Mercedes-Benz", "Classe C"),
    ("classe e", "Mercedes-Benz", "Classe E"),
    ("classe a", "Mercedes-Benz", "Classe A"),

    # ── Audi (composite keys — "a3", "a4" etc. are too short alone) ──
    ("audi a1", "Audi", "A1"),
    ("audi a3", "Audi", "A3"),
    ("audi a4", "Audi", "A4"),
    ("audi a5", "Audi", "A5"),
    ("audi a6", "Audi", "A6"),
    ("audi q2", "Audi", "Q2"),
    ("audi q3", "Audi", "Q3"),
    ("audi q5", "Audi", "Q5"),
    ("audi q7", "Audi", "Q7"),
    ("audi q8", "Audi", "Q8"),

    # ── Renault ──
    ("clio 5", "Renault", "Clio 5"),
    ("clio5", "Renault", "Clio 5"),
    ("clio v", "Renault", "Clio 5"),
    ("clio 4", "Renault", "Clio 4"),
    ("clio4", "Renault", "Clio 4"),
    ("clio iv", "Renault", "Clio 4"),
    ("clio 3", "Renault", "Clio 3"),
    ("clio3", "Renault", "Clio 3"),
    ("clio iii", "Renault", "Clio 3"),
    ("symbol", "Renault", "Symbol"),
    ("duster", "Renault", "Duster"),     # also Dacia Duster — make resolved by context
    ("mégane", "Renault", "Mégane"),
    ("megane", "Renault", "Mégane"),
    ("kangoo", "Renault", "Kangoo"),
    ("master", "Renault", "Master"),
    ("trafic", "Renault", "Trafic"),
    ("captur", "Renault", "Captur"),
    ("kadjar", "Renault", "Kadjar"),

    # ── Dacia ──
    ("sandero stepway", "Dacia", "Sandero Stepway"),
    ("sandero", "Dacia", "Sandero"),
    ("dokker", "Dacia", "Dokker"),
    ("logan mcv", "Dacia", "Logan MCV"),
    ("logan", "Dacia", "Logan"),         # also Renault Logan in older years
    ("lodgy", "Dacia", "Lodgy"),

    # ── Peugeot ──
    # All number models MUST use composite "peugeot XXXX" keys.
    # Bare numbers like "2008", "308", "208" are valid years and engine specs —
    # they match far too broadly as standalone substrings.
    ("peugeot 3008", "Peugeot", "3008"),
    ("peugeot 5008", "Peugeot", "5008"),
    ("peugeot 2008", "Peugeot", "2008"),
    ("peugeot 508", "Peugeot", "508"),
    ("peugeot 408", "Peugeot", "408"),
    ("peugeot 308", "Peugeot", "308"),
    ("peugeot 301", "Peugeot", "301"),
    ("peugeot 208", "Peugeot", "208"),
    ("peugeot 207", "Peugeot", "207"),
    ("peugeot 206", "Peugeot", "206"),
    ("peugeot 405", "Peugeot", "405"),
    ("peugeot 406", "Peugeot", "406"),
    ("peugeot partner", "Peugeot", "Partner"),
    ("peugeot expert", "Peugeot", "Expert"),
    ("partner", "Peugeot", "Partner"),
    ("expert", "Peugeot", "Expert"),

    # ── Volkswagen (composite keys for short model names) ──
    ("vw tiguan", "Volkswagen", "Tiguan"),
    ("volkswagen tiguan", "Volkswagen", "Tiguan"),
    ("tiguan", "Volkswagen", "Tiguan"),
    ("vw golf 7", "Volkswagen", "Golf 7"),
    ("golf 7", "Volkswagen", "Golf 7"),
    ("golf7", "Volkswagen", "Golf 7"),
    ("vw golf 6", "Volkswagen", "Golf 6"),
    ("golf 6", "Volkswagen", "Golf 6"),
    ("golf6", "Volkswagen", "Golf 6"),
    ("vw golf 5", "Volkswagen", "Golf 5"),
    ("golf 5", "Volkswagen", "Golf 5"),
    ("golf5", "Volkswagen", "Golf 5"),
    ("passat", "Volkswagen", "Passat"),
    ("vw polo", "Volkswagen", "Polo"),
    ("volkswagen polo", "Volkswagen", "Polo"),
    ("polo", "Volkswagen", "Polo"),
    ("caddy", "Volkswagen", "Caddy"),
    ("touareg", "Volkswagen", "Touareg"),
    ("t-roc", "Volkswagen", "T-Roc"),

    # ── Kia ──
    ("sportage", "Kia", "Sportage"),
    ("cerato", "Kia", "Cerato"),
    ("picanto", "Kia", "Picanto"),
    ("kia rio", "Kia", "Rio"),
    ("sorento", "Kia", "Sorento"),
    ("stonic", "Kia", "Stonic"),
    ("ceed", "Kia", "Ceed"),

    # ── Hyundai ──
    ("tucson", "Hyundai", "Tucson"),
    ("santa fe", "Hyundai", "Santa Fe"),
    ("accent", "Hyundai", "Accent"),
    ("elantra", "Hyundai", "Elantra"),
    ("i10", "Hyundai", "i10"),
    ("i20", "Hyundai", "i20"),
    ("i30", "Hyundai", "i30"),
    ("kona", "Hyundai", "Kona"),
    ("creta", "Hyundai", "Creta"),

    # ── Toyota ──
    ("land cruiser", "Toyota", "Land Cruiser"),
    ("hilux", "Toyota", "Hilux"),
    ("corolla", "Toyota", "Corolla"),
    ("yaris", "Toyota", "Yaris"),
    ("rav4", "Toyota", "RAV4"),
    ("rav 4", "Toyota", "RAV4"),
    ("camry", "Toyota", "Camry"),
    ("chr", "Toyota", "C-HR"),
    ("c-hr", "Toyota", "C-HR"),
    ("fortuner", "Toyota", "Fortuner"),
    ("prado", "Toyota", "Prado"),

    # ── Seat ──
    ("seat ibiza", "Seat", "Ibiza"),
    ("ibiza", "Seat", "Ibiza"),
    ("seat leon", "Seat", "León"),
    ("seat león", "Seat", "León"),
    ("leoncino", "Iveco", None),   # guard: must precede ("leon",) to avoid "leoncino" → León
    ("leon", "Seat", "León"),
    ("seat ateca", "Seat", "Ateca"),
    ("ateca", "Seat", "Ateca"),
    ("seat arona", "Seat", "Arona"),
    ("arona", "Seat", "Arona"),

    # ── Škoda ──
    ("octavia", "Škoda", "Octavia"),
    ("fabia", "Škoda", "Fabia"),
    ("superb", "Škoda", "Superb"),
    ("karoq", "Škoda", "Karoq"),
    ("kodiaq", "Škoda", "Kodiaq"),

    # ── Citroën ──
    ("berlingo", "Citroën", "Berlingo"),
    ("c-elysee", "Citroën", "C-Elysée"),
    ("c elysee", "Citroën", "C-Elysée"),
    ("c3 aircross", "Citroën", "C3 Aircross"),
    ("c3", "Citroën", "C3"),
    ("c4 cactus", "Citroën", "C4 Cactus"),
    ("c4", "Citroën", "C4"),
    ("c5 aircross", "Citroën", "C5 Aircross"),
    ("c5", "Citroën", "C5"),
    ("dispatch", "Citroën", "Dispatch"),

    # ── Fiat ──
    ("500x", "Fiat", "500X"),
    ("500l", "Fiat", "500L"),
    ("fiat 500", "Fiat", "500"),
    ("tipo", "Fiat", "Tipo"),
    ("punto", "Fiat", "Punto"),
    ("doblo", "Fiat", "Dobló"),
    ("doblò", "Fiat", "Dobló"),

    # ── Ford ──
    ("transit", "Ford", "Transit"),
    ("focus", "Ford", "Focus"),
    ("fiesta", "Ford", "Fiesta"),
    ("kuga", "Ford", "Kuga"),
    ("ranger", "Ford", "Ranger"),
    ("ecosport", "Ford", "EcoSport"),

    # ── Others ──
    ("suzuki swift", "Suzuki", "Swift"),
    ("suzuki vitara", "Suzuki", "Vitara"),
    ("suzuki jimny", "Suzuki", "Jimny"),
    ("alfa giulietta", "Alfa Romeo", "Giulietta"),
    ("alfa romeo giulietta", "Alfa Romeo", "Giulietta"),
    ("opel astra", "Opel", "Astra"),
    ("opel corsa", "Opel", "Corsa"),
    ("opel mokka", "Opel", "Mokka"),
    ("nissan qashqai", "Nissan", "Qashqai"),
    ("nissan juke", "Nissan", "Juke"),
    ("nissan navara", "Nissan", "Navara"),
    ("mazda cx-5", "Mazda", "CX-5"),
    ("mazda 3", "Mazda", "3"),
    ("mitsubishi pajero", "Mitsubishi", "Pajero"),
    ("mitsubishi l200", "Mitsubishi", "L200"),
    ("mitsubishi eclipse", "Mitsubishi", "Eclipse Cross"),
    ("jeep renegade", "Jeep", "Renegade"),
    ("jeep compass", "Jeep", "Compass"),
    ("jeep wrangler", "Jeep", "Wrangler"),
    ("land rover defender", "Land Rover", "Defender"),
    ("range rover", "Land Rover", "Range Rover"),
    ("chevrolet aveo", "Chevrolet", "Aveo"),
    ("chevrolet trax", "Chevrolet", "Trax"),
    ("chevrolet captiva", "Chevrolet", "Captiva"),
]

_MAKE_ALIASES: dict[str, str] = {
    "renault": "Renault",
    "peugeot": "Peugeot",
    "volkswagen": "Volkswagen",
    "vw": "Volkswagen",
    "toyota": "Toyota",
    "hyundai": "Hyundai",
    "kia": "Kia",
    "seat": "Seat",
    "skoda": "Škoda",
    "škoda": "Škoda",
    "citroën": "Citroën",
    "citroen": "Citroën",
    "dacia": "Dacia",
    "ford": "Ford",
    "bmw": "BMW",
    "mercedes": "Mercedes-Benz",
    "mercedes-benz": "Mercedes-Benz",
    "audi": "Audi",
    "nissan": "Nissan",
    "mitsubishi": "Mitsubishi",
    "chevrolet": "Chevrolet",
    "fiat": "Fiat",
    "suzuki": "Suzuki",
    "opel": "Opel",
    "alfa romeo": "Alfa Romeo",
    "honda": "Honda",
    "mazda": "Mazda",
    "subaru": "Subaru",
    "jeep": "Jeep",
    "land rover": "Land Rover",
    "livan": "Livan",
    "chery": "Chery",
    "haval": "Haval",
    "jetour": "Jetour",
    "byd": "BYD",
    "jac": "JAC",
    "omoda": "Omoda",
    "exeed": "Exeed",
    "maxus": "Maxus",
    "geely": "Geely",
    "mg": "MG",
    "great wall": "Great Wall",
    "dfsk": "DFSK",
    "iveco": "Iveco",
}


def normalize_title(title: str) -> tuple[str | None, str | None]:
    """Return (canonical_make, canonical_model) from a listing title."""
    if not title:
        return None, None
    lower = title.lower()
    for key, make, model in _MODEL_MAP:
        if key in lower:
            return make, model
    for alias, canonical_make in _MAKE_ALIASES.items():
        if alias in lower:
            return canonical_make, None
    return None, None

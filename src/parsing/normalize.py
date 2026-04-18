# Canonical make/model lookup for top Algerian market models.
# Key: lowercase substring to match in title -> (canonical_make, canonical_model)
# More specific entries must come before ambiguous ones (e.g. "clio 4" before "clio").
_MODEL_MAP: list[tuple[str, str, str]] = [
    # Renault
    ("clio 4", "Renault", "Clio 4"),
    ("clio4", "Renault", "Clio 4"),
    ("clio iv", "Renault", "Clio 4"),
    ("clio 3", "Renault", "Clio 3"),
    ("clio3", "Renault", "Clio 3"),
    ("clio iii", "Renault", "Clio 3"),
    ("clio 5", "Renault", "Clio 5"),
    ("clio5", "Renault", "Clio 5"),
    ("symbol", "Renault", "Symbol"),
    ("logan", "Renault", "Logan"),
    ("duster", "Renault", "Duster"),
    ("mégane", "Renault", "Mégane"),
    ("megane", "Renault", "Mégane"),
    ("kangoo", "Renault", "Kangoo"),
    # Peugeot
    ("3008", "Peugeot", "3008"),
    ("2008", "Peugeot", "2008"),
    ("508", "Peugeot", "508"),
    ("408", "Peugeot", "408"),
    ("308", "Peugeot", "308"),
    ("301", "Peugeot", "301"),
    ("208", "Peugeot", "208"),
    ("207", "Peugeot", "207"),
    ("206", "Peugeot", "206"),
    ("405", "Peugeot", "405"),
    ("partner", "Peugeot", "Partner"),
    # Volkswagen
    ("golf 7", "Volkswagen", "Golf 7"),
    ("golf7", "Volkswagen", "Golf 7"),
    ("golf 6", "Volkswagen", "Golf 6"),
    ("golf6", "Volkswagen", "Golf 6"),
    ("golf 5", "Volkswagen", "Golf 5"),
    ("golf5", "Volkswagen", "Golf 5"),
    ("passat", "Volkswagen", "Passat"),
    ("tiguan", "Volkswagen", "Tiguan"),
    ("polo", "Volkswagen", "Polo"),
    ("caddy", "Volkswagen", "Caddy"),
    # Toyota
    ("land cruiser", "Toyota", "Land Cruiser"),
    ("hilux", "Toyota", "Hilux"),
    ("corolla", "Toyota", "Corolla"),
    ("yaris", "Toyota", "Yaris"),
    ("rav4", "Toyota", "RAV4"),
    ("rav 4", "Toyota", "RAV4"),
    ("camry", "Toyota", "Camry"),
    # Hyundai
    ("tucson", "Hyundai", "Tucson"),
    ("santa fe", "Hyundai", "Santa Fe"),
    ("accent", "Hyundai", "Accent"),
    ("elantra", "Hyundai", "Elantra"),
    ("i10", "Hyundai", "i10"),
    ("i20", "Hyundai", "i20"),
    ("i30", "Hyundai", "i30"),
    # Kia
    ("sportage", "Kia", "Sportage"),
    ("cerato", "Kia", "Cerato"),
    ("picanto", "Kia", "Picanto"),
    ("rio", "Kia", "Rio"),
    ("sorento", "Kia", "Sorento"),
    # Seat
    ("ibiza", "Seat", "Ibiza"),
    ("leon", "Seat", "León"),
    ("ateca", "Seat", "Ateca"),
    # Skoda
    ("octavia", "Škoda", "Octavia"),
    ("fabia", "Škoda", "Fabia"),
    ("superb", "Škoda", "Superb"),
    # Citroën
    ("berlingo", "Citroën", "Berlingo"),
    ("c-elysee", "Citroën", "C-Elysée"),
    ("c elysee", "Citroën", "C-Elysée"),
    ("c3", "Citroën", "C3"),
    ("c4", "Citroën", "C4"),
    ("c5", "Citroën", "C5"),
    # Dacia
    ("sandero", "Dacia", "Sandero"),
    ("dokker", "Dacia", "Dokker"),
    ("duster", "Dacia", "Duster"),  # also sold as Dacia
    # Mercedes
    ("classe c", "Mercedes-Benz", "Classe C"),
    ("classe e", "Mercedes-Benz", "Classe E"),
    ("classe a", "Mercedes-Benz", "Classe A"),
    ("glc", "Mercedes-Benz", "GLC"),
    ("gle", "Mercedes-Benz", "GLE"),
    ("sprinter", "Mercedes-Benz", "Sprinter"),
    # BMW
    ("série 3", "BMW", "Série 3"),
    ("serie 3", "BMW", "Série 3"),
    ("série 5", "BMW", "Série 5"),
    ("serie 5", "BMW", "Série 5"),
    ("x5", "BMW", "X5"),
    ("x3", "BMW", "X3"),
    # Others
    ("partner", "Peugeot", "Partner"),
    ("master", "Renault", "Master"),
    ("transit", "Ford", "Transit"),
    ("focus", "Ford", "Focus"),
    ("fiesta", "Ford", "Fiesta"),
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
}


def normalize_title(title: str) -> tuple[str | None, str | None]:
    """Return (canonical_make, canonical_model) from a listing title, or (make, None) if only make matched."""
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

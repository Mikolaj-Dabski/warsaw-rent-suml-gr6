"""Opis kolumn: nazwy surowe, nazwy docelowe i dopuszczalne zakresy."""

TARGET = "gross_price"

# Nazwa surowa -> nazwa używana w projekcie.
NUMERIC_COLUMNS = {
    "area": "area",
    "room_num": "rooms",
    "floor": "floor",
    "total_floor": "total_floors",
    "year_built": "year_built",
}

BINARY_COLUMNS = {
    "furniture(meble)": "furniture",
    "balcony(balkon)": "balcony",
    "terrace(taras)": "terrace",
    "garden(ogródek)": "garden",
    "basement(piwnica)": "basement",
    "elevator(winda)": "elevator",
    "separate kitchen(oddzielna kuchnia)": "separate_kitchen",
    "utility room(pom. użytkowe)": "utility_room",
    "air conditioning(klimatyzacja)": "air_conditioning",
}

# Grupy cech binarnych zastępowane jedną liczbą (ile z nich ma mieszkanie).
COUNTED_COLUMNS = {
    "appliance_count": [
        "fridge(lodówka)",
        "stove(kuchenka)",
        "oven(piekarnik)",
        "washer(pralka)",
        "dish_washer(zmywarka)",
        "tv_set(telewizor)",
    ],
    "media_count": [
        "internet",
        "cable TV(telewizja kablowa)",
        "telephone(telefon)",
    ],
}

# Przedrostek kolumn one-hot -> nazwa odtworzonej cechy kategorycznej.
CATEGORY_PREFIXES = {
    "district_": "district",
    "build_type_": "building_type",
}

UNKNOWN_CATEGORY = "brak danych"
OTHER_DISTRICT = "inna / nieokreślona"

# W ogłoszeniach pole dzielnicy bywa wypełnione nazwą okolicy, miasta
# albo województwa, dlatego takie wpisy trzeba ujednolicić.
DISTRICT_ALIASES = {
    "Centrum": "Śródmieście",
    "Metro Wilanowska": "Mokotów",
    "Warszawa": OTHER_DISTRICT,
    "mazowieckie": OTHER_DISTRICT,
}

NUMERIC_FEATURES = [
    *NUMERIC_COLUMNS.values(),
    *COUNTED_COLUMNS,
    *BINARY_COLUMNS.values(),
]
CATEGORICAL_FEATURES = list(CATEGORY_PREFIXES.values())
FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES

# Zakresy wiarygodnych wartości; oferty spoza nich to błędy w ogłoszeniach.
AREA_RANGE = (12, 200)
YEAR_BUILT_RANGE = (1850, 2023)
PRICE_PER_SQM_RANGE = (20, 150)

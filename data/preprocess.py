"""Czyszczenie surowych ofert i budowa cech dla modelu."""

import pandas as pd

from config import PROCESSED_DATA_FILE
from data.download import download_dataset
from data.schema import (
    AREA_RANGE,
    BINARY_COLUMNS,
    CATEGORY_PREFIXES,
    COUNTED_COLUMNS,
    DISTRICT_ALIASES,
    FEATURES,
    NUMERIC_COLUMNS,
    PRICE_PER_SQM_RANGE,
    TARGET,
    UNKNOWN_CATEGORY,
    YEAR_BUILT_RANGE,
)


def category_label(column: str, prefix: str) -> str:
    """Odczytaj polską etykietę kategorii z nazwy kolumny one-hot.

    Przykłady: "build_type_Tenement(kamienica)" -> "kamienica",
    "district_ Wola" -> "Wola".
    """
    label = column.removeprefix(prefix)
    if "(" in label:
        label = label.partition("(")[2].rstrip(")")
    return label.strip()


def decode_category(raw_offers: pd.DataFrame, prefix: str) -> pd.Series:
    """Zamień grupę kolumn one-hot z powrotem na jedną cechę tekstową."""
    columns = [name for name in raw_offers.columns if name.startswith(prefix)]
    indicators = raw_offers[columns].rename(
        columns={name: category_label(name, prefix) for name in columns}
    )
    has_category = indicators.sum(axis=1) > 0
    return indicators.idxmax(axis=1).where(has_category, UNKNOWN_CATEGORY)


def build_features(raw_offers: pd.DataFrame) -> pd.DataFrame:
    """Zbuduj tabelę z cechami modelu i ceną na podstawie surowych ofert."""
    renamed_columns = NUMERIC_COLUMNS | BINARY_COLUMNS
    offers = raw_offers[list(renamed_columns)].rename(columns=renamed_columns)

    for feature, columns in COUNTED_COLUMNS.items():
        offers[feature] = raw_offers[columns].sum(axis=1)
    for prefix, feature in CATEGORY_PREFIXES.items():
        offers[feature] = decode_category(raw_offers, prefix)
    offers["district"] = offers["district"].replace(DISTRICT_ALIASES)

    # Błędny rok (np. 20202) nie przekreśla oferty: staje się brakiem danych,
    # który uzupełnia dopiero potok modelu.
    valid_year = offers["year_built"].between(*YEAR_BUILT_RANGE)
    offers["year_built"] = offers["year_built"].where(valid_year)

    offers[TARGET] = raw_offers[TARGET]
    return offers[[*FEATURES, TARGET]]


def remove_invalid_offers(offers: pd.DataFrame) -> pd.DataFrame:
    """Odrzuć oferty z wartościami odstającymi lub wzajemnie sprzecznymi."""
    price_per_sqm = offers[TARGET] / offers["area"]
    is_valid = (
        offers["area"].between(*AREA_RANGE)
        & price_per_sqm.between(*PRICE_PER_SQM_RANGE)
        & (offers["floor"] <= offers["total_floors"])
    )
    return offers[is_valid].reset_index(drop=True)


def prepare_offers(raw_offers: pd.DataFrame) -> pd.DataFrame:
    """Wykonaj pełne przygotowanie danych: duplikaty, cechy, filtrowanie."""
    return remove_invalid_offers(build_features(raw_offers.drop_duplicates()))


def load_offers() -> pd.DataFrame:
    """Pobierz dane (jeśli trzeba), przygotuj je i zapisz wynik na dysku."""
    offers = prepare_offers(pd.read_csv(download_dataset()))
    PROCESSED_DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    offers.to_csv(PROCESSED_DATA_FILE, index=False)
    return offers


if __name__ == "__main__":
    print(f"Przygotowano {len(load_offers())} ofert: {PROCESSED_DATA_FILE}")

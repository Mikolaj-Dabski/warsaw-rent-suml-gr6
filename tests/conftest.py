"""Dane testowe współdzielone przez testy."""

import pandas as pd
import pytest

from data.schema import BINARY_COLUMNS, COUNTED_COLUMNS, FEATURES


@pytest.fixture(name="raw_offers")
def fixture_raw_offers() -> pd.DataFrame:
    """Mała tabela o takim samym układzie kolumn jak zbiór z Kaggle."""
    offer = {
        "area": 50.0,
        "room_num": 2.0,
        "floor": 3.0,
        "total_floor": 5.0,
        "year_built": 2005.0,
        "district_ Wola": 1.0,
        "district_ Centrum": 0.0,
        "build_type_Apartment_medium_q(blok)": 1.0,
        "build_type_Tenement(kamienica)": 0.0,
        "gross_price": 3000.0,
    }
    flags = [*BINARY_COLUMNS, *sum(COUNTED_COLUMNS.values(), [])]
    offer |= {name: 1.0 for name in flags}
    return pd.DataFrame([offer | {"area": area} for area in (40, 50, 60)])


@pytest.fixture(name="flat")
def fixture_flat() -> dict:
    """Typowe mieszkanie opisane cechami modelu."""
    return dict.fromkeys(FEATURES, 0) | {
        "area": 45,
        "rooms": 2,
        "floor": 2,
        "total_floors": 5,
        "year_built": 2005,
        "appliance_count": 4,
        "district": "Wola",
        "building_type": "blok",
    }

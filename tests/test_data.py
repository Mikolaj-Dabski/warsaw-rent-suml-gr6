"""Testy warstwy danych."""

import io
import zipfile

import pytest

from data.download import download_dataset, extract_csv
from data.market import adjust_rates, district_rates
from data.preprocess import build_features, category_label, prepare_offers
from data.schema import FEATURES, TARGET, UNKNOWN_CATEGORY


def test_extract_csv_reads_plain_and_zipped_content():
    """Pobrany plik może być zwykłym CSV albo archiwum ZIP."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("offers.csv", "a,b")
    assert extract_csv(buffer.getvalue(), "offers.csv") == b"a,b"
    assert extract_csv(b"a,b", "offers.csv") == b"a,b"


def test_download_keeps_existing_file(tmp_path):
    """Istniejący plik nie jest pobierany ponownie."""
    existing_file = tmp_path / "offers.csv"
    existing_file.write_text("a,b", encoding="utf-8")
    assert download_dataset(existing_file).read_text(encoding="utf-8") == "a,b"


@pytest.mark.parametrize(
    ("column", "prefix", "expected"),
    [
        ("district_ Wola", "district_", "Wola"),
        ("build_type_Tenement(kamienica)", "build_type_", "kamienica"),
    ],
)
def test_category_label(column, prefix, expected):
    """Etykieta pochodzi z nawiasu albo z reszty nazwy kolumny."""
    assert category_label(column, prefix) == expected


def test_build_features_decodes_categories(raw_offers):
    """Kolumny one-hot stają się cechami tekstowymi, a grupy - liczbą."""
    raw_offers.loc[0, ["district_ Wola", "district_ Centrum"]] = [0, 1]
    raw_offers.loc[1, "build_type_Apartment_medium_q(blok)"] = 0
    offers = build_features(raw_offers)
    assert list(offers.columns) == [*FEATURES, TARGET]
    assert offers["district"].tolist() == ["Śródmieście", "Wola", "Wola"]
    assert offers.loc[1, "building_type"] == UNKNOWN_CATEGORY
    assert offers.loc[0, "appliance_count"] == 6


def test_impossible_year_becomes_missing(raw_offers):
    """Rok 20202 jest brakiem danych, a oferta zostaje w zbiorze."""
    raw_offers.loc[0, "year_built"] = 20202
    offers = prepare_offers(raw_offers)
    assert len(offers) == 3
    assert offers["year_built"].isna().tolist() == [True, False, False]


@pytest.mark.parametrize(
    ("column", "value"),
    [("area", 3), ("gross_price", 50000), ("floor", 9)],
)
def test_invalid_offers_are_removed(raw_offers, column, value):
    """Oferta z nierealną wartością znika ze zbioru."""
    raw_offers[column] = raw_offers[column].astype(float)
    raw_offers.loc[0, column] = value
    assert len(prepare_offers(raw_offers)) == 2


def test_duplicates_are_removed(raw_offers):
    """Powtórzone ogłoszenie liczy się raz."""
    raw_offers.loc[1] = raw_offers.loc[0]
    assert len(prepare_offers(raw_offers)) == 2


def test_district_rates_and_adjustment(raw_offers):
    """Stawki są liczone dla dzielnicy i skalowane o wzrost cen."""
    rates = district_rates(prepare_offers(raw_offers))
    assert rates.loc[0, "offer_count"] == 3
    assert rates.loc[0, "median_price_per_sqm"] == 60
    adjusted = adjust_rates(rates, 50)
    assert adjusted.loc[0, "median_price_per_sqm"] == pytest.approx(90)
    assert adjusted.loc[0, "offer_count"] == 3

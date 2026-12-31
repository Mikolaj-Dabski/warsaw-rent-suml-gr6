"""Statystyki rynkowe dzielnic, z którymi aplikacja porównuje wycenę."""

import pandas as pd

from data.schema import OTHER_DISTRICT, TARGET


def district_rates(offers: pd.DataFrame) -> pd.DataFrame:
    """Policz liczbę ofert oraz stawki najmu w każdej dzielnicy."""
    known_district = offers[offers["district"] != OTHER_DISTRICT]
    priced_offers = known_district.assign(
        price_per_sqm=known_district[TARGET] / known_district["area"]
    )
    rates = priced_offers.groupby("district").agg(
        offer_count=(TARGET, "size"),
        mean_price=(TARGET, "mean"),
        median_price=(TARGET, "median"),
        median_price_per_sqm=("price_per_sqm", "median"),
    )
    return rates.round(2).reset_index()


def adjust_rates(rates: pd.DataFrame, growth_percent: float) -> pd.DataFrame:
    """Przelicz stawki dzielnic o podany procentowy wzrost cen."""
    price_columns = ["mean_price", "median_price", "median_price_per_sqm"]
    adjusted = rates.copy()
    adjusted[price_columns] *= 1 + growth_percent / 100
    return adjusted

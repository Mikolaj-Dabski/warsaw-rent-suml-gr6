"""Wspólne ścieżki i stałe używane przez warstwy data, model i app."""

from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent

RAW_DATA_FILE = PROJECT_DIR / "data" / "raw" / "data_clean.csv"
PROCESSED_DATA_FILE = PROJECT_DIR / "data" / "processed" / "offers.csv"

ARTIFACTS_DIR = PROJECT_DIR / "model" / "artifacts"
MODEL_FILE = ARTIFACTS_DIR / "rent_model.joblib"
REPORT_FILE = ARTIFACTS_DIR / "report.json"

# Stałe ziarno sprawia, że trening daje te same wyniki na każdym komputerze.
RANDOM_SEED = 42

# Rok, z którego pochodzą ogłoszenia w zbiorze danych.
DATA_YEAR = 2021

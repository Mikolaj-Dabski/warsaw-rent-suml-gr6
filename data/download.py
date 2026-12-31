"""Pobieranie surowego zbioru ofert najmu z serwisu Kaggle."""

import io
import zipfile
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

from config import RAW_DATA_FILE

DATASET_PAGE = (
    "https://www.kaggle.com/datasets/beksultankarimov/warsaw-flat-rent-prices"
)
DOWNLOAD_URL = (
    "https://www.kaggle.com/api/v1/datasets/download/"
    "beksultankarimov/warsaw-flat-rent-prices/data_clean.csv"
)
TIMEOUT_SECONDS = 60


class DatasetDownloadError(RuntimeError):
    """Nie udało się pobrać zbioru danych."""


def extract_csv(content: bytes, file_name: str) -> bytes:
    """Zwróć zawartość CSV; Kaggle wysyła plik spakowany w archiwum ZIP."""
    buffer = io.BytesIO(content)
    if not zipfile.is_zipfile(buffer):
        return content
    with zipfile.ZipFile(buffer) as archive:
        return archive.read(file_name)


def download_dataset(destination: Path = RAW_DATA_FILE) -> Path:
    """Pobierz zbiór danych, o ile nie ma go jeszcze na dysku."""
    if destination.exists():
        return destination
    try:
        with urlopen(DOWNLOAD_URL, timeout=TIMEOUT_SECONDS) as response:
            content = response.read()
    except (URLError, TimeoutError) as error:
        raise DatasetDownloadError(
            "Nie udało się pobrać danych. Pobierz ręcznie data_clean.csv "
            f"z {DATASET_PAGE} i zapisz go jako {destination}."
        ) from error
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(extract_csv(content, "data_clean.csv"))
    return destination


if __name__ == "__main__":
    print(f"Dane zapisane w: {download_dataset()}")

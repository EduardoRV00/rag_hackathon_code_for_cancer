"""Dataset preparation stub."""

from __future__ import annotations

from pathlib import Path

BRONZE_DIR = Path("datalake/bronze")
SILVER_DIR = Path("datalake/silver")


def prepare_dataset() -> None:
    """Placeholder for ETL pipeline."""
    SILVER_DIR.mkdir(parents=True, exist_ok=True)
    print("Reading raw events from", BRONZE_DIR)
    print("Writing cleaned dataset to", SILVER_DIR)


if __name__ == "__main__":
    prepare_dataset()

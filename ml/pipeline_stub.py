"""Pipeline stub for future ML experiments."""

from __future__ import annotations

from pathlib import Path

DATA_ROOT = Path("datalake")


def run_pipeline() -> None:
    """Entry point for future ML pipeline."""
    print("Loading data from", DATA_ROOT)
    # TODO: Implement data loading, feature engineering, training, evaluation, and export.


if __name__ == "__main__":
    run_pipeline()

"""Data lake logging helpers (future integration)."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

from app.config import settings

DATA_LAKE_ROOT = Path("datalake/bronze")


def log_conversation_event(event: dict[str, Any]) -> None:
    """Persist a conversation event locally (to be replaced by S3/MinIO)."""
    DATA_LAKE_ROOT.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S_%f")
    file_path = DATA_LAKE_ROOT / f"conversation_{timestamp}.json"
    file_path.write_text(str(event), encoding="utf-8")

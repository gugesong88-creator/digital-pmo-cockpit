"""Shared paths and formatting helpers for Digital PMO Cockpit."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
OUTPUTS_DIR = BASE_DIR / "outputs"
ASSETS_DIR = BASE_DIR / "assets"


def ensure_directories() -> None:
    """Create project data, output, and asset directories if missing."""
    for path in (DATA_DIR, OUTPUTS_DIR, ASSETS_DIR):
        path.mkdir(parents=True, exist_ok=True)


def normalize_text(value) -> str:
    """Return a clean string value and keep missing values as empty strings."""
    if pd.isna(value):
        return ""
    return str(value).strip()


def format_currency(value: float, currency: str = "¥") -> str:
    """Format a numeric amount for dashboard display."""
    return f"{currency}{float(value or 0):,.0f}"


def current_week_label(today) -> str:
    """Return an ISO calendar week label such as CW23."""
    timestamp = pd.Timestamp(today)
    return f"CW{int(timestamp.isocalendar().week):02d}"

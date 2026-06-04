"""Data loading and schema validation utilities."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd
import streamlit as st

from src.utils import DATA_DIR, normalize_text


PROJECT_COLUMNS = [
    "project_id",
    "project_name",
    "project_type",
    "business_domain",
    "entity",
    "it_pm",
    "business_owner",
    "vendor",
    "budget",
    "planned_start",
    "planned_end",
    "actual_start",
    "actual_end",
    "current_phase",
    "completion_rate",
    "on_track",
    "on_schedule",
    "risk_level",
    "pre_bbp_status",
    "uat_status",
    "go_live_status",
    "blocked_reason",
    "next_action",
    "last_update_week",
]

OPEN_POINT_COLUMNS = [
    "open_point_id",
    "project_id",
    "category",
    "description",
    "owner",
    "priority",
    "status",
    "created_at",
    "due_date",
    "closed_at",
]

MILESTONE_COLUMNS = [
    "milestone_id",
    "project_id",
    "milestone_name",
    "planned_date",
    "actual_date",
    "status",
]


def _read_file(uploaded_file, default_path: Path) -> pd.DataFrame:
    """Read a default or uploaded CSV/Excel file into a DataFrame."""
    if uploaded_file is None:
        return pd.read_csv(default_path)

    filename = uploaded_file.name.lower()
    try:
        if filename.endswith(".csv"):
            return pd.read_csv(uploaded_file)
        if filename.endswith((".xlsx", ".xls")):
            return pd.read_excel(uploaded_file)
    except Exception as exc:
        st.error(f"读取文件失败：{uploaded_file.name}。错误信息：{exc}")
        st.stop()

    st.error(f"不支持的文件类型：{uploaded_file.name}。请上传 CSV、XLSX 或 XLS 文件。")
    st.stop()


def _validate_columns(df: pd.DataFrame, required_columns: Iterable[str], dataset_name: str) -> pd.DataFrame:
    """Validate required columns and stop the Streamlit app on schema errors."""
    missing = [column for column in required_columns if column not in df.columns]
    if missing:
        st.error(f"{dataset_name} 缺少必要字段：{', '.join(missing)}")
        st.stop()
    return df.copy()


def _coerce_projects(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize project date, numeric, boolean, and text columns."""
    for column in ["planned_start", "planned_end", "actual_start", "actual_end"]:
        df[column] = pd.to_datetime(df[column], errors="coerce")

    df["budget"] = pd.to_numeric(df["budget"], errors="coerce").fillna(0)
    df["completion_rate"] = pd.to_numeric(df["completion_rate"], errors="coerce").fillna(0).clip(0, 100)

    for column in ["on_track", "on_schedule"]:
        df[column] = df[column].astype(str).str.lower().map({"true": True, "false": False, "1": True, "0": False}).fillna(False)

    for column in df.select_dtypes(include=["object"]).columns:
        df[column] = df[column].map(normalize_text)

    return df


def _coerce_open_points(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize open point date and text columns."""
    for column in ["created_at", "due_date", "closed_at"]:
        df[column] = pd.to_datetime(df[column], errors="coerce")

    for column in df.select_dtypes(include=["object"]).columns:
        df[column] = df[column].map(normalize_text)

    return df


def _coerce_milestones(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize milestone date and text columns."""
    for column in ["planned_date", "actual_date"]:
        df[column] = pd.to_datetime(df[column], errors="coerce")

    for column in df.select_dtypes(include=["object"]).columns:
        df[column] = df[column].map(normalize_text)

    return df


def load_projects(uploaded_file=None) -> pd.DataFrame:
    """Load project portfolio data from upload or default sample CSV."""
    df = _read_file(uploaded_file, DATA_DIR / "sample_projects.csv")
    df = _validate_columns(df, PROJECT_COLUMNS, "Project Portfolio")
    return _coerce_projects(df)


def load_open_points(uploaded_file=None) -> pd.DataFrame:
    """Load open point data from upload or default sample CSV."""
    df = _read_file(uploaded_file, DATA_DIR / "sample_open_points.csv")
    df = _validate_columns(df, OPEN_POINT_COLUMNS, "Open Points")
    return _coerce_open_points(df)


def load_milestones(uploaded_file=None) -> pd.DataFrame:
    """Load milestone tracker data from upload or default sample CSV."""
    df = _read_file(uploaded_file, DATA_DIR / "sample_milestones.csv")
    df = _validate_columns(df, MILESTONE_COLUMNS, "Milestone Tracker")
    return _coerce_milestones(df)

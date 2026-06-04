"""PMO risk rules for project portfolio status management."""

from __future__ import annotations

from datetime import date

import pandas as pd


ACTIVE_OPEN_POINT_STATUSES = ["Open", "In Progress"]
LATE_PHASES_AFTER_BBP = ["Development", "SIT", "UAT", "Go-Live", "Hypercare"]
LATE_PHASES_AFTER_UAT = ["UAT", "Go-Live", "Hypercare"]
CLOSED_OPEN_POINT_STATUSES = ["Resolved", "Closed"]


def apply_open_point_rules(open_points: pd.DataFrame, today: date | pd.Timestamp) -> pd.DataFrame:
    """Flag overdue open points using due date and closure status."""
    result = open_points.copy()
    today_ts = pd.Timestamp(today).normalize()
    result["due_date"] = pd.to_datetime(result["due_date"], errors="coerce")
    result["open_point_overdue"] = (
        result["due_date"].lt(today_ts)
        & ~result["status"].isin(CLOSED_OPEN_POINT_STATUSES)
    )
    return result


def _build_open_point_aggregates(open_points: pd.DataFrame) -> pd.DataFrame:
    """Aggregate active, overdue, P1, and P2 open point counts by project."""
    if open_points.empty:
        return pd.DataFrame(
            columns=[
                "project_id",
                "open_points_count",
                "overdue_open_points_count",
                "p1_open_points_count",
                "p2_open_points_count",
            ]
        )

    active_mask = ~open_points["status"].isin(CLOSED_OPEN_POINT_STATUSES)
    aggregate = (
        open_points.assign(
            active_open_point=active_mask.astype(int),
            overdue_open_point=open_points["open_point_overdue"].astype(int),
            p1_active=((open_points["priority"].eq("P1")) & active_mask).astype(int),
            p2_active=((open_points["priority"].eq("P2")) & active_mask).astype(int),
        )
        .groupby("project_id", as_index=False)
        .agg(
            open_points_count=("active_open_point", "sum"),
            overdue_open_points_count=("overdue_open_point", "sum"),
            p1_open_points_count=("p1_active", "sum"),
            p2_open_points_count=("p2_active", "sum"),
        )
    )
    return aggregate


def apply_project_risk_rules(projects: pd.DataFrame, open_points: pd.DataFrame, today: date | pd.Timestamp) -> pd.DataFrame:
    """Apply PMO schedule, BBP, UAT, Go-Live, blocked, and open point risk rules."""
    today_ts = pd.Timestamp(today).normalize()
    result = projects.copy()
    points_with_rules = apply_open_point_rules(open_points, today_ts)
    aggregates = _build_open_point_aggregates(points_with_rules)

    result = result.merge(aggregates, on="project_id", how="left")
    count_columns = [
        "open_points_count",
        "overdue_open_points_count",
        "p1_open_points_count",
        "p2_open_points_count",
    ]
    result[count_columns] = result[count_columns].fillna(0).astype(int)

    result["planned_end"] = pd.to_datetime(result["planned_end"], errors="coerce")
    result["days_to_planned_end"] = (result["planned_end"] - today_ts).dt.days

    result["schedule_risk"] = "ON_TIME"
    result.loc[
        result["planned_end"].lt(today_ts) & result["current_phase"].ne("Closed"),
        "schedule_risk",
    ] = "DELAYED"

    result["open_point_risk"] = "NORMAL"
    result.loc[result["open_points_count"].ge(5), "open_point_risk"] = "HIGH_OPEN_POINTS"

    result["bbp_risk"] = "NORMAL"
    result.loc[
        result["current_phase"].isin(LATE_PHASES_AFTER_BBP) & result["pre_bbp_status"].ne("Approved"),
        "bbp_risk",
    ] = "BBP_NOT_APPROVED"

    result["uat_risk"] = "NORMAL"
    result.loc[
        result["current_phase"].isin(LATE_PHASES_AFTER_UAT) & result["uat_status"].ne("Approved"),
        "uat_risk",
    ] = "UAT_NOT_APPROVED"

    result["go_live_risk"] = "NORMAL"
    result.loc[result["go_live_status"].eq("Delayed"), "go_live_risk"] = "GO_LIVE_DELAYED"

    result["blocked_risk"] = "NORMAL"
    result.loc[result["blocked_reason"].fillna("").astype(str).str.strip().ne(""), "blocked_risk"] = "BLOCKED"

    high_mask = (
        result["schedule_risk"].eq("DELAYED")
        | result["go_live_risk"].eq("GO_LIVE_DELAYED")
        | result["blocked_risk"].eq("BLOCKED")
        | result["p1_open_points_count"].gt(0)
    )
    medium_mask = (
        result["open_point_risk"].eq("HIGH_OPEN_POINTS")
        | result["uat_risk"].eq("UAT_NOT_APPROVED")
        | result["bbp_risk"].eq("BBP_NOT_APPROVED")
        | result["p2_open_points_count"].gt(0)
    )

    result["calculated_risk_level"] = "Low"
    result.loc[medium_mask, "calculated_risk_level"] = "Medium"
    result.loc[high_mask, "calculated_risk_level"] = "High"
    return result


def apply_pmo_rules(
    projects: pd.DataFrame,
    open_points: pd.DataFrame,
    today: date | pd.Timestamp,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return projects and open points with all PMO rule fields applied."""
    open_points_with_rules = apply_open_point_rules(open_points, today)
    projects_with_rules = apply_project_risk_rules(projects, open_points_with_rules, today)
    return projects_with_rules, open_points_with_rules

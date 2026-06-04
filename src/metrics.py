"""Metric and summary-table calculations for the PMO dashboard."""

from __future__ import annotations

import pandas as pd


PROJECT_DISPLAY_COLUMNS = [
    "project_id",
    "project_name",
    "entity",
    "business_domain",
    "project_type",
    "it_pm",
    "current_phase",
    "completion_rate",
    "planned_end",
    "calculated_risk_level",
    "schedule_risk",
    "open_points_count",
    "overdue_open_points_count",
    "p1_open_points_count",
    "p2_open_points_count",
    "pre_bbp_status",
    "uat_status",
    "go_live_status",
    "blocked_reason",
    "next_action",
    "last_update_week",
]

OPEN_POINT_DISPLAY_COLUMNS = [
    "open_point_id",
    "project_id",
    "project_name",
    "category",
    "description",
    "owner",
    "priority",
    "status",
    "created_at",
    "due_date",
    "open_point_overdue",
    "closed_at",
]


def _count_by(df: pd.DataFrame, column: str, value_name: str = "count") -> pd.DataFrame:
    """Return a count table for one categorical column."""
    if df.empty or column not in df.columns:
        return pd.DataFrame(columns=[column, value_name])
    return (
        df.groupby(column, dropna=False)
        .size()
        .reset_index(name=value_name)
        .sort_values(value_name, ascending=False)
    )


def _join_project_name(open_points: pd.DataFrame, projects: pd.DataFrame) -> pd.DataFrame:
    """Attach project names to open point rows for display and reports."""
    if "project_name" in open_points.columns:
        return open_points.copy()
    project_lookup = projects[["project_id", "project_name"]].drop_duplicates()
    return open_points.merge(project_lookup, on="project_id", how="left")


def calculate_kpis(projects: pd.DataFrame, open_points: pd.DataFrame) -> dict[str, float | int]:
    """Calculate headline KPI values for the dashboard."""
    total_projects = int(len(projects))
    delayed_projects = int(projects["schedule_risk"].eq("DELAYED").sum()) if not projects.empty else 0
    high_risk_projects = int(projects["calculated_risk_level"].eq("High").sum()) if not projects.empty else 0
    medium_risk_projects = int(projects["calculated_risk_level"].eq("Medium").sum()) if not projects.empty else 0
    total_open_points = int(len(open_points))
    overdue_open_points = int(open_points["open_point_overdue"].sum()) if not open_points.empty else 0
    uat_pending_projects = int(
        (
            projects["current_phase"].isin(["UAT", "Go-Live", "Hypercare"])
            & projects["uat_status"].ne("Approved")
        ).sum()
    ) if not projects.empty else 0
    go_live_delayed_projects = int(projects["go_live_status"].eq("Delayed").sum()) if not projects.empty else 0

    return {
        "Total Projects": total_projects,
        "On Track Projects": int(projects["on_track"].sum()) if not projects.empty else 0,
        "Delayed Projects": delayed_projects,
        "High Risk Projects": high_risk_projects,
        "Medium Risk Projects": medium_risk_projects,
        "Total Open Points": total_open_points,
        "Overdue Open Points": overdue_open_points,
        "UAT Pending Projects": uat_pending_projects,
        "Go-Live Delayed Projects": go_live_delayed_projects,
        "Total Budget": float(projects["budget"].sum()) if not projects.empty else 0.0,
        "Average Completion Rate": float(projects["completion_rate"].mean()) if not projects.empty else 0.0,
    }


def build_summary_tables(projects: pd.DataFrame, open_points: pd.DataFrame, milestones: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Build all chart and detail tables used by the dashboard and reports."""
    open_points_named = _join_project_name(open_points, projects)

    high_risk_projects = (
        projects[projects["calculated_risk_level"].eq("High")]
        .sort_values(["p1_open_points_count", "overdue_open_points_count", "days_to_planned_end"], ascending=[False, False, True])
        .loc[:, [column for column in PROJECT_DISPLAY_COLUMNS if column in projects.columns]]
    )
    delayed_projects = (
        projects[projects["schedule_risk"].eq("DELAYED")]
        .sort_values(["days_to_planned_end", "overdue_open_points_count"], ascending=[True, False])
        .loc[:, [column for column in PROJECT_DISPLAY_COLUMNS if column in projects.columns]]
    )
    uat_pending = (
        projects[
            projects["current_phase"].isin(["UAT", "Go-Live", "Hypercare"])
            & projects["uat_status"].ne("Approved")
        ]
        .sort_values(["calculated_risk_level", "planned_end"], ascending=[True, True])
        .loc[:, [column for column in PROJECT_DISPLAY_COLUMNS if column in projects.columns]]
    )
    go_live_pending = (
        projects[
            projects["current_phase"].isin(["Go-Live", "Hypercare", "UAT"])
            & projects["go_live_status"].isin(["Not Started", "Ready", "Delayed"])
        ]
        .sort_values(["go_live_status", "planned_end"], ascending=[True, True])
        .loc[:, [column for column in PROJECT_DISPLAY_COLUMNS if column in projects.columns]]
    )
    open_point_list = (
        open_points_named.sort_values(["open_point_overdue", "priority", "due_date"], ascending=[False, True, True])
        .loc[:, [column for column in OPEN_POINT_DISPLAY_COLUMNS if column in open_points_named.columns]]
    )

    budget_by_domain = (
        projects.groupby("business_domain", dropna=False)["budget"]
        .sum()
        .reset_index(name="budget")
        .sort_values("budget", ascending=False)
        if not projects.empty
        else pd.DataFrame(columns=["business_domain", "budget"])
    )

    delayed_by_it_pm = (
        projects[projects["schedule_risk"].eq("DELAYED")]
        .groupby("it_pm", dropna=False)
        .size()
        .reset_index(name="delayed_projects")
        .sort_values("delayed_projects", ascending=False)
        if not projects.empty
        else pd.DataFrame(columns=["it_pm", "delayed_projects"])
    )

    return {
        "projects_by_phase": _count_by(projects, "current_phase", "projects"),
        "projects_by_risk_level": _count_by(projects, "calculated_risk_level", "projects"),
        "projects_by_entity": _count_by(projects, "entity", "projects"),
        "budget_by_business_domain": budget_by_domain,
        "open_points_by_category": _count_by(open_points, "category", "open_points"),
        "delayed_projects_by_it_pm": delayed_by_it_pm,
        "uat_status_distribution": _count_by(projects, "uat_status", "projects"),
        "go_live_status_distribution": _count_by(projects, "go_live_status", "projects"),
        "project_portfolio": projects.loc[:, [column for column in PROJECT_DISPLAY_COLUMNS if column in projects.columns]],
        "high_risk_projects": high_risk_projects,
        "delayed_projects": delayed_projects,
        "uat_pending": uat_pending,
        "go_live_pending": go_live_pending,
        "open_point_list": open_point_list,
        "milestone_tracker": milestones.copy(),
    }

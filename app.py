"""Streamlit app for Digital PMO Cockpit."""

from __future__ import annotations

from datetime import date
from html import escape

import pandas as pd
import plotly.express as px
import streamlit as st

from src.data_generator import generate_sample_data
from src.data_loader import load_milestones, load_open_points, load_projects
from src.metrics import build_summary_tables, calculate_kpis
from src.pmo_rules import apply_pmo_rules
from src.report_generator import generate_excel_report, generate_html_weekly_summary, generate_open_points_csv
from src.utils import DATA_DIR, ensure_directories, format_currency


st.set_page_config(
    page_title="Digital PMO Cockpit",
    page_icon="📌",
    layout="wide",
)


def ensure_sample_files() -> None:
    """Generate sample CSV files when they are missing."""
    ensure_directories()
    required_files = [
        DATA_DIR / "sample_projects.csv",
        DATA_DIR / "sample_open_points.csv",
        DATA_DIR / "sample_milestones.csv",
    ]
    if not all(path.exists() for path in required_files):
        generate_sample_data(DATA_DIR)


def inject_styles() -> None:
    """Apply lightweight dashboard styling."""
    st.markdown(
        """
        <style>
        .block-container {padding-top: 1.35rem; padding-bottom: 2.2rem;}
        h1, h2, h3 {letter-spacing: 0;}
        .subtitle {font-size: 1.05rem; color: #475467; margin-top: -0.4rem;}
        .intro-box {
            border-left: 4px solid #2a6f97;
            background: #f7fafc;
            border-radius: 8px;
            padding: 1rem 1.1rem;
            margin: 0.6rem 0 1.2rem;
            color: #1f2937;
        }
        .workflow-grid {
            display: grid;
            grid-template-columns: repeat(5, minmax(0, 1fr));
            gap: 0.75rem;
            margin: 0.4rem 0 1.1rem;
        }
        .workflow-step {
            border: 1px solid #e5e8ee;
            border-radius: 8px;
            background: #ffffff;
            padding: 0.85rem 0.9rem;
            min-height: 118px;
        }
        .workflow-step strong {
            display: block;
            color: #1f5f82;
            margin-bottom: 0.35rem;
        }
        .workflow-step span {
            color: #475467;
            font-size: 0.9rem;
        }
        .kanban-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 0.75rem;
            margin: 0.4rem 0 1.2rem;
        }
        .kanban-column {
            border: 1px solid #E5E8EE;
            border-radius: 8px;
            background: #F8FAFC;
            padding: 0.75rem;
            min-height: 320px;
        }
        .kanban-title {
            display: flex;
            justify-content: space-between;
            align-items: center;
            color: #17324D;
            font-weight: 750;
            margin-bottom: 0.65rem;
        }
        .kanban-count {
            background: #EAF1F8;
            color: #1F5F82;
            border-radius: 999px;
            padding: 0.1rem 0.55rem;
            font-size: 0.78rem;
        }
        .op-card {
            border: 1px solid #E5E8EE;
            border-left: 4px solid #2A6F97;
            border-radius: 8px;
            background: #FFFFFF;
            padding: 0.65rem 0.7rem;
            margin-bottom: 0.55rem;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
        }
        .op-card.p1 {border-left-color: #D92D20;}
        .op-card.p2 {border-left-color: #F79009;}
        .op-card strong {
            display: block;
            color: #111827;
            font-size: 0.86rem;
            margin-bottom: 0.25rem;
        }
        .op-card span {
            display: block;
            color: #667085;
            font-size: 0.78rem;
            line-height: 1.35;
        }
        div[data-testid="stMetric"] {
            background: #ffffff;
            border: 1px solid #e5e8ee;
            border-radius: 8px;
            padding: 0.85rem 1rem;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
        }
        div[data-testid="stMetricLabel"] p {font-size: 0.86rem;}
        div[data-testid="stMetricValue"] {font-size: 1.45rem;}
        .small-note {color: #667085; font-size: 0.9rem;}
        @media (max-width: 900px) {
            .workflow-grid {grid-template-columns: 1fr;}
            .kanban-grid {grid-template-columns: 1fr;}
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def filter_options(df: pd.DataFrame, column: str) -> list[str]:
    """Return sorted non-empty filter options from a DataFrame column."""
    if column not in df.columns:
        return []
    values = df[column].dropna().astype(str).str.strip()
    return sorted([value for value in values.unique().tolist() if value and value.lower() != "nan"])


def apply_sidebar_filters(projects: pd.DataFrame, filters: dict[str, list[str]]) -> pd.DataFrame:
    """Apply selected sidebar filters to the project portfolio."""
    filtered = projects.copy()
    for column, selected_values in filters.items():
        if selected_values and column in filtered.columns:
            filtered = filtered[filtered[column].astype(str).isin(selected_values)]
    return filtered


def filter_related_tables(
    projects: pd.DataFrame,
    open_points: pd.DataFrame,
    milestones: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Filter open points and milestones to the selected project IDs."""
    selected_project_ids = set(projects["project_id"].astype(str).tolist())
    filtered_open_points = open_points[open_points["project_id"].astype(str).isin(selected_project_ids)].copy()
    filtered_milestones = milestones[milestones["project_id"].astype(str).isin(selected_project_ids)].copy()
    return filtered_open_points, filtered_milestones


def plot_bar(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str,
    color: str | None = None,
    orientation: str = "v",
) -> None:
    """Render a Plotly bar chart with consistent PMO styling."""
    if df.empty:
        st.info(f"{title}: 当前筛选范围内暂无数据。")
        return

    fig = px.bar(
        df,
        x=x,
        y=y,
        orientation=orientation,
        color=color or x,
        text=y,
        color_discrete_sequence=["#2a6f97", "#2a9d8f", "#e9c46a", "#f4a261", "#e76f51", "#6c757d"],
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_layout(
        title=title,
        title_font_size=17,
        height=360,
        margin=dict(l=10, r=16, t=52, b=24),
        plot_bgcolor="white",
        paper_bgcolor="white",
        showlegend=False,
    )
    st.plotly_chart(fig, width="stretch")


def render_kpis(kpis: dict[str, float | int]) -> None:
    """Render KPI cards in two rows."""
    first_row = st.columns(5)
    first_row[0].metric("Total Projects", f"{int(kpis['Total Projects']):,}")
    first_row[1].metric("On Track Projects", f"{int(kpis['On Track Projects']):,}")
    first_row[2].metric("Delayed Projects", f"{int(kpis['Delayed Projects']):,}")
    first_row[3].metric("High Risk Projects", f"{int(kpis['High Risk Projects']):,}")
    first_row[4].metric("Total Open Points", f"{int(kpis['Total Open Points']):,}")

    second_row = st.columns(4)
    second_row[0].metric("Overdue Open Points", f"{int(kpis['Overdue Open Points']):,}")
    second_row[1].metric("UAT Pending Projects", f"{int(kpis['UAT Pending Projects']):,}")
    second_row[2].metric("Total Budget", format_currency(kpis["Total Budget"]))
    second_row[3].metric("Average Completion Rate", f"{float(kpis['Average Completion Rate']):.1f}%")


def render_weekly_workflow() -> None:
    """Render the PMO weekly meeting workflow narrative."""
    st.subheader("PMO Weekly Meeting Workflow")
    st.markdown(
        """
        <div class="workflow-grid">
            <div class="workflow-step"><strong>Pre-meeting<br>Risk Scan</strong><span>周会前扫描延期、Blocked、审批异常和 P1/P2 Open Point。</span></div>
            <div class="workflow-step"><strong>Portfolio<br>Review</strong><span>按 entity、business domain、IT PM 和 risk level 复盘项目组合。</span></div>
            <div class="workflow-step"><strong>Open Point<br>Follow-up</strong><span>跟踪 owner、priority、due date 和状态流。</span></div>
            <div class="workflow-step"><strong>Decision<br>Log</strong><span>沉淀风险原因、下周 action、负责人和截止日期。</span></div>
            <div class="workflow-step"><strong>Weekly Report<br>Export</strong><span>周会后导出 PMO Report、Weekly Summary 和 Open Point CSV。</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_executive_summary(
    kpis: dict[str, float | int],
    projects: pd.DataFrame,
    open_points: pd.DataFrame,
    milestones: pd.DataFrame,
    high_risk_projects: pd.DataFrame,
) -> None:
    """Render the weekly PMO executive summary and focus list."""
    blocked_projects = 0
    if "blocked_reason" in projects.columns and not projects.empty:
        blocked_projects = int(projects["blocked_reason"].fillna("").astype(str).str.strip().ne("").sum())

    active_open_points = open_points.copy()
    if "status" in active_open_points.columns:
        active_open_points = active_open_points[
            ~active_open_points["status"].astype(str).str.lower().isin(["resolved", "closed"])
        ]
    p1_p2_open_points = 0
    if "priority" in active_open_points.columns and not active_open_points.empty:
        p1_p2_open_points = int(active_open_points["priority"].isin(["P1", "P2"]).sum())

    delayed_milestones = int(milestones["status"].eq("Delayed").sum()) if not milestones.empty and "status" in milestones else 0
    pending_bbp_uat = 0
    if not projects.empty:
        pending_bbp_uat = int(
            projects["pre_bbp_status"].ne("Approved").sum()
            + projects["uat_status"].ne("Approved").sum()
        )

    st.subheader("This Week Executive Summary")
    summary_cols = st.columns(5)
    summary_cols[0].metric("High Risk Projects", f"{int(kpis['High Risk Projects']):,}")
    summary_cols[1].metric("Delayed Milestones", f"{delayed_milestones:,}")
    summary_cols[2].metric("Blocked Projects", f"{blocked_projects:,}")
    summary_cols[3].metric("Pending BBP / UAT", f"{pending_bbp_uat:,}")
    summary_cols[4].metric("P1/P2 Open Points", f"{p1_p2_open_points:,}")

    focus_list = build_meeting_risk_table(high_risk_projects).head(8)
    if not focus_list.empty:
        st.caption("Weekly Focus List: 用于周会前快速定位本周需要管理层关注的项目。")
        st.dataframe(focus_list, width="stretch", hide_index=True, height=260)


def render_charts(summary_tables: dict[str, pd.DataFrame]) -> None:
    """Render dashboard chart sections."""
    left, right = st.columns(2)
    with left:
        plot_bar(summary_tables["projects_by_phase"], "current_phase", "projects", "Projects by Phase")
        plot_bar(summary_tables["projects_by_entity"], "entity", "projects", "Projects by Entity")
        plot_bar(summary_tables["open_points_by_category"], "category", "open_points", "Open Points by Category")
        plot_bar(summary_tables["uat_status_distribution"], "uat_status", "projects", "UAT Status Distribution")
    with right:
        plot_bar(summary_tables["projects_by_risk_level"], "calculated_risk_level", "projects", "Projects by Risk Level")
        plot_bar(summary_tables["budget_by_business_domain"], "business_domain", "budget", "Budget by Business Domain")
        plot_bar(summary_tables["delayed_projects_by_it_pm"], "it_pm", "delayed_projects", "Delayed Projects by IT PM")
        plot_bar(summary_tables["go_live_status_distribution"], "go_live_status", "projects", "Go-Live Status Distribution")


def render_detail_tables(summary_tables: dict[str, pd.DataFrame]) -> None:
    """Render detail tables inside tabs."""
    tabs = st.tabs(
        [
            "Project Portfolio",
            "High Risk Projects",
            "Delayed Projects",
            "Open Points",
            "UAT Pending",
            "Go-Live Pending",
            "Milestone Tracker",
        ]
    )
    table_keys = [
        "project_portfolio",
        "high_risk_projects",
        "delayed_projects",
        "open_point_list",
        "uat_pending",
        "go_live_pending",
        "milestone_tracker",
    ]
    for tab, key in zip(tabs, table_keys, strict=True):
        with tab:
            st.dataframe(summary_tables[key], width="stretch", height=440)


def build_meeting_risk_table(projects: pd.DataFrame) -> pd.DataFrame:
    """Build a PMO meeting-material table with risk reason and action fields."""
    rows = []
    for row in projects.itertuples(index=False):
        reasons = []
        if getattr(row, "schedule_risk", "") == "DELAYED":
            reasons.append("Schedule delayed")
        blocked_reason = str(getattr(row, "blocked_reason", "") or "").strip()
        if blocked_reason:
            reasons.append(f"Blocked: {blocked_reason}")
        if getattr(row, "bbp_risk", "") == "BBP_NOT_APPROVED":
            reasons.append("BBP not approved")
        if getattr(row, "uat_risk", "") == "UAT_NOT_APPROVED":
            reasons.append("UAT not approved")
        if getattr(row, "go_live_risk", "") == "GO_LIVE_DELAYED":
            reasons.append("Go-Live delayed")
        if int(getattr(row, "p1_open_points_count", 0)) > 0:
            reasons.append(f"P1 open points: {getattr(row, 'p1_open_points_count')}")
        if int(getattr(row, "p2_open_points_count", 0)) > 0:
            reasons.append(f"P2 open points: {getattr(row, 'p2_open_points_count')}")

        rows.append(
            {
                "Project": getattr(row, "project_name", ""),
                "Phase": getattr(row, "current_phase", ""),
                "Risk Level": getattr(row, "calculated_risk_level", ""),
                "Risk Reason": "; ".join(reasons) if reasons else "Monitor",
                "Owner": getattr(row, "it_pm", ""),
                "Next Action": getattr(row, "next_action", ""),
                "Due Date": getattr(row, "planned_end", ""),
            }
        )
    return pd.DataFrame(rows)


def render_open_point_board(open_points: pd.DataFrame) -> None:
    """Render a lightweight Open Point board by workflow status."""
    st.subheader("Open Point Board")
    statuses = ["Open", "In Progress", "Resolved", "Closed"]
    board_columns = st.columns(4)

    for column_container, status in zip(board_columns, statuses, strict=True):
        status_rows = open_points[open_points["status"].astype(str).eq(status)].copy() if not open_points.empty else open_points
        status_rows = status_rows.sort_values(["priority", "due_date"], ascending=[True, True]).head(5)
        status_count = len(open_points[open_points["status"].astype(str).eq(status)]) if not open_points.empty else 0

        with column_container:
            st.markdown(
                f'<div class="kanban-title">{status}<span class="kanban-count">{status_count}</span></div>',
                unsafe_allow_html=True,
            )
            if status_rows.empty:
                st.markdown('<div class="op-card"><span>No open points in this status.</span></div>', unsafe_allow_html=True)
            for point in status_rows.itertuples(index=False):
                priority = str(getattr(point, "priority", ""))
                priority_class = "p1" if priority == "P1" else "p2" if priority == "P2" else ""
                st.markdown(
                    (
                        f'<div class="op-card {priority_class}">'
                        f'<strong>{escape(str(getattr(point, "project_name", "-")))}</strong>'
                        f'<span>{escape(priority)} | Owner: {escape(str(getattr(point, "owner", "-")))}</span>'
                        f'<span>Due: {escape(str(getattr(point, "due_date", "-")))}</span>'
                        f'<span>{escape(str(getattr(point, "description", "-")))[:120]}</span>'
                        "</div>"
                    ),
                    unsafe_allow_html=True,
                )


def render_milestone_timeline(milestones: pd.DataFrame, projects: pd.DataFrame) -> None:
    """Render a Gantt-like milestone timeline for PMO meeting review."""
    st.subheader("Milestone Timeline")
    if milestones.empty:
        st.info("Milestone Timeline: 当前筛选范围内暂无数据。")
        return

    selected_projects = (
        projects.sort_values(["calculated_risk_level", "planned_end"], ascending=[True, True])
        .head(10)["project_id"]
        .astype(str)
        .tolist()
        if not projects.empty
        else []
    )
    timeline = milestones[milestones["project_id"].astype(str).isin(selected_projects)].copy()
    if timeline.empty:
        timeline = milestones.head(80).copy()

    timeline["planned_date"] = pd.to_datetime(timeline["planned_date"], errors="coerce")
    timeline["end_date"] = timeline["planned_date"] + pd.Timedelta(days=4)
    timeline["milestone_label"] = timeline["project_id"].astype(str) + " | " + timeline["milestone_name"].astype(str)
    timeline = timeline.dropna(subset=["planned_date"]).sort_values("planned_date").head(80)
    if timeline.empty:
        st.info("Milestone Timeline: 当前筛选范围内暂无可渲染日期。")
        return

    fig = px.timeline(
        timeline,
        x_start="planned_date",
        x_end="end_date",
        y="milestone_label",
        color="status",
        title="RFP / BBP / SIT / UAT / Go-Live / Hypercare Timeline",
        color_discrete_map={
            "Delayed": "#E76F51",
            "In Progress": "#E9C46A",
            "Completed": "#2A9D8F",
            "Not Started": "#6C757D",
        },
    )
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(height=520, margin=dict(l=10, r=10, t=55, b=10), plot_bgcolor="white", paper_bgcolor="white")
    st.plotly_chart(fig, width="stretch")


def main() -> None:
    """Run the Streamlit dashboard."""
    ensure_sample_files()
    inject_styles()

    st.title("Digital PMO Cockpit")
    st.markdown('<div class="subtitle">企业 IT 项目组合管理驾驶舱</div>', unsafe_allow_html=True)
    st.caption("PMO Weekly Meeting Automation | Portfolio | Milestone | Risk | Open Point | Status Summary")

    with st.sidebar:
        st.header("数据上传")
        project_file = st.file_uploader("上传 Project Portfolio CSV / Excel", type=["csv", "xlsx", "xls"])
        open_point_file = st.file_uploader("上传 Open Points CSV / Excel", type=["csv", "xlsx", "xls"])
        milestone_file = st.file_uploader("上传 Milestones CSV / Excel", type=["csv", "xlsx", "xls"])
        selected_today = st.date_input("today", value=date.today())

    projects_raw = load_projects(project_file)
    open_points_raw = load_open_points(open_point_file)
    milestones_raw = load_milestones(milestone_file)
    projects_with_rules, open_points_with_rules = apply_pmo_rules(projects_raw, open_points_raw, selected_today)

    with st.sidebar:
        st.divider()
        st.header("筛选器")
        filters = {
            "entity": st.multiselect("entity", filter_options(projects_with_rules, "entity")),
            "business_domain": st.multiselect("business_domain", filter_options(projects_with_rules, "business_domain")),
            "project_type": st.multiselect("project_type", filter_options(projects_with_rules, "project_type")),
            "current_phase": st.multiselect("current_phase", filter_options(projects_with_rules, "current_phase")),
            "calculated_risk_level": st.multiselect(
                "calculated_risk_level",
                ["High", "Medium", "Low"],
            ),
            "it_pm": st.multiselect("it_pm", filter_options(projects_with_rules, "it_pm")),
            "uat_status": st.multiselect("uat_status", filter_options(projects_with_rules, "uat_status")),
            "go_live_status": st.multiselect("go_live_status", filter_options(projects_with_rules, "go_live_status")),
            "last_update_week": st.multiselect("last_update_week", filter_options(projects_with_rules, "last_update_week")),
        }

    filtered_projects = apply_sidebar_filters(projects_with_rules, filters)
    filtered_open_points, filtered_milestones = filter_related_tables(filtered_projects, open_points_with_rules, milestones_raw)
    summary_tables = build_summary_tables(filtered_projects, filtered_open_points, filtered_milestones)
    kpis = calculate_kpis(filtered_projects, filtered_open_points)

    st.markdown(
        """
        <div class="intro-box">
        本项目使用模拟项目台账、里程碑和 Open Point 数据，复现 PMO 周会前后的轻量工作流：
        周会前汇总项目状态并识别风险，周会中按 entity、business domain、IT PM 和 risk level 复盘，
        周会后导出 PMO Report、Weekly Summary 和 Open Point 归档。不包含任何真实公司数据。
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_weekly_workflow()
    render_executive_summary(
        kpis,
        filtered_projects,
        filtered_open_points,
        filtered_milestones,
        summary_tables["high_risk_projects"],
    )

    st.subheader("Risk Review Table")
    st.dataframe(build_meeting_risk_table(summary_tables["high_risk_projects"]), width="stretch", hide_index=True, height=420)

    render_open_point_board(summary_tables["open_point_list"])
    render_milestone_timeline(filtered_milestones, filtered_projects)

    st.subheader("Portfolio Dashboard")
    render_kpis(kpis)

    st.subheader("Portfolio Analytics")
    render_charts(summary_tables)

    st.subheader("Project Status Archive")
    render_detail_tables(summary_tables)

    st.subheader("Report Export Center")
    excel_report = generate_excel_report(
        summary_tables["project_portfolio"],
        summary_tables["open_point_list"],
        summary_tables["milestone_tracker"],
        summary_tables,
    )
    html_summary = generate_html_weekly_summary(
        kpis,
        summary_tables["high_risk_projects"],
        summary_tables["open_point_list"],
    )
    open_points_csv = generate_open_points_csv(summary_tables["open_point_list"])

    col_a, col_b, col_c = st.columns(3)
    with col_a:
        st.download_button(
            "下载 Excel PMO Report",
            data=excel_report,
            file_name="digital_pmo_report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    with col_b:
        st.download_button(
            "下载 HTML Weekly Project Status Summary",
            data=html_summary.encode("utf-8"),
            file_name="weekly_project_status_summary.html",
            mime="text/html",
        )
    with col_c:
        st.download_button(
            "下载 Open Point List CSV",
            data=open_points_csv,
            file_name="open_point_list.csv",
            mime="text/csv",
        )

    st.markdown(
        '<div class="small-note">默认样本数据由 data_generator.py 生成，仅用于作品集 Demo 和简历展示。</div>',
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()

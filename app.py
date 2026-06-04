"""Streamlit app for Digital PMO Cockpit."""

from __future__ import annotations

from datetime import date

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
    page_icon="PMO",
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


def main() -> None:
    """Run the Streamlit dashboard."""
    ensure_sample_files()
    inject_styles()

    st.title("Digital PMO Cockpit")
    st.markdown('<div class="subtitle">企业 IT 项目组合管理驾驶舱</div>', unsafe_allow_html=True)
    st.caption("APP Weekly Meeting & Project Portfolio Automation Demo")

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
        本项目使用模拟项目台账、里程碑和 open point 数据，复现企业 IT PMO 周度项目状态收集、
        风险跟踪和周报摘要生成流程。不包含任何真实公司数据。
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("Portfolio KPI")
    render_kpis(kpis)

    st.subheader("Portfolio Analytics")
    render_charts(summary_tables)

    st.subheader("Project & Open Point Details")
    render_detail_tables(summary_tables)

    st.subheader("下载区")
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

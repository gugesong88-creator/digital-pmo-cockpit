"""Downloadable Excel, HTML, and CSV report generation."""

from __future__ import annotations

from html import escape
from io import BytesIO

import pandas as pd


def _safe_text(value) -> str:
    """Return escaped text for HTML output."""
    if pd.isna(value) or value == "":
        return "-"
    return escape(str(value))


def _format_number(value) -> str:
    """Format KPI numbers for HTML output."""
    if isinstance(value, float):
        return f"{value:,.1f}"
    return f"{int(value):,}"


def generate_excel_report(
    projects: pd.DataFrame,
    open_points: pd.DataFrame,
    milestones: pd.DataFrame,
    summary_tables: dict[str, pd.DataFrame],
) -> BytesIO:
    """Generate a formatted PMO Excel report and return it as a BytesIO file."""
    output = BytesIO()
    sheets = {
        "Project Portfolio": projects,
        "High Risk Projects": summary_tables.get("high_risk_projects", pd.DataFrame()),
        "Delayed Projects": summary_tables.get("delayed_projects", pd.DataFrame()),
        "Open Points": open_points,
        "UAT Pending": summary_tables.get("uat_pending", pd.DataFrame()),
        "Go-Live Pending": summary_tables.get("go_live_pending", pd.DataFrame()),
        "Milestone Tracker": milestones,
    }

    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        workbook = writer.book
        header_format = workbook.add_format(
            {"bold": True, "font_color": "white", "bg_color": "#1F4E79", "border": 1, "align": "center"}
        )
        high_format = workbook.add_format({"font_color": "#B42318", "bold": True})
        medium_format = workbook.add_format({"font_color": "#B54708", "bold": True})
        money_format = workbook.add_format({"num_format": "¥#,##0"})
        percent_format = workbook.add_format({"num_format": "0%"})
        date_format = workbook.add_format({"num_format": "yyyy-mm-dd"})

        for sheet_name, df in sheets.items():
            clean_df = df.copy()
            clean_df.to_excel(writer, sheet_name=sheet_name, index=False)
            worksheet = writer.sheets[sheet_name]

            for col_num, column in enumerate(clean_df.columns):
                worksheet.write(0, col_num, column, header_format)
                width = min(max(len(str(column)) + 4, 14), 38)
                worksheet.set_column(col_num, col_num, width)

                column_lower = str(column).lower()
                if "budget" in column_lower:
                    worksheet.set_column(col_num, col_num, 16, money_format)
                if "date" in column_lower or column_lower.endswith("_start") or column_lower.endswith("_end"):
                    worksheet.set_column(col_num, col_num, 14, date_format)
                if "completion_rate" == column_lower:
                    worksheet.set_column(col_num, col_num, 16, percent_format)

            worksheet.freeze_panes(1, 0)
            if len(clean_df.columns) > 0:
                worksheet.autofilter(0, 0, max(len(clean_df), 1), len(clean_df.columns) - 1)

            if "calculated_risk_level" in clean_df.columns:
                risk_col = clean_df.columns.get_loc("calculated_risk_level")
                worksheet.conditional_format(1, risk_col, max(len(clean_df), 1), risk_col, {
                    "type": "text",
                    "criteria": "containing",
                    "value": "High",
                    "format": high_format,
                })
                worksheet.conditional_format(1, risk_col, max(len(clean_df), 1), risk_col, {
                    "type": "text",
                    "criteria": "containing",
                    "value": "Medium",
                    "format": medium_format,
                })

    output.seek(0)
    return output


def generate_html_weekly_summary(
    metrics: dict[str, float | int],
    high_risk_projects: pd.DataFrame,
    open_points: pd.DataFrame,
) -> str:
    """Generate a professional HTML weekly PMO status summary."""
    high_risk_rows = "\n".join(
        "<tr>"
        f"<td>{idx}</td>"
        f"<td>{_safe_text(row.project_id)}</td>"
        f"<td>{_safe_text(row.project_name)}</td>"
        f"<td>{_safe_text(row.it_pm)}</td>"
        f"<td>{_safe_text(row.current_phase)}</td>"
        f"<td>{_safe_text(row.schedule_risk)}</td>"
        f"<td>{_safe_text(row.next_action)}</td>"
        "</tr>"
        for idx, row in enumerate(high_risk_projects.head(10).itertuples(index=False), start=1)
    )
    if not high_risk_rows:
        high_risk_rows = '<tr><td colspan="7" class="empty">当前筛选范围内暂无高风险项目。</td></tr>'

    open_point_rows = "\n".join(
        "<tr>"
        f"<td>{idx}</td>"
        f"<td>{_safe_text(row.open_point_id)}</td>"
        f"<td>{_safe_text(getattr(row, 'project_name', ''))}</td>"
        f"<td>{_safe_text(row.priority)}</td>"
        f"<td>{_safe_text(row.status)}</td>"
        f"<td>{_safe_text(row.due_date)}</td>"
        f"<td>{_safe_text(row.description)}</td>"
        "</tr>"
        for idx, row in enumerate(open_points.head(10).itertuples(index=False), start=1)
    )
    if not open_point_rows:
        open_point_rows = '<tr><td colspan="7" class="empty">当前筛选范围内暂无 Open Point。</td></tr>'

    follow_up_items = []
    if int(metrics.get("High Risk Projects", 0)) > 0:
        follow_up_items.append("Review High risk projects with IT PMs and confirm recovery actions before the next weekly meeting.")
    if int(metrics.get("Overdue Open Points", 0)) > 0:
        follow_up_items.append("Push overdue Open Points to owners and require updated due dates or closure evidence.")
    if int(metrics.get("UAT Pending Projects", 0)) > 0:
        follow_up_items.append("Align UAT approval status with business owners and key users.")
    if int(metrics.get("Go-Live Delayed Projects", 0)) > 0:
        follow_up_items.append("Escalate Go-Live delayed projects and refresh readiness checklist.")
    if not follow_up_items:
        follow_up_items.append("Maintain weekly status hygiene and monitor upcoming milestones.")

    follow_up_html = "\n".join(f"<li>{escape(item)}</li>" for item in follow_up_items)

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Weekly Project Status Summary</title>
<style>
    body {{
        margin: 0;
        padding: 24px;
        background: #f4f6f8;
        color: #172033;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", Arial, sans-serif;
        font-size: 14px;
        line-height: 1.6;
    }}
    .container {{
        max-width: 1080px;
        margin: 0 auto;
        background: #ffffff;
        border: 1px solid #e5e8ee;
        border-radius: 8px;
        overflow: hidden;
        box-shadow: 0 10px 28px rgba(15, 23, 42, 0.08);
    }}
    .header {{
        background: #17324d;
        color: #ffffff;
        padding: 24px 28px;
    }}
    h1 {{ margin: 0 0 6px; font-size: 24px; letter-spacing: 0; }}
    h2 {{ margin: 28px 0 12px; font-size: 18px; }}
    .header p {{ margin: 0; color: #d9e7f4; }}
    .content {{ padding: 24px 28px 30px; }}
    .kpis {{
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 12px;
    }}
    .kpi {{
        border: 1px solid #e5e8ee;
        border-radius: 8px;
        padding: 14px 16px;
        background: #fbfcfd;
    }}
    .label {{ color: #667085; font-size: 12px; }}
    .value {{ font-size: 24px; font-weight: 700; margin-top: 4px; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 8px; }}
    th, td {{ border: 1px solid #e5e8ee; padding: 8px 10px; text-align: left; vertical-align: top; }}
    th {{ background: #eef3f8; font-weight: 700; }}
    .empty {{ text-align: center; color: #667085; }}
    .note {{
        margin-top: 22px;
        padding: 14px 16px;
        background: #f8fafc;
        border-left: 4px solid #2a6f97;
        border-radius: 6px;
    }}
</style>
</head>
<body>
<div class="container">
    <div class="header">
        <h1>Weekly Project Status Summary</h1>
        <p>Digital PMO Cockpit | APP Weekly Meeting & Project Portfolio Automation Demo</p>
    </div>
    <div class="content">
        <div class="kpis">
            <div class="kpi"><div class="label">Total Projects</div><div class="value">{_format_number(metrics.get("Total Projects", 0))}</div></div>
            <div class="kpi"><div class="label">High Risk Projects</div><div class="value">{_format_number(metrics.get("High Risk Projects", 0))}</div></div>
            <div class="kpi"><div class="label">Delayed Projects</div><div class="value">{_format_number(metrics.get("Delayed Projects", 0))}</div></div>
            <div class="kpi"><div class="label">Total Open Points</div><div class="value">{_format_number(metrics.get("Total Open Points", 0))}</div></div>
            <div class="kpi"><div class="label">Overdue Open Points</div><div class="value">{_format_number(metrics.get("Overdue Open Points", 0))}</div></div>
            <div class="kpi"><div class="label">UAT Pending Projects</div><div class="value">{_format_number(metrics.get("UAT Pending Projects", 0))}</div></div>
            <div class="kpi"><div class="label">Go-Live Delayed Projects</div><div class="value">{_format_number(metrics.get("Go-Live Delayed Projects", 0))}</div></div>
            <div class="kpi"><div class="label">Average Completion Rate</div><div class="value">{float(metrics.get("Average Completion Rate", 0)):,.1f}%</div></div>
        </div>

        <h2>High Risk Projects TOP10</h2>
        <table>
            <thead><tr><th>#</th><th>Project ID</th><th>Project Name</th><th>IT PM</th><th>Phase</th><th>Schedule</th><th>Next Action</th></tr></thead>
            <tbody>{high_risk_rows}</tbody>
        </table>

        <h2>Open Points TOP10</h2>
        <table>
            <thead><tr><th>#</th><th>Open Point ID</th><th>Project</th><th>Priority</th><th>Status</th><th>Due Date</th><th>Description</th></tr></thead>
            <tbody>{open_point_rows}</tbody>
        </table>

        <div class="note">
            <strong>Next Week Focus</strong>
            <ul>{follow_up_html}</ul>
        </div>
    </div>
</div>
</body>
</html>"""


def generate_open_points_csv(open_points: pd.DataFrame) -> BytesIO:
    """Return the Open Point list as a UTF-8 CSV BytesIO file."""
    output = BytesIO()
    output.write(open_points.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig"))
    output.seek(0)
    return output

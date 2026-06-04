"""Generate anonymized PMO sample data for the Streamlit demo."""

from __future__ import annotations

import random
import sys
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

if __package__ is None or __package__ == "":
    sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.utils import DATA_DIR, current_week_label, ensure_directories


PROJECT_TYPES = [
    "System Upgrade",
    "Data Dashboard",
    "AI PoC",
    "Interface Platform",
    "Workflow Automation",
    "Compliance",
    "Manufacturing IT",
]

BUSINESS_DOMAINS = [
    "Warehouse",
    "Production",
    "Quality",
    "HR",
    "Finance",
    "IT Infrastructure",
    "Commercial",
    "Manufacturing",
]

ENTITIES = ["ATJ", "ATD", "AC", "ATD II"]

PHASES = [
    "Idea",
    "Requirement",
    "RFP",
    "BM",
    "TAB",
    "Kickoff",
    "BBP",
    "Development",
    "SIT",
    "UAT",
    "Go-Live",
    "Hypercare",
    "Closed",
]

PRE_BBP_STATUSES = ["Not Started", "In Review", "Approved", "Not Required"]
UAT_STATUSES = ["Not Started", "In Progress", "Approved", "Failed", "Not Required"]
GO_LIVE_STATUSES = ["Not Started", "Ready", "Delayed", "Completed", "Not Required"]
RISK_LEVELS = ["Low", "Medium", "High"]
OPEN_POINT_CATEGORIES = ["Requirement", "Interface", "Infra", "Vendor", "UAT", "Security", "Budget", "Data", "Training", "Go-Live"]
OPEN_POINT_PRIORITIES = ["P1", "P2", "P3", "P4"]
OPEN_POINT_STATUSES = ["Open", "In Progress", "Resolved", "Closed"]
MILESTONES = [
    "RFP Completed",
    "BM Approved",
    "TAB Approved",
    "Kickoff",
    "BBP Signed",
    "SIT Completed",
    "UAT Approved",
    "Go-Live",
    "Hypercare Completed",
]
MILESTONE_STATUSES = ["Not Started", "In Progress", "Completed", "Delayed"]

PROJECT_NAME_PREFIXES = [
    "Warehouse Management",
    "Enterprise API",
    "Quality Judgement",
    "Employee Survey",
    "Production Data",
    "Predictive Maintenance",
    "Industrial KPI",
    "Change Release",
    "Manufacturing System",
    "Quality Data",
    "Finance Workflow",
    "Shopfloor Traceability",
    "Supplier Portal",
    "Data Governance",
    "Security Review",
    "Inventory Forecast",
    "Compliance Archive",
    "Interface Monitoring",
    "Operations Command",
    "HR Service",
]

PROJECT_NAME_SUFFIXES = [
    "Upgrade",
    "Platform",
    "Dashboard",
    "Automation",
    "PoC",
    "Rollout",
    "Migration",
    "Optimization",
    "Control Tower",
    "Tracker",
]

BLOCKED_REASONS = [
    "Pending business requirement confirmation",
    "Vendor resource allocation pending",
    "Infrastructure lead time longer than expected",
    "Security review not completed",
    "Budget approval waiting for next review cycle",
    "Interface test dependency not ready",
    "UAT key user availability conflict",
]

NEXT_ACTIONS = [
    "Confirm updated timeline with project team",
    "Align next milestone owner and due date",
    "Prepare steering committee update",
    "Close pending open points before next weekly meeting",
    "Follow up vendor delivery plan",
    "Revalidate UAT entry criteria",
    "Update project status package",
]

OPEN_POINT_DESCRIPTIONS = [
    "Clarify requirement scope and acceptance criteria",
    "Confirm interface mapping and test window",
    "Prepare infrastructure readiness checklist",
    "Follow up vendor delivery dependency",
    "Complete UAT defect retest and sign-off",
    "Close security review comments",
    "Validate budget change impact",
    "Clean sample data for SIT scenario",
    "Prepare key user training material",
    "Confirm go-live readiness checklist",
    "Resolve ownership gap for cross-team task",
    "Update project weekly status evidence",
]


def _random_date(start: date, end: date) -> date:
    """Return a random date between two dates inclusive."""
    delta_days = (end - start).days
    return start + timedelta(days=random.randint(0, max(delta_days, 0)))


def _phase_completion(phase: str) -> int:
    """Return a realistic completion rate range for a project phase."""
    ranges = {
        "Idea": (0, 8),
        "Requirement": (8, 18),
        "RFP": (15, 28),
        "BM": (20, 35),
        "TAB": (30, 45),
        "Kickoff": (35, 50),
        "BBP": (45, 62),
        "Development": (55, 75),
        "SIT": (68, 84),
        "UAT": (75, 92),
        "Go-Live": (88, 98),
        "Hypercare": (92, 99),
        "Closed": (100, 100),
    }
    low, high = ranges.get(phase, (0, 100))
    return random.randint(low, high)


def generate_projects(project_count: int = 90, today: date | None = None) -> pd.DataFrame:
    """Generate anonymized project portfolio sample records."""
    today = today or date.today()
    rows: list[dict] = []

    for idx in range(1, project_count + 1):
        project_id = f"PRJ-{idx:04d}"
        phase = random.choices(
            PHASES,
            weights=[4, 8, 6, 5, 5, 6, 10, 16, 12, 12, 7, 5, 6],
            k=1,
        )[0]

        duration = random.randint(75, 330)
        planned_start = _random_date(today - timedelta(days=280), today + timedelta(days=60))
        planned_end = planned_start + timedelta(days=duration)

        if idx <= 16:
            phase = random.choice(["Development", "SIT", "UAT", "Go-Live", "Hypercare"])
            planned_end = today - timedelta(days=random.randint(5, 85))
            planned_start = planned_end - timedelta(days=random.randint(110, 260))

        actual_start = planned_start + timedelta(days=random.randint(-8, 21))
        actual_end = ""
        if phase == "Closed":
            actual_end = planned_end + timedelta(days=random.randint(-12, 28))

        completion_rate = _phase_completion(phase)
        pre_bbp_status = "Approved" if phase in ["Development", "SIT", "UAT", "Go-Live", "Hypercare", "Closed"] else random.choice(PRE_BBP_STATUSES)
        uat_status = "Approved" if phase in ["Go-Live", "Hypercare", "Closed"] else random.choice(UAT_STATUSES)
        go_live_status = "Completed" if phase in ["Hypercare", "Closed"] else random.choice(GO_LIVE_STATUSES)

        if idx in range(18, 31):
            phase = random.choice(["UAT", "Go-Live", "Hypercare"])
            uat_status = random.choice(["Not Started", "In Progress", "Failed"])
        if idx in range(31, 41):
            phase = random.choice(["Go-Live", "Hypercare", "UAT"])
            go_live_status = "Delayed"
        if idx in range(41, 52):
            pre_bbp_status = random.choice(["Not Started", "In Review"])
            phase = random.choice(["Development", "SIT", "UAT"])

        blocked_reason = ""
        if idx % 9 == 0 or idx in [7, 23, 47, 64]:
            blocked_reason = random.choice(BLOCKED_REASONS)

        schedule_delayed = planned_end < today and phase != "Closed"
        on_schedule = not schedule_delayed
        on_track = bool(on_schedule and not blocked_reason and go_live_status != "Delayed")
        risk_level = random.choices(RISK_LEVELS, weights=[44, 36, 20], k=1)[0]
        if schedule_delayed or blocked_reason or go_live_status == "Delayed":
            risk_level = random.choice(["Medium", "High"])

        rows.append(
            {
                "project_id": project_id,
                "project_name": f"{random.choice(PROJECT_NAME_PREFIXES)} {random.choice(PROJECT_NAME_SUFFIXES)}",
                "project_type": random.choice(PROJECT_TYPES),
                "business_domain": random.choice(BUSINESS_DOMAINS),
                "entity": random.choice(ENTITIES),
                "it_pm": f"IT PM {random.randint(1, 12):02d}",
                "business_owner": f"Business Owner {random.randint(1, 16):02d}",
                "vendor": f"Vendor Partner {random.randint(1, 10):02d}",
                "budget": random.randint(80_000, 2_800_000),
                "planned_start": planned_start,
                "planned_end": planned_end,
                "actual_start": actual_start,
                "actual_end": actual_end,
                "current_phase": phase,
                "completion_rate": completion_rate,
                "on_track": on_track,
                "on_schedule": on_schedule,
                "risk_level": risk_level,
                "pre_bbp_status": pre_bbp_status,
                "uat_status": uat_status,
                "go_live_status": go_live_status,
                "blocked_reason": blocked_reason,
                "next_action": random.choice(NEXT_ACTIONS),
                "last_update_week": f"CW{random.randint(max(int(current_week_label(today)[2:]) - 8, 1), int(current_week_label(today)[2:])):02d}",
            }
        )

    return pd.DataFrame(rows)


def generate_open_points(projects: pd.DataFrame, open_point_count: int = 260, today: date | None = None) -> pd.DataFrame:
    """Generate anonymized open point records linked to projects."""
    today = today or date.today()
    project_ids = projects["project_id"].tolist()
    weighted_project_ids = project_ids + random.choices(project_ids, k=len(project_ids) * 2)
    rows: list[dict] = []

    for idx in range(1, open_point_count + 1):
        project_id = random.choice(weighted_project_ids)
        created_at = _random_date(today - timedelta(days=130), today - timedelta(days=1))
        due_date = created_at + timedelta(days=random.randint(5, 55))
        status = random.choices(OPEN_POINT_STATUSES, weights=[32, 27, 22, 19], k=1)[0]
        priority = random.choices(OPEN_POINT_PRIORITIES, weights=[14, 28, 38, 20], k=1)[0]

        if idx <= 35:
            due_date = today - timedelta(days=random.randint(1, 45))
            status = random.choice(["Open", "In Progress"])
        if idx in range(36, 55):
            priority = "P1"
            status = random.choice(["Open", "In Progress"])
        if idx in range(55, 86):
            priority = "P2"
            status = random.choice(["Open", "In Progress"])

        closed_at = ""
        if status in ["Resolved", "Closed"]:
            closed_at = due_date + timedelta(days=random.randint(-7, 15))

        rows.append(
            {
                "open_point_id": f"OP-{idx:05d}",
                "project_id": project_id,
                "category": random.choice(OPEN_POINT_CATEGORIES),
                "description": random.choice(OPEN_POINT_DESCRIPTIONS),
                "owner": f"Action Owner {random.randint(1, 24):02d}",
                "priority": priority,
                "status": status,
                "created_at": created_at,
                "due_date": due_date,
                "closed_at": closed_at,
            }
        )

    return pd.DataFrame(rows)


def generate_milestones(projects: pd.DataFrame, today: date | None = None) -> pd.DataFrame:
    """Generate milestone tracker rows for each project."""
    today = today or date.today()
    rows: list[dict] = []
    phase_order = {phase: idx for idx, phase in enumerate(PHASES)}

    for project in projects.itertuples(index=False):
        planned_start = pd.Timestamp(project.planned_start).date()
        planned_end = pd.Timestamp(project.planned_end).date()
        project_duration = max((planned_end - planned_start).days, 45)
        milestone_count = random.randint(5, len(MILESTONES))
        selected_milestones = MILESTONES[:milestone_count]
        current_phase_index = phase_order.get(project.current_phase, 0)

        for milestone_idx, milestone_name in enumerate(selected_milestones, start=1):
            planned_date = planned_start + timedelta(days=int(project_duration * milestone_idx / (len(selected_milestones) + 1)))
            status = "Not Started"
            actual_date = ""

            if planned_date < today - timedelta(days=7):
                status = random.choices(["Completed", "Delayed", "In Progress"], weights=[72, 18, 10], k=1)[0]
            elif planned_date <= today + timedelta(days=14):
                status = random.choices(["In Progress", "Not Started", "Delayed"], weights=[55, 30, 15], k=1)[0]

            if project.current_phase == "Closed":
                status = "Completed"
            elif milestone_name == "Go-Live" and project.go_live_status == "Delayed":
                status = "Delayed"
            elif milestone_name == "UAT Approved" and project.uat_status in ["Not Started", "In Progress", "Failed"]:
                status = random.choice(["In Progress", "Delayed"])
            elif milestone_idx <= current_phase_index - 2:
                status = random.choice(["Completed", "Completed", "Delayed"])

            if status == "Completed":
                actual_date = planned_date + timedelta(days=random.randint(-8, 10))
            elif status == "Delayed" and planned_date < today:
                actual_date = ""

            rows.append(
                {
                    "milestone_id": f"MS-{project.project_id}-{milestone_idx:02d}",
                    "project_id": project.project_id,
                    "milestone_name": milestone_name,
                    "planned_date": planned_date,
                    "actual_date": actual_date,
                    "status": status,
                }
            )

    return pd.DataFrame(rows)


def generate_sample_data(output_dir: Path | None = None, seed: int = 42) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Generate all sample CSV files and return the three DataFrames."""
    random.seed(seed)
    ensure_directories()
    output_dir = output_dir or DATA_DIR
    output_dir.mkdir(parents=True, exist_ok=True)

    today = date.today()
    projects = generate_projects(today=today)
    open_points = generate_open_points(projects, today=today)
    milestones = generate_milestones(projects, today=today)

    projects.to_csv(output_dir / "sample_projects.csv", index=False, encoding="utf-8-sig")
    open_points.to_csv(output_dir / "sample_open_points.csv", index=False, encoding="utf-8-sig")
    milestones.to_csv(output_dir / "sample_milestones.csv", index=False, encoding="utf-8-sig")
    return projects, open_points, milestones


if __name__ == "__main__":
    generate_sample_data()

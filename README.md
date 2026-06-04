# Digital PMO Cockpit

企业 IT 项目组合管理驾驶舱  
APP Weekly Meeting & Project Portfolio Automation Demo

## 1. 项目背景

本项目基于企业 IT PMO 实习场景复盘，模拟 APP Weekly Meeting / Overall Project、项目阶段跟踪、风险识别、Open Point 管理和周报摘要生成流程，目标是提升项目管理和项目组合状态同步效率。

项目参考高 star 开源项目管理工具的产品范式：借鉴 Plane 的项目、任务、状态、优先级、周期模型，OpenProject 的项目组合、里程碑、风险状态、计划/实际时间逻辑，以及 Kanban 工具的 Open / In Progress / Resolved / Closed 状态流。最终只保留适合企业 IT PMO 周度例会的轻量 MVP，不实现登录、数据库、多用户权限或复杂后端。

所有数据均为模拟数据，不包含任何真实公司数据、真实员工姓名、真实邮箱或真实系统链接。

## 2. 核心功能

- 项目组合台账管理：展示项目类型、业务域、实体、IT PM、阶段、预算、完成率和周度更新状态。
- PMO 风险自动识别：自动判断延期、BBP 未批准、UAT 未批准、Go-Live 延期、Blocked 和 P1/P2 Open Point 风险。
- Open Point 管理：用 Open / In Progress / Resolved / Closed 状态流跟踪项目问题。
- 里程碑跟踪：展示 RFP、BM、TAB、Kickoff、BBP、SIT、UAT、Go-Live 和 Hypercare 里程碑。
- 多维筛选：支持按 entity、business_domain、project_type、current_phase、risk level、IT PM、UAT、Go-Live 和 last_update_week 筛选。
- 项目组合可视化：使用 Plotly 展示阶段分布、风险分布、实体分布、预算分布、Open Point 类别分布等。
- 周报生成：一键导出 Excel PMO Report、HTML Weekly Project Status Summary 和 Open Point CSV。

## 3. 业务规则

### 项目延期判断

如果 `planned_end < today` 且 `current_phase != "Closed"`，则 `schedule_risk = "DELAYED"`，否则为 `ON_TIME`。

### Open Point 风险

如果未关闭 Open Point 数量 `open_points_count >= 5`，则 `open_point_risk = "HIGH_OPEN_POINTS"`，否则为 `NORMAL`。

### BBP 风险

如果项目阶段已进入 `Development / SIT / UAT / Go-Live / Hypercare`，但 `pre_bbp_status != "Approved"`，则 `bbp_risk = "BBP_NOT_APPROVED"`。

### UAT 风险

如果项目阶段已进入 `UAT / Go-Live / Hypercare`，但 `uat_status != "Approved"`，则 `uat_risk = "UAT_NOT_APPROVED"`。

### Go-Live 风险

如果 `go_live_status == "Delayed"`，则 `go_live_risk = "GO_LIVE_DELAYED"`。

### Blocked 风险

如果 `blocked_reason` 非空，则 `blocked_risk = "BLOCKED"`。

### P1/P2 Open Point 风险

- 存在未关闭 P1 Open Point：项目总风险为 High。
- 存在未关闭 P2 Open Point：项目至少进入 Medium 风险。

### 总风险等级

High 条件：

- 项目延期
- Go-Live 延期
- 项目 Blocked
- 存在未关闭 P1 Open Point

Medium 条件：

- Open Point 数量较高
- UAT 未批准
- BBP 未批准
- 存在未关闭 P2 Open Point

其他项目为 Low。

## 4. 技术栈

- Python
- Pandas
- Streamlit
- Plotly
- openpyxl
- xlsxwriter

## 5. 项目结构

```text
digital-pmo-cockpit/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── data/
│   ├── sample_projects.csv
│   ├── sample_open_points.csv
│   └── sample_milestones.csv
├── src/
│   ├── __init__.py
│   ├── data_generator.py
│   ├── data_loader.py
│   ├── pmo_rules.py
│   ├── metrics.py
│   ├── report_generator.py
│   └── utils.py
├── outputs/
│   └── .gitkeep
└── assets/
    └── .gitkeep
```

## 6. 本地运行方式

```bash
pip install -r requirements.txt
streamlit run app.py
```

如果 `data/` 下缺少 sample 文件，应用启动时会自动生成模拟数据。也可以手动运行：

```bash
python src/data_generator.py
```

## 7. 示例数据说明

项目包含三份模拟数据：

- `sample_projects.csv`：至少 80 条项目台账数据，包含项目类型、业务域、实体、IT PM、预算、计划/实际时间、阶段、状态和风险字段。
- `sample_open_points.csv`：至少 220 条 Open Point 数据，包含项目关联、类别、问题描述、owner、优先级、状态、创建时间、到期时间和关闭时间。
- `sample_milestones.csv`：每个项目若干里程碑数据，覆盖 RFP、BM、TAB、Kickoff、BBP、SIT、UAT、Go-Live 和 Hypercare。

样本中有意保留延期项目、High / Medium / Low 风险样本、UAT Pending 项目、Go-Live Delayed 项目、Blocked 项目、逾期 Open Point，以及未关闭的 P1/P2 Open Point，便于展示 PMO 规则自动识别效果。

## 8. Dashboard Preview

占位：运行 `streamlit run app.py` 后可在 GitHub README 中补充 Dashboard 截图。

## 9. HTML Weekly Summary Preview

占位：点击页面中的 `下载 HTML Weekly Project Status Summary` 后，可补充 HTML 周报截图。

## 10. 可写进简历的项目描述

### 中文简历版

Digital PMO Cockpit｜企业 IT 项目组合管理驾驶舱  
基于企业 IT PMO 周度项目状态管理场景，使用 Python、Pandas、Streamlit 和 Plotly 开发轻量化项目组合管理工具，模拟 APP Weekly Meeting / Overall Project 台账、里程碑和 Open Point 数据，实现项目延期、BBP/UAT/Go-Live、Blocked、P1/P2 Open Point 等风险规则自动识别，并支持多维筛选、KPI 看板、风险明细表、Excel 报表、HTML 周报摘要和 Open Point CSV 一键导出，提升项目状态同步和周报整理效率。

### English Resume Version

Digital PMO Cockpit | Enterprise IT Project Portfolio Management Dashboard  
Built a lightweight PMO automation demo with Python, Pandas, Streamlit, and Plotly to simulate weekly IT project portfolio tracking, milestone monitoring, risk identification, and open point management. Designed rule-based PMO risk logic for schedule delay, BBP/UAT/Go-Live status, blocked issues, and P1/P2 open points. Delivered interactive filters, KPI dashboards, project risk tables, Excel reporting, HTML weekly status summary generation, and CSV export to improve project status consolidation and weekly reporting efficiency.

## 11. 后续优化方向

- Jira / MS Project / Trello API 集成
- 自动邮件周报
- LLM 自动生成项目风险摘要
- 数据库存储历史项目状态
- 甘特图视图
- 用户权限
- 部署到 Streamlit Cloud

## 12. 运行限制

本项目是可运行 MVP，不包含用户登录、数据库、真实 Jira API、真实 MS Project API、真实邮件发送、LLM API、LangChain、LangGraph 或复杂后端。

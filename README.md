# Digital PMO Cockpit

面向 PMO 周会的项目组合状态同步、风险识别、Open Point 闭环和周报自动化工具  
PMO Weekly Meeting Automation / Portfolio / Milestone / Risk / Open Point / Status Summary

## 1. 项目定位

Digital PMO Cockpit 不是普通的项目管理数据看板，而是一个能模拟 PMO 周会前后工作流的轻量工具。它聚焦项目组合管理、PMO 周会自动化、风险识别、Open Point 闭环和管理层状态汇报，适合展示项目管理、PMO、交付管理和 B 端项目协调能力。

| 维度 | 定位 |
| --- | --- |
| 核心场景 | 项目组合、里程碑、Open Point、周会、管理层状态同步 |
| 能力证明 | 项目台账管理、里程碑跟踪、风险规则设计、Open Point 管理、周报自动化、项目组合可视化、管理层汇报 |
| 适配岗位 | 项目管理实习、PMO、产品运营、解决方案运营、交付管理、B 端项目协调 |
| 关键词 | Portfolio、Milestone、Risk、Open Point、Weekly Meeting、Status Summary、PMO |

所有数据均为模拟数据，不包含任何真实公司数据、真实员工姓名、真实邮箱或真实系统链接。

## 2. 差异化核心：PMO Weekly Meeting Automation

项目的核心亮点是把 PMO 周会前、中、后的信息流做成一个可运行的流程，而不是只展示图表。

### 周会前：自动汇总和风险识别

- Load Project Portfolio：加载项目台账、里程碑和 Open Point。
- Identify Risks：识别延期项目、审批异常项目、Blocked 项目、Go-Live 延期和 P1/P2 Open Point。
- Generate Focus List：自动生成本周重点关注清单，供 PMO 周会前预审。

### 周会中：筛选复盘和责任闭环

- 按 entity、business domain、project type、IT PM、risk level、UAT status、Go-Live status 筛选。
- 查看项目风险原因、blocked reason、next action 和 last update week。
- 跟踪 Open Point 的 owner、priority、due date 和状态流。
- 明确下周 action 和责任人。

### 周会后：报表导出和状态归档

- 导出 Excel PMO Report。
- 导出 HTML Weekly Project Status Summary。
- 导出 Open Point CSV。
- 形成项目状态、风险明细、里程碑和 Open Point 归档。

## 3. Demo 首页结构

```text
PMO Weekly Meeting Workflow
        ↓
This Week Executive Summary
        ↓
Portfolio Dashboard
        ↓
Risk Review Table
        ↓
Open Point Board
        ↓
Project Status Archive
        ↓
Report Export Center
```

首页先展示 PMO Weekly Workflow，再展示本周管理层摘要，最后进入项目组合看板、风险复盘、Open Point Board 和导出中心。用户一打开就能理解：这是一个 PMO 周会自动化工具，而不是普通数据看板。

## 4. PMO Weekly Workspace Preview

首屏截图应展示 `PMO Weekly Meeting Workflow → This Week Executive Summary → Risk Review Table → Open Point Board → Milestone Timeline`，突出会前、会中、会后的项目管理闭环。

![PMO Weekly Workspace Preview](assets/pmo_weekly_workspace.png)

截图位置：`assets/pmo_weekly_workspace.png`

## 5. 核心功能

- 项目组合台账管理：展示项目类型、业务域、实体、IT PM、阶段、预算、完成率和周度更新状态。
- PMO 风险自动识别：自动判断延期、BBP 未批准、UAT 未批准、Go-Live 延期、Blocked 和 P1/P2 Open Point 风险。
- This Week Executive Summary：汇总 High Risk Projects、Delayed Projects、Blocked Projects、Pending UAT 和 P1/P2 Open Points。
- Weekly Focus List：自动生成本周重点关注项目清单。
- Open Point Board：用 Open / In Progress / Resolved / Closed 状态流跟踪项目问题。
- 里程碑跟踪：展示 RFP、BM、TAB、Kickoff、BBP、SIT、UAT、Go-Live 和 Hypercare 里程碑。
- 多维筛选：支持按 entity、business_domain、project_type、current_phase、risk level、IT PM、UAT、Go-Live 和 last_update_week 筛选。
- 项目组合可视化：使用 Plotly 展示阶段分布、风险分布、实体分布、预算分布、Open Point 类别分布等。
- 周报生成：一键导出 Excel PMO Report、HTML Weekly Project Status Summary 和 Open Point CSV。

## 6. 业务规则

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

## 7. 技术栈

- Python
- Pandas
- Streamlit
- Plotly
- openpyxl
- xlsxwriter

## 8. 项目结构

```text
digital-pmo-cockpit/
├── app.py
├── requirements.txt
├── README.md
├── data/
│   ├── sample_projects.csv
│   ├── sample_open_points.csv
│   └── sample_milestones.csv
├── src/
│   ├── data_generator.py
│   ├── data_loader.py
│   ├── pmo_rules.py
│   ├── metrics.py
│   ├── report_generator.py
│   └── utils.py
└── outputs/
```

## 9. 本地运行方式

```bash
pip install -r requirements.txt
streamlit run app.py
```

如果 `data/` 下缺少 sample 文件，应用启动时会自动生成模拟数据。也可以手动运行：

```bash
python src/data_generator.py
```

## 10. 示例数据说明

- `sample_projects.csv`：项目台账数据，包含项目类型、业务域、实体、IT PM、预算、计划/实际时间、阶段、状态和风险字段。
- `sample_open_points.csv`：Open Point 数据，包含项目关联、类别、问题描述、owner、优先级、状态、创建时间、到期时间和关闭时间。
- `sample_milestones.csv`：项目里程碑数据，覆盖 RFP、BM、TAB、Kickoff、BBP、SIT、UAT、Go-Live 和 Hypercare。

样本中有意保留延期项目、High / Medium / Low 风险样本、UAT Pending 项目、Go-Live Delayed 项目、Blocked 项目、逾期 Open Point，以及未关闭的 P1/P2 Open Point，便于展示 PMO 规则自动识别效果。

## 11. 可写进简历的项目描述

中文简历版：

> Digital PMO Cockpit｜PMO 周会自动化与项目组合管理工具｜个人项目  
> 基于企业 IT PMO 周度项目状态同步场景，使用 Python、Pandas、Streamlit 和 Plotly 开发轻量化 PMO Cockpit，模拟项目台账、里程碑和 Open Point 数据管理；设计项目延期、BBP/UAT/Go-Live 审批异常、Blocked、P1/P2 Open Point 等风险识别规则，自动生成本周 High Risk、Delayed、Blocked、Pending UAT 和重点 Open Point 清单；支持按 entity、business domain、IT PM、risk level 多维筛选复盘，并导出 Excel PMO Report、HTML Weekly Summary 和 Open Point CSV，覆盖 PMO 周会前汇总、周会中风险复盘和周会后状态归档流程。

English Resume Version:

> Built Digital PMO Cockpit, a lightweight PMO weekly meeting automation tool using Python, Pandas, Streamlit, and Plotly. Simulated project portfolio, milestone, and open point data to support pre-meeting status consolidation, rule-based risk identification, meeting-time risk review, open point tracking, and post-meeting report export. Designed PMO rules for schedule delay, BBP/UAT/Go-Live approval issues, blocked projects, and P1/P2 open points, and delivered Excel PMO report, HTML weekly summary, and Open Point CSV export.

## 12. 后续优化方向

- Jira / MS Project / Trello API 集成
- 自动邮件周报
- LLM 自动生成项目风险摘要
- 数据库存储历史项目状态
- 甘特图视图
- 用户权限
- 部署到 Streamlit Cloud

## 13. 运行限制

本项目是可运行 MVP，不包含用户登录、数据库、真实 Jira API、真实 MS Project API、真实邮件发送、LLM API、LangChain、LangGraph 或复杂后端。

# IS Lead Intelligence Dashboard — Streamlit App

A fully interactive, upload-driven Streamlit dashboard for HubSpot CRM lead analysis.

## Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the app
```bash
streamlit run app.py
```

The dashboard will open at `http://localhost:8501`

---

## How to Use

### Uploading Files
Use the **sidebar** to upload your HubSpot CRM export files each time.

| File Slot | What to Upload |
|---|---|
| **New Leads File** | HubSpot export of leads *created* on the report date |
| **Actioned Leads File** | HubSpot export of older leads with *activity* on the report date |

Supported formats: `.csv`, `.xlsx`, `.xls`, `.xlsm`

Both files are optional — upload one or both. Use the **dataset selector** to toggle between views.

---

## Data Validator

Every upload is automatically validated against the **34 expected HubSpot CRM fields**:

- ✅ **Matched** — field present and recognised
- ⚠️ **Extra** — field not in schema but included in dashboard as-is
- ❌ **Missing** — expected field not found (dashboard will skip metrics that need it)

Additional data quality checks run automatically:
- Null Create Dates
- Unassigned leads (no Contact owner)
- Duplicate Record IDs
- Missing phone numbers

---

## Dashboard Tabs

| Tab | What it Shows |
|---|---|
| 📊 Overview | KPI cards + stage/call/source charts + manager insights |
| ⚡ Speed to Lead | Response time histogram, avg/median, % within 10/30/60 min |
| 🚫 Disqualification | Lost reason breakdown + MQL/MUL split |
| 👤 Agent Scorecard | Per-agent table: response rate, loss rate, raw EOD leads, avg response time |
| 🗂 Field Health | Completeness % for every key qualification field |
| 📋 All Leads | Full sortable/filterable lead table with CSV export |

---

## Sidebar Filters (applied across all tabs)

- **Agent** — filter to a single IS agent
- **Contact Stage** — multi-select stages (includes "Raw Lead" even if 0 present)
- **Call Response Status** — filter by call outcome
- **Create Date range** — date-picker from/to

---

## Expected Schema (34 Fields)

```
Record ID, First Name, Last Name, Email, Phone Number, Contact owner,
Create Date, Last Activity Date, Latest Traffic Source Date, Contact Source,
Marketing contact status, Contact Stage, Call Response Status, Need Another Call?,
Lead Category, Disqualification/Lost reason, Product Interest,
Primary reason for enquiry, Purchase Timeline, Estimated daily ECG Volume,
Estimated Daily ECHO Volumes, Is Decision maker?, Decision maker name,
Decision maker contact number, Current Workflow, Number of Locations,
Customer Segment, Call Outcome, Last Contacted, Lead score (Fit score) ,
Preferred Language, Associated Task, Original Traffic Source Drill-Down 2,
Associated Task IDs
```

---

## Key Metrics Computed

### Lead Coverage
- Total leads, Leads contacted, Not reached, Raw Lead (EOD), Untouched, Lost/DQ'd, Qualified+

### Speed to Lead
- Avg & median response time, % within 10 min / 30 min / 1 hour / over 4 hours

### Data Quality
- Lost without disqualification reason, No Lead Category, field completeness % per field

### Agent Performance
- Response rate, loss rate, raw leads at EOD, avg response time, within-10-min count, missing category count

### Disqualification
- Ranked breakdown of all lost reasons with % of total leads

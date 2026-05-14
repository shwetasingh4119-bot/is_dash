"""
IS Lead Dashboard — Enhanced Streamlit App
============================================
Run with:
    pip install streamlit plotly pandas openpyxl numpy
    streamlit run is_lead_dashboard.py

Upload up to 6 .xlsx / .xls / .csv files.
"""

import io
import warnings
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

warnings.filterwarnings("ignore")

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="IS Lead Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# GLOBAL STYLES
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=DM+Mono:wght@400;500&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: #0d1117; }
[data-testid="stSidebar"] { background: #161b22 !important; border-right: 1px solid #21262d; }
[data-testid="metric-container"] {
    background: #161b22; border: 1px solid #21262d;
    border-radius: 10px; padding: 14px 18px;
}
[data-testid="metric-container"] label { color: #8b949e !important; font-size: 11px !important; text-transform: uppercase; letter-spacing: .06em; }
[data-testid="metric-container"] [data-testid="stMetricValue"] { color: #e6edf3 !important; font-size: 26px !important; font-weight: 700 !important; }
[data-testid="stTabs"] [data-baseweb="tab-list"] { background: #161b22; border-radius: 10px; gap: 4px; padding: 6px; border: 1px solid #21262d; }
[data-testid="stTabs"] [data-baseweb="tab"] { background: transparent; border-radius: 8px; color: #8b949e; font-size: 13px; font-weight: 500; padding: 8px 16px; }
[data-testid="stTabs"] [data-baseweb="tab"]:hover { color: #e6edf3; background: #21262d; }
[data-testid="stTabs"] [aria-selected="true"] { background: #1f6feb !important; color: #fff !important; }
[data-testid="stExpander"] { background: #161b22; border: 1px solid #21262d; border-radius: 10px; }
h1, h2, h3, h4 { color: #e6edf3 !important; }
p, li { color: #8b949e; }
.health-box { background: #161b22; border: 1px solid #21262d; border-radius: 10px; padding: 16px 20px; margin-bottom: 14px; }
.health-ok   { border-left: 4px solid #3fb950; }
.health-warn { border-left: 4px solid #d29922; }
.health-err  { border-left: 4px solid #f85149; }
.health-title { font-weight: 600; font-size: 14px; margin-bottom: 6px; }
.health-ok .health-title   { color: #3fb950; }
.health-warn .health-title { color: #d29922; }
.health-err .health-title  { color: #f85149; }
.section-header { font-size: 14px; font-weight: 600; color: #e6edf3; margin-bottom: 12px; padding-bottom: 8px; border-bottom: 1px solid #21262d; }
.file-badge { display:inline-block; padding:2px 10px; border-radius:20px; font-size:11px; font-weight:600; margin:2px 4px 2px 0; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────────
COL_MAP = {
    "record_id":            "Record ID",
    "first_name":           "First Name",
    "last_name":            "Last Name",
    "owner":                "Contact owner",
    "create_date":          "Create Date",
    "last_activity":        "Last Activity Date",
    "last_contacted":       "Last Contacted",
    "call_response_status": "Call Response Status",
    "contact_stage":        "Contact Stage",
    "need_another_call":    "Need Another Call?",
    "lead_category":        "Lead Category",
    "disq_reason":          "Disqualification/Lost reason",
    "preferred_language":   "Preferred Language",
    "response_time":        "Lead response time (HH:mm:ss)",
    "product_interest":     "Product Interest",
    "primary_reason":       "Primary reason for enquiry",
    "purchase_timeline":    "Purchase Timeline",
    "ecg_volume":           "Estimated daily ECG Volume",
    "echo_volume":          "Estimated Daily ECHO Volumes",
    "decision_maker":       "Is Decision maker?",
    "current_workflow":     "Current Workflow",
    "num_locations":        "Number of Locations",
    "customer_segment":     "Customer Segment",
    "call_outcome":         "Call Outcome",
    "next_activity_date":   "Next Activity Date",
    "city":                 "City",
    "state":                "State/Region",
    "contact_source":       "Contact Source",
    "lifecycle_stage":      "Lifecycle Stage",
    "times_contacted":      "Number of times contacted",
    "is_manager":           "Inside Sales Manager - Name",
    "account_segment":      "Account Segment",
    "city_category":        "City Category",
    "lead_scoring_cat":     "Lead Scoring Category",
    "num_sales_activities": "Number of Sales Activities",
    "contact_unworked":     "Contact unworked",
    "lead_status":          "Lead Status",
    "pricing_pitched":      "Pricing Pitched",
    "center_type":          "Center Type",
}

BASIC_FIELDS  = ["call_response_status", "contact_stage", "need_another_call", "lead_category", "disq_reason"]
BASIC_LABELS  = ["Call Response Status", "Contact Stage", "Need Another Call", "Lead Category", "Disq/Lost Reason"]
EXTENDED_FIELDS = ["product_interest", "primary_reason", "purchase_timeline", "ecg_volume",
                   "echo_volume", "decision_maker", "current_workflow", "num_locations",
                   "customer_segment", "call_outcome"]
EXTENDED_LABELS = ["Product Interest", "Primary Reason", "Purchase Timeline", "ECG Volume",
                   "ECHO Volume", "Decision Maker", "Current Workflow", "No. Locations",
                   "Customer Segment", "Call Outcome"]

STATUS_COLORS = {
    "Call Responded":     "#3fb950",
    "Call Not Responded": "#f85149",
    "Invalid Number":     "#d29922",
}
CAT_COLORS   = {"MQL": "#58a6ff", "MUL": "#f85149", "Not Set": "#484f58"}
STAGE_COLORS = {
    "Lost": "#f85149", "Qualification": "#58a6ff", "Opportunity": "#3fb950",
    "Pass to field": "#bc8cff", "Raw Lead": "#d29922",
    "Zigment Unqualified": "#484f58", "Not Set": "#30363d",
    "Contact in Future": "#d29922", "Cold": "#484f58", "International": "#bc8cff",
}
FILE_COLORS = ["#58a6ff","#3fb950","#d29922","#bc8cff","#f85149","#e3b341"]
PLOTLY_THEME = dict(
    plot_bgcolor="#161b22", paper_bgcolor="#161b22",
    font=dict(color="#8b949e", family="DM Sans"),
    margin=dict(l=0, r=10, t=30, b=10),
)

# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────
def read_file(uploaded) -> pd.DataFrame:
    if uploaded is None:
        return pd.DataFrame()
    name = uploaded.name.lower()
    try:
        if name.endswith(".csv"):
            return pd.read_csv(uploaded, low_memory=False)
        else:
            return pd.read_excel(uploaded, engine="openpyxl")
    except Exception as e:
        st.error(f"Could not read {uploaded.name}: {e}")
        return pd.DataFrame()

def safe_str(series: pd.Series) -> pd.Series:
    return series.fillna("").astype(str).str.strip()

def parse_rt(s) -> float:
    try:
        parts = str(s).strip().split(":")
        if len(parts) == 3:
            return int(parts[0]) * 60 + int(parts[1]) + int(parts[2]) / 60
        return np.nan
    except Exception:
        return np.nan

def fmt_mins(m) -> str:
    if m is None or (isinstance(m, float) and np.isnan(m)):
        return "—"
    m = float(m)
    h, rem = divmod(m, 60)
    mins = int(rem)
    secs = int((rem % 1) * 60)
    if h >= 1:
        return f"{int(h)}h {mins}m"
    if mins > 0:
        return f"{mins}m {secs}s"
    return f"{secs}s"

def pct(num, den, decimals=1):
    if den == 0:
        return 0.0
    return round(num / den * 100, decimals)

def normalise(df: pd.DataFrame, file_label: str = "") -> pd.DataFrame:
    if df.empty:
        return df
    out = pd.DataFrame(index=df.index)
    for key, raw in COL_MAP.items():
        if raw in df.columns:
            out[key] = df[raw]
        else:
            matched = [c for c in df.columns if raw.lower() in c.lower()]
            out[key] = df[matched[0]] if matched else None

    # Preferred language fallback
    if "preferred_language" in out and out["preferred_language"].isna().all():
        if "Preferred language" in df.columns:
            out["preferred_language"] = df["Preferred language"]

    # Dates
    for dc in ["create_date", "last_activity", "last_contacted", "next_activity_date"]:
        out[dc] = pd.to_datetime(out[dc], errors="coerce")

    # Derived date parts
    for dc in ["create_date", "last_activity"]:
        out[f"{dc}_year"]  = out[dc].dt.year
        out[f"{dc}_month"] = out[dc].dt.month
        out[f"{dc}_date"]  = out[dc].dt.date

    # Name
    fn = out["first_name"].fillna("").astype(str).replace("nan", "")
    ln = out["last_name"].fillna("").astype(str).replace("nan", "")
    out["name"] = (fn + " " + ln).str.strip()

    # Response time
    out["rt_mins"] = out["response_time"].apply(parse_rt)

    # Missing basic fields
    out["missing_basic"] = out[BASIC_FIELDS].isnull().sum(axis=1)

    # Numeric
    out["times_contacted"] = pd.to_numeric(out["times_contacted"], errors="coerce")

    # MQL + responded flag
    out["is_mql_responded"] = (
        safe_str(out["lead_category"]).str.upper().eq("MQL") &
        safe_str(out["call_response_status"]).eq("Call Responded")
    )

    # Task flags
    out["has_task"]    = out["next_activity_date"].notna()
    out["needs_task"]  = (
        safe_str(out["call_response_status"]).eq("Call Not Responded") |
        safe_str(out["need_another_call"]).eq("Yes")
    )
    out["task_missing"] = out["needs_task"] & ~out["has_task"]

    # File label
    out["_file"] = file_label
    return out

def biz_filter(df: pd.DataFrame, start_h: int, end_h: int) -> pd.DataFrame:
    if df.empty:
        return df
    dt   = pd.to_datetime(df["create_date"], errors="coerce")
    mask = dt.dt.hour.between(start_h, end_h - 1, inclusive="both")
    return df[mask.fillna(False)].copy()

def style_df(df: pd.DataFrame) -> pd.DataFrame:
    return df.fillna("—")

def make_bar_h(labels, values, colors=None, pct_of=None):
    if not labels:
        return go.Figure()
    if colors is None:
        colors = ["#58a6ff"] * len(labels)
    text = [f"{v}" if pct_of is None else f"{v}  ({pct(v, pct_of):.1f}%)" for v in values]
    fig  = go.Figure(go.Bar(
        x=values, y=labels, orientation="h",
        marker_color=colors,
        text=text, textposition="outside",
        textfont=dict(color="#e6edf3", size=11),
        hovertemplate="%{y}: %{x}<extra></extra>",
    ))
    fig.update_layout(
        **PLOTLY_THEME,
        xaxis=dict(showgrid=False, showticklabels=False, zeroline=False),
        yaxis=dict(tickfont=dict(color="#e6edf3", size=11), autorange="reversed"),
        height=max(180, len(labels) * 44),
    )
    return fig

def make_donut(labels, values, colors=None):
    if not labels or sum(values) == 0:
        return go.Figure()
    fig = go.Figure(go.Pie(
        labels=labels, values=values, hole=0.55,
        marker_colors=colors or px.colors.qualitative.Set2,
        textinfo="percent+label",
        textfont=dict(color="#e6edf3", size=11),
        hovertemplate="%{label}: %{value} (%{percent})<extra></extra>",
    ))
    fig.update_layout(**PLOTLY_THEME, showlegend=False, height=260)
    return fig

def progress_html(labels, filled, totals):
    rows = ""
    for lbl, f, tot in zip(labels, filled, totals):
        p     = pct(f, tot) if tot else 0
        color = "#3fb950" if p >= 90 else "#d29922" if p >= 70 else "#f85149"
        bar   = (f'<div style="background:#21262d;border-radius:4px;height:7px;width:100%">'
                 f'<div style="width:{p:.1f}%;background:{color};height:7px;border-radius:4px"></div></div>')
        rows += (f'<tr>'
                 f'<td style="padding:8px 12px;color:#e6edf3;font-size:12px;white-space:nowrap">{lbl}</td>'
                 f'<td style="padding:8px 12px;width:100%">{bar}</td>'
                 f'<td style="padding:8px 12px;color:{color};font-size:12px;font-weight:600;white-space:nowrap">'
                 f'{f}/{tot} ({p:.1f}%)</td></tr>')
    return (f'<table style="width:100%;border-collapse:collapse;background:#161b22;'
            f'border-radius:8px;overflow:hidden"><tbody>{rows}</tbody></table>')

def alert_md(level, icon, msg):
    bg     = {"ok": "#0a1a0a", "warn": "#1a1500", "err": "#1c0a0a"}[level]
    border = {"ok": "#3fb950", "warn": "#d29922", "err": "#f85149"}[level]
    color  = {"ok": "#3fb950", "warn": "#d29922", "err": "#f85149"}[level]
    return (f'<div style="background:{bg};border:1px solid {border};border-left:4px solid {border};'
            f'border-radius:8px;padding:10px 14px;margin-bottom:8px;font-size:13px;color:{color}">'
            f'{icon} {msg}</div>')

def data_health(df: pd.DataFrame, label: str):
    if df.empty:
        st.markdown(f'<div class="health-box health-err"><div class="health-title">❌ {label} — No data loaded</div></div>', unsafe_allow_html=True)
        return
    total        = len(df)
    key_cols     = list(COL_MAP.values())
    present      = [c for c in key_cols if c in df.columns]
    missing_cols = [c for c in key_cols if c not in df.columns]
    null_rates   = {c: int(df[c].isna().sum()) for c in present}
    high_null    = {c: v for c, v in null_rates.items() if v > 0 and v / total > 0.5}
    score        = max(0, 100 - len(missing_cols) * 2 - len(high_null) * 3)
    level        = "ok" if score >= 80 else "warn" if score >= 60 else "err"
    icon         = "✅" if level == "ok" else "⚠️" if level == "warn" else "❌"
    st.markdown(f"""
    <div class="health-box health-{level}">
      <div class="health-title">{icon} {label} — Health Score: {score}/100</div>
      <p style="font-size:12px;color:#8b949e;margin:0">
        {total} rows &nbsp;·&nbsp; {len(present)}/{len(key_cols)} key columns found
        {f" &nbsp;·&nbsp; <b style='color:#f85149'>{len(missing_cols)} columns missing</b>" if missing_cols else ""}
      </p>
    </div>""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# SIDEBAR — FILE UPLOAD + SETTINGS
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📊 IS Lead Dashboard")
    st.markdown("---")
    st.markdown("### 📂 Upload Files (up to 6)")
    uploaded_files = []
    file_labels    = []
    for i in range(1, 7):
        uf = st.file_uploader(f"File {i}", type=["xlsx","xls","csv"], key=f"upload_f{i}")
        if uf is not None:
            uploaded_files.append(uf)
            file_labels.append(uf.name.rsplit(".", 1)[0][:30])

    st.markdown("---")
    st.markdown("### ⚙️ Settings")
    biz_start = st.slider("Business Hours Start", 0, 23, 9,  key="biz_start")
    biz_end   = st.slider("Business Hours End",   1, 24, 21, key="biz_end")
    st.caption("Used for response time & raw-stage calculations")
    st.markdown("---")
    st.caption("Supports .xlsx / .xls / .csv · Missing columns handled gracefully")

# ─────────────────────────────────────────────
# LOAD & NORMALISE
# ─────────────────────────────────────────────
raw_frames  = []
norm_frames = []
for uf, lbl in zip(uploaded_files, file_labels):
    raw = read_file(uf)
    if not raw.empty:
        raw_frames.append((lbl, raw))
        norm_frames.append((lbl, normalise(raw, lbl)))

no_data = len(norm_frames) == 0

# ─────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────
hc1, hc2 = st.columns([4, 1])
with hc1:
    st.markdown("# 📊 IS Lead Dashboard")
    if norm_frames:
        badges = "".join([
            f'<span class="file-badge" style="background:{FILE_COLORS[i%6]}22;color:{FILE_COLORS[i%6]};border:1px solid {FILE_COLORS[i%6]}44">{lbl}</span>'
            for i, (lbl, _) in enumerate(norm_frames)
        ])
        st.markdown(f"<div>{badges}</div>", unsafe_allow_html=True)
    else:
        st.caption("Upload files from the sidebar to begin →")
with hc2:
    if norm_frames:
        total_leads = sum(len(df) for _, df in norm_frames)
        st.metric("Total Leads", total_leads)

if no_data:
    st.markdown("---")
    st.info("⬆️ Upload at least one file from the sidebar to see the full dashboard.")
    st.stop()

# ─────────────────────────────────────────────
# GLOBAL FILTERS (top of page)
# ─────────────────────────────────────────────
st.markdown("---")
st.markdown("### 🔎 Global Filters")

gf_cols = st.columns([2, 2, 1, 1, 1, 1, 1, 1])

# File selector
file_options = ["All Files"] + [lbl for lbl, _ in norm_frames]
sel_file = gf_cols[0].selectbox("📁 View File", file_options, key="gf_file")

# Combine into working df
if sel_file == "All Files":
    df_working = pd.concat([df for _, df in norm_frames], ignore_index=True)
else:
    df_working = next((df.copy() for lbl, df in norm_frames if lbl == sel_file), pd.DataFrame())

# Date field to filter on
date_field = gf_cols[1].selectbox("📅 Filter By", ["Create Date", "Last Activity Date"], key="gf_date_field")
date_col   = "create_date" if date_field == "Create Date" else "last_activity"

# Year filter
all_years = sorted(df_working[f"{date_col}_year"].dropna().unique().astype(int).tolist())
sel_years = gf_cols[2].multiselect("Year", all_years, default=all_years, key="gf_year")

# Month filter
MONTH_NAMES = {1:"Jan",2:"Feb",3:"Mar",4:"Apr",5:"May",6:"Jun",
               7:"Jul",8:"Aug",9:"Sep",10:"Oct",11:"Nov",12:"Dec"}
all_months = sorted(df_working[f"{date_col}_month"].dropna().unique().astype(int).tolist())
month_opts = [f"{MONTH_NAMES.get(m,m)} ({m})" for m in all_months]
sel_month_strs = gf_cols[3].multiselect("Month", month_opts, default=month_opts, key="gf_month")
sel_months = [int(s.split("(")[1].rstrip(")")) for s in sel_month_strs] if sel_month_strs else all_months

# Date range
valid_dates = df_working[date_col].dropna()
if not valid_dates.empty:
    min_d = valid_dates.min().date()
    max_d = valid_dates.max().date()
else:
    import datetime
    min_d = max_d = datetime.date.today()

date_range = gf_cols[4].date_input("Date Range", value=(min_d, max_d), key="gf_daterange")
if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
    dr_start, dr_end = date_range
else:
    dr_start, dr_end = min_d, max_d

# Extra property filters
all_owners  = sorted(df_working["owner"].dropna().unique().tolist())
all_sources = sorted(safe_str(df_working["contact_source"]).replace("","—").unique().tolist()) if "contact_source" in df_working else []
all_segments= sorted(safe_str(df_working["account_segment"]).replace("","—").unique().tolist()) if "account_segment" in df_working else []
all_products= sorted(safe_str(df_working["product_interest"]).replace("","—").unique().tolist()) if "product_interest" in df_working else []

sel_owner   = gf_cols[5].selectbox("👤 Agent",   ["All"] + all_owners,   key="gf_owner")
sel_source  = gf_cols[6].selectbox("🌐 Source",  ["All"] + all_sources,  key="gf_source")
sel_segment = gf_cols[7].selectbox("🏢 Segment", ["All"] + all_segments, key="gf_segment")

# Second row of filters
gf2 = st.columns([2, 2, 2, 2, 2])
all_stages   = sorted(safe_str(df_working["contact_stage"]).replace("","—").unique().tolist()) if "contact_stage" in df_working else []
all_cats     = sorted(safe_str(df_working["lead_category"]).replace("","—").unique().tolist()) if "lead_category" in df_working else []
all_products2= sorted(safe_str(df_working["product_interest"]).replace("","—").unique().tolist()) if "product_interest" in df_working else []
all_call_s   = sorted(safe_str(df_working["call_response_status"]).replace("","—").unique().tolist()) if "call_response_status" in df_working else []
all_timelines= sorted(safe_str(df_working["purchase_timeline"]).replace("","—").unique().tolist()) if "purchase_timeline" in df_working else []

sel_stage    = gf2[0].selectbox("📋 Stage",          ["All"] + all_stages,    key="gf_stage")
sel_cat      = gf2[1].selectbox("🏷️ Lead Category",  ["All"] + all_cats,      key="gf_cat")
sel_product  = gf2[2].selectbox("🔬 Product",         ["All"] + all_products2, key="gf_product")
sel_call_s   = gf2[3].selectbox("📞 Call Status",     ["All"] + all_call_s,    key="gf_callstatus")
sel_timeline = gf2[4].selectbox("⏳ Purchase Timeline",["All"] + all_timelines, key="gf_timeline")

# ── Apply filters ──
def apply_global_filters(df):
    if df.empty:
        return df
    d = df.copy()
    if sel_years:
        d = d[d[f"{date_col}_year"].isin(sel_years)]
    if sel_months:
        d = d[d[f"{date_col}_month"].isin(sel_months)]
    d = d[d[date_col].dt.date.between(dr_start, dr_end)]
    if sel_owner  != "All": d = d[d["owner"] == sel_owner]
    if sel_source != "All": d = d[safe_str(d["contact_source"]) == sel_source]
    if sel_segment!= "All": d = d[safe_str(d["account_segment"]) == sel_segment]
    if sel_stage  != "All": d = d[safe_str(d["contact_stage"]) == sel_stage]
    if sel_cat    != "All": d = d[safe_str(d["lead_category"]) == sel_cat]
    if sel_product!= "All": d = d[safe_str(d["product_interest"]) == sel_product]
    if sel_call_s != "All": d = d[safe_str(d["call_response_status"]) == sel_call_s]
    if sel_timeline!= "All": d = d[safe_str(d["purchase_timeline"]) == sel_timeline]
    return d

df_all     = apply_global_filters(df_working)
df_new_biz = biz_filter(df_all, biz_start, biz_end)

st.caption(f"**{len(df_all):,} leads** after filters  ·  {sel_file}  ·  {date_field}: {dr_start} → {dr_end}")
st.markdown("---")

# ─────────────────────────────────────────────
# DATA HEALTH
# ─────────────────────────────────────────────
st.markdown("### 🩺 Data Health")
dh_cols = st.columns(min(len(raw_frames), 3))
for i, (lbl, raw) in enumerate(raw_frames):
    with dh_cols[i % 3]:
        data_health(raw, f"File {i+1}: {lbl}")

st.markdown("---")

if df_all.empty:
    st.warning("No leads match the current filters. Try broadening the date range or removing filters.")
    st.stop()

# ─────────────────────────────────────────────
# TABS
# ─────────────────────────────────────────────
tabs = st.tabs([
    "🏠 Overview",
    "⏱️ Response Time",
    "📞 Call Status",
    "📋 Field Completion",
    "✅ Task Audit",
    "🏷️ Lead Qualification",
    "👤 Agent Performance",
    "📞 Contact Frequency",
    "📈 Trends",
    "📑 All Leads",
])

# ══════════════════════════════════════════════
# TAB 0 — OVERVIEW
# ══════════════════════════════════════════════
with tabs[0]:
    def _cnt(df, col, val):
        if df.empty or col not in df.columns:
            return 0
        return int(safe_str(df[col]).eq(val).sum())

    n_all  = len(df_all)
    n_resp = _cnt(df_all, "call_response_status", "Call Responded")
    rt_v   = df_new_biz["rt_mins"].dropna().tolist() if not df_new_biz.empty else []
    avg_rt = float(np.mean(rt_v)) if rt_v else None
    med_rt = float(np.median(rt_v)) if rt_v else None
    n_mql  = int(safe_str(df_all["lead_category"]).str.upper().eq("MQL").sum())
    n_mul  = int(safe_str(df_all["lead_category"]).str.upper().eq("MUL").sum())
    n_task = int(df_all["task_missing"].sum())
    avg_tc = df_all["times_contacted"].mean()

    ov1,ov2,ov3,ov4,ov5,ov6,ov7 = st.columns(7)
    ov1.metric("Total Leads",       n_all)
    ov2.metric("Responded",         n_resp,          f"{pct(n_resp,n_all):.1f}%")
    ov3.metric("Avg Response Time", fmt_mins(avg_rt), f"Median {fmt_mins(med_rt)}")
    ov4.metric("MQL / MUL",         f"{n_mql} / {n_mul}")
    ov5.metric("Tasks Missing ⚠️",  n_task,          delta_color="inverse")
    ov6.metric("Avg Times Contacted", f"{avg_tc:.1f}" if not np.isnan(avg_tc) else "—")
    ov7.metric(f"Biz Hrs ({biz_start}–{biz_end}h)", len(df_new_biz))

    st.markdown("---")
    ov_c1, ov_c2 = st.columns(2)
    with ov_c1:
        st.markdown('<div class="section-header">📞 Call Response Status</div>', unsafe_allow_html=True)
        vc_nl = df_all["call_response_status"].str.strip().value_counts()
        s_lbls = [s for s in ["Call Responded","Call Not Responded","Invalid Number"] if s in vc_nl.index]
        s_vals = [int(vc_nl.get(s,0)) for s in s_lbls]
        st.plotly_chart(make_donut(s_lbls, s_vals, [STATUS_COLORS.get(s,"#8b949e") for s in s_lbls]),
                        use_container_width=True, key="ov_donut_status")

    with ov_c2:
        st.markdown('<div class="section-header">🏷️ Lead Category</div>', unsafe_allow_html=True)
        cat_vc = df_all["lead_category"].fillna("Not Set").str.strip().value_counts()
        c_lbls = cat_vc.index.tolist()
        st.plotly_chart(make_donut(c_lbls, cat_vc.values.tolist(),
                                   [CAT_COLORS.get(l,"#8b949e") for l in c_lbls]),
                        use_container_width=True, key="ov_donut_cat")

    ov_c3, ov_c4 = st.columns(2)
    with ov_c3:
        st.markdown('<div class="section-header">📋 Contact Stage</div>', unsafe_allow_html=True)
        stg  = df_all["contact_stage"].fillna("Not Set").str.strip().value_counts()
        st_l = stg.index.tolist()
        st_c = [STAGE_COLORS.get(l,"#8b949e") for l in st_l]
        st.plotly_chart(make_bar_h(st_l, stg.values.tolist(), st_c, pct_of=n_all),
                        use_container_width=True, key="ov_bar_stage")

    with ov_c4:
        st.markdown('<div class="section-header">⚠️ Key Alerts</div>', unsafe_allow_html=True)
        resp_df   = df_all[safe_str(df_all["call_response_status"]).eq("Call Responded")]
        lang_miss = int(resp_df["preferred_language"].isna().sum()) if not resp_df.empty else 0
        cat_miss  = int(resp_df["lead_category"].isna().sum())      if not resp_df.empty else 0
        mul_nd    = int((safe_str(df_all["lead_category"]).str.upper().eq("MUL") & df_all["disq_reason"].isna()).sum())
        raw_cnt   = int((df_new_biz["contact_stage"].isna() | safe_str(df_new_biz["contact_stage"]).eq("Raw Lead")).sum()) if not df_new_biz.empty else 0

        html_al = ""
        html_al += alert_md("err" if lang_miss > 0 else "ok", "🌐", f"{lang_miss} responded calls missing preferred language ({pct(lang_miss, max(len(resp_df),1)):.1f}%)")
        html_al += alert_md("err" if cat_miss > 0 else "ok",  "🏷️", f"{cat_miss} responded calls missing lead category")
        html_al += alert_md("warn" if mul_nd > 0 else "ok",   "❌", f"{mul_nd} MUL leads missing disqualification reason")
        html_al += alert_md("err" if n_task > 0 else "ok",    "📅", f"{n_task} leads requiring tasks have NO task created")
        html_al += alert_md("warn" if raw_cnt > 0 else "ok",  "🔴", f"{raw_cnt} leads in Raw/unworked stage ({biz_start}–{biz_end}h)")
        st.markdown(html_al, unsafe_allow_html=True)

    # File comparison (if multiple files)
    if sel_file == "All Files" and len(norm_frames) > 1:
        st.markdown("---")
        st.markdown('<div class="section-header">📁 File-by-File Comparison</div>', unsafe_allow_html=True)
        file_summary = []
        for lbl, df_f in norm_frames:
            df_f2 = apply_global_filters(df_f)
            resp  = int(safe_str(df_f2["call_response_status"]).eq("Call Responded").sum()) if not df_f2.empty else 0
            mql   = int(safe_str(df_f2["lead_category"]).str.upper().eq("MQL").sum())       if not df_f2.empty else 0
            mul   = int(safe_str(df_f2["lead_category"]).str.upper().eq("MUL").sum())       if not df_f2.empty else 0
            tc    = df_f2["times_contacted"].mean() if not df_f2.empty else np.nan
            file_summary.append({"File": lbl, "Leads": len(df_f2), "Responded": resp,
                                  "Resp %": pct(resp, max(len(df_f2),1)),
                                  "MQL": mql, "MUL": mul,
                                  "Avg Times Contacted": round(tc,1) if not np.isnan(tc) else 0})
        fs_df = pd.DataFrame(file_summary)
        fig_fc = go.Figure()
        for metric, color in [("Leads","#58a6ff"),("Responded","#3fb950"),("MQL","#bc8cff"),("MUL","#f85149")]:
            fig_fc.add_trace(go.Bar(name=metric, x=fs_df["File"], y=fs_df[metric],
                                    marker_color=color, text=fs_df[metric], textposition="outside",
                                    textfont=dict(color="#e6edf3")))
        fig_fc.update_layout(**PLOTLY_THEME, barmode="group",
                             xaxis=dict(tickfont=dict(color="#e6edf3")),
                             yaxis=dict(gridcolor="#21262d"), height=320, legend=dict(orientation="h",y=1.1))
        st.plotly_chart(fig_fc, use_container_width=True, key="ov_file_compare")
        st.dataframe(fs_df, use_container_width=True, hide_index=True)


# ══════════════════════════════════════════════
# TAB 1 — RESPONSE TIME
# ══════════════════════════════════════════════
with tabs[1]:
    st.markdown("### ⏱️ Response Time Analysis")
    st.caption(f"New leads created between {biz_start}:00–{biz_end}:00 only")

    if df_new_biz.empty:
        st.warning("No leads in the selected business-hours window. Adjust the slider in the sidebar.")
    else:
        rt_s  = df_new_biz["rt_mins"].dropna()
        avg_v = float(rt_s.mean())   if len(rt_s) else None
        med_v = float(rt_s.median()) if len(rt_s) else None
        u5    = int((rt_s < 5).sum())
        o15   = int((rt_s > 15).sum())

        r1,r2,r3,r4,r5 = st.columns(5)
        r1.metric("Leads with RT",  len(rt_s))
        r2.metric("Average RT",     fmt_mins(avg_v))
        r3.metric("Median RT",      fmt_mins(med_v))
        r4.metric("Under 5 min ✅", u5,  f"{pct(u5,  len(rt_s)):.1f}%")
        r5.metric("Over 15 min ⚠️", o15, f"{pct(o15, len(rt_s)):.1f}%", delta_color="inverse")

        st.markdown("---")
        rt_c1, rt_c2 = st.columns(2)
        with rt_c1:
            st.markdown('<div class="section-header">By Agent — Avg & Median RT</div>', unsafe_allow_html=True)
            ag_rt = (df_new_biz.dropna(subset=["rt_mins"])
                     .groupby("owner")["rt_mins"]
                     .agg(["mean","median","count"]).reset_index().sort_values("mean"))
            if not ag_rt.empty:
                ag_rt.columns = ["Agent","Avg","Median","Count"]
                rt_colors = ["#3fb950" if v < 5 else "#d29922" if v < 10 else "#f85149" for v in ag_rt["Avg"]]
                fig_rta = go.Figure()
                fig_rta.add_trace(go.Bar(y=ag_rt["Agent"], x=ag_rt["Avg"], name="Avg RT",
                                         orientation="h", marker_color=rt_colors,
                                         text=[fmt_mins(v) for v in ag_rt["Avg"]],
                                         textposition="outside", textfont=dict(color="#e6edf3",size=10)))
                fig_rta.add_trace(go.Scatter(y=ag_rt["Agent"], x=ag_rt["Median"], name="Median RT",
                                             mode="markers", marker=dict(color="#bc8cff",size=10,symbol="diamond")))
                fig_rta.update_layout(**PLOTLY_THEME,
                                      xaxis=dict(showgrid=True, gridcolor="#21262d", zeroline=False),
                                      yaxis=dict(tickfont=dict(color="#e6edf3"), autorange="reversed"),
                                      legend=dict(orientation="h",y=1.08,x=0),
                                      height=max(250, len(ag_rt)*52))
                st.plotly_chart(fig_rta, use_container_width=True, key="rt_agent_bar")
                ag_rt_disp = ag_rt.copy()
                ag_rt_disp["Avg"]    = ag_rt_disp["Avg"].apply(fmt_mins)
                ag_rt_disp["Median"] = ag_rt_disp["Median"].apply(fmt_mins)
                st.dataframe(ag_rt_disp, use_container_width=True, hide_index=True)

        with rt_c2:
            st.markdown('<div class="section-header">Distribution Buckets</div>', unsafe_allow_html=True)
            bkts  = {"< 2 min": int((rt_s<2).sum()), "2–5 min": int(((rt_s>=2)&(rt_s<5)).sum()),
                     "5–10 min": int(((rt_s>=5)&(rt_s<10)).sum()), "10–15 min": int(((rt_s>=10)&(rt_s<15)).sum()),
                     "15–30 min": int(((rt_s>=15)&(rt_s<30)).sum()), "> 30 min": int((rt_s>=30).sum())}
            b_clrs = ["#3fb950","#3fb950","#d29922","#d29922","#f85149","#f85149"]
            st.plotly_chart(make_bar_h(list(bkts.keys()), list(bkts.values()), b_clrs, pct_of=len(rt_s)),
                            use_container_width=True, key="rt_buckets")
            fig_hist = px.histogram(rt_s, nbins=20, color_discrete_sequence=["#58a6ff"], labels={"value":"Minutes"})
            fig_hist.update_layout(**PLOTLY_THEME, height=200,
                                   xaxis=dict(gridcolor="#21262d"), yaxis=dict(gridcolor="#21262d"))
            st.plotly_chart(fig_hist, use_container_width=True, key="rt_histogram")


# ══════════════════════════════════════════════
# TAB 2 — CALL STATUS
# ══════════════════════════════════════════════
with tabs[2]:
    st.markdown("### 📞 Call Status & Language")
    all_resp  = df_all[safe_str(df_all["call_response_status"]).eq("Call Responded")]
    lang_miss = int(all_resp["preferred_language"].isna().sum()) if not all_resp.empty else 0
    lang_fill = len(all_resp) - lang_miss

    cs1,cs2,cs3,cs4 = st.columns(4)
    cs1.metric("Total Leads",      len(df_all))
    cs2.metric("Responded",        len(all_resp),  f"{pct(len(all_resp),len(df_all)):.1f}%")
    cs3.metric("Language Filled ✅", lang_fill,    f"{pct(lang_fill, max(len(all_resp),1)):.1f}%")
    cs4.metric("Language Missing ⚠️", lang_miss,  f"{pct(lang_miss, max(len(all_resp),1)):.1f}%", delta_color="inverse")

    st.markdown("---")
    cs_c1, cs_c2 = st.columns(2)
    STATUS_ORDER = ["Call Responded","Call Not Responded","Invalid Number"]
    with cs_c1:
        st.markdown('<div class="section-header">Call Status Distribution</div>', unsafe_allow_html=True)
        vc_n = df_all["call_response_status"].str.strip().value_counts()
        n_v  = [int(vc_n.get(s,0)) for s in STATUS_ORDER]
        st.plotly_chart(make_bar_h(STATUS_ORDER, n_v, [STATUS_COLORS[s] for s in STATUS_ORDER], pct_of=len(df_all)),
                        use_container_width=True, key="cs_status_bar")

    with cs_c2:
        st.markdown('<div class="section-header">By Agent — Responded %</div>', unsafe_allow_html=True)
        ag_cs = df_all.groupby("owner").apply(
            lambda x: pd.Series({"Total": len(x),
                                  "Responded": int(safe_str(x["call_response_status"]).eq("Call Responded").sum())})
        ).reset_index()
        ag_cs["Resp%"] = ag_cs.apply(lambda r: pct(r["Responded"],r["Total"]), axis=1)
        ag_cs = ag_cs.sort_values("Resp%", ascending=True)
        fig_ag_cs = go.Figure(go.Bar(
            y=ag_cs["owner"], x=ag_cs["Resp%"], orientation="h",
            marker_color=["#3fb950" if v>=70 else "#d29922" if v>=50 else "#f85149" for v in ag_cs["Resp%"]],
            text=[f"{v:.1f}%" for v in ag_cs["Resp%"]], textposition="outside",
            textfont=dict(color="#e6edf3")
        ))
        fig_ag_cs.update_layout(**PLOTLY_THEME,
                                xaxis=dict(range=[0,115], gridcolor="#21262d"),
                                yaxis=dict(tickfont=dict(color="#e6edf3")),
                                height=max(200, len(ag_cs)*44))
        st.plotly_chart(fig_ag_cs, use_container_width=True, key="cs_agent_resp_bar")

    st.markdown("---")
    st.markdown('<div class="section-header">🌐 Preferred Language Completion by Agent (Responded Calls)</div>', unsafe_allow_html=True)
    if not all_resp.empty:
        lang_ag = (all_resp.assign(has_lang=all_resp["preferred_language"].notna())
                   .groupby("owner").agg(filled=("has_lang","sum"), total=("has_lang","count"))
                   .reset_index().sort_values("filled", ascending=False))
        st.markdown(progress_html(lang_ag["owner"].tolist(), lang_ag["filled"].astype(int).tolist(),
                                  lang_ag["total"].astype(int).tolist()), unsafe_allow_html=True)

    # Call Outcome distribution
    if "call_outcome" in df_all.columns:
        st.markdown("---")
        st.markdown('<div class="section-header">📊 Call Outcome Distribution</div>', unsafe_allow_html=True)
        co_vc = df_all["call_outcome"].fillna("Not Set").str.strip().value_counts().head(12)
        st.plotly_chart(make_bar_h(co_vc.index.tolist(), co_vc.values.tolist(), pct_of=len(df_all)),
                        use_container_width=True, key="cs_call_outcome")


# ══════════════════════════════════════════════
# TAB 3 — FIELD COMPLETION
# ══════════════════════════════════════════════
with tabs[3]:
    st.markdown("### 📋 Field Completion Audit")
    fc_view = st.radio("View", ["Basic Fields","Extended Fields (MQL + Responded)"],
                       horizontal=True, key="fc_view_radio")

    total_fc = len(df_all)
    if "Basic" in fc_view:
        filled_b = [int(df_all[f].notna().sum()) for f in BASIC_FIELDS]
        bfc = st.columns(len(BASIC_FIELDS))
        for i, (lbl, f) in enumerate(zip(BASIC_LABELS, filled_b)):
            bfc[i].metric(lbl, f"{pct(f, total_fc):.1f}%", f"{total_fc-f} missing")
        st.markdown("---")
        ff_c1, ff_c2 = st.columns(2)
        with ff_c1:
            st.markdown('<div class="section-header">Overall Field Completion</div>', unsafe_allow_html=True)
            st.markdown(progress_html(BASIC_LABELS, filled_b, [total_fc]*len(BASIC_FIELDS)), unsafe_allow_html=True)
        with ff_c2:
            f_sel = st.selectbox("Drill by Agent — Field", BASIC_LABELS, key="ff_field_sel")
            f_key = BASIC_FIELDS[BASIC_LABELS.index(f_sel)]
            ag_ff = (df_all.assign(has_val=df_all[f_key].notna())
                     .groupby("owner").agg(filled=("has_val","sum"), total=("has_val","count"))
                     .reset_index().sort_values("filled", ascending=False))
            st.markdown(progress_html(ag_ff["owner"].tolist(), ag_ff["filled"].astype(int).tolist(),
                                      ag_ff["total"].astype(int).tolist()), unsafe_allow_html=True)

        st.markdown("---")
        show_ff = df_all[["name","owner","call_response_status","contact_stage",
                          "need_another_call","lead_category","disq_reason","missing_basic"]].copy()
        st.dataframe(style_df(show_ff), use_container_width=True, hide_index=True)

    else:
        mql_r = df_all[df_all["is_mql_responded"]]
        st.metric("MQL + Responded Leads", len(mql_r))
        if not mql_r.empty:
            total_mr = len(mql_r)
            filled_e = [int(mql_r[f].notna().sum()) for f in EXTENDED_FIELDS]
            efc = st.columns(5)
            for i, (lbl, f) in enumerate(zip(EXTENDED_LABELS, filled_e)):
                efc[i%5].metric(lbl, f"{pct(f,total_mr):.1f}%", f"{total_mr-f} missing")
            st.markdown("---")
            st.markdown(progress_html(EXTENDED_LABELS, filled_e, [total_mr]*len(EXTENDED_LABELS)), unsafe_allow_html=True)


# ══════════════════════════════════════════════
# TAB 4 — TASK AUDIT
# ══════════════════════════════════════════════
with tabs[4]:
    st.markdown("### ✅ Task Creation Audit")
    st.caption("'Call Not Responded' OR 'Need Another Call: Yes' → must have a Next Activity Date")

    needs_t = df_all[df_all["needs_task"]]
    has_t   = needs_t[needs_t["has_task"]]
    miss_t  = needs_t[~needs_t["has_task"]]
    nac_all = df_all[safe_str(df_all["need_another_call"]).eq("Yes")]
    nr_all  = df_all[safe_str(df_all["call_response_status"]).eq("Call Not Responded")]

    ta1,ta2,ta3,ta4,ta5 = st.columns(5)
    ta1.metric("Requiring Task",     len(needs_t))
    ta2.metric("Task Created ✅",    len(has_t),  f"{pct(len(has_t),  max(len(needs_t),1)):.1f}%")
    ta3.metric("Task Missing ⚠️",    len(miss_t), f"{pct(len(miss_t), max(len(needs_t),1)):.1f}%", delta_color="inverse")
    ta4.metric("Call Not Responded", len(nr_all))
    ta5.metric("Need Another Call",  len(nac_all))

    st.markdown("---")
    tc1, tc2 = st.columns(2)
    with tc1:
        st.markdown('<div class="section-header">Call Not Responded — Task Status</div>', unsafe_allow_html=True)
        nr_h = int(nr_all["has_task"].sum())
        st.plotly_chart(make_donut(["Has Task","Missing Task"],[nr_h,len(nr_all)-nr_h],["#3fb950","#f85149"]),
                        use_container_width=True, key="task_dnr")
    with tc2:
        st.markdown('<div class="section-header">Need Another Call — Task Status</div>', unsafe_allow_html=True)
        nac_h = int(nac_all["has_task"].sum())
        st.plotly_chart(make_donut(["Has Task","Missing Task"],[nac_h,len(nac_all)-nac_h],["#3fb950","#f85149"]),
                        use_container_width=True, key="task_dnac")

    st.markdown("---")
    st.markdown('<div class="section-header">Task Gap by Agent</div>', unsafe_allow_html=True)
    if not needs_t.empty:
        ag_tsk = (needs_t.groupby("owner")
                  .agg(required=("has_task","count"), created=("has_task","sum")).reset_index())
        ag_tsk["missing"] = ag_tsk["required"] - ag_tsk["created"]
        ag_tsk = ag_tsk.sort_values("missing", ascending=False)
        fig_tk = go.Figure()
        fig_tk.add_trace(go.Bar(y=ag_tsk["owner"], x=ag_tsk["created"], name="Created",
                                orientation="h", marker_color="#3fb950"))
        fig_tk.add_trace(go.Bar(y=ag_tsk["owner"], x=ag_tsk["missing"], name="Missing",
                                orientation="h", marker_color="#f85149"))
        fig_tk.update_layout(**PLOTLY_THEME, barmode="stack",
                             xaxis=dict(gridcolor="#21262d"),
                             yaxis=dict(tickfont=dict(color="#e6edf3"), autorange="reversed"),
                             height=max(200, len(ag_tsk)*52))
        st.plotly_chart(fig_tk, use_container_width=True, key="task_agent_bar")

    st.markdown("---")
    disp_tk = miss_t[["name","owner","call_response_status","need_another_call",
                       "next_activity_date","contact_stage"]].copy()
    disp_tk["next_activity_date"] = disp_tk["next_activity_date"].dt.strftime("%Y-%m-%d %H:%M").fillna("—")
    disp_tk.columns = ["Name","Agent","Call Status","Need Another Call","Next Activity Date","Stage"]
    st.markdown(f"**{len(disp_tk)} leads with missing tasks**")
    st.dataframe(style_df(disp_tk), use_container_width=True, hide_index=True)


# ══════════════════════════════════════════════
# TAB 5 — LEAD QUALIFICATION
# ══════════════════════════════════════════════
with tabs[5]:
    st.markdown("### 🏷️ Lead Qualification")

    lq_mql  = df_all[safe_str(df_all["lead_category"]).str.upper().eq("MQL")]
    lq_mul  = df_all[safe_str(df_all["lead_category"]).str.upper().eq("MUL")]
    lq_none = df_all[df_all["lead_category"].isna()]
    mul_nd  = lq_mul[lq_mul["disq_reason"].isna()]
    resp_lq = df_all[safe_str(df_all["call_response_status"]).eq("Call Responded")]
    resp_nc = resp_lq[resp_lq["lead_category"].isna()]
    raw_lq  = df_new_biz[(df_new_biz["contact_stage"].isna() | safe_str(df_new_biz["contact_stage"]).eq("Raw Lead"))] if not df_new_biz.empty else pd.DataFrame()

    lq1,lq2,lq3,lq4,lq5,lq6 = st.columns(6)
    lq1.metric("MQL",                  len(lq_mql),  f"{pct(len(lq_mql),len(df_all)):.1f}%")
    lq2.metric("MUL",                  len(lq_mul),  f"{pct(len(lq_mul),len(df_all)):.1f}%")
    lq3.metric("Not Categorized",      len(lq_none), f"{pct(len(lq_none),len(df_all)):.1f}%")
    lq4.metric("MUL Missing Disq ⚠️",  len(mul_nd),  f"{pct(len(mul_nd),max(len(lq_mul),1)):.1f}% of MUL", delta_color="inverse")
    lq5.metric("Responded → No Cat ⚠️",len(resp_nc), f"{pct(len(resp_nc),max(len(resp_lq),1)):.1f}%", delta_color="inverse")
    lq6.metric(f"Raw Stage ({biz_start}–{biz_end}h)", len(raw_lq))

    st.markdown("---")
    lqc1, lqc2 = st.columns(2)
    with lqc1:
        st.markdown('<div class="section-header">MQL vs MUL Distribution</div>', unsafe_allow_html=True)
        cat_v2 = df_all["lead_category"].fillna("Not Set").str.strip().value_counts()
        st.plotly_chart(make_donut(cat_v2.index.tolist(), cat_v2.values.tolist(),
                                   [CAT_COLORS.get(l,"#8b949e") for l in cat_v2.index]),
                        use_container_width=True, key="lq_cat_donut")
    with lqc2:
        st.markdown('<div class="section-header">MUL Disqualification Reasons</div>', unsafe_allow_html=True)
        if not lq_mul.empty:
            dq_vc  = lq_mul["disq_reason"].fillna("NOT SET").str.strip().value_counts()
            dq_clrs = ["#f85149" if l=="NOT SET" else "#58a6ff" for l in dq_vc.index]
            st.plotly_chart(make_bar_h(dq_vc.index.tolist(), dq_vc.values.tolist(), dq_clrs, pct_of=len(lq_mul)),
                            use_container_width=True, key="lq_disq_bar")

    st.markdown("---")
    if "purchase_timeline" in df_all.columns:
        st.markdown('<div class="section-header">Purchase Timeline Distribution</div>', unsafe_allow_html=True)
        pt_vc = df_all["purchase_timeline"].fillna("Not Set").str.strip().value_counts()
        st.plotly_chart(make_bar_h(pt_vc.index.tolist(), pt_vc.values.tolist(), pct_of=len(df_all)),
                        use_container_width=True, key="lq_timeline_bar")

    st.markdown("---")
    st.markdown('<div class="section-header">Lead Category by Agent (Responded Calls)</div>', unsafe_allow_html=True)
    if not resp_lq.empty:
        ag_cat = (resp_lq.assign(has_cat=resp_lq["lead_category"].notna())
                  .groupby("owner").agg(filled=("has_cat","sum"), total=("has_cat","count"))
                  .reset_index().sort_values("filled", ascending=False))
        st.markdown(progress_html(ag_cat["owner"].tolist(), ag_cat["filled"].astype(int).tolist(),
                                  ag_cat["total"].astype(int).tolist()), unsafe_allow_html=True)


# ══════════════════════════════════════════════
# TAB 6 — AGENT PERFORMANCE (deep)
# ══════════════════════════════════════════════
with tabs[6]:
    st.markdown("### 👤 Agent Performance — Deep Dive")

    owners = sorted(df_all["owner"].dropna().unique().tolist())
    rows_ag = []
    for owner in owners:
        ol    = df_all[df_all["owner"] == owner]
        resp  = ol[safe_str(ol["call_response_status"]).eq("Call Responded")]
        mql_c = int(safe_str(ol["lead_category"]).str.upper().eq("MQL").sum())
        mul_c = int(safe_str(ol["lead_category"]).str.upper().eq("MUL").sum())
        rt_v2 = ol["rt_mins"].dropna()
        tc_v  = ol["times_contacted"].dropna()
        l_mis = int(resp["preferred_language"].isna().sum()) if not resp.empty else 0
        t_mis = int(ol["task_missing"].sum())
        bf    = (len(BASIC_FIELDS)*len(ol) - int(ol["missing_basic"].sum())) / max(len(BASIC_FIELDS)*len(ol),1)*100
        avg_r = float(rt_v2.mean()) if len(rt_v2) else None
        avg_tc= float(tc_v.mean())  if len(tc_v)  else None
        tot_tc= float(tc_v.sum())   if len(tc_v)  else None
        raw_s = int((safe_str(ol["contact_stage"]).eq("Raw Lead") | ol["contact_stage"].isna()).sum())
        qual_s= int(safe_str(ol["contact_stage"]).eq("Qualification").sum())
        opp_s = int(safe_str(ol["contact_stage"]).eq("Opportunity").sum())
        rows_ag.append({
            "Agent":         owner,
            "Total":         len(ol),
            "Responded":     len(resp),
            "Resp%":         pct(len(resp), len(ol)),
            "MQL":           mql_c,
            "MUL":           mul_c,
            "MQL%":          pct(mql_c, len(ol)),
            "Lang Missing":  l_mis,
            "Task Missing":  t_mis,
            "Avg RT raw":    avg_r,
            "Avg RT":        fmt_mins(avg_r),
            "Avg TC":        round(avg_tc,1) if avg_tc is not None else np.nan,
            "Total Contacts":int(tot_tc) if tot_tc is not None else 0,
            "Raw Stage":     raw_s,
            "Qualification": qual_s,
            "Opportunity":   opp_s,
            "Fill%":         round(bf, 1),
        })

    ag_df = pd.DataFrame(rows_ag)
    if ag_df.empty:
        st.warning("No agents found in filtered data.")
    else:
        # ── KPI Grid ──
        ag_grid = st.columns(min(3, len(ag_df)))
        for i, row in ag_df.iterrows():
            _rt_raw = row["Avg RT raw"]
            rt_c = "#3fb950" if (_rt_raw is not None and not (isinstance(_rt_raw, float) and np.isnan(_rt_raw)) and _rt_raw < 5) \
                   else "#d29922" if (_rt_raw is not None and not (isinstance(_rt_raw, float) and np.isnan(_rt_raw)) and _rt_raw < 10) \
                   else "#f85149"
            fp_c = "#3fb950" if row["Fill%"] >= 90 else "#d29922" if row["Fill%"] >= 70 else "#f85149"
            lm_c = "#f85149" if row["Lang Missing"] > 0 else "#3fb950"
            tm_c = "#f85149" if row["Task Missing"] > 0 else "#3fb950"
            _tc  = row["Avg TC"]
            _tc_ok = (_tc is not None and not (isinstance(_tc, float) and np.isnan(_tc)))
            tc_display = f"{_tc:.1f}" if _tc_ok else "—"
            tc_c = "#3fb950" if (_tc_ok and _tc >= 3) else "#d29922"
            with ag_grid[i % 3]:
                st.markdown(f"""
                <div style="background:#161b22;border:1px solid #21262d;border-radius:12px;padding:16px;margin-bottom:12px">
                  <div style="font-size:14px;font-weight:700;color:#e6edf3;margin-bottom:10px;border-bottom:1px solid #21262d;padding-bottom:8px">{row['Agent']}</div>
                  <div style="display:grid;grid-template-columns:1fr 1fr;gap:4px">
                    <div style="font-size:11px;color:#8b949e">Total</div><div style="font-size:12px;font-weight:600;color:#e6edf3;text-align:right">{row['Total']}</div>
                    <div style="font-size:11px;color:#8b949e">Responded</div><div style="font-size:12px;font-weight:600;color:#3fb950;text-align:right">{row['Responded']} ({row['Resp%']:.1f}%)</div>
                    <div style="font-size:11px;color:#8b949e">MQL / MUL</div><div style="font-size:12px;font-weight:600;color:#e6edf3;text-align:right">{row['MQL']} / {row['MUL']}</div>
                    <div style="font-size:11px;color:#8b949e">Avg RT</div><div style="font-size:12px;font-weight:600;color:{rt_c};text-align:right">{row['Avg RT']}</div>
                    <div style="font-size:11px;color:#8b949e">Avg Times Contacted</div><div style="font-size:12px;font-weight:600;color:{tc_c};text-align:right">{tc_display}</div>
                    <div style="font-size:11px;color:#8b949e">Total Contacts Made</div><div style="font-size:12px;font-weight:600;color:#e6edf3;text-align:right">{row['Total Contacts']}</div>
                    <div style="font-size:11px;color:#8b949e">Lang Missing</div><div style="font-size:12px;font-weight:600;color:{lm_c};text-align:right">{row['Lang Missing']}</div>
                    <div style="font-size:11px;color:#8b949e">Task Missing</div><div style="font-size:12px;font-weight:600;color:{tm_c};text-align:right">{row['Task Missing']}</div>
                    <div style="font-size:11px;color:#8b949e">Field Fill %</div><div style="font-size:12px;font-weight:600;color:{fp_c};text-align:right">{row['Fill%']:.1f}%</div>
                    <div style="font-size:11px;color:#8b949e">Qualification/Opp</div><div style="font-size:12px;font-weight:600;color:#bc8cff;text-align:right">{row['Qualification']} / {row['Opportunity']}</div>
                  </div>
                </div>""", unsafe_allow_html=True)

        # ── Charts ──
        st.markdown("---")
        ap_c1, ap_c2 = st.columns(2)

        with ap_c1:
            st.markdown('<div class="section-header">Responded % by Agent</div>', unsafe_allow_html=True)
            ag_s = ag_df.sort_values("Resp%")
            fig_rp = go.Figure(go.Bar(
                y=ag_s["Agent"], x=ag_s["Resp%"], orientation="h",
                marker_color=["#3fb950" if v>=70 else "#d29922" if v>=50 else "#f85149" for v in ag_s["Resp%"]],
                text=[f"{v:.1f}%" for v in ag_s["Resp%"]], textposition="outside",
                textfont=dict(color="#e6edf3")))
            fig_rp.update_layout(**PLOTLY_THEME, xaxis=dict(range=[0,115],gridcolor="#21262d"),
                                  yaxis=dict(tickfont=dict(color="#e6edf3")),
                                  height=max(200,len(ag_s)*44))
            st.plotly_chart(fig_rp, use_container_width=True, key="ap_resp_bar")

        with ap_c2:
            st.markdown('<div class="section-header">MQL% by Agent</div>', unsafe_allow_html=True)
            ag_s2 = ag_df.sort_values("MQL%")
            fig_mql = go.Figure(go.Bar(
                y=ag_s2["Agent"], x=ag_s2["MQL%"], orientation="h",
                marker_color="#58a6ff",
                text=[f"{v:.1f}%" for v in ag_s2["MQL%"]], textposition="outside",
                textfont=dict(color="#e6edf3")))
            fig_mql.update_layout(**PLOTLY_THEME, xaxis=dict(range=[0,115],gridcolor="#21262d"),
                                   yaxis=dict(tickfont=dict(color="#e6edf3")),
                                   height=max(200,len(ag_s2)*44))
            st.plotly_chart(fig_mql, use_container_width=True, key="ap_mql_bar")

        ap_c3, ap_c4 = st.columns(2)

        with ap_c3:
            st.markdown('<div class="section-header">Field Fill % by Agent</div>', unsafe_allow_html=True)
            ag_s3 = ag_df.sort_values("Fill%")
            fig_ff = go.Figure(go.Bar(
                y=ag_s3["Agent"], x=ag_s3["Fill%"], orientation="h",
                marker_color=["#3fb950" if v>=90 else "#d29922" if v>=70 else "#f85149" for v in ag_s3["Fill%"]],
                text=[f"{v:.1f}%" for v in ag_s3["Fill%"]], textposition="outside",
                textfont=dict(color="#e6edf3")))
            fig_ff.update_layout(**PLOTLY_THEME, xaxis=dict(range=[0,115],gridcolor="#21262d"),
                                  yaxis=dict(tickfont=dict(color="#e6edf3")),
                                  height=max(200,len(ag_s3)*44))
            st.plotly_chart(fig_ff, use_container_width=True, key="ap_fill_bar")

        with ap_c4:
            st.markdown('<div class="section-header">Stage Breakdown by Agent</div>', unsafe_allow_html=True)
            fig_stg = go.Figure()
            for stage, color in [("Qualification","#58a6ff"),("Opportunity","#3fb950"),("Raw Stage","#d29922")]:
                fig_stg.add_trace(go.Bar(name=stage, y=ag_df["Agent"], x=ag_df[stage],
                                         orientation="h", marker_color=color))
            fig_stg.update_layout(**PLOTLY_THEME, barmode="stack",
                                   xaxis=dict(gridcolor="#21262d"),
                                   yaxis=dict(tickfont=dict(color="#e6edf3"),autorange="reversed"),
                                   legend=dict(orientation="h",y=1.08),
                                   height=max(200,len(ag_df)*44))
            st.plotly_chart(fig_stg, use_container_width=True, key="ap_stage_bar")

        st.markdown("---")
        disp_cols = ["Agent","Total","Responded","Resp%","MQL","MQL%","MUL","Avg RT",
                     "Avg TC","Total Contacts","Lang Missing","Task Missing","Fill%",
                     "Qualification","Opportunity","Raw Stage"]
        st.dataframe(ag_df[disp_cols], use_container_width=True, hide_index=True)

        # Download
        csv_buf = io.StringIO()
        ag_df[disp_cols].to_csv(csv_buf, index=False)
        st.download_button("⬇️ Download Agent Summary CSV", data=csv_buf.getvalue(),
                           file_name="agent_summary.csv", mime="text/csv", key="ap_download")


# ══════════════════════════════════════════════
# TAB 7 — CONTACT FREQUENCY
# ══════════════════════════════════════════════
with tabs[7]:
    st.markdown("### 📞 Contact Frequency Analysis")
    st.caption("Based on 'Number of times contacted' column")

    tc_df = df_all.dropna(subset=["times_contacted"])
    if tc_df.empty:
        st.warning("No 'Number of times contacted' data found in the filtered dataset.")
    else:
        tc_all = tc_df["times_contacted"]
        cf1,cf2,cf3,cf4,cf5 = st.columns(5)
        cf1.metric("Leads with Contact Data", len(tc_df))
        cf2.metric("Total Contact Attempts",  int(tc_all.sum()))
        cf3.metric("Avg Contacts/Lead",       f"{tc_all.mean():.2f}")
        cf4.metric("Median Contacts/Lead",    f"{tc_all.median():.1f}")
        cf5.metric("Max Contacts on 1 Lead",  int(tc_all.max()))

        st.markdown("---")
        cf_c1, cf_c2 = st.columns(2)

        with cf_c1:
            st.markdown('<div class="section-header">Contact Frequency Distribution</div>', unsafe_allow_html=True)
            bins_cf = {
                "0 contacts":   int((tc_all == 0).sum()),
                "1 contact":    int((tc_all == 1).sum()),
                "2 contacts":   int((tc_all == 2).sum()),
                "3 contacts":   int((tc_all == 3).sum()),
                "4–5 contacts": int(((tc_all >= 4) & (tc_all <= 5)).sum()),
                "6–10 contacts":int(((tc_all >= 6) & (tc_all <= 10)).sum()),
                "> 10 contacts":int((tc_all > 10).sum()),
            }
            bin_clrs = ["#484f58","#58a6ff","#3fb950","#3fb950","#d29922","#d29922","#f85149"]
            st.plotly_chart(make_bar_h(list(bins_cf.keys()), list(bins_cf.values()), bin_clrs,
                                       pct_of=len(tc_df)), use_container_width=True, key="cf_dist_bar")

        with cf_c2:
            st.markdown('<div class="section-header">Avg Contacts per Lead — by Agent</div>', unsafe_allow_html=True)
            ag_cf = (tc_df.groupby("owner")["times_contacted"]
                     .agg(["mean","sum","count","median"]).reset_index()
                     .sort_values("mean", ascending=True))
            ag_cf.columns = ["Agent","Avg","Total","Leads","Median"]
            cf_clrs = ["#3fb950" if v >= 3 else "#d29922" if v >= 2 else "#f85149" for v in ag_cf["Avg"]]
            fig_cf = go.Figure()
            fig_cf.add_trace(go.Bar(y=ag_cf["Agent"], x=ag_cf["Avg"], name="Avg Contacts",
                                    orientation="h", marker_color=cf_clrs,
                                    text=[f"{v:.2f}" for v in ag_cf["Avg"]],
                                    textposition="outside", textfont=dict(color="#e6edf3",size=10)))
            fig_cf.add_trace(go.Scatter(y=ag_cf["Agent"], x=ag_cf["Median"], name="Median",
                                        mode="markers", marker=dict(color="#bc8cff",size=10,symbol="diamond")))
            fig_cf.update_layout(**PLOTLY_THEME,
                                  xaxis=dict(showgrid=True,gridcolor="#21262d",zeroline=False),
                                  yaxis=dict(tickfont=dict(color="#e6edf3")),
                                  legend=dict(orientation="h",y=1.08),
                                  height=max(250,len(ag_cf)*52))
            st.plotly_chart(fig_cf, use_container_width=True, key="cf_agent_bar")

        st.markdown("---")
        cf_c3, cf_c4 = st.columns(2)

        with cf_c3:
            st.markdown('<div class="section-header">Total Contacts Made — by Agent</div>', unsafe_allow_html=True)
            ag_cf_s = ag_cf.sort_values("Total", ascending=True)
            fig_tc2 = go.Figure(go.Bar(
                y=ag_cf_s["Agent"], x=ag_cf_s["Total"], orientation="h",
                marker_color="#58a6ff",
                text=ag_cf_s["Total"].astype(int), textposition="outside",
                textfont=dict(color="#e6edf3")))
            fig_tc2.update_layout(**PLOTLY_THEME,
                                   xaxis=dict(gridcolor="#21262d"),
                                   yaxis=dict(tickfont=dict(color="#e6edf3")),
                                   height=max(200,len(ag_cf_s)*44))
            st.plotly_chart(fig_tc2, use_container_width=True, key="cf_total_bar")

        with cf_c4:
            st.markdown('<div class="section-header">Contacts vs Response Rate — by Agent</div>', unsafe_allow_html=True)
            # Scatter: avg contacts vs responded %
            ag_scatter = df_all.groupby("owner").apply(
                lambda x: pd.Series({
                    "Avg TC":   x["times_contacted"].mean(),
                    "Resp%":    pct(int(safe_str(x["call_response_status"]).eq("Call Responded").sum()), len(x)),
                    "Leads":    len(x),
                })
            ).reset_index().dropna()
            fig_sc = px.scatter(ag_scatter, x="Avg TC", y="Resp%", text="owner", size="Leads",
                                color="Resp%", color_continuous_scale=["#f85149","#d29922","#3fb950"],
                                labels={"Avg TC":"Avg Times Contacted","Resp%":"Response Rate %"},
                                range_color=[0,100])
            fig_sc.update_traces(textposition="top center", textfont=dict(color="#e6edf3",size=10))
            fig_sc.update_layout(**PLOTLY_THEME, height=320,
                                  xaxis=dict(gridcolor="#21262d"),
                                  yaxis=dict(gridcolor="#21262d"),
                                  coloraxis_showscale=False)
            st.plotly_chart(fig_sc, use_container_width=True, key="cf_scatter")

        st.markdown("---")
        st.markdown('<div class="section-header">Contact Frequency by Call Response Status</div>', unsafe_allow_html=True)
        cf_status = tc_df.groupby("call_response_status")["times_contacted"].agg(["mean","median","count"]).reset_index()
        cf_status.columns = ["Call Status","Avg Contacts","Median Contacts","Leads"]
        cf_cf1, cf_cf2 = st.columns(2)
        with cf_cf1:
            fig_cfs = go.Figure()
            fig_cfs.add_trace(go.Bar(
                x=cf_status["Call Status"], y=cf_status["Avg Contacts"],
                marker_color=[STATUS_COLORS.get(s,"#8b949e") for s in cf_status["Call Status"]],
                text=[f"{v:.2f}" for v in cf_status["Avg Contacts"]], textposition="outside",
                textfont=dict(color="#e6edf3")))
            fig_cfs.update_layout(**PLOTLY_THEME, yaxis=dict(gridcolor="#21262d"),
                                   xaxis=dict(tickfont=dict(color="#e6edf3")), height=280)
            st.plotly_chart(fig_cfs, use_container_width=True, key="cf_by_status")
        with cf_cf2:
            st.dataframe(cf_status, use_container_width=True, hide_index=True)

        st.markdown("---")
        st.markdown('<div class="section-header">Agent Contact Frequency Summary Table</div>', unsafe_allow_html=True)
        ag_cf_full = (tc_df.groupby("owner")["times_contacted"]
                      .agg(Total_Leads="count", Total_Contacts="sum",
                           Avg_Contacts="mean", Median_Contacts="median",
                           Min_Contacts="min", Max_Contacts="max").reset_index()
                      .sort_values("Avg_Contacts", ascending=False))
        ag_cf_full["Avg_Contacts"]    = ag_cf_full["Avg_Contacts"].round(2)
        ag_cf_full["Median_Contacts"] = ag_cf_full["Median_Contacts"].round(1)
        ag_cf_full.columns = ["Agent","Total Leads","Total Contacts","Avg/Lead","Median/Lead","Min","Max"]
        st.dataframe(ag_cf_full, use_container_width=True, hide_index=True)


# ══════════════════════════════════════════════
# TAB 8 — TRENDS
# ══════════════════════════════════════════════
with tabs[8]:
    st.markdown("### 📈 Trends Over Time")

    trend_gran = st.radio("Granularity", ["Daily","Weekly","Monthly"], horizontal=True, key="trend_gran")
    gran_map   = {"Daily": "D", "Weekly": "W", "Monthly": "M"}
    freq       = gran_map[trend_gran]

    if df_all.empty or df_all["create_date"].isna().all():
        st.warning("No date data available for trend analysis.")
    else:
        df_t = df_all.dropna(subset=["create_date"]).copy()
        df_t["period"] = df_t["create_date"].dt.to_period(freq).dt.to_timestamp()

        tr_c1, tr_c2 = st.columns(2)

        with tr_c1:
            st.markdown('<div class="section-header">Lead Volume Over Time</div>', unsafe_allow_html=True)
            vol = df_t.groupby("period").size().reset_index(name="Leads")
            fig_vol = px.line(vol, x="period", y="Leads", color_discrete_sequence=["#58a6ff"],
                              markers=True)
            fig_vol.update_layout(**PLOTLY_THEME, xaxis=dict(gridcolor="#21262d"),
                                   yaxis=dict(gridcolor="#21262d"), height=280)
            st.plotly_chart(fig_vol, use_container_width=True, key="tr_volume")

        with tr_c2:
            st.markdown('<div class="section-header">Response Rate Over Time</div>', unsafe_allow_html=True)
            resp_t = (df_t.groupby("period").apply(
                lambda x: pct(int(safe_str(x["call_response_status"]).eq("Call Responded").sum()), len(x))
            ).reset_index(name="Resp%"))
            fig_rrt = px.line(resp_t, x="period", y="Resp%", color_discrete_sequence=["#3fb950"], markers=True)
            fig_rrt.add_hline(y=70, line_dash="dash", line_color="#d29922", annotation_text="70% target")
            fig_rrt.update_layout(**PLOTLY_THEME, xaxis=dict(gridcolor="#21262d"),
                                   yaxis=dict(gridcolor="#21262d",range=[0,105]), height=280)
            st.plotly_chart(fig_rrt, use_container_width=True, key="tr_resp_rate")

        tr_c3, tr_c4 = st.columns(2)

        with tr_c3:
            st.markdown('<div class="section-header">MQL Volume Over Time</div>', unsafe_allow_html=True)
            mql_t = df_t.groupby("period").apply(
                lambda x: int(safe_str(x["lead_category"]).str.upper().eq("MQL").sum())
            ).reset_index(name="MQL")
            fig_mql_t = px.bar(mql_t, x="period", y="MQL", color_discrete_sequence=["#58a6ff"])
            fig_mql_t.update_layout(**PLOTLY_THEME, xaxis=dict(gridcolor="#21262d"),
                                     yaxis=dict(gridcolor="#21262d"), height=280)
            st.plotly_chart(fig_mql_t, use_container_width=True, key="tr_mql")

        with tr_c4:
            st.markdown('<div class="section-header">Avg Times Contacted Over Time</div>', unsafe_allow_html=True)
            tc_t = df_t.groupby("period")["times_contacted"].mean().reset_index(name="Avg TC")
            fig_tc_t = px.line(tc_t, x="period", y="Avg TC", color_discrete_sequence=["#bc8cff"], markers=True)
            fig_tc_t.update_layout(**PLOTLY_THEME, xaxis=dict(gridcolor="#21262d"),
                                    yaxis=dict(gridcolor="#21262d"), height=280)
            st.plotly_chart(fig_tc_t, use_container_width=True, key="tr_tc")

        if sel_file == "All Files" and len(norm_frames) > 1:
            st.markdown("---")
            st.markdown('<div class="section-header">Volume by File Over Time</div>', unsafe_allow_html=True)
            frames_t = []
            for lbl, df_f in norm_frames:
                df_f2 = apply_global_filters(df_f).dropna(subset=["create_date"])
                if not df_f2.empty:
                    df_f2["period"] = df_f2["create_date"].dt.to_period(freq).dt.to_timestamp()
                    vol_f = df_f2.groupby("period").size().reset_index(name="Leads")
                    vol_f["File"] = lbl
                    frames_t.append(vol_f)
            if frames_t:
                vol_all_f = pd.concat(frames_t)
                fig_mult = px.line(vol_all_f, x="period", y="Leads", color="File",
                                   color_discrete_sequence=FILE_COLORS, markers=True)
                fig_mult.update_layout(**PLOTLY_THEME, xaxis=dict(gridcolor="#21262d"),
                                        yaxis=dict(gridcolor="#21262d"), height=300)
                st.plotly_chart(fig_mult, use_container_width=True, key="tr_multi_file")


# ══════════════════════════════════════════════
# TAB 9 — ALL LEADS
# ══════════════════════════════════════════════
with tabs[9]:
    st.markdown("### 📑 All Leads — Master Table")

    al_srch = st.text_input("🔍 Search name, city, source…", key="al_search")
    base_al = df_all.copy()
    if al_srch:
        mask   = base_al.apply(lambda r: r.astype(str).str.contains(al_srch, case=False).any(), axis=1)
        base_al = base_al[mask]

    disp_cols = ["name","owner","_file","create_date","last_activity","call_response_status",
                 "contact_stage","lead_category","need_another_call","preferred_language",
                 "times_contacted","rt_mins","disq_reason","product_interest","call_outcome",
                 "purchase_timeline","account_segment","contact_source","city","state",
                 "has_task","task_missing","missing_basic"]
    disp_al = base_al[[c for c in disp_cols if c in base_al.columns]].copy()
    disp_al["create_date"]   = disp_al["create_date"].dt.strftime("%Y-%m-%d %H:%M").fillna("—")
    disp_al["last_activity"] = disp_al["last_activity"].dt.strftime("%Y-%m-%d %H:%M").fillna("—")
    disp_al["rt_mins"]       = disp_al["rt_mins"].apply(fmt_mins)
    disp_al["has_task"]      = disp_al["has_task"].map({True:"✅",False:"❌"})
    disp_al["task_missing"]  = disp_al["task_missing"].map({True:"⚠️ Yes",False:"—",None:"—"}).fillna("—")
    disp_al.columns = [c.replace("_"," ").title() for c in disp_al.columns]

    st.markdown(f"**{len(disp_al):,} leads**")
    st.dataframe(style_df(disp_al), use_container_width=True, hide_index=True, height=520)

    csv_buf = io.StringIO()
    disp_al.to_csv(csv_buf, index=False)
    st.download_button("⬇️ Download filtered data as CSV", data=csv_buf.getvalue(),
                       file_name="filtered_leads.csv", mime="text/csv", key="al_csv_dl")

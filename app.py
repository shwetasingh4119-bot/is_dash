import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import io
from datetime import datetime, date

# ─────────────────────────────────────────────
#  CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="IS Lead Intelligence Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
#  EXPECTED SCHEMA
# ─────────────────────────────────────────────
EXPECTED_FIELDS = [
    "Record ID", "First Name", "Last Name", "Email", "Phone Number",
    "Contact owner", "Create Date", "Last Activity Date",
    "Latest Traffic Source Date", "Contact Source",
    "Marketing contact status", "Contact Stage", "Call Response Status",
    "Need Another Call?", "Lead Category", "Disqualification/Lost reason",
    "Product Interest", "Primary reason for enquiry", "Purchase Timeline",
    "Estimated daily ECG Volume", "Estimated Daily ECHO Volumes",
    "Is Decision maker?", "Decision maker name",
    "Decision maker contact number", "Current Workflow",
    "Number of Locations", "Customer Segment", "Call Outcome",
    "Last Contacted", "Lead score (Fit score) ", "Preferred Language",
    "Associated Task", "Original Traffic Source Drill-Down 2",
    "Associated Task IDs",
]

FIELD_DESCRIPTIONS = {
    "Record ID": "Unique HubSpot contact identifier",
    "First Name": "Lead's first name",
    "Last Name": "Lead's last name",
    "Email": "Lead's email address",
    "Phone Number": "Lead's phone number",
    "Contact owner": "IS Agent assigned to this lead",
    "Create Date": "When the lead entered HubSpot",
    "Last Activity Date": "Date of most recent activity",
    "Contact Source": "Acquisition channel (Facebook, Website, etc.)",
    "Contact Stage": "Current funnel stage",
    "Call Response Status": "Call Responded / Call Not Responded / Invalid Number",
    "Lead Category": "MQL or MUL classification",
    "Disqualification/Lost reason": "Reason lead was marked Lost",
    "Call Outcome": "Interested / Not Interested",
    "Last Contacted": "Timestamp of last outreach",
    "Lead score (Fit score) ": "HubSpot-computed fit score",
    "Is Decision maker?": "Whether contact can make purchase decision",
    "Customer Segment": "SME / Enterprise / etc.",
    "Product Interest": "Which product the lead is interested in",
    "Purchase Timeline": "When the lead plans to buy",
}

STAGE_COLORS = {
    "Lost": "#f87171",
    "Qualification": "#fbbf24",
    "Pass to field": "#00e5c0",
    "Opportunity": "#60a5fa",
    "Hot": "#a78bfa",
    "Contact in Future": "#94a3b8",
    "Zigment Unqualified": "#64748b",
    "International": "#f59e0b",
    "Gallabox Qualified": "#34d399",
    "Raw Lead": "#e2e8f0",
}

# ─────────────────────────────────────────────
#  THEME / STYLES
# ─────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&display=swap');

  html, body, [class*="css"] { font-family: 'Space Grotesk', sans-serif; }

  .stApp { background: #0b0f1a; color: #e2e8f0; }

  section[data-testid="stSidebar"] {
    background: #111827 !important;
    border-right: 1px solid #1e2d4a;
  }

  /* KPI metric cards */
  .kpi-box {
    background: #111827;
    border: 1px solid #1e2d4a;
    border-radius: 10px;
    padding: 16px 18px;
    position: relative;
    overflow: hidden;
    height: 100%;
  }
  .kpi-box::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    border-radius: 10px 10px 0 0;
  }
  .kpi-box.teal::before  { background: #00e5c0; }
  .kpi-box.amber::before { background: #fbbf24; }
  .kpi-box.red::before   { background: #f87171; }
  .kpi-box.blue::before  { background: #60a5fa; }
  .kpi-box.purple::before{ background: #a78bfa; }
  .kpi-box.green::before { background: #34d399; }

  .kpi-label { font-size: 10px; font-weight: 700; text-transform: uppercase;
               letter-spacing: .8px; color: #475569; margin-bottom: 6px; }
  .kpi-val   { font-size: 28px; font-weight: 700; letter-spacing: -1px;
               color: #fff; line-height: 1; }
  .kpi-sub   { font-size: 11px; color: #64748b; margin-top: 4px; }

  /* Validator */
  .val-ok   { background: rgba(0,229,192,.1); border: 1px solid rgba(0,229,192,.3);
              border-radius: 8px; padding: 12px 16px; margin: 4px 0; color: #00e5c0; font-size: 13px; }
  .val-warn { background: rgba(251,191,36,.1); border: 1px solid rgba(251,191,36,.3);
              border-radius: 8px; padding: 12px 16px; margin: 4px 0; color: #fbbf24; font-size: 13px; }
  .val-err  { background: rgba(248,113,113,.1); border: 1px solid rgba(248,113,113,.3);
              border-radius: 8px; padding: 12px 16px; margin: 4px 0; color: #f87171; font-size: 13px; }

  /* Insight cards */
  .insight-good { background: rgba(0,229,192,.07); border: 1px solid rgba(0,229,192,.2);
                  border-radius: 10px; padding: 16px; margin: 6px 0; }
  .insight-bad  { background: rgba(248,113,113,.07); border: 1px solid rgba(248,113,113,.2);
                  border-radius: 10px; padding: 16px; margin: 6px 0; }
  .insight-text { font-size: 13px; color: #94a3b8; line-height: 1.6; }
  .insight-text b { color: #e2e8f0; }

  /* Pills */
  .pill { display:inline-block; padding:2px 9px; border-radius:100px;
          font-size:11px; font-weight:600; }

  /* Section headers */
  .sec-header { font-size: 10px; font-weight: 700; letter-spacing: 1.5px;
                text-transform: uppercase; color: #475569;
                border-bottom: 1px solid #1e2d4a;
                padding-bottom: 8px; margin: 24px 0 14px; }

  div[data-testid="stMetric"] label { color: #94a3b8 !important; font-size: 11px !important; }
  div[data-testid="stMetric"] div   { color: #e2e8f0 !important; }

  .stDataFrame { border-radius: 8px; overflow: hidden; }
  .stTabs [data-baseweb="tab-list"] { background: #111827; border-radius: 8px; }
  .stTabs [data-baseweb="tab"] { color: #64748b; }
  .stTabs [aria-selected="true"] { color: #00e5c0 !important; }

  div[data-testid="stSelectbox"] > div,
  div[data-testid="stMultiSelect"] > div { background: #1a2236; border-color: #1e2d4a; }

  .block-container { padding-top: 1.5rem; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────

def load_file(uploaded) -> pd.DataFrame | None:
    if uploaded is None:
        return None
    name = uploaded.name.lower()
    try:
        if name.endswith(".csv"):
            return pd.read_csv(uploaded)
        elif name.endswith((".xlsx", ".xls", ".xlsm")):
            return pd.read_excel(uploaded)
        else:
            st.error(f"Unsupported file type: {uploaded.name}")
            return None
    except Exception as e:
        st.error(f"Could not read {uploaded.name}: {e}")
        return None


def prep_df(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for col in ["Create Date", "Last Activity Date", "Last Contacted",
                "Latest Traffic Source Date"]:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")
            
    if "Create Date" in df.columns and "Last Contacted" in df.columns:

        def calc_working_minutes(start, end):
            if pd.isna(start) or pd.isna(end):
                return np.nan

            if end < start:
                return np.nan

            work_start = 10  # 10 AM
            work_end = 19    # 7 PM

            total_minutes = 0
            current = start

            while current.date() <= end.date():
                day_start = current.replace(hour=work_start, minute=0, second=0)
                day_end = current.replace(hour=work_end, minute=0, second=0)

                # Adjust for first day
                if current.date() == start.date():
                    day_start = max(day_start, start)

                # Adjust for last day
                if current.date() == end.date():
                    day_end = min(day_end, end)

                if day_end > day_start:
                    total_minutes += (day_end - day_start).total_seconds() / 60

                current += pd.Timedelta(days=1)

            return total_minutes if total_minutes > 0 else np.nan

        df["_response_mins"] = df.apply(
            lambda row: calc_working_minutes(row["Create Date"], row["Last Contacted"])
            if row.get("Contact Stage") != "International"
            else np.nan,
            axis=1
        )
    else:
        df["_response_mins"] = np.nan
        

    # Normalise score col (trailing space variant)
    if "Lead score (Fit score) " in df.columns:
        df["_score"] = pd.to_numeric(df["Lead score (Fit score) "], errors="coerce")
    elif "Lead score (Fit score)" in df.columns:
        df["_score"] = pd.to_numeric(df["Lead score (Fit score)"], errors="coerce")
    else:
        df["_score"] = np.nan
    return df


def fmt_time(mins):
    if mins is None or np.isnan(mins) or mins <= 0:
        return "—"
    mins = int(round(mins))
    if mins < 60:
        return f"{mins}m"
    return f"{mins//60}h {mins%60}m"


def pct(n, d):
    return round(n / d * 100, 1) if d else 0


def color_for_pct(p, good=70, warn=40):
    if p >= good: return "#00e5c0"
    if p >= warn: return "#fbbf24"
    return "#f87171"


def kpi(label, value, sub="", color="teal"):
    return f"""
    <div class="kpi-box {color}">
      <div class="kpi-label">{label}</div>
      <div class="kpi-val">{value}</div>
      <div class="kpi-sub">{sub}</div>
    </div>"""


PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Space Grotesk, sans-serif", color="#94a3b8", size=11),
    margin=dict(l=0, r=0, t=28, b=0),
)


# ─────────────────────────────────────────────
#  DATA VALIDATOR
# ─────────────────────────────────────────────

def validate_schema(df: pd.DataFrame, label: str):
    actual = set(df.columns.tolist())
    expected = set(EXPECTED_FIELDS)

    missing = sorted(expected - actual)
    extra   = sorted(actual - expected)
    present = sorted(expected & actual)

    with st.expander(f"📋 Schema Validation — {label}", expanded=True):
        c1, c2, c3 = st.columns(3)
        c1.metric("✅ Matched Fields", len(present))
        c2.metric("⚠️ Extra Fields", len(extra),
                  delta=f"+{len(extra)}" if extra else "0",
                  delta_color="off" if not extra else "inverse")
        c3.metric("❌ Missing Fields", len(missing),
                  delta=f"-{len(missing)}" if missing else "0",
                  delta_color="off" if not missing else "inverse")

        if not missing and not extra:
            st.markdown(
                '<div class="val-ok">✅ Perfect schema match — all 34 expected fields present, no extras.</div>',
                unsafe_allow_html=True)
        else:
            if missing:
                st.markdown("**Missing fields** (expected but not found in upload):")
                for f in missing:
                    desc = FIELD_DESCRIPTIONS.get(f, "")
                    hint = f" — <i>{desc}</i>" if desc else ""
                    st.markdown(
                        f'<div class="val-err">❌ <code>{f}</code>{hint}</div>',
                        unsafe_allow_html=True)
            if extra:
                st.markdown("**Extra fields** (present in upload but not in schema — will be included in dashboard):")
                for f in extra:
                    st.markdown(
                        f'<div class="val-warn">⚠️ <code>{f}</code> — unrecognised column, shown in raw table</div>',
                        unsafe_allow_html=True)

        # Data quality quick checks
        st.markdown("**Data quality checks:**")
        checks = []
        if "Create Date" in df.columns:
            nulls = df["Create Date"].isna().sum()
            checks.append(("Create Date nulls", nulls, nulls == 0))
        if "Contact owner" in df.columns:
            nulls = df["Contact owner"].isna().sum()
            checks.append(("Unassigned leads", nulls, nulls == 0))
        if "Record ID" in df.columns:
            dups = df["Record ID"].duplicated().sum()
            checks.append(("Duplicate Record IDs", dups, dups == 0))
        if "Phone Number" in df.columns:
            nulls = df["Phone Number"].isna().sum()
            checks.append((f"Missing phone numbers", nulls, nulls < len(df)*0.1))

        for name, val_n, ok in checks:
            cls = "val-ok" if ok else "val-warn"
            icon = "✅" if ok else "⚠️"
            st.markdown(
                f'<div class="{cls}">{icon} {name}: <b>{val_n}</b></div>',
                unsafe_allow_html=True)

    return missing, extra


# ─────────────────────────────────────────────
#  CHART HELPERS
# ─────────────────────────────────────────────

def donut(labels, values, colors, title=""):
    fig = go.Figure(go.Pie(
        labels=labels, values=values,
        hole=0.62,
        marker=dict(colors=colors, line=dict(width=0)),
        textinfo="percent",
        textfont=dict(size=11, color="#e2e8f0"),
        hovertemplate="%{label}: %{value} (%{percent})<extra></extra>",
    ))
    fig.update_layout(**PLOTLY_LAYOUT, title=dict(text=title, font=dict(size=12, color="#94a3b8")),
                      legend=dict(font=dict(size=11), bgcolor="rgba(0,0,0,0)"),
                      height=260)
    return fig


def hbar(labels, values, colors, title=""):
    fig = go.Figure(go.Bar(
        y=labels, x=values, orientation="h",
        marker=dict(color=colors, line=dict(width=0)),
        hovertemplate="%{y}: %{x}<extra></extra>",
        text=values, textposition="outside",
        textfont=dict(color="#94a3b8", size=11),
    ))
    fig.update_layout(**PLOTLY_LAYOUT, title=dict(text=title, font=dict(size=12, color="#94a3b8")),
                      xaxis=dict(showgrid=False, color="#475569"),
                      yaxis=dict(autorange="reversed", color="#94a3b8", tickfont=dict(size=11)),
                      height=max(220, len(labels) * 38))
    return fig


def vbar(labels, values, colors, title=""):
    fig = go.Figure(go.Bar(
        x=labels, y=values,
        marker=dict(color=colors, line=dict(width=0)),
        hovertemplate="%{x}: %{y}<extra></extra>",
        text=values, textposition="outside",
        textfont=dict(color="#94a3b8", size=11),
    ))
    fig.update_layout(**PLOTLY_LAYOUT, title=dict(text=title, font=dict(size=12, color="#94a3b8")),
                      xaxis=dict(color="#94a3b8"),
                      yaxis=dict(showgrid=True, gridcolor="#1e2d4a", color="#475569"),
                      height=260)
    return fig


# ─────────────────────────────────────────────
#  DASHBOARD SECTIONS
# ─────────────────────────────────────────────

def render_kpis(df):
    total = len(df)
    responded  = (df.get("Call Response Status", pd.Series(dtype=str)) == "Call Responded").sum()
    not_resp   = (df.get("Call Response Status", pd.Series(dtype=str)) == "Call Not Responded").sum()
    invalid    = (df.get("Call Response Status", pd.Series(dtype=str)) == "Invalid Number").sum()
    raw        = (df.get("Contact Stage", pd.Series(dtype=str)) == "Raw Lead").sum()
    no_status  = df["Call Response Status"].isna().sum() if "Call Response Status" in df.columns else 0
    lost       = (df.get("Contact Stage", pd.Series(dtype=str)) == "Lost").sum()
    qual_plus  = df["Contact Stage"].isin(["Pass to field","Hot","Opportunity","Gallabox Qualified"]).sum() \
                 if "Contact Stage" in df.columns else 0
    in_qual    = (df.get("Contact Stage", pd.Series(dtype=str)) == "Qualification").sum()

    rt = df["_response_mins"].dropna()
    avg_rt  = int(rt.mean())  if len(rt) else 0
    med_rt  = int(rt.median()) if len(rt) else 0
    w10     = (rt <= 10).sum()
    w60     = (rt <= 60).sum()

    lost_no_reason = 0
    if "Contact Stage" in df.columns and "Disqualification/Lost reason" in df.columns:
        lost_no_reason = ((df["Contact Stage"] == "Lost") & df["Disqualification/Lost reason"].isna()).sum()
    no_cat = df["Lead Category"].isna().sum() if "Lead Category" in df.columns else 0

    resp_rate = pct(responded, total)
    loss_rate = pct(lost, total)
    
    intl = (df.get("Contact Stage", pd.Series(dtype=str)) == "International").sum()
    intl_pct = pct(intl, total)

    st.markdown('<div class="sec-header">📦 Lead Coverage</div>', unsafe_allow_html=True)
    cols = st.columns(7)

    metrics = [
        (cols[0], "Total Leads",      str(total),         "In current view",                  "blue"),
        (cols[1], "Leads Contacted",  str(responded),     f"{resp_rate}% contact rate",        "teal" if resp_rate>=70 else "amber"),
        (cols[2], "Not Reached",      str(not_resp+invalid), f"{not_resp} no-answer · {invalid} invalid", "red" if not_resp+invalid>20 else "amber"),
        (cols[3], "Raw Lead (EOD)",   str(raw),           "Never worked on",                  "red" if raw > 0 else "teal"),
        (cols[4], "Untouched",        str(no_status),     f"{pct(no_status,total)}% no call status", "red" if no_status>10 else "amber"),
        (cols[5], "Lost / DQ'd",      str(lost),          f"{loss_rate}% of all leads",       "red"),
        (cols[6], "International",    str(intl),          f"{intl_pct}% of total leads",      "purple"),  # 👈 NEW CARD
    ]
    for col, label, val, sub, color in metrics:
        col.markdown(kpi(label, val, sub, color), unsafe_allow_html=True)

    st.markdown("")
    cols2 = st.columns(6)
    avg_color = "teal" if avg_rt<=120 else "amber" if avg_rt<=240 else "red"
    med_color = "teal" if med_rt<=120 else "amber" if med_rt<=240 else "red"
    metrics2 = [
        (cols2[0], "Qualified+",       str(qual_plus),   "Pass to Field / Opp / Hot",        "teal"),
        (cols2[1], "In Progress",      str(in_qual),     "Still in Qualification",            "blue"),
        (cols2[2], "Avg Response",     fmt_time(avg_rt), "Lead create → first contact",       avg_color),
        (cols2[3], "Median Response",  fmt_time(med_rt), "50th percentile speed",             med_color),
        (cols2[4], "Within 10 Min",    str(w10),         f"{pct(w10,total)}% of all leads",  "teal" if pct(w10,total)>=30 else "amber"),
        (cols2[5], "Within 1 Hour",    str(w60),         f"{pct(w60,total)}% of all leads",  "amber"),
    ]
    for col, label, val, sub, color in metrics2:
        col.markdown(kpi(label, val, sub, color), unsafe_allow_html=True)

    st.markdown("")
    cols3 = st.columns(6)
    metrics3 = [
        (cols3[0], "Lost w/o Reason",  str(lost_no_reason), "Missing disq reason on lost",    "red" if lost_no_reason>0 else "teal"),
        (cols3[1], "No Lead Category", str(no_cat),         f"{pct(no_cat,total)}% uncategorised", "amber" if pct(no_cat,total)>20 else "teal"),
    ]
    for col, label, val, sub, color in metrics3:
        col.markdown(kpi(label, val, sub, color), unsafe_allow_html=True)


def render_charts(df, key_prefix=""):
    total = len(df)

    st.markdown('<div class="sec-header">📊 Conversion & Stage Distribution</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)

    # Stage donut
    if "Contact Stage" in df.columns:
        vc = df["Contact Stage"].fillna("Unknown").value_counts()
        colors = [STAGE_COLORS.get(s, "#64748b") for s in vc.index]

        c1.plotly_chart(
            donut(list(vc.index), list(vc.values), colors, "Contact Stage Breakdown"),
            use_container_width=True,
            key=f"{key_prefix}_stage"
        )

    # Call response donut
    if "Call Response Status" in df.columns:
        labels = ["Call Responded","Call Not Responded","Invalid Number","No Status"]
        raw_vals = [
            (df["Call Response Status"]=="Call Responded").sum(),
            (df["Call Response Status"]=="Call Not Responded").sum(),
            (df["Call Response Status"]=="Invalid Number").sum(),
            df["Call Response Status"].isna().sum(),
        ]

        lbls = [l for l, v in zip(labels, raw_vals) if v > 0]
        vals = [v for v in raw_vals if v > 0]

        c2.plotly_chart(
            donut(lbls, vals, ["#00e5c0","#fbbf24","#f87171","#475569"], "Call Response Breakdown"),
            use_container_width=True,
            key=f"{key_prefix}_call"
        )

    # Source bar
    if "Contact Source" in df.columns:
        vc = df["Contact Source"].fillna("Unknown").value_counts().head(8)
        palette = ["#00e5c0","#60a5fa","#fbbf24","#a78bfa","#f87171","#34d399","#fb923c","#f472b6"]

        c3.plotly_chart(
            vbar(list(vc.index), list(vc.values), palette[:len(vc)], "Lead Source"),
            use_container_width=True,
            key=f"{key_prefix}_source"
        )

    # Speed section
    st.markdown('<div class="sec-header">⚡ Speed to Lead</div>', unsafe_allow_html=True)
    c1, c2 = st.columns([1.6, 1])

    with c1:
        rt = df["_response_mins"].dropna()

        bins   = [0, 10, 30, 60, 120, 240, 480, float("inf")]
        labels = ["<10m","10–30m","30–60m","1–2h","2–4h","4–8h",">8h"]
        colors = ["#00e5c0","#34d399","#fbbf24","#fb923c","#f87171","#ef4444","#b91c1c"]

        counts = [(rt <= 10).sum()] + [
            ((rt >= bins[i]) & (rt < bins[i+1])).sum()
            for i in range(1, len(labels))
        ]

        fig = go.Figure(go.Bar(
            x=labels,
            y=counts,
            marker=dict(color=colors),
            text=counts,
            textposition="outside"
        ))

        fig.update_layout(**PLOTLY_LAYOUT, height=280)

        st.plotly_chart(
            fig,
            use_container_width=True,
            key=f"{key_prefix}_speed"
        )

    with c2:
        avg_rt = int(rt.mean()) if len(rt) else 0
        med_rt = int(rt.median()) if len(rt) else 0
        w10    = (rt <= 10).sum()
        w30    = (rt <= 30).sum()
        w60    = (rt <= 60).sum()

        st.markdown(f"""
        <div style="background:#111827;border:1px solid #1e2d4a;border-radius:10px;padding:20px;margin-top:8px">
          <div style="display:flex;flex-direction:column;gap:12px">
            {"".join([
              f'<div style="display:flex;justify-content:space-between;border-bottom:1px solid #1e2d4a;padding-bottom:10px">'
              f'<span style="font-size:12px;color:#64748b">{lab}</span>'
              f'<span style="font-size:14px;font-weight:700;color:{col};font-family:monospace">{val}</span></div>'
              for lab, val, col in [
                ("Avg Response Time",  fmt_time(avg_rt), "#fbbf24" if avg_rt>120 else "#00e5c0"),
                ("Median Response Time", fmt_time(med_rt), "#fbbf24" if med_rt>120 else "#00e5c0"),
                ("Within 10 min", f"{w10} ({pct(w10,total)}%)", "#00e5c0"),
                ("Within 30 min", f"{w30} ({pct(w30,total)}%)", "#60a5fa"),
                ("Within 1 hour", f"{w60} ({pct(w60,total)}%)", "#fbbf24"),
                ("Over 4 hours", f"{(rt>240).sum()} ({pct((rt>240).sum(),total)}%)", "#f87171"),
              ]
            ])}
          </div>
        </div>
        """, unsafe_allow_html=True)


def render_disq(df):
    st.markdown('<div class="sec-header">🚫 Disqualification Analysis</div>', unsafe_allow_html=True)
    c1, c2 = st.columns([1.4, 1])

    with c1:
        if "Disqualification/Lost reason" in df.columns:
            vc = df["Disqualification/Lost reason"].dropna().value_counts()
            palette = ["#f87171","#fbbf24","#fb923c","#a78bfa","#60a5fa","#34d399","#94a3b8","#64748b"]
            if len(vc):
                fig = hbar(
                    list(vc.index)[::-1],
                    list(vc.values)[::-1],
                    palette[:len(vc)][::-1],
                    "Disqualification / Lost Reasons"
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No disqualification data in current view.")
        else:
            st.warning("Column 'Disqualification/Lost reason' not found.")

    with c2:
        if "Lead Category" in df.columns:
            mql    = (df["Lead Category"] == "MQL").sum()
            mul    = (df["Lead Category"] == "MUL").sum()
            no_cat = df["Lead Category"].isna().sum()
            fig = donut(["MQL","MUL","Unclassified"], [mql, mul, no_cat],
                        ["#00e5c0","#60a5fa","#475569"], "Lead Category Split")
            st.plotly_chart(fig, use_container_width=True)


def render_agent_table(df):
    st.markdown('<div class="sec-header">👤 Agent Performance Scorecard</div>', unsafe_allow_html=True)

    if "Contact owner" not in df.columns:
        st.warning("Contact owner column missing.")
        return

    agg = []
    for agent, g in df.groupby("Contact owner"):
        total   = len(g)
        resp    = (g.get("Call Response Status", pd.Series()) == "Call Responded").sum()
        no_r    = (g.get("Call Response Status", pd.Series()) == "Call Not Responded").sum()
        inv     = (g.get("Call Response Status", pd.Series()) == "Invalid Number").sum()
        lost    = (g.get("Contact Stage", pd.Series()) == "Lost").sum()
        raw     = (g.get("Contact Stage", pd.Series()) == "Raw Lead").sum()
        qual    = g["Contact Stage"].isin(["Pass to field","Hot","Opportunity","Gallabox Qualified"]).sum() \
                  if "Contact Stage" in g.columns else 0
        rt      = g["_response_mins"].dropna()
        avg_rt  = int(rt.mean()) if len(rt) else 0
        w10     = (rt <= 10).sum()
        no_cat  = g["Lead Category"].isna().sum() if "Lead Category" in g.columns else 0
        no_disq = ((g.get("Contact Stage", pd.Series()) == "Lost") &
                   g.get("Disqualification/Lost reason", pd.Series(dtype=str)).isna()).sum()

        agg.append({
            "Agent":           agent,
            "Total":           total,
            "Responded":       int(resp),
            "Not Responded":   int(no_r),
            "Invalid":         int(inv),
            "Response Rate":   f"{pct(resp,total)}%",
            "Lost":            int(lost),
            "Loss Rate":       f"{pct(lost,total)}%",
            "Raw Lead (EOD)":  int(raw),
            "Qualified+":      int(qual),
            "Avg Resp Time":   fmt_time(avg_rt),
            "Within 10 min":   f"{w10} ({pct(w10,total)}%)",
            "No Category":     int(no_cat),
            "Lost w/o Reason": int(no_disq),
        })

    agent_df = pd.DataFrame(agg).sort_values("Total", ascending=False)
    st.dataframe(
        agent_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Agent":           st.column_config.TextColumn("Agent", width=180),
            "Total":           st.column_config.NumberColumn("Total", format="%d"),
            "Responded":       st.column_config.NumberColumn("✅ Responded"),
            "Not Responded":   st.column_config.NumberColumn("📵 Not Resp"),
            "Invalid":         st.column_config.NumberColumn("❌ Invalid"),
            "Response Rate":   st.column_config.TextColumn("📈 Resp Rate"),
            "Lost":            st.column_config.NumberColumn("🚫 Lost"),
            "Loss Rate":       st.column_config.TextColumn("Loss Rate"),
            "Raw Lead (EOD)":  st.column_config.NumberColumn("🔴 Raw EOD"),
            "Qualified+":      st.column_config.NumberColumn("⭐ Qual+"),
            "Avg Resp Time":   st.column_config.TextColumn("⏱ Avg Resp"),
            "Within 10 min":   st.column_config.TextColumn("🏎 <10 min"),
            "No Category":     st.column_config.NumberColumn("⚠ No Cat"),
            "Lost w/o Reason": st.column_config.NumberColumn("🚩 No Disq"),
        }
    )


def render_field_health(df):
    st.markdown('<div class="sec-header">🗂 Field Completeness Audit</div>', unsafe_allow_html=True)

    key_fields = [
        ("Phone Number",                  "Phone Number"),
        ("Email",                         "Email"),
        ("Contact Stage",                 "Contact Stage"),
        ("Call Response Status",          "Call Response Status"),
        ("Lead Category",                 "Lead Category"),
        ("Disqualification/Lost reason",  "Disq. Reason"),
        ("Is Decision maker?",            "Is Decision Maker?"),
        ("Customer Segment",              "Customer Segment"),
        ("Product Interest",              "Product Interest"),
        ("Purchase Timeline",             "Purchase Timeline"),
        ("Preferred Language",            "Preferred Language"),
        ("Call Outcome",                  "Call Outcome"),
        ("Need Another Call?",            "Need Another Call?"),
    ]

    total = len(df)
    rows = []
    for col, label in key_fields:
        if col in df.columns:
            filled = df[col].notna().sum()
            p = pct(filled, total)
            rows.append({"Field": label, "Filled": int(filled), "Total": total,
                         "Completeness %": p})
        else:
            rows.append({"Field": f"⚠ {label} (missing col)", "Filled": 0,
                         "Total": total, "Completeness %": 0.0})

    fdf = pd.DataFrame(rows)
    st.dataframe(
        fdf,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Field":           st.column_config.TextColumn("Field", width=220),
            "Filled":          st.column_config.NumberColumn("Filled"),
            "Total":           st.column_config.NumberColumn("Total"),
            "Completeness %":  st.column_config.ProgressColumn(
                "Completeness %", min_value=0, max_value=100, format="%.1f%%"),
        }
    )


def render_lead_table(df):
    st.markdown('<div class="sec-header">📋 Lead-Level Detail</div>', unsafe_allow_html=True)

    display_cols = [c for c in [
        "First Name", "Last Name", "Contact owner", "Contact Source",
        "Create Date", "Last Contacted", "_response_mins", "Contact Stage",
        "Call Response Status", "Lead Category",
        "Disqualification/Lost reason", "_score", "Email", "Phone Number",
    ] if c in df.columns]

    rename = {"_response_mins": "Resp Time (min)", "_score": "Lead Score"}
    show_df = df[display_cols].rename(columns=rename).copy()

    if "Resp Time (min)" in show_df.columns:
        show_df["Resp Time (min)"] = show_df["Resp Time (min)"].apply(
            lambda x: round(x, 0) if pd.notna(x) else None)

    st.dataframe(
        show_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Create Date":       st.column_config.DatetimeColumn("Create Date",   format="DD MMM, HH:mm"),
            "Last Contacted":    st.column_config.DatetimeColumn("Last Contacted", format="DD MMM, HH:mm"),
            "Resp Time (min)":   st.column_config.NumberColumn("⏱ Resp (min)", format="%.0f"),
            "Lead Score":        st.column_config.NumberColumn("Score", format="%.0f"),
            "Contact Stage":     st.column_config.TextColumn("Stage", width=140),
            "Call Response Status": st.column_config.TextColumn("Call Status", width=160),
        }
    )

    csv = show_df.to_csv(index=False).encode()
    st.download_button("⬇️ Download filtered leads as CSV", csv,
                       "filtered_leads.csv", "text/csv")


def render_insights(df):
    total = len(df)
    rt = df["_response_mins"].dropna()
    avg_rt  = int(rt.mean()) if len(rt) else 0
    w10     = (rt <= 10).sum()
    responded = (df.get("Call Response Status", pd.Series()) == "Call Responded").sum()
    lost      = (df.get("Contact Stage", pd.Series()) == "Lost").sum()
    qual      = df["Contact Stage"].isin(["Pass to field","Hot","Opportunity"]).sum() \
                if "Contact Stage" in df.columns else 0
    raw       = (df.get("Contact Stage", pd.Series()) == "Raw Lead").sum()
    no_cat    = df["Lead Category"].isna().sum() if "Lead Category" in df.columns else 0
    no_email  = df["Email"].isna().sum() if "Email" in df.columns else 0
    is_dm     = df["Is Decision maker?"].notna().sum() if "Is Decision maker?" in df.columns else 0
    lost_no_r = ((df.get("Contact Stage", pd.Series()) == "Lost") &
                 df.get("Disqualification/Lost reason", pd.Series(dtype=str)).isna()).sum()
    in_qual   = (df.get("Contact Stage", pd.Series()) == "Qualification").sum()

    disq = df["Disqualification/Lost reason"].dropna().value_counts() \
           if "Disqualification/Lost reason" in df.columns else pd.Series(dtype=int)
    top_disq = (disq.index[0], int(disq.iloc[0])) if len(disq) else ("N/A", 0)
    fb_leads  = (df.get("Contact Source", pd.Series()) == "Facebook").sum()

    st.markdown('<div class="sec-header">💡 Manager Insights</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)

    good = []
    if pct(responded, total) >= 60:
        good.append(f"<b>Strong call response rate ({pct(responded,total)}%)</b> — over 60% of leads were successfully contacted.")
    if lost_no_r == 0:
        good.append("<b>Zero lost leads missing a disqualification reason</b> — excellent data hygiene, every lost lead is coded.")
    if w10 > 0:
        good.append(f"<b>{w10} leads ({pct(w10,total)}%) contacted within 10 minutes</b> — speed-to-lead leaders are setting the right standard.")
    if qual > 0:
        good.append(f"<b>{qual} leads advanced to Qualified+ stage</b> — the funnel is generating pipeline, not just disposing leads.")
    if not good:
        good.append("Upload data to see positive highlights.")

    bad = []
    if avg_rt > 120:
        bad.append(f"<b>Avg response time is {fmt_time(avg_rt)}</b> — well above the 5-min benchmark. Responding within 5 min vs 30 min increases conversion by 21×.")
    if raw > 0:
        bad.append(f"<b>{raw} leads ended the day as Raw Leads (never worked)</b> — these are completely untouched opportunities. Immediate follow-up required.")
    if pct(no_cat, total) > 20:
        bad.append(f"<b>{no_cat} leads ({pct(no_cat,total)}%) have no Lead Category</b> — agents are not classifying MQL/MUL, making pipeline reporting unreliable.")
    if pct(is_dm, total) < 20:
        bad.append(f"<b>'Is Decision Maker?' field only {pct(is_dm,total)}% filled</b> — qualification depth is very low, undermining lead scoring accuracy.")
    if top_disq[0] != "N/A":
        bad.append(f"<b>Top disq reason: '{top_disq[0]}' ({top_disq[1]} leads, {pct(top_disq[1],total)}%)</b> — this points to a targeting/audience quality problem from {('Facebook campaigns' if fb_leads > total*0.7 else 'lead sources')}.")
    if pct(no_email, total) > 10:
        bad.append(f"<b>{no_email} leads missing email addresses</b> — reduces nurture capability and long-term re-engagement.")
    if pct(in_qual, total) > 25:
        bad.append(f"<b>{in_qual} leads ({pct(in_qual,total)}%) still in Qualification at EOD</b> — leads are not being closed within the same day.")
    if not bad:
        bad.append("No significant issues detected in current view.")

    with c1:
        st.markdown("#### ✅ What the Team is Doing Well")
        for item in good:
            st.markdown(f'<div class="insight-good"><div class="insight-text">{item}</div></div>',
                        unsafe_allow_html=True)

    with c2:
        st.markdown("#### ⚠️ Areas Needing Improvement")
        for item in bad:
            st.markdown(f'<div class="insight-bad"><div class="insight-text">{item}</div></div>',
                        unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  SIDEBAR
# ─────────────────────────────────────────────

with st.sidebar:
    st.markdown("""
    <div style="padding:12px 0 20px">
      <div style="font-size:20px;font-weight:700;color:#fff;letter-spacing:-.3px">📊 IS Dashboard</div>
      <div style="font-size:11px;color:#475569;margin-top:2px;font-family:monospace">Lead Intelligence · HubSpot CRM</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### 📂 Upload Files")
    file_new = st.file_uploader(
        "New Leads File (created today)",
        type=["csv","xlsx","xls","xlsm"],
        help="Leads created on the report date",
        key="new_leads"
    )
    file_act = st.file_uploader(
        "Actioned Leads File (older leads worked today)",
        type=["csv","xlsx","xls","xlsm"],
        help="Previously created leads with activity today",
        key="act_leads"
    )

    st.markdown("---")
    st.markdown("### ⚙️ Filters")

    # Filters populated after data loads
    agent_filter    = None
    stage_filter    = None
    call_filter     = None
    date_from_f     = None
    date_to_f       = None

    if "df_combined" in st.session_state and st.session_state.df_combined is not None:
        df_all = st.session_state.df_combined

        agents = ["All Agents"] + sorted(df_all["Contact owner"].dropna().unique().tolist()) \
                 if "Contact owner" in df_all.columns else ["All Agents"]
        agent_filter = st.selectbox("Agent", agents)

        all_stages = sorted(df_all["Contact Stage"].dropna().unique().tolist()) \
                     if "Contact Stage" in df_all.columns else []
        all_stages_with_raw = sorted(set(all_stages + ["Raw Lead"]))
        stage_filter = st.multiselect("Contact Stage", all_stages_with_raw,
                                      placeholder="All stages")

        call_options = ["Call Responded","Call Not Responded","Invalid Number"]
        call_filter = st.multiselect("Call Response Status", call_options,
                                     placeholder="All statuses")

        if "Create Date" in df_all.columns:
            min_date = df_all["Create Date"].min()
            max_date = df_all["Create Date"].max()
            min_d = min_date.date() if pd.notna(min_date) else date.today()
            max_d = max_date.date() if pd.notna(max_date) else date.today()
            date_from_f = st.date_input("Create Date From", min_d)
            date_to_f   = st.date_input("Create Date To",   max_d)

    st.markdown("---")
    st.markdown("""
    <div style="font-size:10px;color:#475569;line-height:1.6">
      <b style="color:#64748b">Expected Schema</b><br>
      34 HubSpot CRM fields.<br>
      Extra/missing fields are flagged<br>in the Data Validator section.
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  MAIN PAGE
# ─────────────────────────────────────────────

st.markdown("""
<div style="margin-bottom:24px">
  <h1 style="font-size:26px;font-weight:700;color:#fff;letter-spacing:-.5px;margin-bottom:4px">
    IS Team Lead Intelligence Dashboard
  </h1>
  <p style="color:#475569;font-size:12px;font-family:monospace">
    HubSpot CRM Export · Inside Sales Performance Analytics
  </p>
</div>
""", unsafe_allow_html=True)

# ── LOAD & VALIDATE DATA ──
df_new_raw = load_file(file_new) if file_new else None
df_act_raw = load_file(file_act) if file_act else None

if df_new_raw is None and df_act_raw is None:
    st.markdown("""
    <div style="background:#111827;border:1px solid #1e2d4a;border-radius:12px;
                padding:48px;text-align:center;margin:32px 0">
      <div style="font-size:48px;margin-bottom:16px">📂</div>
      <div style="font-size:18px;font-weight:600;color:#e2e8f0;margin-bottom:8px">
        Upload your HubSpot export files to get started
      </div>
      <div style="font-size:13px;color:#475569;max-width:480px;margin:0 auto;line-height:1.7">
        Use the sidebar to upload one or both files:<br>
        <b style="color:#94a3b8">New Leads File</b> — leads created on the report date<br>
        <b style="color:#94a3b8">Actioned Leads File</b> — older leads with activity today<br><br>
        Supports <code>.csv</code>, <code>.xlsx</code>, <code>.xls</code>, <code>.xlsm</code>
      </div>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# Validate schemas
if df_new_raw is not None or df_act_raw is not None:
    st.markdown('<div class="sec-header">🔍 Data Validator</div>', unsafe_allow_html=True)

    missing_new, extra_new = [], []
    missing_act, extra_act = [], []

    if df_new_raw is not None:
        missing_new, extra_new = validate_schema(df_new_raw, f"New Leads — {file_new.name}")
    if df_act_raw is not None:
        missing_act, extra_act = validate_schema(df_act_raw, f"Actioned Leads — {file_act.name}")

# Prep data
frames = []
if df_new_raw is not None:
    df_n = prep_df(df_new_raw)
    df_n["_dataset"] = f"New Leads ({file_new.name})"
    frames.append(df_n)
if df_act_raw is not None:
    df_a = prep_df(df_act_raw)
    df_a["_dataset"] = f"Actioned Leads ({file_act.name})"
    frames.append(df_a)

df_combined = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
st.session_state.df_combined = df_combined

# ── DATASET SELECTOR ──
st.markdown('<div class="sec-header">📁 Dataset Selection</div>', unsafe_allow_html=True)
options = []
if df_new_raw is not None: options.append(f"New Leads ({file_new.name})")
if df_act_raw is not None: options.append(f"Actioned Leads ({file_act.name})")
if len(options) > 1:       options.append("Combined (Both Files)")

col_ds, col_info = st.columns([2, 3])
with col_ds:
    selected_ds = st.radio("View dataset", options, horizontal=False)
with col_info:
    st.markdown(f"""
    <div style="background:#111827;border:1px solid #1e2d4a;border-radius:8px;padding:14px;font-size:12px;color:#64748b;line-height:1.7">
      {'<br>'.join([
        f'<b style="color:#94a3b8">{f"New Leads ({file_new.name})" if file_new else ""}</b>: {len(df_new_raw):,} rows' if df_new_raw is not None else '',
        f'<b style="color:#94a3b8">{f"Actioned Leads ({file_act.name})" if file_act else ""}</b>: {len(df_act_raw):,} rows' if df_act_raw is not None else '',
      ])}
    </div>
    """, unsafe_allow_html=True)

# Select active dataframe
if "Combined" in selected_ds:
    active_df = df_combined.copy()
elif df_new_raw is not None and "New" in selected_ds:
    active_df = df_n.copy() if df_new_raw is not None else df_combined.copy()
else:
    active_df = df_a.copy() if df_act_raw is not None else df_combined.copy()

# Apply sidebar filters
if agent_filter and agent_filter != "All Agents" and "Contact owner" in active_df.columns:
    active_df = active_df[active_df["Contact owner"] == agent_filter]

if stage_filter:
    if "Contact Stage" in active_df.columns:
        active_df = active_df[active_df["Contact Stage"].isin(stage_filter)]

if call_filter:
    if "Call Response Status" in active_df.columns:
        active_df = active_df[active_df["Call Response Status"].isin(call_filter)]

if date_from_f and "Create Date" in active_df.columns:
    active_df = active_df[active_df["Create Date"].dt.date >= date_from_f]
if date_to_f and "Create Date" in active_df.columns:
    active_df = active_df[active_df["Create Date"].dt.date <= date_to_f]

if len(active_df) == 0:
    st.warning("⚠️ No leads match the current filters. Try adjusting sidebar filters.")
    st.stop()

# ── RENDER DASHBOARD SECTIONS ──
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📊 Overview", "⚡ Speed to Lead", "🚫 Disqualification",
    "👤 Agent Scorecard", "🗂 Field Health", "📋 All Leads"
])

with tab1:
    render_kpis(active_df)
    render_charts(active_df, key_prefix="tab1")
    render_insights(active_df)

with tab2:
    render_kpis(active_df)
    render_charts(active_df, key_prefix="tab2")

with tab3:
    render_disq(active_df)

with tab4:
    render_agent_table(active_df)

with tab5:
    render_field_health(active_df)

with tab6:
    render_lead_table(active_df)

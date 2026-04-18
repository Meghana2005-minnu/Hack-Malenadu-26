"""
app.py  —  Customer Review Intelligence Platform
=================================================
Run:  streamlit run app.py

Sections:
  1. Sidebar     — Upload CSV / JSON / paste text
  2. KPI strip   — total, flagged, sentiment %
  3. Trend alerts — Layer 3 emerging complaints
  4. Graph 1     — Sentiment donut + per-product bar
  5. Graph 2     — Feature sentiment horizontal bar
  6. Graph 3     — Sentiment over time (line chart)
  7. Review table — explore all reviews with filter
  8. Download    — CSV report + trend summary
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from io import StringIO
import json, os

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Review Intelligence",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=DM+Mono:wght@400;500&display=swap');

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }

/* KPI cards */
.kpi { background:#1c1f2e; border:1px solid #2e3347; border-radius:10px;
       padding:1rem 1.2rem; margin-bottom:.5rem; }
.kpi-label { color:#6b7494; font-size:.72rem; font-weight:600;
             letter-spacing:.08em; text-transform:uppercase; margin-bottom:.3rem; }
.kpi-value { color:#e4e9f7; font-size:1.9rem; font-weight:700; line-height:1; }
.kpi-sub   { color:#444c6a; font-size:.75rem; margin-top:.25rem; }

/* Alert boxes */
.alert { border-radius:8px; padding:.9rem 1.1rem; margin:.4rem 0; }
.alert-high   { background:#2b1616; border-left:4px solid #f05252; }
.alert-medium { background:#29210f; border-left:4px solid #f5a623; }
.alert-good   { background:#0f2b1e; border-left:4px solid #2dd4a0; }
.alert-title  { font-weight:600; color:#e4e9f7; font-size:.92rem; }
.alert-desc   { font-size:.82rem; color:#8a93b0; margin-top:.35rem; line-height:1.5; }

/* Lang badges */
.badge { display:inline-block; padding:2px 9px; border-radius:999px;
         font-size:.7rem; font-weight:600; font-family:'DM Mono',monospace; }
.b-en { background:#1a2840; color:#5b9cf6; }
.b-hi { background:#2b1e38; color:#c77dff; }
.b-kn { background:#1a2e22; color:#52c77d; }
.b-ta { background:#2e2215; color:#f5a623; }
.b-bot  { background:#3d1a2e; color:#ff6699; }
.b-dup  { background:#1a2a3d; color:#6699ff; }
.b-sarc { background:#2d2415; color:#ffbb44; }
</style>
""", unsafe_allow_html=True)

# ── Load analyzer (cached so model only loads once) ───────────────────────────
@st.cache_resource(show_spinner="Loading AI model (first time only)…")
def load_analyzer():
    from analyzer import analyse, detect_trends, get_insights
    return analyse, detect_trends, get_insights

# ── Analysis cache ────────────────────────────────────────────────────────────
@st.cache_data(show_spinner="Analysing with AI…")
def run_analysis(raw: str, fmt: str):
    analyse, detect_trends, get_insights = load_analyzer()
    if fmt == "json":
        data = json.loads(raw)
        df = pd.DataFrame(data)
    else:
        df = pd.read_csv(StringIO(raw))
    if "review_text" not in df.columns:
        raise ValueError("File must have a 'review_text' column.")
    df = df.copy()
    result  = analyse(df)
    trends  = detect_trends(result)
    summary = get_insights(result)
    return result, trends, summary

# ── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🔍 Review Intelligence")
    st.markdown("*Hack Malenadu '26 · Consumer Track*")
    st.divider()

    mode = st.radio("Input method", ["Load sample data", "Upload CSV", "Upload JSON", "Paste reviews"])

    raw_data, fmt = None, "csv"

    if mode == "Load sample data":
        for fname in ("reviews_dataset.csv", "reviews_dataset.json"):
            if os.path.exists(fname):
                with open(fname, encoding="utf-8") as f:
                    raw_data = f.read()
                fmt = "json" if fname.endswith(".json") else "csv"
                st.success(f"Loaded: {fname}  ✓")
                break
        if raw_data is None:
            st.warning("Run `python generate_data.py` first.")

    elif mode == "Upload CSV":
        up = st.file_uploader("Upload CSV", type=["csv"])
        if up:
            raw_data = up.read().decode("utf-8")
            fmt = "csv"
            st.success(f"Loaded: {up.name}  ✓")

    elif mode == "Upload JSON":
        up = st.file_uploader("Upload JSON", type=["json"])
        if up:
            raw_data = up.read().decode("utf-8")
            fmt = "json"
            st.success(f"Loaded: {up.name}  ✓")

    elif mode == "Paste reviews":
        pasted = st.text_area("One review per line", height=200,
                              placeholder="Great product!\nPackaging was damaged.\nबहुत अच्छा sound!")
        if pasted.strip():
            lines = [l.strip() for l in pasted.splitlines() if l.strip()]
            tmp = pd.DataFrame({
                "review_id":       [f"P{i+1:03d}" for i in range(len(lines))],
                "review_text":     lines,
                "product_name":    "Pasted Product",
                "product_category":"Manual",
                "date":            "2025-01-01",
            })
            raw_data = tmp.to_csv(index=False)
            fmt = "csv"
            st.success(f"{len(lines)} reviews pasted  ✓")

    st.divider()
    st.markdown("**Display options**")
    show_bots = st.checkbox("Show bot / spam rows", value=False)
    show_dups = st.checkbox("Show duplicate rows",  value=False)

# ── MAIN ─────────────────────────────────────────────────────────────────────
st.markdown("# Customer Review Intelligence Platform")
st.markdown("*Multilingual · Feature-level sentiment · Trend detection · Actionable insights*")
st.divider()

if raw_data is None:
    st.info("👈  Choose an input method from the sidebar to get started.")
    st.markdown("""
**Supported formats**
- **CSV** — must have a `review_text` column (other columns optional)
- **JSON** — array of objects, each with a `review_text` key
- **Languages supported**: English · Hindi (हिंदी) · Kannada (ಕನ್ನಡ) · Tamil (தமிழ்)
""")
    st.stop()

try:
    df, trends, summary = run_analysis(raw_data, fmt)
except Exception as e:
    st.error(f"Analysis error: {e}")
    st.stop()

# Apply display filters
display_df = df.copy()
if not show_bots:
    display_df = display_df[display_df["analysis_flag"] != "bot"]
if not show_dups:
    display_df = display_df[display_df["analysis_flag"] != "duplicate"]

valid = display_df[display_df["analysis_flag"] == "ok"]

# ── KPI STRIP ─────────────────────────────────────────────────────────────────
k1, k2, k3, k4, k5 = st.columns(5)

def kpi(col, label, value, sub=""):
    col.markdown(f"""
    <div class="kpi">
      <div class="kpi-label">{label}</div>
      <div class="kpi-value">{value}</div>
      <div class="kpi-sub">{sub}</div>
    </div>""", unsafe_allow_html=True)

kpi(k1, "Total Reviews",    summary["total"],   "ingested")
kpi(k2, "Flagged / Spam",   summary["flagged"], "bot + duplicate")
kpi(k3, "Human Review",     summary["sarcastic"],"sarcastic / ambiguous")
kpi(k4, "Positive",         f"{summary['positive_pct']}%", f"of {summary['valid']} valid reviews")
kpi(k5, "Trend Alerts",     len(trends),        "emerging signals")

# Language distribution
lang_html = " &nbsp; ".join(
    f'<span class="badge b-{k[:2].lower()}">{k}: {v}</span>'
    for k, v in summary["languages"].items()
)
st.markdown(f"**Languages detected:** {lang_html}", unsafe_allow_html=True)
st.divider()

# ── TREND ALERTS (LAYER 3) ────────────────────────────────────────────────────
st.markdown("### 🚨 Trend & Anomaly Alerts")

if not trends:
    st.success("No significant emerging trends detected in this batch.")
else:
    for t in trends:
        css  = {"HIGH":"alert-high","MEDIUM":"alert-medium","POSITIVE":"alert-good"}.get(t["severity"],"alert-medium")
        icon = {"HIGH":"🔴","MEDIUM":"🟡","POSITIVE":"🟢"}.get(t["severity"],"⚪")
        st.markdown(f"""
        <div class="alert {css}">
          <div class="alert-title">
            {icon} {t['type'].replace('_',' ')} — <b>{t['feature'].upper()}</b>
            &nbsp; <span style="color:#6b7494;font-weight:400;font-size:.8rem">[{t['scope']}]</span>
          </div>
          <div class="alert-desc">{t['summary']}</div>
        </div>""", unsafe_allow_html=True)

st.divider()

# ════════════════════════════════════════════════════════════════════
# GRAPH 1 — Sentiment overview (donut left, per-product bar right)
# ════════════════════════════════════════════════════════════════════
st.markdown("### 📊 Graph 1 · Overall Sentiment")

g1a, g1b = st.columns(2)
COLORS = {"POSITIVE":"#d477ee","NEGATIVE":"#cdef7c","NEUTRAL":"#ffffff","SKIPPED":"#3a3f52"}

with g1a:
    sent_cnt = valid["overall_sentiment"].value_counts().reset_index()
    sent_cnt.columns = ["Sentiment","Count"]
    fig = px.pie(sent_cnt, names="Sentiment", values="Count", hole=0.55,
                 color="Sentiment", color_discrete_map=COLORS,
                 title="Sentiment Distribution")
    fig.update_traces(textposition="inside", textinfo="percent+label")
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font_color="#c8d0e0", showlegend=False,
                      margin=dict(t=40,b=10,l=10,r=10))
    st.plotly_chart(fig, use_container_width=True)

with g1b:
    if valid["product_name"].nunique() > 1:
        ps = valid.groupby(["product_name","overall_sentiment"]).size().reset_index(name="count")
        fig2 = px.bar(ps, x="product_name", y="count", color="overall_sentiment",
                      barmode="group", color_discrete_map=COLORS,
                      title="Sentiment by Product", labels={"product_name":"Product","count":"Reviews"})
        fig2.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                           font_color="#c8d0e0",
                           xaxis=dict(gridcolor="#2a2d3e"),
                           yaxis=dict(gridcolor="#2a2d3e"),
                           legend_title_text="Sentiment",
                           margin=dict(t=40,b=10,l=10,r=10))
        st.plotly_chart(fig2, use_container_width=True)
    else:
        # confidence histogram if only 1 product
        fig2 = px.histogram(valid, x="overall_score", nbins=15, title="Confidence Score Distribution",
                            color_discrete_sequence=["#5b9cf6"])
        fig2.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                           font_color="#c8d0e0",
                           xaxis=dict(gridcolor="#2a2d3e"),
                           yaxis=dict(gridcolor="#2a2d3e"),
                           margin=dict(t=40,b=10,l=10,r=10))
        st.plotly_chart(fig2, use_container_width=True)

st.divider()

# ════════════════════════════════════════════════════════════════════
# GRAPH 2 — Feature-level sentiment (horizontal bar)
# ════════════════════════════════════════════════════════════════════
st.markdown("### 🔬 Graph 2 · Feature-Level Sentiment Analysis")

from collections import defaultdict
feat_data = defaultdict(lambda: {"pos":0,"neg":0,"total":0})

for _, row in valid.iterrows():
    for feat, sent in row["feature_sentiments"].items():
        if isinstance(sent, dict) and "label" in sent:
            feat_data[feat]["total"] += 1
            if sent["label"] == "POSITIVE": feat_data[feat]["pos"] += 1
            elif sent["label"] == "NEGATIVE": feat_data[feat]["neg"] += 1

if feat_data:
    rows_feat = []
    for feat, c in feat_data.items():
        if c["total"] == 0: continue
        score = round(100*c["pos"]/c["total"],1) - round(100*c["neg"]/c["total"],1)
        rows_feat.append({"Feature":feat.title(),"Score":score,
                          "Positive %":round(100*c["pos"]/c["total"],1),
                          "Negative %":round(100*c["neg"]/c["total"],1),
                          "Mentions":c["total"]})
    feat_df = pd.DataFrame(rows_feat).sort_values("Score", ascending=True)

    fa, fb = st.columns([3,2])
    with fa:
        fig3 = go.Figure(go.Bar(
            x=feat_df["Score"], y=feat_df["Feature"], orientation="h",
            marker=dict(
                color=feat_df["Score"],
                colorscale=[[0,"#80bfe3"],[0.5,"#6b7494"],[1,"#2dd4a0"]],
                cmin=-100, cmax=100,
            ),
            text=[f"{v:+.0f}" for v in feat_df["Score"]],
            textposition="outside",
        ))
        fig3.update_layout(
            title="Feature Sentiment Score  (Positive% − Negative%)",
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font_color="#c8d0e0",
            xaxis=dict(gridcolor="#2a2d3e", range=[-115,125]),
            yaxis=dict(gridcolor="#2a2d3e"),
            margin=dict(t=40,b=10,l=10,r=70), height=360,
        )
        st.plotly_chart(fig3, use_container_width=True)

    with fb:
        st.markdown("**Feature Summary**")
        st.dataframe(
            feat_df[["Feature","Mentions","Positive %","Negative %"]].reset_index(drop=True),
            use_container_width=True, height=340,
        )
        st.caption(
            "Score = Positive% − Negative%. "
            "Features with score below −20 need immediate attention. "
            "Mentions show how many reviews reference each attribute."
        )
else:
    st.info("No feature mentions detected. Try uploading more descriptive reviews.")

st.divider()

# ════════════════════════════════════════════════════════════════════
# GRAPH 3 — Sentiment over time
# ════════════════════════════════════════════════════════════════════
st.markdown("### 📈 Graph 3 · Sentiment Over Time")

time_df = valid.copy()
time_df["month"] = pd.to_datetime(time_df["date"],errors="coerce").dt.to_period("M").astype(str)
monthly = time_df.groupby(["month","overall_sentiment"]).size().reset_index(name="count")

if monthly["month"].nunique() > 1:
    fig4 = px.line(monthly, x="month", y="count", color="overall_sentiment",
                   markers=True, color_discrete_map=COLORS,
                   title="Monthly Review Volume by Sentiment",
                   labels={"month":"Month","count":"Reviews","overall_sentiment":"Sentiment"})
    fig4.update_traces(line_width=2.5)
    fig4.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font_color="#c8d0e0",
        xaxis=dict(gridcolor="#2a2d3e"),
        yaxis=dict(gridcolor="#2a2d3e"),
        legend_title_text="",
        margin=dict(t=40,b=10,l=10,r=10),
    )
    st.plotly_chart(fig4, use_container_width=True)
    st.caption(
        "Each point = total reviews of that sentiment in that month. "
        "A rising NEGATIVE line or a crossing of NEGATIVE above POSITIVE is an early warning signal."
    )
else:
    st.info("Time-series view needs reviews spanning multiple months.")

st.divider()

# ── REVIEW EXPLORER ───────────────────────────────────────────────────────────
st.markdown("### 🗂 Review Explorer")

f1, f2, f3 = st.columns(3)
with f1:
    prod_opts = ["All"] + sorted(valid["product_name"].unique().tolist())
    prod_f = st.selectbox("Product", prod_opts)
with f2:
    lang_opts = ["All"] + sorted(valid["detected_language"].unique().tolist())
    lang_f = st.selectbox("Language", lang_opts)
with f3:
    sent_f = st.selectbox("Sentiment", ["All","POSITIVE","NEGATIVE","NEUTRAL"])

exp = valid.copy()
if prod_f != "All": exp = exp[exp["product_name"] == prod_f]
if lang_f != "All": exp = exp[exp["detected_language"] == lang_f]
if sent_f != "All": exp = exp[exp["overall_sentiment"] == sent_f]

srch = st.text_input("Search in review text", placeholder="e.g. packaging, battery, ಬ್ಯಾಟರಿ")
if srch:
    exp = exp[exp["review_text"].str.contains(srch, case=False, na=False)]

st.markdown(f"*Showing {len(exp)} reviews*")
st.dataframe(
    exp[["review_id","product_name","detected_language","review_text",
         "overall_sentiment","overall_score","ai_description","date"]].reset_index(drop=True),
    use_container_width=True,
    height=380,
    column_config={
        "review_text":      st.column_config.TextColumn("Review", width="large"),
        "ai_description":   st.column_config.TextColumn("AI Summary", width="large"),
        "overall_score":    st.column_config.ProgressColumn("Confidence", min_value=0, max_value=1),
        "overall_sentiment":st.column_config.TextColumn("Sentiment", width="small"),
        "detected_language":st.column_config.TextColumn("Lang", width="small"),
    }
)

st.divider()

# ── FLAGGED REVIEWS ───────────────────────────────────────────────────────────
with st.expander(f"🚩 Flagged Reviews — bot / duplicate / sarcastic ({len(df[df['analysis_flag'] != 'ok'])} total)"):
    flagged = df[df["analysis_flag"] != "ok"][
        ["review_id","product_name","detected_language","review_text","analysis_flag","date"]
    ]
    st.dataframe(flagged.reset_index(drop=True), use_container_width=True, height=280,
                 column_config={
                     "review_text":   st.column_config.TextColumn("Review", width="large"),
                     "analysis_flag": st.column_config.TextColumn("Flag", width="small"),
                 })

st.divider()

# ── DOWNLOAD ──────────────────────────────────────────────────────────────────
st.markdown("### 📥 Download Report")

export = df[[
    "review_id","product_name","product_category","review_text",
    "detected_language","date","analysis_flag",
    "overall_sentiment","overall_score","ai_description"
]].copy()

dl1, dl2 = st.columns(2)
with dl1:
    st.download_button(
        "⬇️ Download Full Analysis (CSV)",
        data=export.to_csv(index=False).encode("utf-8"),
        file_name="review_analysis_report.csv", mime="text/csv",
    )
with dl2:
    if trends:
        lines = [
            "CUSTOMER REVIEW INTELLIGENCE — TREND SUMMARY",
            "=" * 55,
            f"Total reviews analysed: {summary['total']}",
            f"Overall positive: {summary['positive_pct']}%  |  Negative: {summary['negative_pct']}%",
            f"Languages: {', '.join(f'{k}({v})' for k,v in summary['languages'].items())}",
            "",
            "TREND ALERTS",
            "-" * 40,
        ]
        for t in trends:
            lines += [
                f"[{t['severity']}] {t['type']}  —  {t['feature'].upper()}  [{t['scope']}]",
                f"  {t['summary']}",
                "",
            ]
        st.download_button(
            "⬇️ Download Trend Summary (TXT)",
            data="\n".join(lines).encode("utf-8"),
            file_name="trend_summary.txt", mime="text/plain",
        )

st.divider()
st.markdown(
    "<div style='text-align:center;color:#2e3347;font-size:.75rem'>"
    "Hack Malenadu '26 · Consumer & Retail Track · Built with Streamlit + HuggingFace</div>",
    unsafe_allow_html=True,
)

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from classifier import load_data, classify
from data.download_dataset import download

st.set_page_config(
    page_title="Global Drought Severity Classifier",
    page_icon="🌵",
    layout="wide"
)

st.markdown("""
<style>
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
        border-right: 1px solid #E76F51;
    }
    .title-box {
        background: linear-gradient(135deg, #1a1a2e, #16213e, #0f3460);
        padding: 28px;
        border-radius: 15px;
        text-align: center;
        margin-bottom: 20px;
        border: 1px solid #E76F51;
    }
    .severity-banner {
        border-radius: 12px;
        padding: 18px;
        text-align: center;
        margin: 15px 0;
    }
    div[data-testid="metric-container"] {
        background: #1e2130;
        border-radius: 10px;
        padding: 12px;
        border-left: 3px solid #E76F51;
    }
</style>
""", unsafe_allow_html=True)

# ── Load data ──────────────────────────────────────────────
download()
df = load_data()

countries = sorted(df["country"].unique())
decades   = sorted(df["decade"].unique())
years     = sorted(df["year"].unique())

COLOUR = {"Low": "#38a169", "Medium": "#d69e2e",
          "High": "#dd6b20", "Extreme": "#e53e3e"}
EMOJI  = {"Low": "🟢", "Medium": "🟡", "High": "🟠", "Extreme": "🔴"}

# ══════════════════════════════════════════════════════════
# SIDEBAR  — controls + full country intelligence panel
# ══════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## 🎛️ Controls")
    country = st.selectbox("🌍 Country", countries)
    decade  = st.selectbox("📅 Decade",  decades)
    year    = st.selectbox("📆 Year",    years, index=len(years)-1)
    st.markdown("---")

    # ── Country subset ──────────────────────────────────
    c_df        = df[df["country"] == country].copy()
    c_decade_df = c_df[c_df["decade"] == decade]
    c_year_val  = c_df[c_df["year"] == year]["drought_index"]
    year_score  = round(float(c_year_val.values[0]), 4) if len(c_year_val) else None

    # ── Key stats ───────────────────────────────────────
    st.markdown(f"### 📋 {country} — At a Glance")
    overall_avg = round(c_df["drought_index"].mean(), 4)
    worst_year  = int(c_df.loc[c_df["drought_index"].idxmax(), "year"])
    best_year   = int(c_df.loc[c_df["drought_index"].idxmin(), "year"])
    worst_score = round(float(c_df["drought_index"].max()), 4)
    best_score  = round(float(c_df["drought_index"].min()), 4)

    st.metric("📊 Overall Avg Index",  overall_avg)
    st.metric("🔴 Worst Year",  f"{worst_year}  ({worst_score})")
    st.metric("🟢 Best Year",   f"{best_year}  ({best_score})")
    if year_score:
        st.metric(f"📆 {year} Index", year_score)
    st.markdown("---")

    # ── Severity distribution pie ───────────────────────
    st.markdown("### 🥧 Severity Distribution")
    sev_counts = c_df["severity"].value_counts().reset_index()
    sev_counts.columns = ["severity", "count"]
    pie = px.pie(
        sev_counts, names="severity", values="count",
        color="severity",
        color_discrete_map=COLOUR,
        hole=0.4
    )
    pie.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#a0aec0",
        margin=dict(t=10, b=10, l=10, r=10),
        showlegend=True,
        legend=dict(font=dict(size=10))
    )
    st.plotly_chart(pie, use_container_width=True)
    st.markdown("---")

    # ── Decade avg mini bar ─────────────────────────────
    st.markdown("### 📊 Decade Averages")
    d_avg = c_df.groupby("decade")["drought_index"].mean().reset_index()
    mini_bar = px.bar(
        d_avg, x="decade", y="drought_index",
        color="drought_index",
        color_continuous_scale="Reds"
    )
    mini_bar.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#a0aec0",
        coloraxis_showscale=False,
        margin=dict(t=5, b=5, l=5, r=5),
        xaxis_title="", yaxis_title="Index",
        height=180
    )
    st.plotly_chart(mini_bar, use_container_width=True)
    st.markdown("---")

    # ── Classification legend ───────────────────────────
    st.markdown("### 🏷️ Classification Scale")
    for label, col in COLOUR.items():
        st.markdown(
            f"<span style='color:{col}; font-size:15px;'>"
            f"{EMOJI[label]} **{label}**</span>",
            unsafe_allow_html=True
        )

# ══════════════════════════════════════════════════════════
# MAIN PANEL
# ══════════════════════════════════════════════════════════
st.markdown(f"""
<div class='title-box'>
    <h1 style='color:#E76F51; font-size:38px; margin:0;'>
        🌵 Global Drought Severity Classifier
    </h1>
    <p style='color:#a0aec0; margin:6px 0 0 0;'>
        57 countries · 1901–2026 · AmeriGEOSS / WRI Aqueduct
    </p>
</div>
""", unsafe_allow_html=True)

result = classify(df, country, decade)

if "error" in result:
    st.warning(result["error"])
else:
    sev = result["severity"]

    # ── Top metrics row ──────────────────────────────────
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("🌍 Country",       country)
    m2.metric("📅 Decade",        f"{decade}s")
    m3.metric("📊 Avg Index",     result["avg_score"])
    m4.metric("📆 Data Points",
              len(df[(df["country"]==country)&(df["decade"]==decade)]))

    # ── Severity banner ──────────────────────────────────
    c = COLOUR[sev]
    st.markdown(f"""
    <div class='severity-banner'
         style='background:{c}22; border:2px solid {c};'>
        <h2 style='color:{c}; margin:0;'>
            {EMOJI[sev]} Drought Severity for {country} in the {decade}s: {sev}
        </h2>
        <p style='color:#a0aec0; margin:4px 0 0 0;'>
            Average drought index: {result["avg_score"]}
        </p>
    </div>
    """, unsafe_allow_html=True)

# ── Chart row 1 ──────────────────────────────────────────
cl, cr = st.columns(2)

with cl:
    st.markdown(f"### 📈 {country} — Full Trend (1901–2026)")
    fig = px.line(c_df, x="year", y="drought_index",
                  color_discrete_sequence=["#E76F51"])
    fig.add_vline(x=year, line_dash="dash", line_color="#63b3ed",
                  annotation_text=str(year),
                  annotation_font_color="#63b3ed")
    fig.add_hrect(y0=0.75, y1=1.0,
                  fillcolor="red", opacity=0.07, line_width=0,
                  annotation_text="Extreme", annotation_font_color="#e53e3e")
    fig.add_hrect(y0=0.50, y1=0.75,
                  fillcolor="orange", opacity=0.07, line_width=0)
    fig.update_layout(
        plot_bgcolor="#1e2130", paper_bgcolor="#1e2130",
        font_color="#a0aec0", height=360,
        xaxis_title="Year", yaxis_title="Drought Index"
    )
    st.plotly_chart(fig, use_container_width=True)

with cr:
    st.markdown("### 🏜️ Top 10 Driest Countries This Decade")
    top10 = (df[df["decade"] == decade]
             .groupby("country")["drought_index"]
             .mean().nlargest(10).reset_index())
    top10["color"] = top10["drought_index"].apply(
        lambda v: "#e53e3e" if v>0.75 else
                  "#dd6b20" if v>0.50 else
                  "#d69e2e" if v>0.25 else "#38a169"
    )
    fig2 = go.Figure(go.Bar(
        x=top10["drought_index"], y=top10["country"],
        orientation="h", marker_color=top10["color"],
        text=top10["drought_index"].round(3),
        textposition="outside"
    ))
    fig2.update_layout(
        plot_bgcolor="#1e2130", paper_bgcolor="#1e2130",
        font_color="#a0aec0", height=360,
        xaxis_title="Avg Drought Index",
        yaxis=dict(autorange="reversed")
    )
    st.plotly_chart(fig2, use_container_width=True)

# ── Chart row 2 ──────────────────────────────────────────
st.markdown(f"### 📊 {country} — Year-by-Year in the {decade}s")
decade_detail = c_df[c_df["decade"] == decade].copy()
decade_detail["color"] = decade_detail["drought_index"].apply(
    lambda v: "#e53e3e" if v>0.75 else
              "#dd6b20" if v>0.50 else
              "#d69e2e" if v>0.25 else "#38a169"
)
fig3 = go.Figure(go.Bar(
    x=decade_detail["year"],
    y=decade_detail["drought_index"],
    marker_color=decade_detail["color"],
    text=decade_detail["drought_index"].round(3),
    textposition="outside"
))
fig3.update_layout(
    plot_bgcolor="#1e2130", paper_bgcolor="#1e2130",
    font_color="#a0aec0", height=320,
    xaxis_title="Year", yaxis_title="Drought Index"
)
st.plotly_chart(fig3, use_container_width=True)

# ── Raw data table ────────────────────────────────────────
with st.expander(f"📄 View Raw Data — {country}"):
    st.dataframe(
        c_df[["year", "decade", "drought_index", "severity"]]
        .sort_values("year", ascending=False)
        .reset_index(drop=True),
        use_container_width=True
    )

# ── Download ──────────────────────────────────────────────
st.download_button(
    label=f"📥 Download {country} Drought Data (CSV)",
    data=c_df.to_csv(index=False),
    file_name=f"{country}_drought_data.csv",
    mime="text/csv"
)
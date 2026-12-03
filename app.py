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

# Custom CSS
st.markdown("""
<style>
    .main { background-color: #0e1117; }
    .stMetric {
        background: linear-gradient(135deg, #1e2130, #2d3250);
        border-radius: 12px;
        padding: 15px;
        border-left: 4px solid #E76F51;
    }
    .title-box {
        background: linear-gradient(135deg, #1a1a2e, #16213e, #0f3460);
        padding: 30px;
        border-radius: 15px;
        text-align: center;
        margin-bottom: 25px;
        border: 1px solid #E76F51;
    }
    .severity-box {
        padding: 20px;
        border-radius: 12px;
        text-align: center;
        font-size: 24px;
        font-weight: bold;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class='title-box'>
    <h1 style='color:#E76F51; font-size:42px;'>🌵 Global Drought Severity Classifier</h1>
    <p style='color:#a0aec0; font-size:16px;'>Analyzing drought patterns across 57 countries from 1901 to 2026</p>
    <p style='color:#718096; font-size:13px;'>Source: AmeriGEOSS / WRI Aqueduct</p>
</div>
""", unsafe_allow_html=True)

download()
df = load_data()

countries = sorted(df["country"].unique())
decades   = sorted(df["decade"].unique())
years     = sorted(df["year"].unique())

# Sidebar controls
with st.sidebar:
    st.markdown("## 🎛️ Controls")
    st.markdown("---")
    country = st.selectbox("🌍 Select Country", countries)
    decade  = st.selectbox("📅 Select Decade", decades)
    year    = st.selectbox("📆 Select Year", years, index=len(years)-1)
    st.markdown("---")
    st.markdown("### 📊 Classification Scale")
    st.markdown("🟢 **Low** — below 0.25")
    st.markdown("🟡 **Medium** — 0.25 to 0.50")
    st.markdown("🟠 **High** — 0.50 to 0.75")
    st.markdown("🔴 **Extreme** — above 0.75")

# Classification result
result = classify(df, country, decade)

if "error" in result:
    st.warning(result["error"])
else:
    colour = {"Low": "#38a169", "Medium": "#d69e2e", "High": "#dd6b20", "Extreme": "#e53e3e"}
    emoji  = {"Low": "🟢", "Medium": "🟡", "High": "🟠", "Extreme": "🔴"}
    sev    = result["severity"]

    # Top metrics
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("🌍 Country", country)
    col2.metric("📅 Decade", f"{decade}s")
    col3.metric("📊 Avg Index", result["avg_score"])
    col4.metric("📆 Years of Data", len(df[(df["country"] == country) & (df["decade"] == decade)]))

    # Severity banner
    st.markdown(f"""
    <div style='background:{colour[sev]}22; border:2px solid {colour[sev]};
    border-radius:12px; padding:20px; text-align:center; margin:20px 0;'>
        <h2 style='color:{colour[sev]}; margin:0;'>{emoji[sev]} Drought Severity: {sev}</h2>
        <p style='color:#a0aec0; margin:5px 0 0 0;'>
        {country} in the {decade}s had an average drought index of {result["avg_score"]}
        </p>
    </div>
    """, unsafe_allow_html=True)

# Charts row
col_left, col_right = st.columns(2)

with col_left:
    st.markdown("### 📈 Drought Trend (All Years)")
    subset = df[df["country"] == country].copy()
    fig = px.line(subset, x="year", y="drought_index",
                  color_discrete_sequence=["#E76F51"])
    fig.add_vline(x=year, line_dash="dash", line_color="#63b3ed",
                  annotation_text=str(year), annotation_font_color="#63b3ed")
    fig.update_layout(
        plot_bgcolor="#1e2130", paper_bgcolor="#1e2130",
        font_color="#a0aec0", xaxis_title="Year",
        yaxis_title="Drought Index", height=350
    )
    st.plotly_chart(fig, use_container_width=True)

with col_right:
    st.markdown("### 📊 Decade Averages")
    decade_avg = df[df["country"] == country].groupby("decade")["drought_index"].mean().reset_index()
    colors = ["#e53e3e" if v > 0.75 else "#dd6b20" if v > 0.50
              else "#d69e2e" if v > 0.25 else "#38a169"
              for v in decade_avg["drought_index"]]
    fig2 = go.Figure(go.Bar(
        x=decade_avg["decade"], y=decade_avg["drought_index"],
        marker_color=colors
    ))
    fig2.update_layout(
        plot_bgcolor="#1e2130", paper_bgcolor="#1e2130",
        font_color="#a0aec0", xaxis_title="Decade",
        yaxis_title="Avg Drought Index", height=350
    )
    st.plotly_chart(fig2, use_container_width=True)

# Bottom — top 10 driest countries
st.markdown("### 🏜️ Top 10 Driest Countries (Selected Decade)")
top10 = df[df["decade"] == decade].groupby("country")["drought_index"].mean().nlargest(10).reset_index()
fig3 = px.bar(top10, x="drought_index", y="country", orientation="h",
              color="drought_index", color_continuous_scale="Reds")
fig3.update_layout(
    plot_bgcolor="#1e2130", paper_bgcolor="#1e2130",
    font_color="#a0aec0", height=350,
    yaxis=dict(autorange="reversed")
)
st.plotly_chart(fig3, use_container_width=True)

# Download button
csv = df[df["country"] == country].to_csv(index=False)
st.download_button(
    label="📥 Download Data for Selected Country",
    data=csv,
    file_name=f"{country}_drought_data.csv",
    mime="text/csv"
)
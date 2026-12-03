import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import time
import requests
from datetime import datetime
from classifier import load_data, classify
from data.download_dataset import download

st.set_page_config(
    page_title="Global Drought Severity Classifier",
    page_icon="🌵",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.stApp {
    background: linear-gradient(135deg, #0a0a0f 0%, #0d1117 40%, #0a0f1e 100%);
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1117 0%, #0a0f1e 100%);
    border-right: 1px solid rgba(231,111,81,0.3);
}

.glass-card {
    background: rgba(255,255,255,0.03);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px;
    padding: 24px;
    margin: 10px 0;
    box-shadow: 0 8px 32px rgba(0,0,0,0.4);
}

.hero-banner {
    background: linear-gradient(135deg,
        rgba(231,111,81,0.15) 0%,
        rgba(13,17,23,0.9) 50%,
        rgba(99,179,237,0.1) 100%);
    border: 1px solid rgba(231,111,81,0.4);
    border-radius: 20px;
    padding: 36px;
    text-align: center;
    margin-bottom: 24px;
    box-shadow: 0 0 60px rgba(231,111,81,0.1),
                inset 0 0 60px rgba(0,0,0,0.3);
}

.severity-card {
    border-radius: 16px;
    padding: 24px;
    text-align: center;
    margin: 16px 0;
    box-shadow: 0 8px 32px rgba(0,0,0,0.5);
    transition: transform 0.2s;
}

.live-badge {
    display: inline-block;
    background: rgba(56,161,105,0.2);
    border: 1px solid #38a169;
    border-radius: 20px;
    padding: 4px 14px;
    font-size: 12px;
    color: #68d391;
    animation: pulse 2s infinite;
}

@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
}

.chat-message-user {
    background: rgba(231,111,81,0.15);
    border: 1px solid rgba(231,111,81,0.3);
    border-radius: 12px 12px 2px 12px;
    padding: 12px 16px;
    margin: 8px 0;
    color: #fed7c3;
}

.chat-message-bot {
    background: rgba(99,179,237,0.1);
    border: 1px solid rgba(99,179,237,0.2);
    border-radius: 12px 12px 12px 2px;
    padding: 12px 16px;
    margin: 8px 0;
    color: #bee3f8;
}

.metric-glass {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 12px;
    padding: 16px;
    text-align: center;
    box-shadow: 0 4px 16px rgba(0,0,0,0.3);
}

div[data-testid="metric-container"] {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 12px;
    padding: 12px;
    box-shadow: 0 4px 16px rgba(0,0,0,0.3);
}

.stSelectbox > div > div {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 10px;
    color: white;
}

.stButton > button {
    background: linear-gradient(135deg, #E76F51, #c0392b);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 10px 24px;
    font-weight: 600;
    transition: all 0.3s;
    box-shadow: 0 4px 15px rgba(231,111,81,0.4);
}

.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(231,111,81,0.6);
}

.stTextInput > div > div > input {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 10px;
    color: white;
}

::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: rgba(0,0,0,0.2); }
::-webkit-scrollbar-thumb {
    background: rgba(231,111,81,0.5);
    border-radius: 3px;
}
</style>
""", unsafe_allow_html=True)

# ── Constants ──────────────────────────────────────────────
COLOUR = {"Low": "#38a169", "Medium": "#d69e2e",
          "High": "#dd6b20", "Extreme": "#e53e3e"}
EMOJI  = {"Low": "🟢", "Medium": "🟡", "High": "🟠", "Extreme": "🔴"}

# ── Session state ──────────────────────────────────────────
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "last_refresh" not in st.session_state:
    st.session_state.last_refresh = time.time()

# ── Load data ──────────────────────────────────────────────
download()
df = load_data()

countries = sorted(df["country"].unique())
decades   = sorted(df["decade"].unique())
years     = sorted(df["year"].unique())

# ══════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding:10px 0 5px 0;'>
        <span style='font-size:32px;'>🌵</span>
        <p style='color:#E76F51; font-weight:700; font-size:16px; margin:4px 0;'>
            Drought Classifier
        </p>
    </div>
    """, unsafe_allow_html=True)

    now = datetime.now().strftime("%H:%M:%S")
    st.markdown(f"<div style='text-align:center;'><span class='live-badge'>🟢 LIVE — {now}</span></div>",
                unsafe_allow_html=True)
    st.markdown("---")

    st.markdown("### 🎛️ Controls")
    country = st.selectbox("🌍 Country",  countries)
    decade  = st.selectbox("📅 Decade",   decades)
    year    = st.selectbox("📆 Year",     years, index=len(years)-1)

    refresh_rate = st.slider("🔄 Auto-refresh (seconds)", 10, 120, 30)
    st.markdown("---")

    # Country intelligence
    c_df        = df[df["country"] == country].copy()
    c_year_val  = c_df[c_df["year"] == year]["drought_index"]
    year_score  = round(float(c_year_val.values[0]), 4) if len(c_year_val) else None
    overall_avg = round(c_df["drought_index"].mean(), 4)
    worst_year  = int(c_df.loc[c_df["drought_index"].idxmax(), "year"])
    best_year   = int(c_df.loc[c_df["drought_index"].idxmin(), "year"])
    worst_score = round(float(c_df["drought_index"].max()), 4)
    best_score  = round(float(c_df["drought_index"].min()), 4)

    st.markdown(f"### 📋 {country} Intelligence")
    st.metric("📊 Overall Avg", overall_avg)
    st.metric("🔴 Worst Year",  f"{worst_year} ({worst_score})")
    st.metric("🟢 Best Year",   f"{best_year} ({best_score})")
    if year_score:
        st.metric(f"📆 {year} Score", year_score)
    st.markdown("---")

    # Pie chart
    st.markdown("### 🥧 Severity Split")
    sev_counts = c_df["severity"].value_counts().reset_index()
    sev_counts.columns = ["severity", "count"]
    pie = px.pie(sev_counts, names="severity", values="count",
                 color="severity", color_discrete_map=COLOUR, hole=0.5)
    pie.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#a0aec0",
                      margin=dict(t=5,b=5,l=5,r=5), showlegend=True,
                      legend=dict(font=dict(size=10)))
    pie.update_traces(textfont_color="white")
    st.plotly_chart(pie, use_container_width=True)
    st.markdown("---")

    # Decade mini bar
    st.markdown("### 📊 By Decade")
    d_avg = c_df.groupby("decade")["drought_index"].mean().reset_index()
    mini  = px.bar(d_avg, x="decade", y="drought_index",
                   color="drought_index", color_continuous_scale="Reds")
    mini.update_layout(paper_bgcolor="rgba(0,0,0,0)",
                       plot_bgcolor="rgba(0,0,0,0)",
                       font_color="#a0aec0", coloraxis_showscale=False,
                       margin=dict(t=5,b=5,l=5,r=5),
                       xaxis_title="", yaxis_title="Index", height=160)
    st.plotly_chart(mini, use_container_width=True)
    st.markdown("---")

    st.markdown("### 🏷️ Scale")
    for label, col in COLOUR.items():
        st.markdown(
            f"<span style='color:{col};'>{EMOJI[label]} **{label}**</span>",
            unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════
# MAIN PANEL — Tabs
# ══════════════════════════════════════════════════════════
st.markdown(f"""
<div class='hero-banner'>
    <h1 style='color:#E76F51; font-size:40px; margin:0; letter-spacing:-1px;'>
        🌵 Global Drought Severity Classifier
    </h1>
    <p style='color:#a0aec0; margin:8px 0 4px 0; font-size:15px;'>
        57 countries · 1901–2026 · AmeriGEOSS / WRI Aqueduct
    </p>
    <span class='live-badge'>🟢 LIVE MONITORING ACTIVE</span>
</div>
""", unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["📊 Dashboard", "🌍 Global View", "🤖 AI Assistant"])

# ──────────────────────────────────────────────────────────
# TAB 1 — Dashboard
# ──────────────────────────────────────────────────────────
with tab1:
    result = classify(df, country, decade)

    if "error" in result:
        st.warning(result["error"])
    else:
        sev = result["severity"]
        c   = COLOUR[sev]

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("🌍 Country",     country)
        m2.metric("📅 Decade",      f"{decade}s")
        m3.metric("📊 Avg Index",   result["avg_score"])
        m4.metric("📆 Data Points",
                  len(df[(df["country"]==country)&(df["decade"]==decade)]))

        st.markdown(f"""
        <div class='severity-card'
             style='background:{c}18; border:1.5px solid {c};'>
            <h2 style='color:{c}; margin:0; font-size:28px;'>
                {EMOJI[sev]} {country} in the {decade}s — {sev} Drought Severity
            </h2>
            <p style='color:#a0aec0; margin:6px 0 0 0;'>
                Average drought index: <strong style='color:{c};'>
                {result["avg_score"]}</strong>
            </p>
        </div>
        """, unsafe_allow_html=True)

    # Charts
    cl, cr = st.columns(2)
    with cl:
        st.markdown(f"#### 📈 {country} Trend (1901–2026)")
        fig = px.line(c_df, x="year", y="drought_index",
                      color_discrete_sequence=["#E76F51"])
        fig.add_vline(x=year, line_dash="dash", line_color="#63b3ed",
                      annotation_text=str(year),
                      annotation_font_color="#63b3ed")
        fig.add_hrect(y0=0.75, y1=1.0, fillcolor="red",
                      opacity=0.07, line_width=0)
        fig.add_hrect(y0=0.50, y1=0.75, fillcolor="orange",
                      opacity=0.06, line_width=0)
        fig.update_layout(
            plot_bgcolor="rgba(255,255,255,0.02)",
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="#a0aec0", height=340,
            xaxis_title="Year", yaxis_title="Drought Index",
            xaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
            yaxis=dict(gridcolor="rgba(255,255,255,0.05)")
        )
        st.plotly_chart(fig, use_container_width=True)

    with cr:
        st.markdown(f"#### 📊 {country} — {decade}s Year by Year")
        d_detail = c_df[c_df["decade"] == decade].copy()
        d_detail["color"] = d_detail["drought_index"].apply(
            lambda v: "#e53e3e" if v>0.75 else
                      "#dd6b20" if v>0.50 else
                      "#d69e2e" if v>0.25 else "#38a169")
        fig2 = go.Figure(go.Bar(
            x=d_detail["year"], y=d_detail["drought_index"],
            marker_color=d_detail["color"],
            text=d_detail["drought_index"].round(3),
            textposition="outside", textfont=dict(color="white", size=10)
        ))
        fig2.update_layout(
            plot_bgcolor="rgba(255,255,255,0.02)",
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="#a0aec0", height=340,
            xaxis_title="Year", yaxis_title="Drought Index",
            xaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
            yaxis=dict(gridcolor="rgba(255,255,255,0.05)")
        )
        st.plotly_chart(fig2, use_container_width=True)

    # Raw data expander + download
    with st.expander(f"📄 Raw Data — {country}"):
        st.dataframe(
            c_df[["year","decade","drought_index","severity"]]
            .sort_values("year", ascending=False)
            .reset_index(drop=True),
            use_container_width=True
        )
    st.download_button(
        label=f"📥 Download {country} Data (CSV)",
        data=c_df.to_csv(index=False),
        file_name=f"{country}_drought_data.csv",
        mime="text/csv"
    )

# ──────────────────────────────────────────────────────────
# TAB 2 — Global View
# ──────────────────────────────────────────────────────────
with tab2:
    st.markdown("#### 🌍 Global Drought Index — Selected Decade")
    global_avg = (df[df["decade"] == decade]
                  .groupby("country")["drought_index"]
                  .mean().reset_index())
    global_avg.columns = ["country","drought_index"]

    fig_map = px.choropleth(
        global_avg, locations="country",
        locationmode="country names",
        color="drought_index",
        color_continuous_scale=["#38a169","#d69e2e","#dd6b20","#e53e3e"],
        range_color=[0, 1],
        title=f"Average Drought Index by Country — {decade}s"
    )
    fig_map.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#a0aec0", height=480,
        geo=dict(bgcolor="rgba(0,0,0,0)",
                 showframe=False,
                 showcoastlines=True,
                 coastlinecolor="rgba(255,255,255,0.1)",
                 landcolor="rgba(255,255,255,0.05)",
                 showocean=True,
                 oceancolor="rgba(13,17,23,0.8)"),
        coloraxis_colorbar=dict(
            title="Index",
            tickfont=dict(color="#a0aec0"),
            titlefont=dict(color="#a0aec0")
        )
    )
    st.plotly_chart(fig_map, use_container_width=True)

    # Top 10 driest
    st.markdown(f"#### 🏜️ Top 10 Driest Countries — {decade}s")
    top10 = global_avg.nlargest(10, "drought_index")
    top10["color"] = top10["drought_index"].apply(
        lambda v: "#e53e3e" if v>0.75 else
                  "#dd6b20" if v>0.50 else
                  "#d69e2e" if v>0.25 else "#38a169")
    fig3 = go.Figure(go.Bar(
        x=top10["drought_index"], y=top10["country"],
        orientation="h", marker_color=top10["color"],
        text=top10["drought_index"].round(3), textposition="outside",
        textfont=dict(color="white")
    ))
    fig3.update_layout(
        plot_bgcolor="rgba(255,255,255,0.02)",
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#a0aec0", height=360,
        xaxis_title="Avg Drought Index",
        yaxis=dict(autorange="reversed",
                   gridcolor="rgba(255,255,255,0.05)")
    )
    st.plotly_chart(fig3, use_container_width=True)

    # Live refresh
    elapsed = time.time() - st.session_state.last_refresh
    remaining = max(0, int(refresh_rate - elapsed))
    st.markdown(f"""
    <div class='glass-card' style='text-align:center;'>
        <span class='live-badge'>🟢 LIVE</span>
        <p style='color:#a0aec0; margin:8px 0 0 0; font-size:13px;'>
            Last updated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")} ·
            Next refresh in {remaining}s
        </p>
    </div>
    """, unsafe_allow_html=True)

    if elapsed >= refresh_rate:
        st.session_state.last_refresh = time.time()
        st.rerun()

    time.sleep(1)
    st.rerun()

# ──────────────────────────────────────────────────────────
# TAB 3 — AI Chatbot
# ──────────────────────────────────────────────────────────
with tab3:
    st.markdown("#### 🤖 Drought AI Assistant")
    st.markdown("""
    <div class='glass-card'>
        <p style='color:#a0aec0; margin:0; font-size:14px;'>
        Ask me anything about global drought patterns, your dataset,
        climate resilience, or water scarcity. I combine your 1901–2026
        drought data with general climate knowledge.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Chat history display
    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            st.markdown(f"<div class='chat-message-user'>👤 {msg['content']}</div>",
                        unsafe_allow_html=True)
        else:
            st.markdown(f"<div class='chat-message-bot'>🤖 {msg['content']}</div>",
                        unsafe_allow_html=True)

    # Input
    user_input = st.chat_input("Ask about drought data, climate, water scarcity...")

    if user_input:
        st.session_state.chat_history.append(
            {"role": "user", "content": user_input})

        # Build data context for selected country
        c_avg   = round(c_df["drought_index"].mean(), 4)
        c_worst = int(c_df.loc[c_df["drought_index"].idxmax(), "year"])
        c_best  = int(c_df.loc[c_df["drought_index"].idxmin(), "year"])
        d_avg_val = round(
            float(c_df[c_df["decade"]==decade]["drought_index"].mean()), 4)
        global_rank = (df[df["decade"]==decade]
                       .groupby("country")["drought_index"]
                       .mean().rank(ascending=False)
                       .get(country, "N/A"))

        data_context = f"""
You are a drought and climate expert assistant embedded in the
Global Drought Severity Classifier app.

CURRENT DATASET CONTEXT:
- Selected country: {country}
- Selected decade: {decade}s
- Selected year: {year}
- {country} overall avg drought index (1901-2026): {c_avg}
- {country} worst drought year: {c_worst}
- {country} best year: {c_best}
- {country} avg index in {decade}s: {d_avg_val}
- {country} global rank in {decade}s: #{int(global_rank) if global_rank != 'N/A' else 'N/A'} driest
- Classification: Low(<0.25), Medium(0.25-0.50), High(0.50-0.75), Extreme(>0.75)
- Dataset covers 57 countries from 1901 to 2026

Answer the user's question using both this data context and your
general knowledge of climate science, drought, and water scarcity.
Be concise, insightful, and use specific numbers from the context
where relevant. Keep responses under 200 words.
"""
        messages = [{"role": "user", "content": data_context + "\n\nUser question: " + user_input}]

        with st.spinner("🤖 Thinking..."):
            try:
                response = requests.post(
                    "https://api.anthropic.com/v1/messages",
                    headers={"Content-Type": "application/json"},
                    json={
                        "model": "claude-sonnet-4-6",
                        "max_tokens": 1000,
                        "messages": messages
                    },
                    timeout=30
                )
                data = response.json()
                reply = data["content"][0]["text"]
            except Exception as e:
                reply = f"Sorry, I couldn't connect to the AI. Error: {str(e)}"

        st.session_state.chat_history.append(
            {"role": "assistant", "content": reply})
        st.rerun()

    if st.button("🗑️ Clear Chat"):
        st.session_state.chat_history = []
        st.rerun()
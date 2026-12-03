import streamlit as st
from classifier import load_data, classify
from charts import trend_chart
from data.download_dataset import download

st.set_page_config(page_title="Global Drought Classifier", page_icon="🌵")
st.title("🌵 Global Drought Severity Classifier")
st.caption("Source: AmeriGEOSS / WRI Aqueduct — 1901–2008")

download()           # no-op if CSV already present
df = load_data()

countries = sorted(df["country"].unique())
decades   = sorted(df["decade"].unique())
years     = sorted(df["year"].unique())

col1, col2, col3 = st.columns(3)
country = col1.selectbox("Country", countries)
decade  = col2.selectbox("Decade", decades)
year    = col3.selectbox("Year", years, index=len(years)-1)

result = classify(df, country, decade)
if "error" in result:
    st.warning(result["error"])
else:
    colour = {"Low": "🟢", "Medium": "🟡", "High": "🟠", "Extreme": "🔴"}
    st.metric("Severity", f"{colour[result['severity']]} {result['severity']}")
    st.metric("Avg Drought Index", result["avg_score"])

st.plotly_chart(trend_chart(df, country), use_container_width=True)
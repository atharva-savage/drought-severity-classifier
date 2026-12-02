import plotly.express as px
import pandas as pd

def trend_chart(df: pd.DataFrame, country: str):
    subset = df[df["country"] == country].copy()
    fig = px.line(subset, x="year", y="drought_index",
                  color_discrete_sequence=["#E76F51"],
                  title=f"Drought Index Trend — {country}")
    fig.update_layout(yaxis_title="Drought Index Score", xaxis_title="Year")
    return fig
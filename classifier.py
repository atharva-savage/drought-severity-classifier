import pandas as pd

BINS = [float("-inf"), 0.25, 0.50, 0.75, float("inf")]
LABELS = ["Low", "Medium", "High", "Extreme"]

def load_data(path: str = "data/aqueduct_global_drought_severity.csv") -> pd.DataFrame:
    df = pd.read_csv(path)
    df.columns = df.columns.str.lower().str.strip()
    df["decade"] = (df["year"] // 10) * 10
    df["severity"] = pd.cut(df["drought_index"], bins=BINS, labels=LABELS)
    return df

def classify(df: pd.DataFrame, country: str, decade: int) -> dict:
    subset = df[(df["country"] == country) & (df["decade"] == decade)]
    if subset.empty:
        return {"error": "No data for this combination."}
    avg_score = subset["drought_index"].mean()
    label = pd.cut([avg_score], bins=BINS, labels=LABELS)[0]
    return {"country": country, "decade": decade,
            "avg_score": round(avg_score, 4), "severity": label}

import pandas as pd

def normalize_colnames(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    return df

def coerce_numeric(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series, errors="coerce")

def normalize_city(x: str) -> str:
    if x is None:
        return ""
    s = str(x).strip()
    return " ".join(s.split())

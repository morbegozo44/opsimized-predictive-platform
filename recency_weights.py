import numpy as np
import pandas as pd

def exponential_recency_weights(timestamps: pd.Series, halflife_days: int = 30) -> pd.Series:
    ts = pd.to_datetime(timestamps, errors="coerce")
    if ts.isna().all():
        return pd.Series(np.ones(len(timestamps)), index=timestamps.index)
    tmax = ts.max()
    age_days = (tmax - ts).dt.total_seconds() / (3600 * 24)
    lam = np.log(2) / max(1, halflife_days)
    w = np.exp(-lam * age_days)
    return w.fillna(1.0)

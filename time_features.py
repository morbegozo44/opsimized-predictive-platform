import pandas as pd

def combine_date_time(date_series, time_series):
    return pd.to_datetime(date_series.astype(str) + " " + time_series.astype(str), errors="coerce")

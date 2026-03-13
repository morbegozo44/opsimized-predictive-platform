import numpy as np
import pandas as pd
from utils.cleaning import coerce_numeric
from utils.recency_weights import exponential_recency_weights

def compute_costs(df_std: pd.DataFrame, assumptions: dict) -> pd.DataFrame:
    df = df_std.copy()

    mpg = float(assumptions.get("mpg", 6.5))
    diesel_price = float(assumptions.get("diesel_price", 4.10))
    driver_cpm = float(assumptions.get("driver_pay_per_mile", 0.70))
    lease_cpm = float(assumptions.get("lease_cost_per_mile", 0.20))
    overtime = float(assumptions.get("overtime_per_late_trip", 75.0))
    penalty = float(assumptions.get("penalty_per_late_trip", 120.0))
    halflife = int(assumptions.get("recency_halflife_days", 30))

    df["total_miles"] = coerce_numeric(df.get("total_miles", 0)).fillna(0)
    df["toll_cost"] = coerce_numeric(df.get("toll_cost", 0)).fillna(0)

    if "fuel_cost" in df.columns and df["fuel_cost"].notna().any():
        df["fuel_cost"] = coerce_numeric(df["fuel_cost"]).fillna(0)
    else:
        df["fuel_gallons_est"] = np.where(df["total_miles"]>0, df["total_miles"]/mpg, 0.0)
        df["fuel_cost"] = df["fuel_gallons_est"] * diesel_price

    if "labor_cost" in df.columns and df["labor_cost"].notna().any():
        df["labor_cost"] = coerce_numeric(df["labor_cost"]).fillna(0)
    else:
        df["labor_cost"] = df["total_miles"] * driver_cpm

    if "fleet_cost" in df.columns and df["fleet_cost"].notna().any():
        df["fleet_cost"] = coerce_numeric(df["fleet_cost"]).fillna(0)
    else:
        df["fleet_cost"] = df["total_miles"] * lease_cpm

    status = df.get("arrival_status", pd.Series(["Unknown"]*len(df))).astype(str).str.lower()
    df["late_flag"] = status.str.contains("late").astype(int)

    df["overtime_cost"] = df["late_flag"] * overtime
    df["penalty_cost"] = df["late_flag"] * penalty

    df["total_trip_cost"] = df["fuel_cost"] + df["toll_cost"] + df["labor_cost"] + df["fleet_cost"] + df["overtime_cost"] + df["penalty_cost"]
    df["cost_per_mile"] = np.where(df["total_miles"]>0, df["total_trip_cost"]/df["total_miles"], np.nan)

    # recency weights from best available timestamp
    ts = df.get("actual_dispatch_dt", df.get("scheduled_dispatch_dt", pd.Series([pd.NaT]*len(df))))
    df["recency_weight"] = exponential_recency_weights(ts, halflife_days=halflife)

    return df

def lane_rollup(df_costed: pd.DataFrame) -> pd.DataFrame:
    if "origin_city" not in df_costed.columns or "destination_city" not in df_costed.columns:
        return pd.DataFrame()
    g = df_costed.groupby(["origin_city","destination_city"], dropna=False).agg(
        trips=("origin_city","count"),
        late_pct=("late_flag","mean"),
        avg_cost_per_mile=("cost_per_mile","mean"),
        avg_miles=("total_miles","mean"),
        total_cost=("total_trip_cost","sum"),
        weighted_late_pct=("late_flag", lambda s: (s * df_costed.loc[s.index,"recency_weight"]).sum()/max(1e-9, df_costed.loc[s.index,"recency_weight"].sum())),
    ).reset_index()
    g["late_pct"] = (g["late_pct"]*100).round(1)
    g["weighted_late_pct"] = (g["weighted_late_pct"]*100).round(1)
    g["avg_cost_per_mile"] = g["avg_cost_per_mile"].round(2)
    g["avg_miles"] = g["avg_miles"].round(0)
    return g.sort_values(["weighted_late_pct","avg_cost_per_mile","trips"], ascending=False)

import pandas as pd
from services.cost_engine import compute_costs

def test_compute_costs_runs():
    df = pd.DataFrame({
        "origin_city":["A"],
        "destination_city":["B"],
        "arrival_status":["Late"],
        "total_miles":[100],
        "toll_cost":[10],
    })
    out = compute_costs(df, {
        "mpg":10, "diesel_price":4, "driver_pay_per_mile":1, "lease_cost_per_mile":1,
        "overtime_per_late_trip":50, "penalty_per_late_trip":25, "recency_halflife_days":30
    })
    assert "total_trip_cost" in out.columns
    assert out["late_flag"].iloc[0] == 1

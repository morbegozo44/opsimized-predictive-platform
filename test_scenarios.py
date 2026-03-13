import pandas as pd
from services.cost_engine import compute_costs
from services.scenario_engine import simulate_add_drivers

def test_add_drivers_returns_df():
    df = pd.DataFrame({
        "origin_city":["A"]*10,
        "destination_city":["B"]*10,
        "arrival_status":["Late"]*10,
        "total_miles":[100]*10,
        "toll_cost":[10]*10,
    })
    base = compute_costs(df, {
        "mpg":10, "diesel_price":4, "driver_pay_per_mile":1, "lease_cost_per_mile":1,
        "overtime_per_late_trip":50, "penalty_per_late_trip":25, "recency_halflife_days":30
    })
    scn, invest, notes = simulate_add_drivers(base, {"late_reduction_pct":0.5, "add_drivers_count":2, "monthly_cost_per_driver":1000})
    assert len(scn) == len(base)
    assert invest == 2000

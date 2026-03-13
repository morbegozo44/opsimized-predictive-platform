import numpy as np
import pandas as pd

def simulate_add_drivers(df_costed: pd.DataFrame, assumptions: dict):
    late_reduction = float(assumptions.get("late_reduction_pct", 0.18))
    drivers = int(assumptions.get("add_drivers_count", 8))
    cost_per_driver = float(assumptions.get("monthly_cost_per_driver", 8500.0))
    investment = drivers * cost_per_driver

    out = df_costed.copy()
    late_idx = out.index[out["late_flag"]==1].tolist()
    rng = np.random.default_rng(7)
    n_fix = int(round(len(late_idx) * late_reduction))
    if n_fix > 0:
        fix_idx = rng.choice(late_idx, size=n_fix, replace=False).tolist()
        out.loc[fix_idx, "late_flag"] = 0
        out.loc[fix_idx, "overtime_cost"] = 0.0
        out.loc[fix_idx, "penalty_cost"] = 0.0
        out["total_trip_cost"] = out["fuel_cost"] + out["toll_cost"] + out["labor_cost"] + out["fleet_cost"] + out["overtime_cost"] + out["penalty_cost"]
        out["cost_per_mile"] = np.where(out["total_miles"]>0, out["total_trip_cost"]/out["total_miles"], np.nan)

    notes = {
        "upside": [
            "Lower late-trip rate by improving coverage and reducing overload on constrained lanes.",
            "Can reduce overtime and customer penalties when lateness is capacity-driven."
        ],
        "downside": [
            "Adds recurring labor expense; savings depend on whether lateness is truly capacity-related.",
            "May not help if delays are driven by facility congestion or missorts."
        ],
        "risk": [
            "Assumes uniform late reduction across late trips; real impact varies by lane and day-of-week."
        ]
    }
    return out, investment, notes

def simulate_new_facility(df_costed: pd.DataFrame, assumptions: dict):
    invest = float(assumptions.get("facility_monthly_fixed_cost", 85000.0))
    divert_share = float(assumptions.get("facility_divert_share", 0.25))
    miles_factor = float(assumptions.get("facility_miles_reduction_factor", 0.85))

    out = df_costed.copy()
    rng = np.random.default_rng(9)
    n_divert = int(round(len(out) * divert_share))
    if n_divert > 0:
        divert_idx = rng.choice(out.index.tolist(), size=n_divert, replace=False).tolist()
        for col in ["total_miles","toll_cost","fuel_cost","labor_cost","fleet_cost"]:
            if col in out.columns:
                out.loc[divert_idx, col] = out.loc[divert_idx, col] * miles_factor

        out["total_trip_cost"] = out["fuel_cost"] + out["toll_cost"] + out["labor_cost"] + out["fleet_cost"] + out["overtime_cost"] + out["penalty_cost"]
        out["cost_per_mile"] = np.where(out["total_miles"]>0, out["total_trip_cost"]/out["total_miles"], np.nan)

    notes = {
        "upside": [
            "Reduces miles and operating costs by shortening lanes and improving proximity to demand.",
            "Can improve service reliability when distance is a primary driver of lateness."
        ],
        "downside": [
            "Adds fixed facility cost; requires sustained volume to break even.",
            "Introduces operational complexity (staffing, inventory positioning, new contracts)."
        ],
        "risk": [
            "Prototype uses a simplified diversion model; real site selection should use lane clustering + constraints."
        ]
    }
    return out, invest, notes

def simulate_rebalance(df_costed: pd.DataFrame, assumptions: dict):
    invest = float(assumptions.get("rebalance_monthly_program_cost", 15000.0))
    shift_share = float(assumptions.get("rebalance_shift_share", 0.20))
    miles_factor = float(assumptions.get("rebalance_miles_reduction_factor", 0.90))

    out = df_costed.copy()
    rng = np.random.default_rng(11)
    n_shift = int(round(len(out) * shift_share))
    if n_shift > 0:
        shift_idx = rng.choice(out.index.tolist(), size=n_shift, replace=False).tolist()
        for col in ["total_miles","toll_cost","fuel_cost","labor_cost","fleet_cost"]:
            if col in out.columns:
                out.loc[shift_idx, col] = out.loc[shift_idx, col] * miles_factor

        out["total_trip_cost"] = out["fuel_cost"] + out["toll_cost"] + out["labor_cost"] + out["fleet_cost"] + out["overtime_cost"] + out["penalty_cost"]
        out["cost_per_mile"] = np.where(out["total_miles"]>0, out["total_trip_cost"]/out["total_miles"], np.nan)

    notes = {
        "upside": [
            "Shifts volume away from stressed lanes/facilities to reduce volatility and late deliveries.",
            "Often cheaper and faster than adding a facility."
        ],
        "downside": [
            "May require changes in carrier assignments or facility workflows.",
            "Benefits depend on alternate capacity actually being available."
        ],
        "risk": [
            "Prototype applies miles reduction to a share of trips; real rebalancing needs facility capacity constraints."
        ]
    }
    return out, invest, notes

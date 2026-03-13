from dataclasses import dataclass, asdict

@dataclass
class Assumptions:
    mpg: float = 6.5
    diesel_price: float = 4.10
    driver_pay_per_mile: float = 0.70
    lease_cost_per_mile: float = 0.20
    overtime_per_late_trip: float = 75.0
    penalty_per_late_trip: float = 120.0

    recency_halflife_days: int = 30
    forecast_horizon_days: int = 7

    facility_monthly_fixed_cost: float = 85000.0
    facility_capture_radius_miles: float = 150.0
    facility_divert_share: float = 0.25
    facility_miles_reduction_factor: float = 0.85

    add_drivers_count: int = 8
    monthly_cost_per_driver: float = 8500.0
    late_reduction_pct: float = 0.18

    rebalance_monthly_program_cost: float = 15000.0
    rebalance_shift_share: float = 0.20
    rebalance_miles_reduction_factor: float = 0.90

def to_dict(a: Assumptions):
    return asdict(a)

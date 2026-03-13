import pandas as pd

def recommend_top_actions(lane_table: pd.DataFrame):
    if lane_table is None or lane_table.empty:
        return []
    recs = []
    for _, r in lane_table.head(5).iterrows():
        recs.append({
            "title": f"Investigate lane: {r['origin_city']} → {r['destination_city']}",
            "why_now": f"Weighted late%={r['weighted_late_pct']}%, avg cost/mi=${r['avg_cost_per_mile']}.",
            "good": [
                "Targeted action can reduce repeated service failures and cost volatility.",
                "Improves reliability for customers on this lane."
            ],
            "bad": [
                "Root cause may be upstream (facility congestion, missed departures, missorts), not just driver capacity."
            ],
            "risk": [
                "Lane ranking depends on correct mapping and timestamp quality."
            ]
        })
    return recs

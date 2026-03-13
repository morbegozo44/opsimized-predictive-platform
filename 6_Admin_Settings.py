import streamlit as st
from services.mapping_service import list_profiles, load_profile, save_profile

st.set_page_config(page_title="Admin / Settings — Opsimized", layout="wide")
st.title("Admin / Settings")

profiles = list_profiles()
if not profiles:
    st.warning("Create a Company Profile in Data Mapping first.")
    st.stop()

company = st.selectbox("Company Profile", profiles)
profile = load_profile(company)

a = dict(profile.assumptions)

st.subheader("Core assumptions")
c1, c2, c3 = st.columns(3)
with c1:
    a["mpg"] = st.number_input("MPG", 3.0, 12.0, float(a.get("mpg", 6.5)), 0.1)
    a["diesel_price"] = st.number_input("Diesel price ($/gal)", 1.0, 8.0, float(a.get("diesel_price", 4.10)), 0.05)
    a["recency_halflife_days"] = st.number_input("Recency half-life (days)", 3, 365, int(a.get("recency_halflife_days", 30)), 1)
with c2:
    a["driver_pay_per_mile"] = st.number_input("Driver pay ($/mile)", 0.30, 1.50, float(a.get("driver_pay_per_mile", 0.70)), 0.01)
    a["lease_cost_per_mile"] = st.number_input("Lease cost ($/mile)", 0.05, 1.00, float(a.get("lease_cost_per_mile", 0.20)), 0.01)
with c3:
    a["overtime_per_late_trip"] = st.number_input("Overtime per late trip ($)", 0.0, 1000.0, float(a.get("overtime_per_late_trip", 75.0)), 5.0)
    a["penalty_per_late_trip"] = st.number_input("Penalty per late trip ($)", 0.0, 2000.0, float(a.get("penalty_per_late_trip", 120.0)), 10.0)

st.markdown("---")
st.subheader("Scenario defaults")
a["add_drivers_count"] = st.number_input("Add drivers count", 1, 50, int(a.get("add_drivers_count", 8)), 1)
a["monthly_cost_per_driver"] = st.number_input("Monthly cost per driver", 3000.0, 15000.0, float(a.get("monthly_cost_per_driver", 8500.0)), 100.0)
a["late_reduction_pct"] = st.slider("Late reduction % (add drivers)", 0, 60, int(float(a.get("late_reduction_pct", 0.18))*100), 1) / 100.0

a["facility_monthly_fixed_cost"] = st.number_input("Facility fixed cost (monthly)", 10000.0, 500000.0, float(a.get("facility_monthly_fixed_cost", 85000.0)), 5000.0)
a["facility_divert_share"] = st.slider("Facility divert share %", 0, 80, int(float(a.get("facility_divert_share", 0.25))*100), 1) / 100.0
a["facility_miles_reduction_factor"] = st.slider("Facility miles reduction factor", 0.60, 0.98, float(a.get("facility_miles_reduction_factor", 0.85)), 0.01)

a["rebalance_monthly_program_cost"] = st.number_input("Rebalance program cost (monthly)", 0.0, 250000.0, float(a.get("rebalance_monthly_program_cost", 15000.0)), 1000.0)
a["rebalance_shift_share"] = st.slider("Rebalance shift share %", 0, 70, int(float(a.get("rebalance_shift_share", 0.20))*100), 1) / 100.0
a["rebalance_miles_reduction_factor"] = st.slider("Rebalance miles reduction factor", 0.70, 0.99, float(a.get("rebalance_miles_reduction_factor", 0.90)), 0.01)

if st.button("Save assumptions to profile"):
    profile.assumptions = a
    save_profile(profile)
    st.success("Saved.")

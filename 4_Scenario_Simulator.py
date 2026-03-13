import streamlit as st
import pandas as pd
from services.mapping_service import list_profiles, load_profile
from services.ingestion import load_upload, load_excel_sheet
from services.cost_engine import compute_costs
from services.scenario_engine import simulate_add_drivers, simulate_new_facility, simulate_rebalance

st.set_page_config(page_title="Scenario Simulator — Opsimized", layout="wide")
st.title("Scenario Simulator")

profiles = list_profiles()
if not profiles:
    st.warning("Create a Company Profile in Data Mapping first.")
    st.stop()

company = st.selectbox("Company Profile", profiles)
profile = load_profile(company)

uploaded = st.file_uploader("Upload dataset (Excel/CSV)", type=["xlsx","csv"])
df = None
xls = None
if uploaded is not None:
    df_csv, xls = load_upload(uploaded)
    if df_csv is not None:
        df = df_csv
if xls is not None:
    sheet = st.selectbox("Choose a sheet", xls.sheet_names)
    df = load_excel_sheet(xls, sheet)
if df is None:
    st.info("Upload a dataset to simulate scenarios.")
    st.stop()

mapping = profile.mapping
def get_col(std):
    c = mapping.get(std,"")
    return c if c in df.columns else None

std = pd.DataFrame()
std["origin_city"] = df[get_col("origin_city")] if get_col("origin_city") else ""
std["destination_city"] = df[get_col("destination_city")] if get_col("destination_city") else ""
std["arrival_status"] = df[get_col("arrival_status")] if get_col("arrival_status") else "Unknown"
std["total_miles"] = df[get_col("total_miles")] if get_col("total_miles") else 0
std["toll_cost"] = df[get_col("toll_cost")] if get_col("toll_cost") else 0
std["fuel_cost"] = df[get_col("fuel_cost")] if get_col("fuel_cost") else None
std["labor_cost"] = df[get_col("labor_cost")] if get_col("labor_cost") else None
std["fleet_cost"] = df[get_col("fleet_cost")] if get_col("fleet_cost") else None

for dfield, tfield, outfield in [
    ("actual_dispatch_date","actual_dispatch_time","actual_dispatch_dt"),
    ("scheduled_dispatch_date","scheduled_dispatch_time","scheduled_dispatch_dt"),
]:
    dc = get_col(dfield); tc = get_col(tfield)
    if dc and tc:
        std[outfield] = pd.to_datetime(df[dc].astype(str) + " " + df[tc].astype(str), errors="coerce")

base = compute_costs(std, profile.assumptions)
base_cost = float(base["total_trip_cost"].sum())

scenario = st.radio("Scenario type", ["Add Drivers", "New Facility", "Rebalance"], horizontal=True)
assump = dict(profile.assumptions)

if scenario == "Add Drivers":
    assump["add_drivers_count"] = st.slider("Drivers to add", 1, 50, int(assump.get("add_drivers_count", 8)), 1)
    assump["monthly_cost_per_driver"] = st.number_input("Monthly cost per driver", 3000.0, 15000.0, float(assump.get("monthly_cost_per_driver", 8500.0)), 100.0)
    assump["late_reduction_pct"] = st.slider("Late reduction (%)", 0, 60, int(float(assump.get("late_reduction_pct", 0.18))*100), 1) / 100.0
    scn, invest, notes = simulate_add_drivers(base, assump)
elif scenario == "New Facility":
    assump["facility_monthly_fixed_cost"] = st.number_input("Monthly facility fixed cost", 10000.0, 500000.0, float(assump.get("facility_monthly_fixed_cost", 85000.0)), 5000.0)
    assump["facility_divert_share"] = st.slider("Divert share (%)", 0, 80, int(float(assump.get("facility_divert_share", 0.25))*100), 1) / 100.0
    assump["facility_miles_reduction_factor"] = st.slider("Miles reduction factor", 0.60, 0.98, float(assump.get("facility_miles_reduction_factor", 0.85)), 0.01)
    scn, invest, notes = simulate_new_facility(base, assump)
else:
    assump["rebalance_monthly_program_cost"] = st.number_input("Monthly program cost", 0.0, 250000.0, float(assump.get("rebalance_monthly_program_cost", 15000.0)), 1000.0)
    assump["rebalance_shift_share"] = st.slider("Shift share (%)", 0, 70, int(float(assump.get("rebalance_shift_share", 0.20))*100), 1) / 100.0
    assump["rebalance_miles_reduction_factor"] = st.slider("Miles reduction factor", 0.70, 0.99, float(assump.get("rebalance_miles_reduction_factor", 0.90)), 0.01)
    scn, invest, notes = simulate_rebalance(base, assump)

scn_cost = float(scn["total_trip_cost"].sum())
savings = base_cost - scn_cost
roi = (savings/invest) if invest > 0 else None
payback = (invest/savings) if (invest > 0 and savings > 0) else None

c1,c2,c3,c4 = st.columns(4)
c1.metric("Baseline Cost", f"${base_cost:,.0f}")
c2.metric("Scenario Cost", f"${scn_cost:,.0f}", f"${(scn_cost-base_cost):,.0f}")
c3.metric("Monthly Savings", f"${savings:,.0f}")
c4.metric("Investment", f"${invest:,.0f}")

st.markdown("### ROI & Payback")
st.write("**ROI:** " + ("(set investment)" if roi is None else f"{roi:.2f}x per month"))
st.write("**Payback:** " + ("(needs positive savings)" if payback is None else f"{payback:.1f} months"))

st.markdown("---")
st.subheader("Scenario reasoning")
st.write("**Upside**\n- " + "\n- ".join(notes["upside"]))
st.write("**Downside**\n- " + "\n- ".join(notes["downside"]))
st.write("**Risk notes**\n- " + "\n- ".join(notes["risk"]))

st.markdown("---")
st.download_button("Download Scenario CSV", data=scn.to_csv(index=False).encode("utf-8"), file_name="scenario_output.csv", mime="text/csv")
st.dataframe(scn.head(200), use_container_width=True, height=420)

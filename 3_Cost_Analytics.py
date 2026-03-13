import streamlit as st
import pandas as pd
from services.mapping_service import list_profiles, load_profile
from services.ingestion import load_upload, load_excel_sheet
from services.cost_engine import compute_costs, lane_rollup

st.set_page_config(page_title="Cost & Service Analytics — Opsimized", layout="wide")
st.title("Cost & Service Analytics")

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
    st.info("Upload a dataset to analyze.")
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

costed = compute_costs(std, profile.assumptions)

total_cost = float(costed["total_trip_cost"].sum())
late_pct = float(costed["late_flag"].mean()*100) if len(costed) else 0
weighted_late = float((costed["late_flag"]*costed["recency_weight"]).sum()/max(1e-9, costed["recency_weight"].sum())*100) if len(costed) else 0
avg_cpm = float(costed["cost_per_mile"].mean())

c1,c2,c3,c4 = st.columns(4)
c1.metric("Total Cost", f"${total_cost:,.0f}")
c2.metric("Late %", f"{late_pct:.1f}%")
c3.metric("Weighted Late %", f"{weighted_late:.1f}%")
c4.metric("Avg Cost/Mile", f"${avg_cpm:.2f}")

st.markdown("---")
st.subheader("Lane rollup")
lanes = lane_rollup(costed)
st.dataframe(lanes.head(200), use_container_width=True, height=420)

st.markdown("---")
st.subheader("Trip-level table (first 200)")
st.dataframe(costed.head(200), use_container_width=True, height=420)

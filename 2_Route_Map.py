import streamlit as st
import pandas as pd
import pydeck as pdk
from services.mapping_service import list_profiles, load_profile
from services.ingestion import load_upload, load_excel_sheet
from services.cost_engine import compute_costs, lane_rollup
from services.recommendation_engine import recommend_top_actions
from services.geospatial_service import TERMINAL_COORDS

st.set_page_config(page_title="Route Map — Opsimized", layout="wide")
st.title("Route Map")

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
    st.info("Upload a dataset to view routes.")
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

# timestamps (optional) for recency weights
for dfield, tfield, outfield in [
    ("actual_dispatch_date","actual_dispatch_time","actual_dispatch_dt"),
    ("scheduled_dispatch_date","scheduled_dispatch_time","scheduled_dispatch_dt"),
]:
    dc = get_col(dfield); tc = get_col(tfield)
    if dc and tc:
        std[outfield] = pd.to_datetime(df[dc].astype(str) + " " + df[tc].astype(str), errors="coerce")

costed = compute_costs(std, profile.assumptions)
lanes = lane_rollup(costed)

st.subheader("Problem lanes (recency-weighted)")
st.dataframe(lanes.head(100), use_container_width=True, height=360)

st.subheader("Terminal map (demo terminals)")
terms = pd.DataFrame([{"name":k, "lat":v[0], "lon":v[1]} for k,v in TERMINAL_COORDS.items()])
layer = pdk.Layer("ScatterplotLayer", data=terms, get_position='[lon, lat]', get_radius=9000, pickable=True)
view = pdk.ViewState(latitude=42.5, longitude=-73.0, zoom=4)
st.pydeck_chart(pdk.Deck(layers=[layer], initial_view_state=view, tooltip={"text":"{name}"}), use_container_width=True)

st.markdown("---")
st.subheader("Top recommendations (explainable)")
recs = recommend_top_actions(lanes)
for r in recs:
    with st.expander(r["title"]):
        st.write("**Why now:**", r["why_now"])
        st.write("**Upside:**\n- " + "\n- ".join(r["good"]))
        st.write("**Downside:**\n- " + "\n- ".join(r["bad"]))
        st.write("**Risk notes:**\n- " + "\n- ".join(r["risk"]))

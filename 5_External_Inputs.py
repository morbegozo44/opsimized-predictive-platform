import streamlit as st
from services.mapping_service import list_profiles, load_profile
from services.diesel_api import get_diesel_price_fallback
from services.traffic_api import traffic_status
from services.weather_api import weather_status

st.set_page_config(page_title="External Inputs — Opsimized", layout="wide")
st.title("External Inputs")

profiles = list_profiles()
if not profiles:
    st.warning("Create a Company Profile in Data Mapping first.")
    st.stop()

company = st.selectbox("Company Profile", profiles)
profile = load_profile(company)

st.subheader("Diesel price")
default_price = float(profile.assumptions.get("diesel_price", 4.10))
price, source = get_diesel_price_fallback(default_price)
st.metric("Diesel price ($/gal)", f"{price:.2f}", help=source)
st.info("Set DIESEL_API_URL and DIESEL_API_KEY (Streamlit secrets) to enable live prices.")

st.markdown("---")
st.subheader("Traffic")
st.json(traffic_status())

st.markdown("---")
st.subheader("Weather")
st.json(weather_status())

import streamlit as st
import pandas as pd
from models.standardized_schema import STANDARD_FIELDS
from services.ingestion import load_upload, load_excel_sheet
from services.mapping_service import list_profiles, load_profile, save_profile
from utils.validation import validate_mapping

st.set_page_config(page_title="Data Mapping — Opsimized", layout="wide")
st.title("Data Mapping")

profiles = ["(new)"] + list_profiles()
sel = st.selectbox("Company Profile", profiles)

if sel == "(new)":
    company_name = st.text_input("New company profile name", value="DemoCompany")
    profile = load_profile(company_name)
else:
    company_name = sel
    profile = load_profile(company_name)

uploaded = st.file_uploader("Upload Excel (.xlsx) or CSV (.csv)", type=["xlsx","csv"])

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
    st.info("Upload a file to start mapping.")
    st.stop()

st.subheader("Preview")
st.dataframe(df.head(25), use_container_width=True)

st.subheader("Map your columns to standardized meanings")
cols = [""] + list(df.columns)

mapping = dict(profile.mapping) if profile.mapping else {}
var_defs = dict(profile.variable_definitions) if profile.variable_definitions else {}

left, right = st.columns([1,1])

with left:
    for field in STANDARD_FIELDS:
        current = mapping.get(field, "")
        idx = cols.index(current) if current in cols else 0
        mapping[field] = st.selectbox(field, cols, index=idx, key=f"map_{field}")

with right:
    for field in STANDARD_FIELDS:
        var_defs[field] = st.text_input(f"Define '{field}' (optional)", value=var_defs.get(field,""), key=f"def_{field}")

errors = validate_mapping(df, mapping)
if errors:
    st.error("Mapping issues:\n- " + "\n- ".join(errors))
else:
    st.success("Mapping looks valid.")

if st.button("Save Company Profile"):
    profile.name = company_name
    profile.mapping = mapping
    profile.variable_definitions = var_defs
    save_profile(profile)
    st.success(f"Saved profile: {company_name}")

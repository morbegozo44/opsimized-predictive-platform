import pandas as pd
from utils.cleaning import normalize_colnames

def load_upload(uploaded_file):
    if uploaded_file is None:
        return None, None
    name = uploaded_file.name.lower()
    if name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
        return normalize_colnames(df), None
    xls = pd.ExcelFile(uploaded_file)
    return None, xls

def load_excel_sheet(xls: pd.ExcelFile, sheet_name: str) -> pd.DataFrame:
    df = pd.read_excel(xls, sheet_name=sheet_name)
    return normalize_colnames(df)

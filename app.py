import streamlit as st

st.set_page_config(page_title="Opsimized — Logistics Decision Platform", layout="wide")

st.title("Opsimized — Route-Intelligent Logistics Decision Platform")
st.caption("Upload → Map fields → Analyze current state → Simulate scenarios → Compare financial impact.")

st.markdown(
    '''
### What this prototype supports
- **Flexible data mapping**: works with arbitrary Excel/CSV formats by letting you map fields to a standardized schema.
- **Editable assumptions**: diesel, MPG, driver pay, lease, tolls, penalties—editable inside the app.
- **Recency-aware intelligence**: metrics can weight newer rows more heavily than older rows.
- **Scenario comparison**: add drivers, new facility, rebalance lanes with baseline vs scenario financial impact.

Use the Pages menu to navigate. Start with **Data Mapping**.
'''
)

# Opsimized — Logistics Decision Platform (Streamlit)

Built to match the attached AI Build Brief:
- Upload Excel/CSV
- Map columns to a standardized schema per company profile
- Recency-weighted analytics
- Route map + problem lanes
- Scenario simulator with baseline vs scenario financial impact + written tradeoffs
- External inputs (diesel/traffic/weather) via modular service interfaces
- Admin/settings for assumptions and profiles
- Basic tests

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy to Streamlit Community Cloud
1. Push this repo to GitHub (public).
2. Streamlit Community Cloud → New app → select repo → main → `app.py`.

## Notes
- Company profiles (mappings + assumptions) are stored at `data/company_profiles/`.
- External APIs are optional; the app falls back to assumptions with warnings.

import os
import requests

def get_diesel_price_fallback(default_price: float):
    url = os.getenv("DIESEL_API_URL", "").strip()
    key = os.getenv("DIESEL_API_KEY", "").strip()
    if not url:
        return default_price, "No API configured — using default assumption."
    try:
        headers = {"Authorization": f"Bearer {key}"} if key else {}
        r = requests.get(url, headers=headers, timeout=10)
        r.raise_for_status()
        obj = r.json()
        return float(obj.get("diesel_price")), "Live API"
    except Exception as e:
        return default_price, f"API error — using default assumption. ({e})"

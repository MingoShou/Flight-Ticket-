import streamlit as st
import requests
import pandas as pd
from datetime import date, timedelta

st.set_page_config(page_title="斯洛維尼亞機票雷達 (Duffel 版)", page_icon="✈️", layout="centered")
st.title("✈️ 斯洛維尼亞機票雷達 (Duffel API)")

# 讀取 Streamlit Secrets 中的金鑰
DUFFEL_TOKEN = st.secrets.get("DUFFEL_TOKEN", "")

EU_AIRPORTS = {
    "LJU", "ZAG", "TRS", "VCE", "TSF", "BCN", "MAD", "PAR", "CDG", "ORY", "BVA",
    "BRU", "CRL", "LUX", "AMS", "EIN", "RTM", "ROM", "FCO", "CIA", "OPO", "LIS", "BER",
}
EXCLUDED_CITIES = {"LJU", "VCE", "BCN", "MAD", "TRS", "ZAG"}

def search_duffel_flights(origin: str, destination: str, departure_date: str):
    """直接透過 REST API 呼叫 Duffel 查詢單程航班"""
    url = "https://api.duffel.com/air/offer_requests"
    headers = {
        "Authorization": f"Bearer {DUFFEL_TOKEN}",
        "Duffel-Version": "v2",
        "Accept": "application/json",
        "Content-Type": "application/json",
    }
    payload = {
        "data": {
            "slices": [
                {
                    "origin": origin,
                    "destination": destination,
                    "departure_date": departure_date,
                }
            ],
            "passengers": [{"type": "adult"}],
            "cabin_class": "economy",
        }
    }

    res = requests.post(url, headers=headers, json=payload, timeout=20)
    if res.status_code != 201:
        st.error(f"查詢失敗 ({origin}→{destination} {departure_date})：{res.status_code} {res.text}")
        return []

    offers = res.json().get("data", {}).get("offers", [])
    rows = []
    for offer in offers:
        price = float(offer.get("total_amount", 0))
        currency = offer.get("total_currency", "EUR")
        airline = offer.get("owner", {}).get("name", "Unknown")
        eu_mark = " ✅" if destination in EU_AIRPORTS else ""

        rows.append({
            "日期": departure_date,
            "航空": airline,
            "路線": f"{origin} → {destination}",
            "價格": price,
            "幣別": currency,
            "標籤": "🔥 <€30" if price < 30 else ("⭐ <€50" if price < 50 else ("✅ <€100" if price < 100 else "")),
            "其他城市 (✅=歐盟)": f"{destination}{eu_mark}" if destination not in EXCLUDED_CITIES else ("✅" if destination in EU_AIRPORTS else ""),
        })
    return rows

# --- Streamlit 操作介面 ---
if not DUFFEL_TOKEN:
    st.warning("尚未設定 `DUFFEL_TOKEN`，請至 Streamlit Settings → Secrets 新增你的 Duffel API 金鑰。")

with st.expander("🔍 設定查詢條件", expanded=True):
    origins = st.multiselect("出發機場", ["LJU", "ZAG", "TRS", "VCE"], default=["LJU"])
    destinations = st.multiselect("目的機場（Duffel 需指定機場代碼）", ["BCN", "MAD", "CDG", "AMS", "LHR", "LGW", "FCO"], default=["BCN"])
    start_dt = st.date_input("起始日期", value=date(2027, 1, 13))
    days = st.slider("往後查詢幾天（API 請求次數 = 機場數 × 天數）", 1, 5, 2)
    sort_by = st.radio("排序方式", ["依價格由低到高", "依日期排序（同日最便宜優先）"], horizontal=True)

if st.button("🚀 透過 Duffel 查詢", use_container_width=True):
    if not DUFFEL_TOKEN:
        st.stop()

    all_rows = []
    with st.spinner("正在向 Duffel API 查詢航班中..."):
        for i in range(days):
            d_str = (start_dt + timedelta(days=i)).strftime("%Y-%m-%d")
            for orig in origins:
                for dest in destinations:
                    all_rows.extend(search_duffel_flights(orig, dest, d_str))

    if not all_rows:
        st.warning("找不到符合條件的航班。")
    else:
        df = pd.DataFrame(all_rows)
        if "價格" in sort_by:
            df = df.sort_values(by=["價格", "日期"])
        else:
            df = df.sort_values(by=["日期", "價格"])
        st.success(f"共抓到 {len(df)} 筆報價！")
        st.dataframe(df, use_container_width=True, hide_index=True)

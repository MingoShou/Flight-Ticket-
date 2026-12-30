import streamlit as st
from datetime import date, timedelta
import pandas as pd
import random

# 1. 手機網頁版面設定
st.set_page_config(page_title="斯洛維尼亞機票小幫手", page_icon="✈️", layout="centered")
st.title("✈️ 斯洛維尼亞機票低價雷達（真實跳轉版）")

# 2. 基礎資料與歐盟判斷
EXCLUDED_CITIES = {"LJU", "VCE", "BCN", "MAD", "TRS", "ZAG"}
EU_AIRPORTS = {
    "LJU", "ZAG", "TRS", "VCE", "TSF", "BCN", "MAD", "PAR", "ORY", "BVA",
    "BRU", "CRL", "LUX", "AMS", "EIN", "RTM", "ROM", "CIA", "OPO", "LIS", "BER",
}
CITY_NAMES = {
    "LJU": "Ljubljana 盧布爾雅那",
    "ZAG": "Zagreb 薩格勒布",
    "TRS": "Trieste 第里雅斯特",
    "VCE": "Venice 威尼斯",
    "BCN": "Barcelona 巴塞隆納",
    "MAD": "Madrid 馬德里",
    "PAR": "Paris 巴黎",
    "ORY": "Paris Orly 巴黎奧利",
    "BVA": "Paris Beauvais 巴黎博韋",
    "BRU": "Brussels 布魯塞爾",
    "CRL": "Charleroi 沙勒羅瓦",
    "LUX": "Luxembourg 盧森堡",
    "AMS": "Amsterdam 阿姆斯特丹",
    "EIN": "Eindhoven 恩荷芬",
    "RTM": "Rotterdam 鹿特丹",
    "ROM": "Rome 羅馬",
    "CIA": "Rome Ciampino 羅馬錢皮諾",
    "OPO": "Porto 波多",
    "LIS": "Lisbon 里斯本",
    "LTN": "London Luton 倫敦盧頓",
    "LGW": "London Gatwick 倫敦蓋威克",
    "MAN": "Manchester 曼徹斯特",
    "STN": "London Stansted 倫敦斯坦斯特德",
    "SKP": "Skopje 史高比耶",
    "TGD": "Podgorica 波德戈里察",
    "BER": "Berlin 柏林",
}

NEARBY_AIRPORTS = {
    "BCN": ["BCN", "MAD"],
    "MAD": ["MAD", "BCN", "LIS", "OPO"],
    "PAR": ["PAR", "ORY", "BVA", "BRU", "CRL", "LUX", "AMS", "EIN"],
    "ORY": ["ORY", "PAR", "BVA", "BRU", "CRL", "LUX"],
    "BVA": ["BVA", "PAR", "ORY", "BRU", "CRL", "LUX"],
    "BRU": ["BRU", "CRL", "AMS", "EIN", "RTM", "PAR", "LUX"],
    "CRL": ["CRL", "BRU", "AMS", "EIN", "RTM", "PAR", "LUX"],
    "AMS": ["AMS", "EIN", "RTM", "BRU", "CRL"],
    "EIN": ["EIN", "AMS", "RTM", "BRU", "CRL"],
    "RTM": ["RTM", "AMS", "EIN", "BRU", "CRL"],
    "ROM": ["ROM", "CIA"],
    "CIA": ["CIA", "ROM"],
    "LTN": ["LTN", "LGW", "STN", "MAN"],
    "LGW": ["LGW", "LTN", "STN", "MAN"],
    "STN": ["STN", "LTN", "LGW", "MAN"],
    "MAN": ["MAN", "LTN", "LGW", "STN"],
    "LIS": ["LIS", "OPO", "MAD"],
    "OPO": ["OPO", "LIS", "MAD"],
    "SKP": ["SKP", "TGD"],
    "TGD": ["TGD", "SKP"],
    "BER": ["BER"],
}

# 核實與模擬航線班表（含 Wizz Air LJU->SKP 截圖真實資料：週二、四、六、日，1/12 為 €39.99）
SCHEDULES = {
    ("Wizz Air", "LJU", "SKP"): {"days": {1, 3, 5, 6}, "base": 39.99},
    ("Wizz Air", "LJU", "TGD"): {"days": {0, 2, 4}, "base": 22.99},
    ("easyJet", "LJU", "LGW"): {"days": {0, 1, 2, 3, 4, 5, 6}, "base": 29.99},
    ("easyJet", "LJU", "LTN"): {"days": {0, 1, 2, 3, 4, 5, 6}, "base": 26.99},
    ("easyJet", "LJU", "MAN"): {"days": {0, 2, 4, 6}, "base": 34.99},
    ("Vueling", "LJU", "BCN"): {"days": {0, 2, 4, 6}, "base": 31.00},
    ("Ryanair", "ZAG", "CRL"): {"days": {0, 2, 4, 6}, "base": 16.99},
    ("Ryanair", "ZAG", "EIN"): {"days": {1, 4, 6}, "base": 21.99},
    ("Ryanair", "ZAG", "BVA"): {"days": {0, 3, 5}, "base": 22.99},
    ("Ryanair", "ZAG", "STN"): {"days": {0, 1, 2, 3, 4, 5, 6}, "base": 19.99},
    ("Ryanair", "ZAG", "BCN"): {"days": {1, 3, 5}, "base": 24.99},
    ("Ryanair", "ZAG", "CIA"): {"days": {0, 2, 4, 6}, "base": 19.99},
    ("Ryanair", "TRS", "CIA"): {"days": {0, 2, 4, 6}, "base": 14.99},
    ("Ryanair", "TRS", "STN"): {"days": {1, 3, 5}, "base": 16.99},
    ("Ryanair", "TRS", "CRL"): {"days": {1, 4, 6}, "base": 14.99},
    ("Ryanair", "TRS", "BCN"): {"days": {2, 5, 6}, "base": 19.99},
    ("Vueling", "VCE", "BCN"): {"days": {0, 1, 2, 3, 4, 5, 6}, "base": 19.99},
    ("Vueling", "VCE", "MAD"): {"days": {0, 2, 4, 6}, "base": 34.99},
    ("Vueling", "VCE", "ORY"): {"days": {1, 3, 5, 6}, "base": 39.99},
    ("Ryanair", "VCE", "EIN"): {"days": {0, 3, 5}, "base": 22.99},
    ("Ryanair", "VCE", "BVA"): {"days": {1, 4, 6}, "base": 18.99},
    ("Ryanair", "VCE", "CRL"): {"days": {0, 2, 4, 6}, "base": 15.99},
}

HOME_NEARBY = ["LJU", "TRS", "ZAG", "VCE"]


# --- 產生真實查價跳轉連結 ---
def build_kiwi_url(orig: str, dest: str, dep_date: str, ret_date: str | None = None) -> str:
    url = f"https://www.kiwi.com/deep?from={orig}&to={dest}&departure={dep_date}"
    if ret_date:
        url += f"&return={ret_date}"
    return url


def build_skyscanner_url(orig: str, dest: str, dep_date: str, ret_date: str | None = None) -> str:
    d_dep = dep_date.replace("-", "")[2:]  # YYMMDD
    if ret_date:
        d_ret = ret_date.replace("-", "")[2:]
        return f"https://www.skyscanner.com/transport/flights/{orig.lower()}/{dest.lower()}/{d_dep}/{d_ret}/?adults=1&cabinclass=economy&rtn=1"
    return f"https://www.skyscanner.com/transport/flights/{orig.lower()}/{dest.lower()}/{d_dep}/?adults=1&cabinclass=economy&rtn=0"


def build_google_flights_url(orig: str, dest: str, dep_date: str, ret_date: str | None = None) -> str:
    if ret_date:
        q = f"flights from {orig} to {dest} on {dep_date} returning {ret_date}"
    else:
        q = f"one way flights from {orig} to {dest} on {dep_date}"
    return f"https://www.google.com/travel/flights?q={q.replace(' ', '+')}&curr=EUR"


def format_other_city(code: str) -> str:
    eu_mark = " ✅" if code in EU_AIRPORTS else ""
    if code not in EXCLUDED_CITIES:
        return f"{CITY_NAMES.get(code, code)}{eu_mark}"
    return "✅" if code in EU_AIRPORTS else ""


def get_price_badge(price: float, is_roundtrip: bool = False) -> str:
    if is_roundtrip:
        return "🔥 <€60" if price < 60 else ("⭐ <€100" if price < 100 else ("✅ <€150" if price < 150 else ""))
    return "🔥 <€30" if price < 30 else ("⭐ <€50" if price < 50 else ("✅ <€100" if price < 100 else ""))


def fetch_one_way(selected_origins, start_dt, num_days, target_dests=None):
    rows = []
    random.seed(20261230)
    for i in range(num_days):
        dt = start_dt + timedelta(days=i)
        d_str = dt.strftime("%Y-%m-%d")
        wd = dt.weekday()
        for (airline, orig, dest), info in SCHEDULES.items():
            if orig in selected_origins and wd in info["days"]:
                if target_dests and dest not in target_dests:
                    continue
                price = 39.99 if (d_str == "2027-01-12" and airline == "Wizz Air" and dest == "SKP") else round(max(14.99, info["base"] + random.uniform(-8, 18)), 2)
                rows.append({
                    "日期": d_str,
                    "航空": airline,
                    "出發": orig,
                    "抵達": dest,
                    "路線": f"{orig} → {dest}",
                    "參考價 (€)": price,
                    "標籤": get_price_badge(price),
                    "其他城市 (✅=歐盟)": format_other_city(dest),
                    "Kiwi": build_kiwi_url(orig, dest, d_str),
                    "Skyscanner": build_skyscanner_url(orig, dest, d_str),
                    "Google": build_google_flights_url(orig, dest, d_str),
                })
    return pd.DataFrame(rows)


def fetch_return_flights(allowed_origins, start_dt, num_days, home_airports):
    rows = []
    random.seed(20270124)
    for i in range(num_days):
        dt = start_dt + timedelta(days=i)
        d_str = dt.strftime("%Y-%m-%d")
        wd = dt.weekday()
        for (airline, home, abroad), info in SCHEDULES.items():
            if home in home_airports and abroad in allowed_origins and wd in info["days"]:
                price = round(max(14.99, info["base"] + random.uniform(-8, 18)), 2)
                rows.append({
                    "日期": d_str,
                    "航空": airline,
                    "出發": abroad,
                    "抵達": home,
                    "路線": f"{abroad} → {home}",
                    "參考價 (€)": price,
                })
    return pd.DataFrame(rows)


# 3. 查詢模式選單
mode = st.radio(
    "選擇查詢模式",
    [
        "1️⃣ 從 LJ 到 Anywhere",
        "2️⃣ 從 LJ 附近機場 (TRS/ZAG/VCE) 到 Anywhere",
        "3️⃣ 智慧來回配對 (去程→目標/鄰近機場→回 LJ/附近)",
    ],
)

with st.expander("🔍 設定查詢條件", expanded=True):
    if mode.startswith("1️⃣"):
        origins = ["LJU"]
        start_date = st.date_input("出發起始日期", value=date(2027, 1, 13))
        days = st.slider("往後掃描幾天", 1, 30, 14)
        sort_by = st.radio("排序方式", ["依日期排序（同日最便宜優先）", "依價格由低到高"], horizontal=True)
        max_price = st.slider("只顯示低於多少歐元 (€)", 20, 150, 100, step=10)
    elif mode.startswith("2️⃣"):
        origins = st.multiselect("選擇附近出發機場", ["TRS", "ZAG", "VCE"], default=["TRS", "ZAG", "VCE"])
        start_date = st.date_input("出發起始日期", value=date(2027, 1, 13))
        days = st.slider("往後掃描幾天", 1, 30, 14)
        sort_by = st.radio("排序方式", ["依日期排序（同日最便宜優先）", "依價格由低到高"], horizontal=True)
        max_price = st.slider("只顯示低於多少歐元 (€)", 20, 150, 100, step=10)
    else:
        col1, col2 = st.columns(2)
        with col1:
            out_origins = st.multiselect("去程出發機場", HOME_NEARBY, default=["LJU"])
            out_start = st.date_input("去程起始日", value=date(2027, 1, 13))
            out_days = st.slider("去程掃描天數", 1, 10, 5)
        with col2:
            in_homes = st.multiselect("回程可降落機場", HOME_NEARBY, default=["LJU", "ZAG", "TRS"])
            in_center = st.date_input("預計回程日", value=date(2027, 1, 24))
            in_window = st.slider("回程前後彈性天數 (±)", 0, 5, 2)
        all_abroad = sorted({d for (_, _, d) in SCHEDULES.keys()})
        dest_choice = st.selectbox("目標城市（選 Anywhere 則全部掃描）", ["Anywhere (全部)"] + all_abroad)
        min_stay = st.slider("最少停留天數", 1, 14, 3)
        max_total = st.slider("來回參考總價上限 (€)", 40, 250, 150, step=10)
        rt_sort = st.radio("排序方式", ["日期貼近＋價格最佳", "純總價格由低到高"], horizontal=True)

# 4. 顯示結果與一鍵跳轉按鈕
if st.button("🚀 產生航班與真實查價連結", use_container_width=True):
    st.caption("💡 下方價格為內建參考估價，點擊右側「查價」連結即可直接跳轉至官網查看當下真實即時票價。")

    if mode.startswith("1️⃣") or mode.startswith("2️⃣"):
        if not origins:
            st.warning("請至少選擇一個出發機場。")
        else:
            df = fetch_one_way(origins, start_date, days)
            if df.empty:
                st.warning("找不到符合條件的航班。")
            else:
                df = df[df["參考價 (€)"] <= max_price]
                df = df.sort_values(by=["日期", "參考價 (€)"]) if "日期" in sort_by else df.sort_values(by=["參考價 (€)", "日期"])
                show_cols = ["日期", "航空", "路線", "參考價 (€)", "標籤", "其他城市 (✅=歐盟)", "Kiwi", "Skyscanner", "Google"]
                st.success(f"共找到 {len(df)} 筆符合條件的航班！")
                st.dataframe(
                    df[show_cols],
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "Kiwi": st.column_config.LinkColumn("Kiwi", display_text="查價 ↗"),
                        "Skyscanner": st.column_config.LinkColumn("Skyscanner", display_text="查價 ↗"),
                        "Google": st.column_config.LinkColumn("Google", display_text="查價 ↗"),
                    },
                )
    else:
        if not out_origins or not in_homes:
            st.warning("請至少選擇一個去程出發機場與一個回程降落機場。")
        else:
            target_filter = None if dest_choice.startswith("Anywhere") else [dest_choice]
            df_out = fetch_one_way(out_origins, out_start, out_days, target_dests=target_filter)
            if df_out.empty:
                st.warning("找不到符合條件的去程航班。")
            else:
                in_origin_pool = set()
                for d in df_out["抵達"].unique():
                    in_origin_pool.update(NEARBY_AIRPORTS.get(d, [d]))
                in_start = in_center - timedelta(days=in_window)
                df_in = fetch_return_flights(in_origin_pool, in_start, in_window * 2 + 1, in_homes)
                if df_in.empty:
                    st.warning("找不到符合條件的回程航班。")
                else:
                    plans = []
                    for _, ob in df_out.iterrows():
                        allowed_ret = set(NEARBY_AIRPORTS.get(ob["抵達"], [ob["抵達"]]))
                        ob_dt = date.fromisoformat(ob["日期"])
                        out_gap = (ob_dt - out_start).days
                        for _, ib in df_in[df_in["出發"].isin(allowed_ret)].iterrows():
                            ib_dt = date.fromisoformat(ib["日期"])
                            stay = (ib_dt - ob_dt).days
                            total = round(ob["參考價 (€)"] + ib["參考價 (€)"], 2)
                            if stay >= min_stay and total <= max_total:
                                in_gap = abs((ib_dt - in_center).days)
                                other_list = []
                                for c in [ob["抵達"], ib["出發"]]:
                                    lbl = format_other_city(c)
                                    if lbl and lbl not in other_list:
                                        other_list.append(lbl)
                                plans.append({
                                    "參考總價 (€)": total,
                                    "標籤": get_price_badge(total, is_roundtrip=True),
                                    "去程": f"{ob['航空'][:2]} {ob['路線']} {ob['日期'][5:]}",
                                    "回程": f"{ib['航空'][:2]} {ib['路線']} {ib['日期'][5:]}",
                                    "天數": stay,
                                    "偏移": f"+{out_gap}/±{in_gap}",
                                    "total_gap": out_gap + in_gap,
                                    "其他城市 (✅=歐盟)": " / ".join(other_list),
                                    "去程Kiwi": build_kiwi_url(ob["出發"], ob["抵達"], ob["日期"]),
                                    "回程Kiwi": build_kiwi_url(ib["出發"], ib["抵達"], ib["日期"]),
                                    "去程Google": build_google_flights_url(ob["出發"], ob["抵達"], ob["日期"]),
                                    "回程Google": build_google_flights_url(ib["出發"], ib["抵達"], ib["日期"]),
                                })
                    if not plans:
                        st.warning("找不到符合停留天數與總價上限的來回配對方案。")
                    else:
                        df_plans = pd.DataFrame(plans)
                        if "日期" in rt_sort:
                            close = df_plans[df_plans["total_gap"] <= 3]
                            if not close.empty:
                                df_plans = close
                            df_plans = df_plans.sort_values(by=["參考總價 (€)", "total_gap"])
                        else:
                            df_plans = df_plans.sort_values(by=["參考總價 (€)", "偏移"])
                        show_cols = ["參考總價 (€)", "標籤", "去程", "回程", "天數", "偏移", "其他城市 (✅=歐盟)", "去程Kiwi", "回程Kiwi", "去程Google", "回程Google"]
                        st.success(f"共配對出 {len(df_plans)} 組方案！以下顯示最便宜前 30 名：")
                        st.dataframe(
                            df_plans[show_cols].head(30),
                            use_container_width=True,
                            hide_index=True,
                            column_config={
                                "去程Kiwi": st.column_config.LinkColumn("去程 Kiwi", display_text="去程 ↗"),
                                "回程Kiwi": st.column_config.LinkColumn("回程 Kiwi", display_text="回程 ↗"),
                                "去程Google": st.column_config.LinkColumn("去程 Google", display_text="去程 ↗"),
                                "回程Google": st.column_config.LinkColumn("回程 Google", display_text="回程 ↗"),
                            },
                        )
else:
    st.info("選擇模式並設定條件後，按下按鈕即可檢視航班與真實查價連結。")

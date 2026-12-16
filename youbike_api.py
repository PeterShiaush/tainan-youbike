# ==========================================
# 🌐 抓取與處理 YouBike API 資料
# ==========================================
import requests
import streamlit as st
from utils import calc_distance

# YouBike 2.0 全臺官方即時場站資料 API（涵蓋臺南市等全臺服務區）
YOUBIKE_API_URL = "https://apis.youbike.com.tw/json/station-yb2.json"


# 快取機制 60 秒
@st.cache_data(ttl=60)
def fetch_all_youbike():
    """發送 HTTP GET 請求取得全臺 YouBike 2.0 即時場站資料 JSON"""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    try:
        res = requests.get(YOUBIKE_API_URL, headers=headers, timeout=20)
        res.raise_for_status()
        return res.json()
    except requests.RequestException as e:
        st.error(f"無法存取 YouBike API 資料：{e}")
        return []


def get_nearby_stations(center_lat, center_lng, radius):
    """篩選並依距離排序搜尋半徑內的 YouBike 場站"""
    raw_data = fetch_all_youbike()
    stations = []
    for s in raw_data:
        # 檢查場站是否營運中（全臺 API 使用 status，舊格式使用 act）
        if str(s.get("status", s.get("act", "1"))) != "1":
            continue
        try:
            lat = float(s.get("lat"))
            lng = float(s.get("lng"))
        except (TypeError, ValueError):
            continue

        dist = calc_distance(center_lat, center_lng, lat, lng)
        if dist <= radius:
            station = dict(s)
            station["distance_m"] = round(dist)
            # 相容 map_utils.py 的 sna 欄位（全臺 API 的中文站名為 name_tw）
            station["sna"] = station.get("name_tw") or station.get("sna", "未命名站點")
            stations.append(station)

    stations.sort(key=lambda x: x["distance_m"])
    return stations

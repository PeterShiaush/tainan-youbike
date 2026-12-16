# 載入 Streamlit 網頁應用程式框架
import streamlit as st
from streamlit_folium import st_folium
from streamlit_js_eval import get_geolocation

# 載入自訂模組與設定檔
from config import (
    DEFAULT_STUDENT_CLASS,
    DEFAULT_STUDENT_ID,
    DEFAULT_STUDENT_NAME,
    DEFAULT_STUDENT_INTERESTS,
    DEFAULT_STUDENT_SKILLS,
    PRESETS,
)
from youbike_api import get_nearby_stations
from map_utils import create_youbike_map
from utils import generate_qr_code

# 設定 Streamlit 網頁標題與寬螢幕版面佈局
st.set_page_config(page_title="周邊 YouBike 2.0 即時地圖", layout="wide")
st.title("🚲 周邊 YouBike 2.0 即時車位地圖")

# ==========================================
# 👤 學生個人資訊設定 (側邊欄)
# ==========================================
st.sidebar.header("📋 學生個人資訊")
student_class = st.sidebar.text_input(
    "班級", value=DEFAULT_STUDENT_CLASS, help="請輸入您的班級"
)
student_id = st.sidebar.text_input(
    "學號", value=DEFAULT_STUDENT_ID, help="請輸入您的學號"
)
student_name = st.sidebar.text_input(
    "姓名", value=DEFAULT_STUDENT_NAME, help="請輸入您的姓名"
)
student_interests = st.sidebar.text_input(
    "興趣", value=DEFAULT_STUDENT_INTERESTS, help="請輸入您的興趣"
)
student_skills = st.sidebar.text_input(
    "專長", value=DEFAULT_STUDENT_SKILLS, help="請輸入您的專長"
)

# 顯示個人名片
st.info(
    f"🎓 **專案作者：** {student_class}｜{student_id}｜{student_name}  \n📌 **興趣：** {student_interests} ｜ 💡 **專長：** {student_skills}"
)
st.divider()

# ==========================================
# 📍 地標資料與定位方式設定
# ==========================================
mode = st.sidebar.radio(
    "選擇定位方式",
    ["指定地標（電腦教室推薦）", "瀏覽器自動定位（手機 GPS）", "手動輸入座標"],
)

center_lat, center_lng = PRESETS["臺南市私立德光高級中學"]
location_label = "臺南市私立德光高級中學"

if mode == "指定地標（電腦教室推薦）":
    place = st.sidebar.selectbox("選擇中心地標", list(PRESETS.keys()))
    center_lat, center_lng = PRESETS[place]
    location_label = place
elif mode == "瀏覽器自動定位（手機 GPS）":
    loc = get_geolocation()
    if loc and "coords" in loc:
        center_lat = loc["coords"]["latitude"]
        center_lng = loc["coords"]["longitude"]
        acc = round(loc["coords"].get("accuracy", 0))
        location_label = f"目前定位（誤差約 {acc}m）"
        st.sidebar.success(f"座標：{center_lat:.5f}, {center_lng:.5f}")
    else:
        st.sidebar.warning("未取得定位（桌機無 GPS 或權限未開），暫以德光中學顯示")
else:
    center_lat = st.sidebar.number_input(
        "緯度 (Latitude)", value=22.9797, format="%.5f"
    )
    center_lng = st.sidebar.number_input(
        "經度 (Longitude)", value=120.2220, format="%.5f"
    )
    location_label = "自訂座標"

# 搜尋半徑設定與重新整理按鈕
radius = st.sidebar.slider("搜尋半徑（公尺）", 200, 2000, 1000, 100)
if st.sidebar.button("🔄 立即重新整理車況"):
    st.cache_data.clear()
    st.rerun()

# 取得經篩選與排序後的場站資料
stations = get_nearby_stations(center_lat, center_lng, radius)
st.sidebar.metric(f"半徑 {radius}m 內站點數", len(stations))

# 建立地圖並於 Streamlit 網頁呈現
m = create_youbike_map(center_lat, center_lng, location_label, radius, stations)
st_folium(m, width="100%", height=550, returned_objects=[])

# ==========================================
# 📱 產出手機掃描用 QR Code (側邊欄)
# ==========================================
st.sidebar.divider()
st.sidebar.subheader("📱 手機掃描開啟")

# 嘗試自動偵測目前網頁網址（部署到 Streamlit Cloud 時會自動帶入）
default_url = ""
try:
    host = st.context.headers.get("host", "")
    if host and not host.startswith(("localhost", "127.0.0.1")):
        default_url = f"https://{host}"
except Exception:
    pass

app_url = st.sidebar.text_input(
    "專案網址",
    value=default_url,
    placeholder="請貼上部署後的網址（例如 https://xxx.streamlit.app）",
)

if app_url.strip():
    qr_bytes = generate_qr_code(app_url.strip())
    st.sidebar.image(qr_bytes, caption="手機掃描開啟即時地圖", width=200)
    st.sidebar.download_button(
        label="⬇️ 下載 QR Code 圖檔",
        data=qr_bytes,
        file_name="youbike_map_qrcode.png",
        mime="image/png",
    )
else:
    st.sidebar.caption(
        "💡 本機開發時請貼上雲端部署網址，或改填電腦的區網 IP（如 http://192.168.x.x:8501）即可產生。"
    )

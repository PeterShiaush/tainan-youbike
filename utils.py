# ==========================================
# 📐 工具函數：距離計算與 QR Code 產出
# ==========================================
import io
import math
import qrcode


def calc_distance(lat1, lon1, lat2, lon2):
    """
    輸入：起點緯度(lat1), 起點經度(lon1), 終點緯度(lat2), 終點經度(lon2)
    輸出：兩點在地表上的最短距離（單位：公尺）
    """
    # 步驟 1：設定地球半徑（單位：公尺）
    R = 6371000

    # 步驟 2：度數轉弧度
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)

    # 步驟 3：套用 Haversine 公式
    a = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    )

    # 步驟 4：反推圓心角 theta
    theta = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    # 步驟 5：計算弧長
    distance = R * theta
    return distance


def generate_qr_code(url):
    """將網址轉換為 QR Code 的 PNG 圖片位元組"""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=8,
        border=2,
    )
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()

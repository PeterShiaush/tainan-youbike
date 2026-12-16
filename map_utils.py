# ==========================================
# 🗺️ 繪製 Folium 地圖與站點標籤
# ==========================================
import folium


def create_youbike_map(center_lat, center_lng, location_label, radius, stations):
    """繪製包含中心點、半徑範圍及 YouBike 站點標籤的 Folium 地圖"""
    # 初始化地圖
    m = folium.Map(
        location=[center_lat, center_lng], zoom_start=16, tiles="OpenStreetMap"
    )

    # 於中心點繪製藍色地標圖示
    folium.Marker(
        location=[center_lat, center_lng],
        popup=f"<b>{location_label}</b>",
        tooltip=location_label,
        icon=folium.Icon(color="blue", icon="map-pin", prefix="fa"),
    ).add_to(m)

    # 繪製半徑範圍半透明藍色圓圈
    folium.Circle(
        location=[center_lat, center_lng],
        radius=radius,
        color="#3b82f6",
        weight=1.5,
        fill=True,
        fill_opacity=0.06,
    ).add_to(m)

    # 逐一將每個 YouBike 站點畫到地圖上
    for s in stations:
        lat, lng = float(s["lat"]), float(s["lng"])
        name = s.get("sna", "").replace("YouBike2.0_", "")
        bikes = int(s.get("available_spaces", 0))
        empty = int(s.get("empty_spaces", 0))
        total = bikes + empty
        dist = s["distance_m"]

        # 根據可借車輛數決定標籤顏色
        bg_color = "#16a34a" if bikes >= 5 else ("#ea580c" if bikes > 0 else "#dc2626")
        bike_icon = folium.DivIcon(
            icon_size=(78, 28),
            icon_anchor=(39, 14),
            html=(
                f'<div style="background:white;border:2px solid {bg_color};'
                f'border-radius:16px;padding:2px 8px 2px 3px;display:inline-flex;'
                f'align-items:center;gap:5px;white-space:nowrap;'
                f'box-shadow:0 2px 5px rgba(0,0,0,0.3);font-size:12px;'
                f'font-weight:bold;color:#1f2937;">'
                f'<span style="background:{bg_color};color:white;border-radius:50%;'
                f'width:20px;height:20px;display:inline-flex;align-items:center;'
                f'justify-content:center;font-size:11px;">'
                f'<i class="fa fa-bicycle"></i></span>'
                f'<span>{bikes}/{total}</span>'
                f'</div>'
            ),
        )
        folium.Marker(
            location=[lat, lng],
            icon=bike_icon,
            popup=folium.Popup(
                f"<b>{name}</b><br>距離：{dist}m<br>可借：{bikes} 台 / 空位：{empty} 位",
                max_width=220,
            ),
            tooltip=f"{name}｜可借 {bikes} 台（距 {dist}m）",
        ).add_to(m)
    return m

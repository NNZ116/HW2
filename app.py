import streamlit as st
import pandas as pd
import sqlite3
import folium
from streamlit_folium import st_folium
import os

st.set_page_config(layout="wide", page_title="Taiwan Agriculture Weather Forecast")

st.title("Taiwan 7-Day Agriculture Weather Forecast")

# 必須從 SQLite3 資料庫查詢資料
@st.cache_data
def get_data_from_db():
    if not os.path.exists("data.db"):
        return pd.DataFrame()
        
    conn = sqlite3.connect("data.db")
    df = pd.read_sql_query("SELECT * FROM TemperatureForecasts", conn)
    conn.close()
    
    # 增加地圖所需的經緯度與平均溫度
    coord_map = {
        "北部": (25.03, 121.56), "中部": (24.14, 120.67), "南部": (22.62, 120.32),
        "東北部": (24.75, 121.75), "東部": (23.98, 121.60), "東南部": (22.75, 121.11),
        "北部地區": (25.03, 121.56), "中部地區": (24.14, 120.67), "南部地區": (22.62, 120.32),
        "東北部地區": (24.75, 121.75), "東部地區": (23.98, 121.60), "東南部地區": (22.75, 121.11)
    }
    df["Latitude"] = df["regionName"].apply(lambda n: coord_map.get(n, (0,0))[0])
    df["Longitude"] = df["regionName"].apply(lambda n: coord_map.get(n, (0,0))[1])
    df["AvgT"] = (df["mint"] + df["maxt"]) / 2
    return df

df = get_data_from_db()

if df.empty:
    st.warning("No data found. Please run fetch_data.py to populate the SQLite database (data.db).")
else:
    dates = sorted(df["dataDate"].unique())
    regions = sorted(df["regionName"].unique())
    
    # 排版: 左右各半
    col1, col2 = st.columns([1, 1])
    
    # 原始需求: 使用 Folium Map 以日期為條件來視覺化所有地區溫度
    with col1:
        st.subheader("全國氣溫分佈地圖")
        selected_date = st.selectbox("請選擇預報日期", dates)
        
        map_df = df[df["dataDate"] == selected_date]
        m = folium.Map(location=[23.7, 120.9], zoom_start=7)
        
        for idx, row in map_df.iterrows():
            avg_t = row["AvgT"]
            # 指標顏色 (blue <20°C, green 20-25°C, yellow/orange 25-30°C, red >30°C)
            if avg_t < 20: color = "blue"
            elif 20 <= avg_t <= 25: color = "green"
            elif 25 < avg_t <= 30: color = "orange"
            else: color = "red"
            
            popup_html = f"<b>{row['regionName']}</b><br>Min: {row['mint']}°C<br>Max: {row['maxt']}°C<br>Avg: {avg_t:.1f}°C"
            folium.CircleMarker(
                location=[row["Latitude"], row["Longitude"]],
                radius=15, 
                popup=folium.Popup(popup_html, max_width=200),
                color=color, 
                fill=True, 
                fill_color=color, 
                fill_opacity=0.8,
                tooltip=f"{row['regionName']}: {avg_t:.1f}°C"
            ).add_to(m)
            
        st_folium(m, width=500, height=500, key="folium_map")
        
    # 新增需求: 下拉選單選擇地區，顯示該地區折線圖與表格
    with col2:
        st.subheader("特定地區一週預報")
        selected_region = st.selectbox("請選擇預報地區", regions)
        
        region_df = df[df["regionName"] == selected_region].copy()
        
        # 繪製折線圖
        st.write(f"**{selected_region}** 未來一週最高與最低溫度變化")
        chart_df = region_df[["dataDate", "mint", "maxt"]].set_index("dataDate")
        st.line_chart(chart_df, y=["mint", "maxt"], color=["#1f77b4", "#ff7f0e"])
        
        # 顯示氣溫資料表
        st.write("詳細氣溫資料表格")
        display_df = region_df[["dataDate", "mint", "maxt"]].copy()
        display_df.columns = ["日期", "最低氣溫(°C)", "最高氣溫(°C)"]
        st.dataframe(display_df.reset_index(drop=True), use_container_width=True)

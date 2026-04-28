import os
import urllib3
import requests
import json
import sqlite3
import pandas as pd

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
API_KEY = os.environ.get("CWA_API_KEY", "CWA-198C6B96-B7FD-40AC-A947-39EA35A966A4")
URL = f"https://opendata.cwa.gov.tw/fileapi/v1/opendataapi/F-A0010-001?Authorization={API_KEY}&format=JSON"

def fetch_weather_data():
    try:
        print("Fetching data from CWA API...")
        response = requests.get(URL, verify=False)
        response.raise_for_status()
        raw_data = response.json()
        
        # 1. 觀察獲得的資料 (要求：使用 json.dumps 觀察獲得的資料)
        print("========== 觀察原始部分資料 ==========")
        print(json.dumps(raw_data['cwaopendata']['datasetName'], ensure_ascii=False, indent=2))
        
        locations = raw_data["cwaopendata"]["resources"]["resource"]["data"]["agrWeatherForecasts"]["weatherForecasts"]["location"]
        
        parsed_data = []
        for loc in locations:
            loc_name = loc.get("locationName")
            weather_elements = loc.get("weatherElements", {})
            mint_daily = weather_elements.get("MinT", {}).get("daily", [])
            maxt_daily = weather_elements.get("MaxT", {}).get("daily", [])
            
            mint_map = {d["dataDate"]: d["temperature"] for d in mint_daily}
            maxt_map = {d["dataDate"]: d["temperature"] for d in maxt_daily}
            
            for date_str, mint_val in mint_map.items():
                parsed_data.append({
                    "regionName": loc_name,
                    "dataDate": date_str,
                    "mint": float(mint_val),
                    "maxt": float(maxt_map.get(date_str, 0))
                })
                
        # 2. 觀察提取的資料 (要求：找出最高與最低氣溫位置並提取，用 json.dumps 觀察)
        print("\n========== 觀察提取後的資料 (前2筆) ==========")
        print(json.dumps(parsed_data[:2], ensure_ascii=False, indent=2))
        
        # 3. 將氣溫資料儲存到 SQLite3 資料庫以供後續查詢
        db_path = "data.db"
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS TemperatureForecasts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                regionName TEXT,
                dataDate TEXT,
                mint REAL,
                maxt REAL
            )
        ''')
        
        cursor.execute('DELETE FROM TemperatureForecasts') # 清除舊資料以避免重複
        
        for item in parsed_data:
            cursor.execute('''
                INSERT INTO TemperatureForecasts (regionName, dataDate, mint, maxt)
                VALUES (?, ?, ?, ?)
            ''', (item['regionName'], item['dataDate'], item['mint'], item['maxt']))
            
        conn.commit()
        
        # 4. 從資料庫查詢資料以檢查資料正確性
        print("\n========== 從資料庫檢查資料 ==========")
        print("--- 列出所有地區名稱 ---")
        cursor.execute('SELECT DISTINCT regionName FROM TemperatureForecasts')
        regions = cursor.fetchall()
        for idx, r in enumerate(regions):
            print(f"{idx+1}. {r[0]}")
            
        print("\n--- 列出中部地區的氣溫資料 ---")
        cursor.execute("SELECT regionName, dataDate, mint, maxt FROM TemperatureForecasts WHERE regionName LIKE '%中部%'")
        central_data = cursor.fetchall()
        for row in central_data:
            print(f"地區: {row[0]}, 日期: {row[1]}, 最低溫: {row[2]}°C, 最高溫: {row[3]}°C")
            
        conn.close()
        
        print("\n[SUCCESS] 資料已成功存入 SQLite3 (data.db)。")
        return True
    except Exception as e:
        print(f"Error fetching data: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    fetch_weather_data()

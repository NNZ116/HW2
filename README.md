# 臺灣農業氣象預報系統 (Taiwan Agriculture Weather Forecast)

這是一個基於 Python 開發的氣象預報視覺化專案。它能從中央氣象署 (CWA) API 獲取最新的農業氣象資料，將其儲存於 SQLite3 資料庫中，並透過 Streamlit 打造一個直覺、美觀的互動式儀表板。

## 🌟 專案功能

- **資料自動化擷取**：透過 `fetch_data.py` 使用 Requests 套件從中央氣象署 API (F-A0010-001) 取得氣象 JSON。
- **資料庫整合**：將解析後的氣溫資料 (最高溫、最低溫) 存入 SQLite3 資料庫 (`data.db`)，確保資料處理效能。
- **互動式地圖**：使用 Folium 在 Streamlit 上呈現臺灣各地區的溫度分佈，半徑圓標的顏色會根據平均氣溫動態變化。
- **精確視覺化**：右側面板提供地區下拉選單，並利用折線圖顯現該地區未來一週的氣溫變化走勢。
- **防呆與檢查**：資料擷取過程會自動列印資料結構觀察紀錄，並對資料庫進行查詢測試。

## 📁 檔案結構

- `fetch_data.py`: 資料擷取、解析、與資料庫儲存腳本。
- `app.py`: Streamlit Web App 視覺化主程式。
- `data.db`: 專案運作時生成的 SQLite3 資料庫檔案。
- `.venv/`: Python 虛擬環境資料夾。

## 🛠️ 環境設定與安裝

1. **確保 Python 環境**：本專案使用 Python 內建的虛擬環境。
2. **安裝必要套件**：
   ```powershell
   .venv\Scripts\python.exe -m pip install requests pandas streamlit folium streamlit-folium
   ```

## 🚀 如何使用

### 步驟 1：獲取最新資料
執行以下指令。這會更新 `data.db` 中的氣象資訊，並在終端機顯示 CSV 內容與資料庫檢查結果。
```powershell
.venv\Scripts\python.exe fetch_data.py
```

### 步驟 2：啟動 Web App 網頁
執行以下指令來啟動互動式儀表板。
```powershell
.venv\Scripts\streamlit.exe run app.py
```
啟動後會自動開啟瀏覽器頁面（通常位址為 `http://localhost:8501`）。

## 📝 備註
- API 金鑰已預設於 `fetch_data.py` 中。
- 資料來源為「中央氣象署開放資料平台」。

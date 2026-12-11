# 晴雨表

簡單好懂的天氣預報：降雨機率、48 小時逐時、14 天預報、東北季風／西南季風與冷氣團推估、空氣品質，以及 Windy 雨量／雷達／風場地圖。繁體中文／English。

- 資料：Open-Meteo（ECMWF、GFS、JMA、ICON 等模式）、Open-Meteo 空氣品質（CAMS）；地圖：Windy.com 嵌入。
- 季風與冷空氣等級為 App 依模式資料推估，非中央氣象署正式發布。
- 推送到 main 會自動打包 APK 發布到 Releases，並更新 GitHub Pages 網頁版。
- 改圖示：改 `scripts/make_icons.py` 後執行 `python scripts/make_icons.py`。

## 更新機制

- `scripts/copy-www.js` 打包時把版本號（build＝Actions run_number）與 App 本體雜湊（native）寫進頁面，並產生 `version.json`。
- App：開啟時比對線上 `version.json`；網頁有新版就在背景下載存進手機，下次開啟由頁首的啟動器直接換成新版（不跳頁）；換版後沒成功啟動會自動退回內建版。
- App 本體檔案（`android-res/`、`native/`、`capacitor.config.json`、`package*.json`、`build.yml`）有改時，跳出更新視窗，`native/ApkUpdaterPlugin.java` 在 App 內下載 APK 並開啟安裝畫面。
- 網頁版：有新版時顯示提示列。按「稍後／×」同一版 24 小時內不再提示。

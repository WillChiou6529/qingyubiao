# 騎士預報（原名晴雨表）

簡單好懂的天氣預報：降雨機率、48 小時逐時、14 天預報、東北季風／西南季風與冷氣團推估、空氣品質，以及 Windy 雨量／雷達／風場地圖。繁體中文／English。

- 資料：Open-Meteo（ECMWF、GFS、JMA、ICON 等模式）、Open-Meteo 空氣品質（CAMS）；地圖：Windy.com 嵌入。
- 路線天氣（重機／出遊）：輸入起點、終點（可加途經點）與出發時間，算出沿路經過的鄉鎮，依「騎到那裡的時間」查各地預報；預設柱狀圖，可切折線圖（降雨機率／雨量／氣溫／陣風／能見度／海拔），另有雨具建議、體感溫度、結冰、強陣風、起霧、天黑抵達等警示，以及前後 12 小時換時段比較。路線用 Valhalla 機車模式（備援 BRouter／OSRM），地名用 Nominatim；騎乘時間為估計值。
- 地名搜尋：`vendor/places.json`（全台 368 鄉鎮市區＋約 1.7 萬個聚落、車站、山名，取自 GeoNames，CC BY 4.0）內建，打字即時建議、離線可用；重產：下載 GeoNames `TW.zip` 解壓後 `python scripts/make_places.py TW.txt`。預報頁上方有「目前位置／最近地區／更換地區」快捷列。
- 圖示：`scripts/make_icons.py` 的 SHAPES（重機側面剪影＋小太陽），同時輸出 PNG 與 `icons/icon.svg`。
- 離線地圖：`vendor/leaflet/`（Leaflet 1.9.4）與 `vendor/tw.json`（台灣 21 縣市輪廓，取自 Natural Earth 10m admin-1，公有領域，約 30 KB）打包進 APK；看過的 OSM 圖磚存在 Cache Storage（`qyb-tiles`，最多 1500 張），離線時用存過的；不預先整區下載（OSM 使用規範）。最近一次路線結果存 `qyb.rtLast`（36 小時內離線重開可看）。Windy 地圖分頁仍需網路。
- 季風與冷空氣等級為 App 依模式資料推估，非中央氣象署正式發布。
- 推送到 main 會自動打包 APK 發布到 Releases，並更新 GitHub Pages 網頁版。
- 改圖示：改 `scripts/make_icons.py` 後執行 `python scripts/make_icons.py`。

## 更新機制

- `scripts/copy-www.js` 打包時把版本號（build＝Actions run_number）與 App 本體雜湊（native）寫進頁面，並產生 `version.json`。
- App：開啟時比對線上 `version.json`；網頁有新版就在背景下載存進手機，下次開啟由頁首的啟動器直接換成新版（不跳頁）；換版後沒成功啟動會自動退回內建版。
- App 本體檔案（`android-res/`、`native/`、`capacitor.config.json`、`package*.json`、`build.yml`）有改時，跳出更新視窗，`native/ApkUpdaterPlugin.java` 在 App 內下載 APK 並開啟安裝畫面。
- 網頁版：有新版時顯示提示列。按「稍後／×」同一版 24 小時內不再提示。

# 晴雨表

簡單好懂的天氣預報：降雨機率、48 小時逐時、14 天預報、東北季風／西南季風與冷氣團推估、空氣品質，以及 Windy 雨量／雷達／風場地圖。繁體中文／English。

- 資料：Open-Meteo（ECMWF、GFS、JMA、ICON 等模式）、Open-Meteo 空氣品質（CAMS）；地圖：Windy.com 嵌入。
- 季風與冷空氣等級為 App 依模式資料推估，非中央氣象署正式發布。
- 推送到 main 會自動打包 APK 發布到 Releases，並更新 GitHub Pages 網頁版。
- 改圖示：改 `scripts/make_icons.py` 後執行 `python scripts/make_icons.py`。

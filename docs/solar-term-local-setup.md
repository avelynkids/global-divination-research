# 節氣引擎本機執行方式

本專案不會自動下載第三方天文資料。以下套件及星曆均免費，但需要自行下載一次。

1. 安裝 Python 3.10+。
2. 在專案根目錄執行 python -m pip install -r requirements.txt（目前固定 Skyfield 1.55）。
3. 從 NASA/JPL 官方星曆目錄下載 de442s.bsp（約 32 MB）：https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de442s.bsp
4. 將檔案放在本機路徑，例如 ./ephemeris/de442s.bsp（不要把大型 BSP 檔提交到 GitHub）。
5. 先產生目標年份及前一個完整曆年資料（年初排盤需要前一年的立春與大雪）（測試跨年時需要前一年的立春及大雪事件）：python scripts/generate_solar_terms.py --ephemeris ./ephemeris/de442s.bsp --start-year 2024 --end-year 2026
6. 單年測試及官方資料核對通過後，再產生完整星曆計算範圍：python scripts/generate_solar_terms.py --ephemeris ./ephemeris/de442s.bsp --start-year 1850 --end-year 2149 --output data/solar_terms.json
7. 執行測試：python -m unittest discover -s tests -v

DE442s 約 32 MB；完整事件 JSON 預計遠小於星曆檔。1850 年立春之前的出生日期需要 1849 年的前置節氣，而 DE442s 覆蓋不足以生成該年完整資料，因此此資料集不承諾 1850 年立春前的完整四柱。下載和計算皆在本機完成，不需付費 API、雲端服務或常駐伺服器。

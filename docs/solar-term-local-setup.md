# 節氣引擎本機執行方式

本專案的節氣計算在本機執行，不需付費 API、雲端服務或常駐伺服器。以下流程區分「多年度驗證樣本」、「初始出生範圍候選資料」與「正式資料集」；三者不可混為一談。

## 1. 環境準備

1. 安裝 Python 3.10+。
2. 在專案根目錄執行 `python -m pip install -r requirements.txt`（目前固定 Skyfield 1.55）。
3. 從 NASA/JPL 官方星曆目錄下載 `de442s.bsp`（約 32 MB）：https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de442s.bsp
4. 將檔案放在本機路徑，例如 `./ephemeris/de442s.bsp`；不要把大型 BSP 檔提交到 GitHub。

## 2. 產生多年度驗證樣本

目前官方分鐘級交叉驗證範圍為 2012–2028：2012 年臺北市官方 24 項、HKO 2013–2016 及 2024–2028 共 216 項、CWA 2017–2026 共 240 項，均通過 60 秒容差。另有 HKO 1969 年 24 項日期級參考及 1970–2011 年 1,008 項日期級參考（1,007 項相符，1979 大寒 1 項近午夜邊界例外）。研究工作流程會連續生成 2013–2028 全部年度，以便檢查年度資料結構及跨年事件：

```bash
python scripts/generate_solar_terms.py \
  --ephemeris ./ephemeris/de442s.bsp \
  --start-year 2013 --end-year 2028 \
  --output /tmp/solar_terms_2013_2028.json

python scripts/validate_hko_solar_terms.py /tmp/solar_terms_2013_2028.json
python scripts/validate_four_pillar_reference_case.py /tmp/solar_terms_2013_2028.json
python scripts/validate_cwa_solar_terms.py /tmp/solar_terms_2013_2028.json
python scripts/validate_cwa_solar_terms.py /tmp/solar_terms_2013_2028.json \
  --references tests/fixtures/cwa_solar_terms_2017_2023.csv

python scripts/generate_solar_terms.py --ephemeris ./ephemeris/de442s.bsp --start-year 2012 --end-year 2012 --output /tmp/solar_terms_2012.json
python scripts/validate_cwa_solar_terms.py /tmp/solar_terms_2012.json --references tests/fixtures/taipei_solar_terms_2012.csv

python scripts/generate_solar_terms.py --ephemeris ./ephemeris/de442s.bsp --start-year 1969 --end-year 1969 --output /tmp/solar_terms_1969.json
python scripts/validate_hko_solar_term_dates.py /tmp/solar_terms_1969.json
python scripts/validate_hko_historical_solar_term_dates.py data/candidate/solar_terms_1969_2026.json \
  --references tests/fixtures/hko_solar_term_dates_1970_2011.csv \
  --output /tmp/hko_solar_term_dates_1970_2011_validation.csv
python scripts/validate_january_pillar_boundaries.py --events-1969 /tmp/solar_terms_1969.json --events-2012 /tmp/solar_terms_2012.json
```

第二個驗證器使用 CWA 2024–2026 年度日曆 PDF 的 72 項臺灣時間參考值；資料列已保存來源 URL、PDF 頁碼及 UTC+8 時區。兩個官方來源分開驗證，不合併分鐘值。最新 CI 中 HKO 216 項與 CWA 72 項均已通過。CWA 年度 PDF 公開可讀，不需要 CWA API 金鑰。

這份樣本不是完整的 1970–2026 歷史驗收。另有 2017–2023 年 CWA 官方參考資料 168 項，已加入第二次驗證命令及 CI；CI 已完成 168/168 項比對，最大絕對差異為 30.383 秒；成功紀錄：https://github.com/avelynkids/global-divination-research/actions/runs/48452671938。2017 年 PDF 頁序欄位已修正，修正後版本亦已通過 CI；紀錄：https://github.com/avelynkids/global-divination-research/actions/runs/48452760651。

## 3. 產生初始出生範圍候選資料

初始網站出生年份目標為 1970–2026。為計算 1970 年年初的年柱、月柱，資料還需要包含 1969 年的前置節氣。因此候選資料的生成範圍為 1969–2026：

```bash
python scripts/generate_solar_terms.py \
  --ephemeris ./ephemeris/de442s.bsp \
  --start-year 1969 --end-year 2026 \
  --output /tmp/solar_terms_candidate_1969_2026.json
```

`tests/fixtures/hko_solar_term_dates_1970_2011.csv` contains 1,008 date-only references from HKO annual calendars. It uses fixed UTC+8 standard time, not historical Hong Kong DST. `scripts/extract_hko_historical_solar_term_dates.py` is only needed to refresh this fixture; routine validation uses the checked-in CSV and its SHA-256 sidecar.

目前 CI 已確認候選檔包含 1,392 個事件（58 年 × 24）。1969 年 HKO 24 項日期級參考相符；1970–2011 年 HKO 1,008 項日期級參考有 1,007 項完全相符及 1 項近午夜邊界例外；2012 年臺北市官方 24 項分鐘級參考通過。這些結果不等於 1970–2011 年分鐘級時刻已逐年驗證，候選檔不得直接作為正式排盤資料。

## 4. 執行 Python 測試

```bash
python -m unittest discover -s tests -v
```

目前 Python 單元測試 58 項通過。1970／2013 年 1 月邊界已使用 DE442s 生成的 1969／2012 真實前置事件測試；1969 年官方核對僅日期級，2012 年有 24 項分鐘級參考。多年度官方驗證及單元測試成功紀錄見 GitHub Actions。

## 5. 瀏覽器四柱計算模組與 Python 對照

瀏覽器純計算模組已拆分為：
- `web/pillar-utils.mjs`：日柱、時柱、年柱、月柱。
- `web/timezone-utils.mjs`：依固定 IANA transition table 將本地時間轉 UTC。
- `web/bazi-engine.mjs`：精確出生時間的四柱整合入口。
- `web/tzdb-2026f.json`：固定 IANA tzdb 2026f（486 zones、19,648 transitions），支援 1970–2026 出生年份。

`index.html` 已接入固定 tzdb 與 `data/candidate/solar_terms_1969_2026.json`：確切時間可產生四柱研究候選結果；約略／時辰／未知時間會計算整個可能時間區間的年柱／月柱候選值，若跨越節氣則顯示多組可能及節氣邊界紀錄。54 組 Python／JavaScript parity 與表單 smoke test 已通過。候選資料不是正式驗收資料。資料 SHA-256 分別記錄於 `.sha256` sidecar。

```bash
python scripts/export_browser_pillar_parity_cases.py > /tmp/pillar-parity-cases.json
node scripts/validate_browser_pillar_parity.mjs /tmp/pillar-parity-cases.json

python scripts/export_browser_year_month_parity_cases.py /tmp/solar_terms_2013_2028.json > /tmp/year-month-parity-cases.json
node scripts/validate_browser_year_month_parity.mjs /tmp/year-month-parity-cases.json

python scripts/generate_browser_tzdb.py --output /tmp/browser-tzdb-2026f.json --expected-version 2026f
python scripts/validate_browser_tzdb.py /tmp/browser-tzdb-2026f.json --expected-version 2026f
python scripts/export_browser_timezone_parity_cases.py /tmp/browser-tzdb-2026f.json > /tmp/browser-timezone-cases.json
node scripts/validate_browser_timezone_parity.mjs /tmp/browser-timezone-cases.json /tmp/browser-tzdb-2026f.json

python scripts/export_browser_full_chart_parity_cases.py /tmp/solar_terms_2013_2028.json /tmp/browser-tzdb-2026f.json > /tmp/full-chart-parity-cases.json
node scripts/validate_browser_full_chart_parity.mjs /tmp/full-chart-parity-cases.json
```

對照案例包含日柱／時柱 9 個公曆日期、120 組日干與時支、52 個鐘點及 8 個由 Python 產生的出生時間精度案例；年柱／月柱 38 個 UTC 時點（含交節前 1 微秒）；時區 9 個有效案例及 4 個 gap/fold 案例；完整精確時刻四柱 11 個案例（含秒級時辰交界與 DST fold）。所有結果與 Python 引擎一致。另以 `node scripts/validate_index_ui_smoke.mjs` 驗證實際表單的確切時間、秒級輸入、DST gap/fold、子時時辰輸入、約略時間跨午夜及時間不詳流程。CI 同時抽取 `index.html` 的 inline module script 執行 `node --check`。

本機預覽網站時，ES module 必須透過 HTTP 載入：

```bash
python -m http.server 8000
```

再開啟 `http://localhost:8000`，不要直接以 `file://` 開啟。

## 6. 正式資料集尚未核准

目前不要將候選 JSON 複製或改名為 `data/solar_terms.json`，也不要把研究預覽的候選結果標示為正式排盤。`index.html` 載入候選資料僅供研究預覽，不代表正式資料核准。正式資料集仍須完成：

- 1970–2011 年仍缺官方分鐘級交節時刻逐年驗證；目前只有 1,008 項 HKO 日期級參考（1,007 項相符、1 項近午夜邊界例外）。
- ΔT、UTC、閏秒及遠期時間尺度政策審查。
- HKO、CWA 等資料來源的授權與使用條款審查。
- 精確時間四柱函式 parity 與表單 smoke test 已通過；仍須完成約略／只知道時辰／未知時間下年柱與月柱的可能值區間分析，以及更完整的產品端到端驗收。
- 年柱、月柱及四柱整合測試與正式驗收。

DE442s 的星曆覆蓋範圍不等於 UTC 時刻精度已在整段範圍驗證。1850 年立春之前的出生日期需要 1849 年前置節氣；現有資料生成政策不承諾該邊界的完整四柱。

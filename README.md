# Global Divination Research & Development

全球命理研究與開發。本儲存庫以來源可追溯、規則可重現、結果可驗證為原則，目標是建立可實際使用的八字排盤與命理分析網站。

## 網站目前狀態

- 根目錄 index.html：出生資料輸入介面原型，可選擇確切時間、約略時間、只知時辰或時間不詳。
- 介面可計算日柱，並在出生時間明確時推算時柱；年柱、月柱仍需已生成並驗證的節氣事件資料。
- 在 DE440s 節氣資料完成生成與官方交叉驗證前，網站不會把候選年柱、月柱當成正式命盤。
- 出生資料目前只在瀏覽器頁面記憶體中處理，不傳送伺服器、不寫入資料庫。

## 第一版已定案規則

- 日柱採子正換日（出生地當地民用時間 00:00）。
- 23:00–23:59 為晚子時，日柱仍屬當日；00:00 起屬新民用日期。
- 格局分析主體採《子平真詮》月令格局法；旺衰扶抑及調候不混入第一版核心格局判定。
- 不提供任何程式或 AI 隨機抽取的占卜結果。

## 已實作程式模組

| 模組 | 程式 | 狀態 |
|---|---|---|
| 日界 | engine/day_boundary.py | 已實作 |
| 日柱 | engine/sexagenary_day.py | 已實作，依 CWA JDN 錨點 |
| 時柱 | engine/hour_pillar.py | 已實作，五鼠遁 |
| 日柱／時柱整合 | engine/bazi_day_hour.py | 已實作 |
| IANA 時區轉換 | engine/birth_time.py | 已實作，處理 DST 缺時及重複時刻 |
| 節氣事件求解 | engine/solar_terms.py | 候選實作，待 DE440s 實際執行驗證 |
| 年柱／月柱 | engine/calendar_pillars.py | 候選實作，待節氣資料驗證 |
| 四柱整合 | engine/bazi_chart.py | 候選整合入口，需已驗證節氣事件 |

## 節氣計算

- 規格：docs/solar-term-engine-research.md。
- Skyfield 版本固定為 1.55（MIT）；星曆採 NASA/JPL DE440s（約 32 MB）。
- 程式只讀取本機星曆檔，不會自動下載星曆或其他天文資料。
- 生成工具：scripts/generate_solar_terms.py。
- 本機安裝及執行方式：docs/solar-term-local-setup.md。
- 目前尚未產生 data/solar_terms.json，亦尚未與 HKO 2026 官方節氣時刻完成實際逐項比對。

## 測試

在 Python 3.10+ 環境執行：

```bash
python -m unittest discover -s tests -v
```

GitHub Actions 工作流程：.github/workflows/python-tests.yml。若工作流程未啟用或未觸發，請以 GitHub Actions 頁面的實際執行狀態為準；不可把本機合成資料測試當成 DE440s 天文驗收。

## 免費工具原則

只使用免費工具與資料；不使用付費 API、付費資料庫、付費雲端主機、免費試用或可能產生額外帳單的服務。Skyfield 與 JPL DE440s 均可免費取得。BSP 星曆檔不提交到公開 GitHub 儲存庫。

## 研究與驗收聲明

程式可執行不等於歷史規則已證實，天文算法可重現不等於命理預測能力已獲科學驗證。年柱、月柱必須通過實際星曆計算與官方曆書交叉核對後，才可標示為正式計算完成。

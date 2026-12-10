# Global Divination Research & Development

全球命理研究與開發。本儲存庫以來源可追溯、規則可重現、結果可驗證為原則，目標是建立可實際使用的八字排盤與命理分析網站。

## 網站目前狀態

- 根目錄 index.html 是出生資料輸入介面原型。
- **目前網頁尚未輸出完整命盤**；表單只確認出生資料，不會把候選結果冒充正式排盤。
- Python 引擎已有日柱、時柱、時區處理及年柱／月柱候選模組。
- 已在 GitHub Actions 使用 JPL DE442s 生成 2013–2028 共 384 個節氣事件；HKO 2013–2016、2024–2028 九個年度的 216 項參考通過 60 秒容差。另已加入 CWA 2024–2026 共 72 項年度日曆 PDF 參考，最新 CI 的 72 項比對全部通過；並新增 CWA 2017–2023 共 168 項官方參考資料，已納入 CI，最新驗證仍待完成。所有官方比對均為分鐘級，不代表完整支援年份範圍已驗收。
- 出生資料目前只在瀏覽器頁面記憶體中處理，不傳送伺服器、不寫入資料庫。

## 第一版已定案規則

- 日柱採子正換日（出生地當地民用時間 00:00）。
- 23:00–23:59 為晚子時，日柱仍屬當日；00:00 起屬新民用日期。
- 格局分析主體採《子平真詮》月令格局法；旺衰扶抑及調候不混入第一版核心格局判定。
- 不提供任何程式或 AI 隨機抽取的占卜結果。

## 已建立的計算模組

| 模組 | 程式 | 狀態 |
|---|---|---|
| 日界 | engine/day_boundary.py | 已實作 |
| 日柱 | engine/sexagenary_day.py | 已實作；有 CWA JDN 錨點案例 |
| 時柱 | engine/hour_pillar.py | 已實作；五鼠遁 |
| 日柱／時柱整合 | engine/bazi_day_hour.py | 已建立 |
| IANA 時區轉換 | engine/birth_time.py | 已實作；處理 DST 缺時及重複時刻 |
| 節氣事件求解 | engine/solar_terms.py | DE442s 實際生成 2013–2028 樣本；HKO 九個年度全 216 項分鐘級驗證通過 |
| 年柱／月柱 | engine/calendar_pillars.py | 候選實作；待節氣資料驗證 |
| 四柱整合 | engine/bazi_chart.py | 候選入口；需要已驗證節氣事件 |

## 節氣計算

- 規格：docs/solar-term-engine-research.md。
- Skyfield 固定版本 1.55（MIT）；星曆採 NASA/JPL DE442s。
- HKO 與 CWA 參考資料分開保存、分開驗證；來源間分鐘差異不互相覆寫。
- 程式使用本機星曆檔，不會自動下載星曆或時間資料。
- 生成工具：scripts/generate_solar_terms.py。
- 本機執行方式：docs/solar-term-local-setup.md。
- 尚未產生正式 data/solar_terms.json；本次 Actions 生成檔先寫入暫存路徑，並另保存 1969–2026 候選資料附件（1,392 事件），兩者均不視為正式資料。候選附件名稱為 `solar-terms-1969-2026-de442s-candidate`，JSON SHA-256：`9eddfa662ab6fbbf44dc271becc3177394944aadc42b7cb4b4782d931df21879`。HKO 九個選取年度的 216 項參考（2013–2016、2024–2028）通過 60 秒容差；2017–2023 及更遠年份仍待驗證。雖然 2027–2028 樣本也通過分鐘級容差，仍不能據此推定 2029 年以後或歷史遠期 UTC 精度已驗證。

## 測試

在 Python 3.10+ 環境執行：

```bash
python -m unittest discover -s tests -v
```

GitHub Actions：先前執行已成功下載 JPL DE442s、生成 2013–2028 共 384 個節氣事件，並通過 HKO 九個選取年度 216 項的 60 秒容差檢查；同次執行 40 項 Python 單元測試全部通過。新增 CWA 2024–2026 72 項驗證器後，最新完整驗證工作流程的 HKO 216 項、CWA 72 項及 Python 單元測試均已通過。以上仍不代表所有年份或年柱／月柱模組已正式驗收。先前 HKO 執行紀錄：https://github.com/avelynkids/global-divination-research/actions/runs/48445981013

## 免費工具原則

只使用免費工具與資料；不使用付費 API、付費資料庫、付費雲端主機、免費試用或可能產生額外帳單的服務。BSP 星曆檔不提交到公開 GitHub 儲存庫。

## 研究與驗收聲明

程式可執行不等於歷史規則已證實，天文算法可重現不等於命理預測能力已獲科學驗證。年柱、月柱必須通過實際星曆計算與官方曆書交叉核對後，才可標示為正式計算完成。

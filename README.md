# Global Divination Research & Development

全球命理研究與開發。本儲存庫以來源可追溯、規則可重現、結果可驗證為原則，目標是建立可實際使用的八字排盤與命理分析網站。

## 網站目前狀態

- 根目錄 `index.html` 已是可操作的研究預覽：確切出生時間可計算候選年柱、月柱、日柱、時柱；約略時間、只知道時辰及時間不詳則只顯示目前可確定的日／時欄位，年／月柱標示待確認。
- **所有四柱結果仍屬研究候選，不是正式驗收或正式命盤**。畫面會顯示資料版本、UTC 標準化結果、節氣交界、時區版本及資料 SHA-256。
- 精確時間欄位支援秒；DST 不存在的本地時間會拒絕，DST 重複時間會要求選擇 fold=0／fold=1。
- Python 與瀏覽器均有日柱、時柱、時區、年柱／月柱及精確時刻四柱模組；出生時間精度分析也有 Python／JavaScript 對照。
- DE442s/Skyfield 1.55 已在 CI 生成 2013–2028 共 384 個事件；HKO 九個選定年度 216/216、CWA 2017–2026 共 240/240、臺北市政府 2012 年曆象表 24/24，均通過 60 秒分鐘解析度容差；HKO 1969 年 24/24 節氣日期亦通過日期級核對（不宣稱分鐘精度）。
- 以實際 1969／2012 星曆事件執行的 1970／2013 年 1 月排柱邊界測試通過：1970 年 1 月 1 日為己酉年丙子月，2013 年 1 月 1 日為壬辰年壬子月。2022-10-10 12:00 Asia/Taipei 四柱整合案例亦通過，結果壬寅、庚戌、丙申、甲午。這些是指定規則版本的計算驗證，不代表 1970–2011 年已逐年官方分鐘級驗證。
- 出生資料只在瀏覽器頁面記憶體中處理，不傳送伺服器、不寫入資料庫；頁面只下載公開的靜態計算資料。出生地文字僅作紀錄，不會自動猜測座標或真太陽時；時區必須明確選擇。
- 出生地時區可選預設 IANA 區域或輸入其他 IANA 時區；不依地名文字猜測時區。若只知道子時但已知當地民用出生日期，採子正換日仍可確定日柱與時柱；年柱、月柱則需檢查子時可能時間範圍是否跨越節氣交界。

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
| 年柱／月柱 | engine/calendar_pillars.py | 候選實作；選定官方樣本與邊界案例通過，1970–2011 尚未逐年驗證 |
| 四柱整合 | engine/bazi_chart.py | 候選入口；2022 參考案例通過，整體支援範圍仍待驗收 |
| 出生時間精度 | engine/bazi_day_hour.py | exact／approximate／branch／unknown 的日／時可確定欄位判定 |
| 瀏覽器時區轉換 | web/timezone-utils.mjs | 固定 IANA tzdb 2026f；拒絕 gap、要求 fold 選擇 |
| 瀏覽器四柱整合 | web/bazi-engine.mjs | 確切時間四柱研究候選計算；與 Python 交叉測試 |
| 瀏覽器資料版本 | web/tzdb-2026f.json | 486 IANA zones、19,648 個 transition records；SHA-256 sidecar |

## 節氣計算

- 規格：docs/solar-term-engine-research.md。
- Skyfield 固定版本 1.55（MIT）；星曆採 NASA/JPL DE442s。
- HKO 與 CWA 參考資料分開保存、分開驗證；來源間分鐘差異不互相覆寫。
- 程式使用本機星曆檔，不會自動下載星曆或時間資料。
- 生成工具：scripts/generate_solar_terms.py。
- 本機執行方式：docs/solar-term-local-setup.md。
- 尚未產生正式 `data/solar_terms.json`。研究預覽使用 `data/candidate/solar_terms_1969_2026.json`（1,392 events），**只作候選計算，不是正式資料**；SHA-256：`9eddfa662ab6fbbf44dc271becc3177394944aadc42b7cb4b4782d931df21879`。瀏覽器時區表 `web/tzdb-2026f.json` 的 SHA-256：`8dd0d666a1304e1620cd3f508a65b4805309156a9a2441d7282a9abe41b5f8f5`。HKO 九個選取年度 216 項、CWA 2017–2026 共 240 項、臺北市政府 2012 年 24 項均通過 60 秒容差；HKO 1969 年 24 項只通過日期級核對。1970–2011 仍缺完整逐年官方分鐘級驗證；2029 年以後及歷史遠期 UTC／ΔT 精度亦未驗收。

## 測試

本機預覽網站（ES module 需經 HTTP 載入，不要直接以 `file://` 開啟）：

```bash
python -m http.server 8000
```

然後開啟 `http://localhost:8000`。

在 Python 3.10+ 環境執行：

```bash
python -m unittest discover -s tests -v
```

GitHub Actions 已生成 2013–2028 共 384 個節氣事件；HKO 216 項、CWA 240 項、臺北市政府 2012 年 24 項分鐘級參考全部通過 60 秒容差；HKO 1969 年 24 項日期級參考全部相符。以實際 1969／2012 事件完成 1970／2013 年 1 月前置節氣排柱測試，通過 2022-10-10 12:00 Asia/Taipei 四柱案例及 2022 年十二個節月交界。Python 單元測試目前 58 項通過。瀏覽器／Python parity：日柱／時柱 9 個日期、120 組日干×時支、52 個鐘點及 8 個出生時間精度案例；年柱／月柱 38 個 UTC 時點（含每個 2022 節氣交界前 1 微秒及交界瞬間）；IANA 時區轉換 9 個有效與 4 個 gap/fold 案例；精確時刻完整四柱 11 個案例（含秒級子時／丑時邊界及 DST fold）。瀏覽器表單 smoke test 已覆蓋確切時間、秒級輸入、DST gap/fold、只知道子時、約略時間跨午夜、出生時間不詳，以及立春／驚蟄等節氣交界造成的年柱／月柱多解。新增 54 組約略／時辰／未知時間區間分析的 Python／JavaScript parity，涵蓋十二節交界、DST fold/gap 與跳過的民用日期。秒級／微秒級擴充驗證已全部通過；完整節氣、時區、四柱及表單 smoke test 紀錄：https://github.com/avelynkids/global-divination-research/actions/runs/48472994055；Python 單元測試與日／時精度 parity：https://github.com/avelynkids/global-divination-research/actions/runs/48473763878。所有結果均不代表 1970–2011 年逐年官方分鐘級驗證，也不代表命理預測能力獲科學驗證。

## 免費工具原則

只使用免費工具與資料；不使用付費 API、付費資料庫、付費雲端主機、免費試用或可能產生額外帳單的服務。BSP 星曆檔不提交到公開 GitHub 儲存庫。

## 研究與驗收聲明

程式可執行不等於歷史規則已證實，天文算法可重現不等於命理預測能力已獲科學驗證。年柱、月柱必須通過實際星曆計算與官方曆書交叉核對後，才可標示為正式計算完成。

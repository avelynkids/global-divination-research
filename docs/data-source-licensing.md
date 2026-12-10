# 資料來源授權與使用限制

更新日期：2026-12-10

本文件是初步來源與授權風險盤點，不構成法律意見，也不代表任何資料已取得商業使用授權。正式網站上線前，必須依實際營運模式完成授權審查。

## 1. 香港天文台（HKO）資料

### 1.1 研究用途與使用條件

本專案使用 HKO 2013–2016、2024–2028 年 24 節氣日期／時間資料作分鐘級獨立比對；另使用 HKO 1969 年及 1970–2011 年曆作日期級比對（共 1,032 項）。HKO 公布的節氣時刻為香港標準時間 UTC+8，天文資料參考 HM Nautical Almanac Office（英國）及 USNO（美國）。HKO 2013 年官方說明指出節氣曆法時刻採 UTC+8；因此歷史年曆即使註明民用夏令時間，節氣日期比對仍使用固定 UTC+8，不套用歷史 DST。參考：[HKO 標準時間說明](https://www.hko.gov.hk/en/Observatorys-Blog/101741/Which-day-is-the-Tuen-Ng-Festival-for-this-year-2013)。

HKO 網站資料的非商業使用，依 HKO 公布條件，須至少遵守：

- 只使用知識產權由香港特別行政區政府擁有的材料；如材料由第三方授權 HKO，須另查該材料的權利。
- 準確重現材料，不得造成誤導。
- 清楚承認香港特別行政區政府為材料權利人，並註明資料來自 HKO 網站。
- 依 HKO 條件重現知識產權公告及使用條件。
- 隨材料顯示 HKO 指定免責聲明或其標誌。
- 非商業條件禁止為任何利益、收益、利潤或報酬出售或交換材料；HKO 亦保留撤回許可的權利。

官方條款：
- 網站材料非商業使用條件：https://www.hko.gov.hk/en/appweb/applink.htm
- 網站材料商業使用條件：https://www.hko.gov.hk/en/appweb/commercial.htm
- HKO 網站知識產權公告：https://www.hko.gov.hk/en/readme/readme.htm
- 刊物材料非商業使用條件：https://www.hko.gov.hk/en/publica/non-commercialuse.htm
- 刊物材料商業使用條件：https://www.hko.gov.hk/en/publica/commercialuse.htm

### 1.2 商業用途限制

HKO 明確規定，商業用途必須遵守商業使用條件，並事先取得 HKO 代表香港特別行政區政府發出的書面授權。商業使用條件亦列明材料不得為利益、收益、利潤或報酬而出售或交換。

因此：

- 本專案現有 HKO 參考值只列為研究驗證資料。
- 尚未取得書面授權前，不得將 HKO 參考表或其複製內容當成付費服務的正式資料來源。
- 不得因為資料可在網站免費瀏覽，就推定可無限制複製或商業再利用。
- 若網站將來採用訂閱、付費報告、廣告或其他營利模式，必須重新審查 HKO 資料的使用方式；不能只以「有標示來源」推定符合商業條件。

HKO 指定免責聲明原文（如依條件重現 HKO 網站材料，須確認適用版本及完整要求）：

> This website / publication / product / service contains information that is copied or extracted from data made available on the websites of the Hong Kong Observatory (the "Observatory") including https://www.weather.gov.hk, https://www.hko.gov.hk, and the subdomains of "weather.gov.hk" and "hko.gov.hk".
>
> The provision of the information copied or extracted from or a link to the Observatory’s websites shall not be constituted as any form of co-operation or affiliation by the Observatory with any person in relation to this website / publication / product / service or any contents herein.
>
> Nothing in this website / publication / product / service shall give rise to any representation, warranty or implication that the Observatory agrees with, approves of, recommends or endorses this website / publication / product / service.
>
> The Observatory does not have any liability, obligation or responsibility whatsoever for any loss, destruction or damages (including without limitation consequential loss, destruction or damages) howsoever arising from or in respect of your use or misuse of or reliance on or inability to use any contents herein.

**目前狀態：授權未完成；HKO 資料不可標示為正式產品資料來源。** 本文件的摘要與免責聲明摘錄，不應被視為已完成 HKO 全部條款的法遵要求。

## 2. 台灣中央氣象署（CWA）開放資料

### 2.1 候選資料集

候選資料集正確代碼：**A-A0087-003**（日曆資料－節氣日期；不是 A0087-003）。另外，中央氣象署每年公開的《日曆資料表／天文日曆》PDF，可直接由官網網址查閱，這條路線不需要 API 金鑰。

目前已查到的欄位說明包含：
- 公曆日期
- 節氣名稱
- 節氣時間（時、分）

官方資料說明指出，資料時間以分鐘呈現；閏秒調整可能造成約 ±1 分鐘差異。此資料精度與本專案目前採用的 60 秒來源解析度容差相容，但仍須取得實際資料並逐筆驗證。

### 2.2 授權

若資料集確實以《政府資料開放授權條款－第1版》釋出，該條款允許在遵守標示要求下，免費、非專屬、不可撤回地進行重製、散布、公開傳輸、編輯、改作及開發產品或服務；授權不包含商標與專利權。

官方條款：
- CWA 政府網站資料開放宣告：https://wede.cwa.gov.tw/openDataDeclare
- 政府資料開放授權條款：https://data.gov.tw/license
- A0087-003 資料集入口：https://opendata.cwa.gov.tw/dataset/astronomy/A-A0087-003

使用時仍須依資料集實際授權版本及指定格式標示來源。建議保留資料集名稱、代碼、版本／下載日期及原始下載檔的 SHA-256。

### 2.3 不使用 API 金鑰的官方來源路線

中央氣象署官網公開《日曆資料表》PDF，列有當年 24 節氣的臺灣時間（UTC+8）日期與時分，可直接用公開網址查閱，無須登入開放資料平台，也不需要 API 授權碼。已確認可公開讀取的官方 PDF：

- 2024：https://www.cwa.gov.tw/Data/astronomy/2024cal.pdf（第 2、4 頁有 2024 年 24 節氣表）
- 2025：https://www.cwa.gov.tw/Data/astronomy/2025cal.pdf（第 2 頁有 2025 年 24 節氣表）
- 2026：https://www.cwa.gov.tw/Data/astronomy/2026cal.pdf（第 2 頁有 2026 年 24 節氣表）

CWA 產品說明指出，天文日曆使用 USNO 的 MICA 軟體計算，並參考日本國立天文台資料；日出、日沒及月球時刻只提供至分鐘。節氣表同樣以臺灣時間列示，應以其原始欄位和頁面說明為準，不可把分鐘值當成秒級真值。

本專案將先採這條公開 PDF 路線進行研究比對與版本留存。每年保存來源 URL、發布／出版日期、頁碼、人工轉錄的雙人核對紀錄、標準化 UTC 值及 SHA-256；只有在完整逐項比對後，才更新驗證狀態。

### 2.4 API 路線（非必要）

若日後要自動下載資料集 A-A0087-003 的 CSV／API，CWA 平台規定須使用有效會員授權碼。這只影響自動化取得該資料集，不是本專案繼續研究、驗證或開發的前提。使用 API 時才需要把金鑰放在本機環境變數或 GitHub Actions Secret；不應要求使用者為目前的研究工作先設定 `CWA_API_KEY`。

**目前決策：不等待 API 金鑰；優先使用公開 CWA 年度日曆 PDF，並以 JPL DE442s 獨立計算交叉驗證。**

## 3. 目前資料來源決策

| 資料來源 | 目前角色 | 正式產品使用狀態 |
|---|---|---|
| JPL DE442s + Skyfield 1.55 | 節氣時刻計算來源 | 候選計算來源；仍須界定 ΔT／UTC 支援範圍 |
| HKO 24 節氣資料 | 獨立研究比對參考 | 授權未完成；不得直接作為商業產品資料 |
| CWA 年度日曆 PDF | 公開官方分鐘級交叉比對來源 | 可公開查閱；需依官網授權宣告標示來源並逐年核對 |
| CWA A-A0087-003 CSV/API | 可選的自動化資料來源 | 需會員授權碼；非目前必要條件 |

## 4. 已提交資料檔與使用邊界

- `data/candidate/solar_terms_1969_2026.json`：Skyfield 1.55 + JPL DE442s 生成的 1969–2026 年候選節氣事件，共 1,392 筆。此檔由獨立天文計算生成，不是 HKO／CWA PDF 的複製資料。1970–2011 年已有 1,008 項 HKO 日期級參考（1,007 項完全相符、1 項近午夜邊界例外），但仍缺該範圍逐年官方分鐘級時刻驗證；因此只可供研究預覽及測試，不可改名為正式資料集或宣稱完整驗收。SHA-256：`9eddfa662ab6fbbf44dc271becc3177394944aadc42b7cb4b4782d931df21879`。
- `web/tzdb-2026f.json`：IANA tzdb 2026f 的版本化時區轉換表，486 個 zone keys、19,648 個 transition records。由系統 TZif 資料生成，供瀏覽器以固定版本處理本地民用時間、DST gap/fold；SHA-256：`8dd0d666a1304e1620cd3f508a65b4805309156a9a2441d7282a9abe41b5f8f5`。
- 兩個資料檔均有 `.sha256` sidecar。瀏覽器研究預覽會顯示資料 SHA-256、版本與計算狀態。出生資料只在瀏覽器本機處理，不上傳伺服器。
- `index.html` 的確切時間四柱結果屬候選研究輸出；約略／時辰／未知出生時間已實作整個可能時間區間的年柱／月柱候選分析，54 組 Python／JavaScript parity 及表單測試通過；仍屬候選結果。正式資料集及商業授權尚未驗收。

## 5. 正式上線門檻

未完成下列事項前，不得將任何 HKO 或 CWA 參考資料標示為正式資料集：

1. 確認網站營運模式（非商業或商業）。
2. 完成對應資料來源的授權與歸屬標示。
3. 完成原始資料版本、下載日期、SHA-256 與轉換軌跡保存。
4. 完成跨年份、時區、閏秒及節氣邊界測試。
5. 完成 Python 與瀏覽器 JavaScript 的一致性測試。

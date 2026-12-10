# 資料來源授權與使用限制

更新日期：2026-12-10

本文件是初步來源與授權風險盤點，不構成法律意見，也不代表任何資料已取得商業使用授權。正式網站上線前，必須依實際營運模式完成授權審查。

## 1. 香港天文台（HKO）資料

### 1.1 研究用途與使用條件

本專案目前用 HKO 24 節氣日期／時間資料作為天文計算的獨立分鐘級比對參考。HKO 公布的節氣時刻為香港時間（UTC+8），其頁面說明天文資料參考 HM Nautical Almanac Office（英國）及 USNO（美國）。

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

候選資料集：A0087-003（24 節氣資料）。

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

### 2.3 API 存取與待辦

CWA API 下載需要有效 API 金鑰。金鑰不得寫入 Git、程式碼、文件或公開日誌；正式自動化應使用本機環境變數或 GitHub Actions Secret（例如 `CWA_API_KEY`）。

尚待完成：
- 取得合法 API 金鑰並成功下載原始資料。
- 核對資料集年份覆蓋範圍、是否包含歷史年份、未來年份及完整 24 節氣。
- 核對節氣名稱、時區、分鐘精度、閏秒說明及資料更新方式。
- 將原始 CSV、標準化資料、下載時間、資料集版本及 SHA-256 一併保存。
- 以 CWA 資料獨立比對 DE442s 計算結果，並與現有 HKO 研究樣本比較。

**目前狀態：正式資料來源候選；尚未完成下載、欄位驗證及計算交叉測試。**

## 3. 目前資料來源決策

| 資料來源 | 目前角色 | 正式產品使用狀態 |
|---|---|---|
| JPL DE442s + Skyfield 1.55 | 節氣時刻計算來源 | 候選計算來源；仍須界定 ΔT／UTC 支援範圍 |
| HKO 24 節氣資料 | 獨立研究比對參考 | 授權未完成；不得直接作為商業產品資料 |
| CWA A0087-003 | 開放資料來源候選 | 優先評估；待 API 金鑰、資料覆蓋與實測驗證 |

## 4. 正式上線門檻

未完成下列事項前，不得將任何 HKO 或 CWA 參考資料標示為正式資料集：

1. 確認網站營運模式（非商業或商業）。
2. 完成對應資料來源的授權與歸屬標示。
3. 完成原始資料版本、下載日期、SHA-256 與轉換軌跡保存。
4. 完成跨年份、時區、閏秒及節氣邊界測試。
5. 完成 Python 與瀏覽器 JavaScript 的一致性測試。

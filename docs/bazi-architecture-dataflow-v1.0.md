# 八字排命盤與分析系統 — 總體架構與資料流 v1.0 草案

- 文件狀態：Draft — 架構提案，待審閱；不是程式實作或正式驗收
- 建立日期：2026-12-21
- Repository：avelynkids/global-divination-research
- 基礎分支：docs/bazi-product-requirements-v1
- 上位需求：docs/bazi-product-requirements-v1.0.md
- 產品範圍決策：docs/bazi-only-product-scope-change-v1.0.md
- 變更邊界：本分支只新增本文件；不修改程式、公式、資料、測試、PR、其他分支或部署設定。

---

## 1. 目的與架構決策摘要

本文件將單一八字排命盤與分析產品拆分為可獨立驗收的資料、計算、規則、呈現及分析層，定義資料流、模組責任、依賴關係、版本與追溯契約。

### 1.1 核心架構決策

1. **分層而非單體計算：** 出生輸入、時間標準化、曆法／節氣、四柱、衍生欄位、大運、分析及呈現分層。
2. **核心計算純函式化：** 計算模組盡量採明確輸入、明確輸出、無隱藏狀態的 deterministic 函式；外部資料載入與 UI 副作用置於邊界。
3. **規則與程式分離：** 規則版本、參考資料版本、引擎版本各自識別；程式實作不得代替來源依據。
4. **結果逐欄位帶狀態：** 命盤不是單一成功／失敗旗標。每個欄位保留 verified、candidate、partial、ambiguous、unknown、unavailable 或 invalid_input 等狀態。
5. **時間不確定性先於排盤：** 只有可唯一標準化的 UTC instant 才能流入要求精確瞬間的模組；區間輸入須做區間推演，不可用中點代替。
6. **版本鎖定：** 每次計算固定一組 school/rule/dataset/engine/schema 版本，禁止在一次命盤內靜默切換版本。
7. **分析不回寫計算：** AI／詮釋層只讀取結構化結果，不得修正或補造計算欄位。
8. **先保留既有系統，再逐步模組化：** 目前 index.html 是整合熱點；本文件定義目標邊界，不授權立即重構。

### 1.2 本文件不代表

- 不代表目前程式已符合此目標架構。
- 不代表候選規則、節氣資料或衍生欄位已正式驗收。
- 不決定唯一八字流派。
- 不決定真太陽時、地方平太陽時或大運公曆交運的未決規則。
- 不授權合併 PR、重排分支、重構或部署。

---

## 2. 系統上下文與邊界

### 2.1 系統上下文

~~~mermaid
flowchart LR
  U[使用者] --> UI[八字排盤介面]
  UI --> IN[輸入驗證與標準化]
  IN --> CALC[固定計算引擎]
  CALC --> RES[結構化命盤結果]
  RES --> VIEW[命盤呈現與匯出]
  RES --> ANA[核准規則分析層]
  KNOW[來源／流派／規則／參考資料] --> CALC
  KNOW --> ANA
  TRACE[計算紀錄與版本清單] <--> CALC
  TRACE --> VIEW
~~~

### 2.2 產品內部範圍

| 範圍內元件 | 責任 | 不負責 |
|---|---|---|
| 使用者介面 | 收集出生資料、規則選擇、顯示狀態與結果 | 自行推算干支或分析 |
| 輸入／標準化 | 驗證日期、時間精度、時區及位置資料 | 猜測缺失出生時間 |
| 曆法／節氣 | 依固定版本解析曆法日期、節氣事件及時間邊界 | 決定某流派如何解釋命盤 |
| 四柱引擎 | 依選定規則計算年、月、日、時柱 | 自行決定未選定規則 |
| 衍生欄位 | 計算十神、藏干、納音、旬空、長生、統計等 | 把不同流派混成一套 |
| 大運／歲運 | 依選定版本執行方向、序列、起運及歲運模組 | 在規則未定時補出交運日期 |
| 分析資料層 | 管理來源、流派、規則、詮釋與現代推論 | 將未查證主張標示為古籍定論 |
| AI 分析介面 | 依核准結構化資料產生說明 | 計算、補值或變更規則 |
| 結果／追溯 | 顯示結果、狀態、版本、來源、計算軌跡 | 隱藏候選狀態 |
| 匯出 | 提供可重現的 JSON 結果 | 匯出未揭露的推測值 |

### 2.3 明確排除的系統邊界

- 不接入其他命理／占術系統。
- 不建立隨機抽取或隨機起卦服務。
- 不將第三方 AI 服務視為計算引擎。
- 未經另行批准，不建立雲端出生資料儲存或使用者帳戶系統。

---

## 3. 邏輯分層架構

~~~mermaid
flowchart TB
  subgraph L1[Presentation Layer]
    FORM[出生資料表單]
    CHART[四柱與衍生欄位檢視]
    SOURCE[來源／規則／版本檢視]
    EXPORT[JSON 匯出]
  end
  subgraph L2[Application Orchestration]
    VALID[輸入驗證]
    PLAN[計算計畫與版本鎖定]
    PIPE[依賴排序／部分結果協調]
    STATUS[狀態與錯誤彙整]
  end
  subgraph L3[Domain Calculation]
    TIME[時間與曆法標準化]
    SOLAR[節氣事件]
    FOUR[四柱]
    DERIVE[衍生欄位]
    LUCK[大運／歲運]
  end
  subgraph L4[Knowledge and Reference]
    SCHOOL[流派目錄]
    RULE[規則版本]
    SOURCEW[來源見證]
    DATA[參考資料集]
    INTERP[詮釋資料]
  end
  subgraph L5[Evidence and Quality]
    TRACE[計算軌跡]
    TEST[測試案例]
    REVIEW[審查紀錄]
    MANIFEST[版本清單／校驗值]
  end
  FORM --> VALID --> PLAN --> PIPE
  PIPE --> TIME --> SOLAR --> FOUR
  FOUR --> DERIVE
  FOUR --> LUCK
  DERIVE --> STATUS
  LUCK --> STATUS
  STATUS --> CHART
  STATUS --> EXPORT
  SCHOOL --> PLAN
  RULE --> PLAN
  SOURCEW --> RULE
  DATA --> TIME
  DATA --> SOLAR
  DATA --> DERIVE
  RULE --> DERIVE
  RULE --> LUCK
  INTERP --> SOURCE
  STATUS --> TRACE
  PLAN --> TRACE
  TRACE --> EXPORT
~~~

### 3.1 Presentation Layer

- 只負責輸入、呈現、互動與匯出。
- UI 不應自行複製計算公式。
- 欄位顯示必須讀取模組狀態及來源標籤。
- 選擇流派／規則時顯示其適用範圍與狀態。
- 候選結果與正式結果在視覺及文字上清楚區分。
- 若未來將單頁拆成多模組，先以現有 UI smoke test 建立行為基線。

### 3.2 Application Orchestration

- 將使用者輸入轉成明確的計算請求。
- 檢查必要輸入與可用規則版本。
- 產生不可在計算中途變動的版本 manifest。
- 按依賴順序執行模組。
- 容許可獨立計算的欄位部分成功。
- 彙整欄位狀態與原因，不把部分結果偽裝成完整命盤。

### 3.3 Domain Calculation

- 不直接讀取 DOM、localStorage、網路或 UI 狀態。
- 對同一輸入與同一版本回傳同一結果。
- 明確區分輸入不足、規則未開放、資料缺失、歧義及程式錯誤。
- 每個計算模組有自己的規則與資料依賴，不從其他模組隱式讀取全域變數。

### 3.4 Knowledge and Reference

- 來源見證、歷史主張、操作規則、規則版本、參考資料與詮釋資料分開儲存。
- 原典轉錄、版本差異及來源定位不應只存在程式註解。
- 候選資料必須攜帶 candidate 狀態及限制說明。
- 參考資料變更要有版本與完整性識別，不以覆寫方式抹去舊版。

### 3.5 Evidence and Quality

- 計算軌跡與測試案例不是同一資料。
- 測試通過不能代替來源校勘；來源存在也不能代替程式測試。
- 每次正式發布要有模組審查紀錄與版本清單。
- CI 必須保留既有測試並增量新增回歸案例。

---

## 4. 端到端資料流

### 4.1 主流程

~~~mermaid
flowchart TD
  A[原始出生資料] --> B{輸入完整且格式有效?}
  B -- 否 --> B1[回傳欄位錯誤／要求補充]
  B -- 是 --> C[時間精度與曆法標記]
  C --> D[時區／DST／歷史 offset 解析]
  D --> E{能否唯一定位瞬間?}
  E -- 是 --> F[標準化 UTC instant]
  E -- 否 --> G[保留時間區間或未知狀態]
  F --> H[依規則版本建立計算計畫]
  G --> H
  H --> I[節氣／曆法資料查詢]
  I --> J[年柱／月柱計算]
  H --> K[日柱計算]
  J --> L[四柱整合]
  K --> L
  L --> M[時柱計算／完整性檢查]
  M --> N[四柱結果與逐欄位狀態]
  N --> O[衍生欄位模組]
  N --> P[大運模組]
  O --> Q[命盤結果組裝]
  P --> Q
  Q --> R[來源／版本／計算軌跡附加]
  R --> S[結果呈現／JSON 匯出]
  R --> T[核准的傳統分析]
~~~

注意：圖示為邏輯流程。實際執行時，日柱、年／月柱及時柱的先後依賴應由模組契約決定；不可僅依圖形排列推定程式順序。時間區間輸入應由 orchestration 層對必要範圍執行多個候選情境或區間分析，不能將未知時間轉成單一 instant。

### 4.2 階段輸入與輸出

| 階段 | 輸入 | 輸出 | 阻斷條件 |
|---|---|---|---|
| A. 原始輸入 | 日期、時間、精度、曆法、地點、時區 | BirthInput | 日期格式或必填欄位無效 |
| B. 時間標準化 | BirthInput、tzdb／曆法版本 | NormalizedBirthTime 或時間區間 | DST gap 未解決、fold 未選擇、時區未知 |
| C. 計算計畫 | 標準化資料、school/rule manifest | CalculationPlan | 規則版本不存在或未允許執行 |
| D. 節氣資料 | UTC instant／時間區間、節氣資料集 | 節氣事件及相鄰節 | 日期超出資料覆蓋或節氣邊界不確定 |
| E. 四柱 | 日期時間、節氣、日界與時柱規則 | FourPillarsResult | 相關輸入不足或規則未驗收 |
| F. 衍生欄位 | 四柱欄位、衍生規則與參考資料 | DerivedFieldsResult | 所需柱位不唯一或資料未開放 |
| G. 大運／歲運 | 四柱、出生瞬間、指定傳統欄位及規則 | LuckResult | 起運規則未驗收、缺少必要欄位 |
| H. 結果組裝 | 各模組結果與狀態 | ChartResult | 不應因單一非核心模組失敗而丟棄所有結果 |
| I. 分析 | ChartResult、核准詮釋資料 | InterpretationResult | 依據欄位不合格或詮釋資料未核准 |
| J. 匯出 | ChartResult、manifest、trace | JSON | schema 不相容或敏感資料匯出未提示 |

### 4.3 時間區間處理

對約略時間、時間區間或只知時辰：

1. 把使用者提供的精度轉成明確區間，並保留原始描述。
2. 依指定時區與歷史 offset 規則，判斷區間是否可唯一映射到 UTC。
3. 檢查區間是否跨越立春、十二節、日界、時辰邊界、DST gap/fold 或其他規則邊界。
4. 對會改變的欄位分別回傳候選結果；對整個區間都一致的欄位可回傳穩定值。
5. 不任選中點、不挑選「較合理」命盤、不由 AI 決定哪一個結果是真的。
6. 下游模組若要求唯一欄位，遇到多解時標示 ambiguous 或 unavailable。

---

## 5. 計算依賴圖與模組契約

### 5.1 主要依賴圖

~~~mermaid
flowchart TD
  IN[BirthInput] --> NORM[時間／曆法標準化]
  NORM --> UTC[UTC instant 或時間區間]
  UTC --> SOLAR[節氣事件與相鄰節]
  UTC --> DAY[日柱]
  UTC --> HOUR[時支判定]
  SOLAR --> YM[年柱／月柱]
  DAY --> HOURP[時干／時柱]
  HOUR --> HOURP
  YM --> FOUR[四柱整合]
  DAY --> FOUR
  HOURP --> FOUR
  FOUR --> TG[透干十神]
  FOUR --> HS[藏干]
  HS --> HSTG[藏干十神]
  FOUR --> NY[納音]
  FOUR --> XK[旬空]
  FOUR --> GROW[十二長生]
  FOUR --> ELEM[五行表層計數]
  FOUR --> LUCK[大運候選]
  SOLAR --> LUCK
  LUCK --> YEAR[歲運候選]
  FOUR --> ANALYSIS[核准分析]
  TG --> ANALYSIS
  HS --> ANALYSIS
  HSTG --> ANALYSIS
  NY --> ANALYSIS
  XK --> ANALYSIS
  GROW --> ANALYSIS
  ELEM --> ANALYSIS
  LUCK --> ANALYSIS
~~~

圖中依賴是概念關係。具體規則可能只依賴部分欄位；例如大運是否需要性別欄位、採何種順逆規則，必須由選定規則版本定義，不可由通用架構硬編碼。

### 5.2 模組契約

| 模組 ID | 模組 | 必要輸入 | 輸出 | 主要依賴 | 當前成熟度提示 |
|---|---|---|---|---|---|
| M-IN | BirthInput | 使用者輸入 | 原始輸入物件 | UI schema | 需求規格待實作核對 |
| M-TIME | BirthTimeNormalization | 日期、時間精度、時區、曆法 | UTC instant／區間／錯誤狀態 | tzdb、曆法規則 | 既有程式與測試；須刷新審查 |
| M-SOLAR | SolarTerms | instant／範圍、資料版本 | 節氣事件、相鄰節、精度 | DE442s／Skyfield 候選資料及外部參考 | 候選資料；授權及歷史覆蓋仍有缺口 |
| M-YM | YearMonthPillars | 節氣事件、年界／月界規則 | 年柱、月柱 | M-SOLAR、干支參考資料 | 候選實作，須規則與資料驗收 |
| M-DAY | DayPillar | 日期／日界規則 | 日柱 | JDN／六十甲子錨點 | 有實作與測試；仍需來源及邊界審查 |
| M-HOUR | HourPillar | 日干、時支、五鼠遁規則 | 時柱 | M-DAY、時間標準化 | 有實作與測試；仍需規則審查 |
| M-4P | FourPillars | 年、月、日、時柱結果 | 四柱組合及欄位狀態 | M-YM、M-DAY、M-HOUR | 有整合資產；需刷新 parity 與部分結果 |
| M-TG | VisibleTenGods | 日干、各柱天干、映射規則 | 透干十神 | M-4P、十神表 | 候選顯示與映射；原典校勘未完整 |
| M-HS | HiddenStems | 地支、藏干資料版本 | 藏干序列 | M-4P、來源見證 | 單一掃描見證；未完成跨版本校勘 |
| M-HSTG | HiddenStemTenGods | 日干、藏干、十神映射 | 藏干十神 | M-HS、M-TG 規則 | 衍生候選；非藏干原文直接提供 |
| M-REF | ReferenceData | 干支、所選對照表版本 | 納音、旬空、長生等查表值 | 參考資料集 | 候選資料；各表需獨立審查 |
| M-ELEM | ElementCounts | 已知柱位、指定計數口徑 | 表層五行出現次數 | M-4P | 候選口徑；不得稱旺衰 |
| M-LUCK | MajorLuck | 月柱、出生瞬間、指定規則欄位、相鄰節 | 順逆、干支序列、起運間隔／年齡 | M-4P、M-SOLAR | 候選；公曆交運日期未實作 |
| M-ANALYSIS | Interpretation | 合格 ChartResult、規則及來源 | 帶證據標籤的說明 | 各已驗收模組、詮釋資料 | 尚未視為整體已開放 |
| M-EXPORT | Export | ChartResult、manifest、trace | JSON | 全部結果資料 | schema 待獨立定義與測試 |

### 5.3 模組狀態傳遞

- 下游模組必須檢查其實際依賴欄位，而非只檢查整張命盤的總狀態。
- 若輸入欄位是 candidate，下游輸出不得被標成 verified。
- 若依賴欄位 ambiguous，下游需要唯一值時應回傳 ambiguous，不可自行選值。
- 若某模組 unavailable，其他不依賴它的模組仍可執行。
- 分析模組只能引用其所需欄位均達到該分析規則要求的狀態。
- 狀態升級需有審查紀錄，不得因程式測試通過自動把 candidate 改為 verified。

---

## 6. 版本鎖定與計算 manifest

### 6.1 每次計算的版本 manifest

建議每次計算固定記錄：

| 欄位 | 說明 |
|---|---|
| calculation_id | 本次計算唯一識別碼 |
| schema_version | 輸入／輸出 schema 版本 |
| engine_version | 計算引擎版本或 commit |
| application_version | 應用程式版本 |
| school_id | 選定流派；若尚無明確歸屬，記錄候選規格識別 |
| rule_set | 各模組 rule_id 與 rule_version |
| dataset_manifest | 節氣、干支、藏干及其他參考資料版本與 hash |
| calendar_config | 輸入曆法及轉換版本 |
| timezone_config | IANA zone、offset、tzdb 版本及 DST 處理 |
| location_config | 地名／座標與精度、資料來源 |
| time_precision | exact／approximate／range／shichen_only／unknown |
| correction_policy | 真太陽時等校正選項；未採用也應明示 |
| generated_at | 計算執行時間；不可用它替代出生時間 |
| trace_id | 計算軌跡識別 |
| result_status | 各欄位狀態，不只單一總狀態 |

### 6.2 版本不可變原則

- 同一 calculation_id 不得在執行中途更換規則或參考資料。
- 修訂規則需建立新 rule_version；修正程式需建立新 engine_version。
- 參考資料修訂需產生新 dataset version 與完整性 hash。
- 新版本不能覆寫舊版本的計算紀錄。
- 舊命盤如要重算，建立新的 calculation_id，並保留舊結果及新舊差異。
- 版本不相容時明確拒絕計算或標示 unavailable，不自動選取「最新」規則。

---

## 7. 建議資料契約（概念 schema）

以下是架構層級的概念契約，不是已發布的 API schema，也不應直接複製成程式實作。欄位名稱須在實作前與現有程式核對。

### 7.1 計算請求

~~~json
{
  "schema_version": "bazi-input-v1",
  "birth": {
    "date_raw": "YYYY-MM-DD",
    "calendar": "gregorian",
    "time_raw": null,
    "time_precision": "unknown",
    "timezone": {
      "iana_id": null,
      "user_supplied_offset": null
    },
    "location": {
      "name_raw": null,
      "latitude": null,
      "longitude": null,
      "precision": "unknown"
    }
  },
  "selection": {
    "school_id": null,
    "rule_set": {},
    "time_correction_policy": "none"
  }
}
~~~

示例中的日期及空值僅表示資料結構；不代表系統可在沒有實際日期、時區或規則時完成命盤。

### 7.2 模組結果

~~~json
{
  "module_id": "year_pillar",
  "value": null,
  "status": "unavailable",
  "reason_codes": ["RULE_VERSION_NOT_SELECTED"],
  "input_refs": ["normalized_birth_time"],
  "rule_ref": null,
  "dataset_refs": [],
  "trace_ref": null
}
~~~

### 7.3 整體命盤結果

~~~json
{
  "schema_version": "bazi-chart-v1",
  "calculation_id": "example-only",
  "manifest": {},
  "birth_input_ref": "birth-input",
  "normalized_time_ref": "normalized-time",
  "pillars": {
    "year": {},
    "month": {},
    "day": {},
    "hour": {}
  },
  "derived_fields": {},
  "major_luck": {},
  "interpretations": [],
  "field_statuses": {},
  "trace_ref": "trace"
}
~~~

### 7.4 錯誤與原因碼

建議先建立穩定原因碼，再由 UI 映射中文說明：

- INVALID_DATE
- CALENDAR_UNSUPPORTED
- TIMEZONE_REQUIRED
- TIMEZONE_UNKNOWN
- DST_GAP
- DST_FOLD_AMBIGUOUS
- TIME_PRECISION_INSUFFICIENT
- TIME_INTERVAL_CROSSES_BOUNDARY
- LOCATION_PRECISION_INSUFFICIENT
- RULE_VERSION_NOT_SELECTED
- RULE_NOT_APPROVED
- DATASET_OUT_OF_RANGE
- SOURCE_REVIEW_INCOMPLETE
- DEPENDENCY_AMBIGUOUS
- MODULE_NOT_IMPLEMENTED
- SCHEMA_VERSION_UNSUPPORTED
- ENGINE_ERROR

正式原因碼清單需與既有 Python／JavaScript 錯誤處理核對後再定案。

---

## 8. 計算軌跡與證據追溯

### 8.1 軌跡事件建議欄位

- trace_id、calculation_id、module_id
- step_index、step_name、timestamp（執行時間）
- input_digest 與必要的非敏感中間值
- rule_id、rule_version、engine_version
- dataset_id、dataset_version、hash
- boundary_check 與判定依據
- output_digest、field_status
- reason_code、error details
- source_ref（若此步驟依賴特定來源或規則）

### 8.2 追溯鏈

~~~text
Chart field
  → Calculation module
  → Engine implementation/version
  → Rule ID/version
  → School / text edition (when applicable)
  → Source witness / citation location
  → Reference dataset/version/hash
  → Input fields and normalization decisions
  → Test cases and review record
~~~

### 8.3 隱私與紀錄最小化

- 不在公開 CI log、Git commit、測試報告或分析服務中放入真實使用者出生資料。
- 使用合成或已去識別化測試案例。
- trace 預設不保存不必要的個資；需重現時計算必要的輸入摘要與版本資訊。
- 若未來提供雲端保存，另訂同意、保存期限、刪除、存取控制及備份政策。
- 匯出包含出生資料時，介面需提示使用者。

---

## 9. 既有程式與目標架構映射

本節是依現有專案基線與 PR 依賴分析整理的初步映射，不是最新逐行程式審查。需在下一階段重新核對檔案、函式、介面及實際分支狀態。

| 現有路徑／資產 | 目標層 | 初步責任映射 | 注意事項 |
|---|---|---|---|
| engine/birth_time.py | 時間標準化 | 出生時間與精度處理 | 核對時區資料版本及輸入契約 |
| engine/day_boundary.py | 時間／日界規則 | 日界判定 | 規則版本與來源仍需審查 |
| engine/solar_terms.py | 曆法／節氣 | 節氣計算 | 與候選資料及授權政策一致 |
| engine/calendar_pillars.py | 四柱／曆法 | 年月柱整合 | 年界、月界規則須可注入與版本化 |
| engine/sexagenary_day.py | 四柱／日柱 | 日柱計算 | 錨點與序列測試 |
| engine/hour_pillar.py | 四柱／時柱 | 時柱計算 | 依賴日干及時支 |
| engine/bazi_day_hour.py | 四柱整合 | 日時柱協調 | 避免重複或隱式日界邏輯 |
| engine/bazi_chart.py | 應用協調 | 命盤整合 | 應評估是否承擔過多責任 |
| engine/ten_god.py | 衍生欄位 | 十神映射 | 需與規則版本及資料表分離 |
| data/stems.json | 參考資料 | 天干資料 | 核對 schema、來源及版本 |
| data/ten_god_mapping.json | 參考資料 | 十神映射 | 候選／正式狀態須明確 |
| web/major-luck.mjs（PR #6 堆疊分支） | 大運 | 大運候選計算 | 不在 main 基線；交運日期未完成 |
| web/bazi-reference-data.mjs（PR #6 堆疊分支） | 參考資料 | 基礎對照表 | 逐表來源審查 |
| web/ten-god.mjs（PR #3 堆疊分支） | 衍生欄位 | 透干十神 | 依賴堆疊分支，不可視為 main 已有 |
| web/hidden-stems.mjs（PR #5 堆疊分支） | 衍生欄位 | 藏干候選資料 | 單一來源見證 |
| web/hidden-stem-ten-gods.mjs（PR #5 堆疊分支） | 衍生欄位 | 藏干十神衍生 | 依賴十神及藏干 |
| index.html | Presentation／composition | 表單、計算呼叫與顯示 | 高度整合熱點；先盤點再重構 |
| tests/*.py | 品質層 | Python 單元與整合測試 | 不得刪改既有案例來消除失敗 |
| scripts/validate_index_ui_smoke.mjs（PR 堆疊） | 品質層 | UI smoke | 目前為多模組整合檢查熱點 |
| .github/workflows/*.yml | 品質／發布 | CI、資料驗證與 Pages | 部署 ref 與 workflow 權限需另行審查 |

### 9.1 既有架構風險

- index.html 同時承載多個 UI 與計算整合責任，是明顯耦合點。
- PR #2–#6 採堆疊式依賴；不能只 cherry-pick 下游模組而忽略上游契約。
- Python 與瀏覽器 JavaScript 存在跨實作 parity 需求；必須明確定義共同支援範圍。
- 候選節氣資料、藏干見證、十神映射及大運候選的證據狀態不同，不能只用「已加入網站」代表已驗收。
- PR #2 的 CI 寫入權限及 PR #4 手動部署 ref 保護是已知審查項目；本架構文件不修改 workflow，也不宣稱風險已修復。

### 9.2 漸進式模組化建議

1. 先建立目前 UI 與計算行為的測試基準。
2. 明確定義輸入／輸出 schema 與模組依賴。
3. 把計算核心從 DOM 與 UI 狀態中隔離；先新增 adapter，不立即刪除舊路徑。
4. 將規則版本與資料版本由隱式常數改為明確配置；每次變更保留舊測試。
5. 將 UI 分區組件化，維持相同輸出及 smoke test。
6. 每次只遷移一個模組，做 parity、回歸及差異檢查。
7. 在所有依賴及測試通過後，才評估移除重複路徑；移除需另行批准。

---

## 10. 故障隔離與降級策略

| 故障／限制 | 系統行為 | 不允許的行為 |
|---|---|---|
| 時區未知 | 阻止依賴精確 instant 的欄位；顯示原因 | 自動使用裝置時區 |
| DST fold 未消歧 | 保留兩個可能 instant 或要求明確選擇 | 默認選其中一個 |
| 時間區間跨立春／節氣 | 回傳受影響欄位多解 | 只顯示一套四柱 |
| 節氣資料超出覆蓋 | 對相關欄位 unavailable | 外推並標為正式 |
| 某規則版本未核准 | 顯示候選或停止正式計算 | 默認採用最新候選 |
| 藏干資料缺少來源審查 | 可在研究區標示 candidate | 在正式分析中當作 verified |
| 大運缺少必要欄位 | 保留四柱，停止大運欄位 | 推測方向或交運日期 |
| AI 服務不可用 | 保留命盤計算結果 | 為了完整而改用 AI 代算 |
| 單一衍生模組錯誤 | 只標記該模組失敗 | 丟棄無依賴關係的有效欄位 |
| JSON schema 不相容 | 拒絕匯出或提供明確版本錯誤 | 靜默刪除欄位或改寫舊 schema |

---

## 11. 安全、隱私與部署邊界

- v1 優先採瀏覽器端計算，不把出生資料送往不必要的服務。
- UI 與計算核心之間採明確資料物件，不依賴 DOM 值作隱式計算輸入。
- CI 使用合成測試資料；不將真實命盤上傳為 fixture。
- workflow 權限採最小權限；外部 PR 不取得寫入 token。
- Pages 部署只應由明確核准的 ref 觸發；現有 workflow 需獨立審查與修正，不在本文件中視為已完成。
- 第三方 Actions、節氣資料、地理資料及 AI 服務均須記錄授權與版本。
- 未經明確決策，不新增付費服務、雲端資料庫、帳戶或出生資料同步。
- 對外發布的候選資料必須清楚標示候選狀態及覆蓋範圍。

---

## 12. 架構驗收與測試策略

### 12.1 架構級驗收條件

- 每個模組有明確輸入、輸出、依賴及狀態契約。
- 不存在 UI／AI 直接計算正式四柱的路徑。
- 每次計算有不可變版本 manifest。
- 時間精度與不確定性可沿整條資料流傳遞。
- 候選上游欄位不會在下游被升格為 verified。
- 單一模組失敗不會污染無依賴模組。
- Python／JavaScript parity 的共同範圍及例外有文件。
- 每個正式欄位能回溯至規則、來源、資料集、引擎與測試。
- JSON 匯出包含 schema、欄位狀態及版本資訊。
- 隱私與部署邊界有可測試的檢查。

### 12.2 建議測試

| 測試層 | 案例 |
|---|---|
| Schema | 必填、未知欄位、錯誤型別、舊版 schema |
| 時間標準化 | 時區、DST gap/fold、歷史 offset、時間區間 |
| 邊界傳遞 | 立春、十二節、日界、時辰邊界 |
| 模組契約 | 缺依賴、candidate 依賴、ambiguous 依賴 |
| Determinism | 相同 manifest 重複計算結果一致 |
| Parity | Python／JS 同一 golden cases 結果一致 |
| 隔離 | 一個衍生模組錯誤不影響其他模組 |
| Trace | 每個輸出欄位可追至計算步驟及版本 |
| Export | JSON 可驗證、可重建、狀態不遺失 |
| Privacy | 出生資料不送出非必要網路請求 |
| Regression | 保留所有既有測試並增加回歸案例 |

### 12.3 不可混淆的驗收層級

- 架構文件完成 ≠ 架構已實作。
- 程式測試通過 ≠ 傳統來源校勘完成。
- 文獻來源存在 ≠ 規則已形式化。
- 規則形式化 ≠ 程式實作正確。
- 計算可重現 ≠ 命理預測具科學效度。
- 網站可顯示候選欄位 ≠ 該欄位已正式驗收。

---

## 13. 實施順序建議

本節是架構實施建議，不是合併或重構授權。

1. **A0 — 架構／資料契約審閱：** 確認分層、欄位狀態、manifest 與資料流。
2. **A1 — 現況介面盤點：** 對照現有 Python、JavaScript、HTML、JSON、CI 與 PR stack，確認真實函式契約。
3. **A2 — Schema 草案：** 定義 input、normalized time、module result、chart result、manifest、trace 的 JSON schema。
4. **A3 — 時間與曆法邊界：** 明確時間精度、DST、日界、節氣資料覆蓋及候選狀態。
5. **A4 — 四柱模組契約：** 分離年／月／日／時柱輸入輸出與規則版本。
6. **A5 — 衍生模組契約：** 依賴圖逐項建立十神、藏干、參考資料等契約。
7. **A6 — 大運規格：** 先解決規則與起運／交運的來源問題，再決定正式計算界面。
8. **A7 — 分析資料界面：** 建立欄位引用、來源引用、證據標籤及 AI read-only 契約。
9. **A8 — 漸進式實作與驗收：** 一個模組一個 feature branch，新增測試、保留既有行為、逐項驗收。

---

## 14. 待決策事項

| ID | 問題 | 影響 |
|---|---|---|
| ARCH-D01 | 是否以瀏覽器端為 v1 唯一正式執行環境，Python 作研究／驗證引擎？ | 決定唯一計算來源及跨端 parity 策略 |
| ARCH-D02 | school_id 是否必須在四柱基礎層指定，或僅部分規則模組需要？ | 避免將尚未確認流派歸屬的基礎算法硬綁流派 |
| ARCH-D03 | 出生地是否為 v1 必填，或只在選用時間校正規則時要求？ | 影響輸入表單與地理資料需求 |
| ARCH-D04 | 候選結果是否在一般使用者介面顯示，或僅研究模式可見？ | 影響 UI 與風險隔離 |
| ARCH-D05 | 計算軌跡在瀏覽器端暫存、下載，或未來可選擇保存？ | 影響隱私、追溯及儲存設計 |
| ARCH-D06 | 首版是否只支援公曆輸入？ | 影響曆法轉換及測試範圍 |
| ARCH-D07 | 真太陽時／地方平太陽時是否列為後續可插拔時間轉換模組？ | 影響時間標準化界面 |
| ARCH-D08 | 是否需要多規則版本並列比較介面？ | 影響計算計畫及結果呈現複雜度 |

未決事項不得由架構文件自行決定。若未決項目不影響當前模組，可先保留可擴充界面，但不應提前實作未批准功能。

---

## 15. 結論

目標架構應以出生資料標準化為入口，以版本鎖定的固定計算引擎為核心，以逐欄位狀態、來源見證、規則版本、參考資料及計算軌跡作為可信度基礎；衍生欄位、大運與分析都只能依賴明確且合格的上游結果。

最重要的工程原則是：**任何一個命盤欄位都不能脫離其輸入、規則、來源、資料集、引擎版本與測試證據而單獨存在。**

**文件狀態：v1.0 架構草案，待審閱。此文件未修改程式、公式、資料、測試、PR 或部署設定，也不代表架構已實作或任何模組已正式驗收。**

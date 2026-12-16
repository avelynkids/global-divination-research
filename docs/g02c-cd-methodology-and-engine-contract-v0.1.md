# G02-C 研究方法與獨立評估引擎規格 v0.1

建立日期：2026-12-16  
狀態：**研究／工程規格草案；尚未完成規則核准、程式實作或測試驗收。**  
決策：採用 C＋D；保留 NTL-9900014380 原典支線。

## 1. 決策紀錄

使用者已決定：
- G02-C 改採「概念與規則研究 → 獨立案例驗證 → 分類引擎」的研究路徑。
- 用神純雜判斷改為獨立評估模組，不直接控制整個格局判斷。
- 保留原先指定的 B 版工作底本：國立臺灣圖書館典藏《淵海子平子平真詮 v.2》，秦慎安校勘，文明書局，1926 年，館藏識別 NTL-9900014380。
- 不安排人工逐字校對。機器辨讀不確定之處必須標記，不得猜補。
- 不得把其他版本或電子轉錄的案例冒充為 B 版原典案例。
- G02 未完成驗收前不得進入 G03。

## 2. 版本治理差異（必須公開，不得暗中合併）

既有文件 `docs/ziping-zhenquan-month-command-rule-ledger-v0.1.md` 及候選目錄 `data/research/ziping-zhenquan-month-command-candidates.v0.1.json`，目前將中國國家圖書館掃描識別 NLC416-13jh002326-46443 列為唯一正式 v1 文字見證，並將 NTL-9900014380 列為比較參照。

本決策則將 NTL-9900014380 指定為 G02-C 工作底本。兩項紀錄存在治理差異，不能在未留下版本決策紀錄前宣稱已完成全專案底本政策遷移。

本文件採以下過渡政策：
1. G02-C 的研究工作底本按使用者決策記錄為 NTL-9900014380。
2. NLC416-13jh002326-46443 僅保留為另一份書目／影像見證，不得與 NTL 影像逐頁混接。
3. 既有台帳的歷史內容不在本次修改中覆寫。
4. 正式採納 G02-C 規則前，必須建立明確的 source-policy decision record，說明 NTL 工作底本與既有 NLC 正式基準的適用範圍、版本關係及是否需要更新全專案政策。
5. 若無法確認兩份掃描是否為相同印次／版次／校勘狀態，保留為不同 witness，不推定等同。

## 3. 研究架構：C＋D

### C1 — 概念與規則研究

目標：先釐清「用神純雜」在指定《子平真詮》文本脈絡中的用語、判斷對象、條件及適用邊界，不以五個尚未成功擷取的案例作為唯一研究入口。

每一條候選規則須記錄：
- rule_id、規則名稱及精確命題；
- 原文／轉錄文字及 witness_id；
- 書內印刷頁碼、PDF 頁碼或 image_id；
- 機器辨讀引擎、版本、設定及原始輸出；
- OCR 引擎間差異、文字信心資訊及影像品質限制；
- 規則抽取者／方法版本（自動流程版本）；
- 證據類型：primary_scan、machine_transcription、secondary_transcription、research_inference；
- 規則狀態：candidate_rule、machine_supported、source_uncertain、rule_conflict、verified_rule；
- 不適用情況、缺少條件及反例需求。

不得先假定「純」與「雜」具有可直接量化的分數，也不得自行建立古籍未明示的優先序、權重或門檻。

### C2 — 獨立案例驗證

案例來源分開管理，至少使用以下欄位：
- case_id；
- case_origin（NTL_primary_scan、other_edition、secondary_transcription、constructed_test）；
- witness_id；
- source_locator（印刷頁碼、PDF 頁碼、影像識別）；
- transcription_status；
- input_facts；
- rule_ids；
- expected_result；
- expected_reason_codes；
- uncertainty_notes；
- permitted_use。

案例集分層：
1. NTL 原典案例：只有從指定 B 版擷取且機器辨讀達到專案門檻者，才能標記為 NTL 原典案例。不得以其他版本補缺。
2. 其他版本案例：可作比較研究，必須保留獨立 witness_id，不能併入 NTL 原典案例集。
3. 次級轉錄案例：僅供搜尋與提出假說，不可直接成為正式規則的唯一依據。
4. 人工構造測試案例：只測試程式邊界與狀態處理，不可標示為古籍案例或傳統例證。

五個先前指定的 B 版案例仍是待取得資料，不得以新案例取代其身分。新案例可擴充驗證集，但不能宣稱已完成原先五案例核實。

### C3 — 規則驗證與分類引擎

引擎只消費已版本化的規則資料與結構化命盤輸入，不自行生成規則。每個結果必須可追溯到 rule_id、rule_version、witness_id、case_id 及程式版本。

## 4. D — 獨立評估模組契約

G02-C 不直接覆寫月令初始取用、格局名稱或 G02-A／G02-B 結果。它只輸出一份獨立評估紀錄，供上層整合器在規則核准後使用。

建議資料介面（v0.1，尚非既有實作）：

```json
{
  "module": "G02-C",
  "module_version": "0.1.0",
  "status": "undetermined",
  "classification": null,
  "candidate_classifications": [],
  "rule_refs": [],
  "source_refs": [],
  "case_refs": [],
  "reason_codes": [],
  "uncertainties": [],
  "limitations": [],
  "trace": []
}
```

允許狀態：
- `determined`：規則已核准、必要輸入齊全、唯一結果通過測試。
- `multiple_candidates`：現有已核准規則支持多個候選，無法唯一裁決。
- `undetermined`：證據或規則不足，不能作分類。
- `insufficient_source`：所需原典或文字見證不可讀／未完成機器辨讀。
- `insufficient_input`：必要命盤欄位缺失。
- `rule_conflict`：已核准規則或來源間存在未解決衝突。
- `not_implemented`：規則或程式尚未實作。

只有 `determined` 可以輸出正式 classification。其他狀態 classification 必須為 null；若有候選，只能列在 candidate_classifications 並標示其非正式性。

## 5. 無人工校對的機器辨讀政策

全自動流程應保存原始影像及可重現的處理紀錄：
1. 對指定 NTL PDF 建立檔案雜湊、頁數及影像中繼資料。
2. 以頁面影像而非整份 PDF 長任務為主要處理單位。
3. 先定位印刷頁碼，再記錄 PDF 頁碼與影像識別；不可把 PDF 第 24 頁等同印刷頁碼「二四」。
4. 使用至少兩個獨立 OCR／文字辨讀流程；保存原始逐字輸出及模型／引擎版本。
5. 比較輸出，標記不一致字元、低信心字元、缺字、疑似異體字及版面切分錯誤。
6. 以固定的自動門檻產生 machine_supported 或 machine_uncertain 狀態；門檻必須版本化，不能臨時為個案調整。
7. 不確定文字不得自動補全；保留原圖座標、候選字串及差異。
8. 所有 OCR 結果均不得標示為人工校勘或原典逐字核定。

重要限制：多個 OCR 引擎一致只表示機器輸出一致，不能單獨證明文字正確。沒有人工校對時，專案只能宣稱「機器辨讀達到指定門檻」，不得宣稱「逐字校勘完成」。若使用者不接受人工校對，則須以較嚴格的機器門檻、影像保留及不確定狀態作為替代控制。

## 6. 不得混入的規則

- 不得以其他子平流派的旺衰扶抑公式補足本模組。
- 不得把調候、歲運或其他模組的判斷混進 G02-C，除非另有明確核准的規則依據。
- 不得由「純／雜」自行推導吉凶、命運事件或科學預測能力。
- 不得把案例中的傳統詮釋直接當成程式規則。
- 不得把研究者的現代分類推論標示為古籍原文。

## 7. 工程拆分與測試要求

建議實作拆分（路徑為提案，尚未建立程式）：
- `engine/g02c_models.py`：型別、狀態、來源與結果模型。
- `engine/g02c_source_records.py`：witness、transcription、rule、case provenance。
- `engine/g02c_evaluator.py`：純函式評估器，只讀取核准規則。
- `engine/g02c_ocr_pipeline.py`：外部 OCR 執行紀錄的標準化介面，不在核心分類函式內直接呼叫模型。
- `engine/g02c.py`：公開入口及輸出 trace。
- `tests/test_g02c_models.py`
- `tests/test_g02c_statuses.py`
- `tests/test_g02c_provenance.py`
- `tests/test_g02c_evaluator.py`
- `tests/test_g02c_uncertainty.py`
- `tests/test_g02c_regression.py`

最低測試：
1. 同一輸入、規則版本及參數，輸出完全一致。
2. 缺少來源 locator 時不得回傳 determined。
3. OCR 有歧異時不得回傳 determined。
4. 其他版本案例不得被標記為 NTL 原典案例。
5. 構造案例不得被標記為傳統案例。
6. 多候選不得被壓成單一分類。
7. 未核准規則不得進入正式評估。
8. 不確定欄位不得被預設值靜默填補。
9. G02-C 不得修改 G02-A／G02-B 的原始結果。
10. Python／JavaScript 若有雙端實作，需使用同一測試向量做 parity。

## 8. 驗收閘門

| 閘門 | 必要證據 | 通過後可做什麼 |
|---|---|---|
| G02-C-R1 研究定義 | 概念、規則命題、證據層級及爭議清單 | 凍結候選規則清單 |
| G02-C-R2 機器來源辨讀 | NTL 影像 locator、OCR 輸出、差異與信心紀錄 | 建立機器支持的原典案例 |
| G02-C-R3 規則核准 | 每條規則有來源、條件、反例及適用界線 | 標記 verified_rule |
| G02-C-R4 引擎實作 | 型別、純函式評估器、trace | 執行自動測試 |
| G02-C-R5 測試驗收 | 正例、反例、邊界、回歸及跨語言測試 | G02-C 可申請驗收 |
| G02 整體驗收 | G02-A、G02-B、G02-C 各自通過且整合不混算 | 才能考慮進入 G03 |

本規格建立本身不代表任何閘門已通過。

## 9. 目前狀態與下一步

- C＋D 路線：已由使用者決定。
- NTL-9900014380：保留為 G02-C 工作底本及原典支線。
- NTL 印刷頁「二四」及原先五個案例：尚未成功辨讀。
- C1 概念／規則研究：可依既有候選台帳整理，但所有未由 NTL 原頁確認的內容必須標為候選或次級轉錄線索。
- C2 案例集：可先建立資料模型與非原典測試案例；不得冒充古籍案例。
- D 評估契約：本文件提出，尚未程式化。
- G02-C：未實作、未驗收。
- G02 整體：未驗收。
- G03：維持暫停。

下一個工作項目：建立 C1 的規則命題與證據矩陣，並建立 C2 的 case schema／測試資料格式；先不輸出任何未經核准的純／雜分類結果。

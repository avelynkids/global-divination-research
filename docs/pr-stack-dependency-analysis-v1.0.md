# PR #2–#6 差異、依賴與整合風險分析 v1.0

- 分析日期：2026-12-18
- Repository：`avelynkids/global-divination-research`
- 分析基準：PR metadata、各 PR 完整 changed-file 清單、base/head compare、逐檔 patch 與關鍵來源檔案
- 文件分支：`docs/pr-stack-dependency-analysis-v1`（由 `main` 建立）
- 基準 main：`661106e23a17435b8b529ede55238f96897d70ca`
- 範圍：只讀分析；本文件不修改既有 PR、原功能分支、main 或部署狀態。

## 1. 執行摘要

PR #2–#6 是明確的線性堆疊，不是五個互相獨立、都以 main 為基底的 PR：

```text
main
└── #2 fix/solar-term-hko-24-validation
    └── #3 feat/visible-stem-ten-gods
        └── #4 feat/first-release-site-shell
            └── #5 feat/hidden-stems-source-data
                └── #6 feat/foundational-bazi-reference-data
```

各 PR 的 base/head 與 compare 結果均顯示 base 是 head 的直接祖先，behind_by=0。這確認目前堆疊關係；不代表分支已整合或已通過產品驗收。

| PR | 直接 base → head | 直接差異檔案數 | compare ahead | 狀態 |
|---|---|---:|---:|---|
| #2 | main → fix/solar-term-hko-24-validation | 53 | 320 | Open、非 Draft |
| #3 | #2 → feat/visible-stem-ten-gods | 7 | 12 | Open、Draft |
| #4 | #3 → feat/first-release-site-shell | 5 | 8 | Open、Draft |
| #5 | #4 → feat/hidden-stems-source-data | 12 | 26 | Open、Draft |
| #6 | #5 → feat/foundational-bazi-reference-data | 11 | 35 | Open、Draft |

注意：compare ahead／PR commit count 是 Git commit 數，不等於獨立功能數、唯一程式碼工作量或測試數。尤其 #2 的 320 commits 不應解讀成 320 個功能。

## 2. 各 PR 的直接新增範圍

### PR #2 — 節氣引擎、出生時間精度及 Python／瀏覽器計算底層

直接差異涵蓋 53 個檔案，主要範圍：

- `engine/`：新增不確定時間區間處理；擴充日／時整合、出生時間標準化與四柱整合。
- `web/`：新增瀏覽器四柱引擎、柱位工具、時區轉換與固定 tzdb 2026f 資料。
- `data/candidate/`：新增 1969–2026 候選節氣資料及 SHA-256。
- `tests/fixtures/`：HKO、CWA、臺北市 2012 參考資料。
- `scripts/`：節氣來源比對、歷史日期抽取、時區資料產生、Python／瀏覽器 parity 與 UI smoke tests。
- `index.html`：由資料確認頁擴充為研究候選四柱計算介面，支援 exact／approximate／branch／unknown、DST gap/fold、JSON 計算紀錄匯出。
- `requirements.txt`、CI workflows 與節氣研究／授權文件。

**主要依賴：** JPL DE442s、Skyfield 固定版本、官方曆象參考資料、IANA tzdb 版本，以及現有日柱／時柱與年柱／月柱規則。

**驗證證據：** PR 說明記載 2013–2028 生成 384 個節氣事件；HKO、CWA、臺北市參考資料按其不同解析度驗證；瀏覽器與 Python 多項 parity、58 個 Python 單元測試及 UI smoke test 曾通過。這是 PR 內所列 CI 證據，不是本次重新執行測試。

**仍未接受：** 1970–2011 缺逐年官方分鐘級時刻；1979 大寒日期級午夜邊界例外仍保留；正式 `data/solar_terms.json` 未建立；遠期 ΔT／UTC 精度與來源商用授權未完成。候選資料不得升格為正式資料。

### PR #3 — 透干十神候選顯示

直接差異 7 個檔案：

- 新增 `web/ten-god.mjs` 與 `scripts/validate_visible_stem_ten_gods.mjs`。
- 新增 `docs/visible-stem-ten-gods.md`。
- 修改 `index.html`、UI smoke test、Python test workflow 及 README。

功能只針對四柱可確定的天干，依日主與各柱天干作映射；不包含藏干、格局、旺衰、調候、大運或 AI 解讀。

**依賴：** #2 提供可確定的四柱欄位及瀏覽器計算介面；十神映射本身另有原典／版本校勘工作。

**驗證證據：** PR 說明記載 100-case ten-god mapping、瀏覽器語法、UI smoke test、Python 測試與 day/hour parity 通過。這只驗證既有映射的程式輸出及介面行為，不代表十神歷史規則已驗收。

### PR #4 — 首版網站導覽、範圍揭露與 Pages workflow

直接差異 5 個檔案：

- 新增 `.github/workflows/deploy-pages.yml`。
- 修改 `index.html`、README、Python test workflow 與 UI smoke test。
- 新增導覽、計算範圍、隱私／來源揭露及尚未提供功能的說明。
- 未變更曆法、天文、時區、四柱或十神公式。

**依賴：** #2 的計算頁與候選狀態、#3 的透干十神展示。此 PR 是產品殼層與發布管線，不是新的命理計算模組。

**重要部署風險：** workflow 的觸發條件包含 `push: branches: [main]` 及 `workflow_dispatch`，但檔案本身沒有明確限制手動 dispatch 必須選取 main。GitHub 手動執行可選擇 ref，因此「只會從 main 部署」不能只由目前 workflow 內容保證；若在 feature branch 手動 dispatch，build/deploy job 可能使用該 ref 的內容。合併前應加上 main-only guard，或移除手動部署入口／採用明確環境核准。此項是本次檢視 workflow 內容所得的風險判讀，尚未實際觸發部署驗證。

**驗證證據：** PR 說明記載 GitHub Actions run 48504482333 通過，包含 58 Python tests、瀏覽器語法、100-case ten-god、UI smoke、Pages bundle 與 day/hour parity。未代表網站已部署或計算已正式驗收。

### PR #5 — 藏干單一文本見證、衍生十神及月令研究帳冊

直接差異 12 個檔案：

- 新增 `web/hidden-stems.mjs`、`web/hidden-stem-ten-gods.mjs`。
- 新增藏干來源稽核文件、子平真詮月令候選規則帳冊與機器可讀候選目錄。
- 新增藏干、藏干十神與單一見證政策 validator。
- 修改 `index.html`、README、CI 與 UI smoke test。

**文本來源必須分開：**
1. 藏干歌訣資料採中國國家圖書館單一掃描見證 `NLC416-15jh007754-99036`，館藏出版年記為 `[192-?]`，PDF 第 54 頁／書內頁碼三六。文件記錄已目視核對此單一頁面，但尚未跨版本校勘。
2. 子平真詮月令規則另指定 1926 文明書局《淵海子平 子平真詮》第二卷為 v1 唯一正式候選底本；PR 說明同時指出該掃描正文影像／文字在目前研究環境無法直接取得。因此七個候選規則家族仍是未驗證研究紀錄，不得由其他版本補缺。
3. 藏干十神是以日主呼叫既有 `tenGodForStems` 函式所衍生，具有獨立規則版本；不是藏干歌訣直接提供的傳統十神表。

**依賴：** #3 的 `web/ten-god.mjs` 及既有四柱結果；#2 的出生時間不確定性欄位；#4 的 UI 區塊。

**驗證證據：** PR 說明記載 Python、瀏覽器語法、透干十神、藏干資料、藏干衍生十神、UI smoke、JSON export、Pages bundle、day/hour parity，以及單一正式見證政策 validator 通過。測試證明資料映射與限制政策被程式檢查，不等於跨版本文本學驗收。

### PR #6 — 八字基礎參考資料與大運候選

直接差異 11 個檔案：

- 新增 `web/bazi-reference-data.mjs`、`web/major-luck.mjs`。
- 新增基礎參考資料規格、大運規則研究、公曆交運日期研究。
- 新增兩個 validator，擴充 UI smoke test。
- 修改 `index.html`、README、Python test workflow。

內容包括天干地支五行陰陽、六十納音、六旬旬空、十二長生、表層五行出現次數，以及大運順逆、八步干支序列、相鄰十二節起運間隔與候選年齡折算。

**依賴：**
- #2 的 `web/pillar-utils.mjs`、四柱結果、節氣事件與出生 UTC 精確時刻。
- #3 的十神顯示已存在於同一 UI，但基礎參考資料模組本身不以十神為計算依賴。
- #5 的藏干區塊與單一見證政策已在同一計算紀錄介面中；PR #6 新增的表層五行計數明確排除藏干，不應把兩者混為一種五行統計。

**重要限制：** 大運方向輸入使用傳統男／女二分欄位；缺少輸入時仍可計算四柱，但不產生大運方向。起運間隔只採十二節，不採中氣；以 3 日折 1 年、1 日折 4 月、2 小時折 10 日及 360 日年／30 日月表示年齡。公曆交運日期明確未實作，且研究文件記錄「進六日／進六月」與閏月轉換仍有待影像校勘及規則驗證。

**驗證證據：** PR 說明記載完整既有 CI run 50219836683 通過，包括 58 Python tests、瀏覽器語法、參考資料 validator、大運 validator、UI smoke、Pages bundle、day/hour parity。PR 最新變更為研究文件，說明稱未改計算程式。這些均不是傳統規則或預測效度的正式驗收。

## 3. 檔案重疊與整合熱點

依各 PR 的直接 changed-file 清單，重複修改最明顯的是：

| 檔案 | 涉及 PR | 風險 |
|---|---|---|
| `index.html` | #2、#3、#4、#5、#6 | 極高：單一頁面承載表單、計算、UI、資料匯出，多分支連續修改 |
| `.github/workflows/python-tests.yml` | #2、#3、#4、#5、#6 | 高：CI job 與驗證步驟逐層擴充，需檢查條件、重複步驟與觸發範圍 |
| `README.md` | #2、#3、#4、#5、#6 | 中高：產品狀態與候選／正式用語容易出現過期或互相矛盾 |
| `scripts/validate_index_ui_smoke.mjs` | #2、#3、#4、#5、#6 | 高：單一整合 smoke test 同時檢查多個模組，易造成脆弱耦合 |
| `web/pillar-utils.mjs` | #2 新增；#6 依賴 | 中：下游大運引用上游干支與 UTC 微秒工具，需維持介面契約 |
| `web/bazi-engine.mjs` | #2 新增；#3–#6 在 UI 層使用 | 高：是四柱欄位與下游顯示的核心資料契約 |
| `web/ten-god.mjs` | #3 新增；#5 衍生層依賴 | 高：十神規則版本及 API 變更會影響藏干十神 |
| `data/candidate/solar_terms_1969_2026.json` | #2 新增；#4 Pages bundle、#5/#6 間接依賴 | 高：候選資料、雜湊與網站發布產物必須一致 |

### 重疊的實際意義

- 這些重疊不是自動代表衝突；堆疊式 PR 本來就會在後續 PR 中延續修改。
- 但若把多個 PR 改成同時以 main 為 base，或單獨 cherry-pick 後續 PR，容易漏掉必要的上游模組與 UI／測試前置條件。
- `index.html` 是目前最明顯的整合瓶頸。後續產品架構應考慮逐步把 UI 區塊及計算紀錄組裝責任模組化；但在完成依賴盤點前，不應直接重構。
- README 的描述應在每次版本更新後核對候選／正式狀態，避免網站宣稱超過實際驗證。

## 4. 模組依賴圖（目前觀察）

```mermaid
flowchart TD
  A[PR #2: 出生時間與時區標準化] --> B[PR #2: 節氣事件與年/月柱]
  A --> C[PR #2: 日柱/時柱與四柱引擎]
  B --> C
  C --> D[PR #3: 透干十神]
  D --> E[PR #5: 藏干十神衍生]
  C --> F[PR #5: 藏干顯示]
  C --> G[PR #6: 基礎參考資料查表]
  B --> H[PR #6: 大運相鄰節起運]
  C --> H
  D --> I[PR #4: 網站導覽與範圍揭露]
  F --> I
  G --> J[PR #6: UI與JSON紀錄]
  H --> J
  I --> J
```

圖中表示程式／資料流依賴，不表示每個上游模組已通過歷史規則驗收。尤其 #5 藏干資料與月令規則是不同來源與不同審查狀態；#6 基礎資料中的傳統對照也仍標示候選。

## 5. CI、測試與證據層級

| PR | 主要新增／擴充驗證 | 證據可支持的結論 | 不可推論 |
|---|---|---|---|
| #2 | 節氣參考比對、TZDB 驗證、Python／瀏覽器 parity、不確定時間與 UI smoke | 指定資料、版本、案例下的計算一致性與比對結果 | 全歷史分鐘級準確、正式授權、正式產品驗收 |
| #3 | 100-case 十神映射、瀏覽器語法、UI smoke | 映射程式在測試案例中穩定 | 十神原典來源已完成、預測有效 |
| #4 | 導覽／範圍／隱私 smoke、Pages bundle 檢查 | 靜態網站組裝與文案元素存在 | 已安全部署、手動部署只能來自 main |
| #5 | 藏干映射、衍生十神、單一見證政策、UI/JSON | 指定單一見證資料可按規則映射；候選限制有測試守門 | 跨版本校勘完成、月令七類規則成立 |
| #6 | 基礎參考資料、大運 validator、UI/JSON、既有全套 CI | 固定候選規則下的資料查表與大運程式行為 | 公曆交運日期已解決、傳統規則普遍一致 |

測試結果均依 PR 描述所引用的 Actions runs 記錄。此次分析未重新觸發 CI，也未把歷史測試結果冒稱為本次新測試。

## 6. 整合風險評級與處理建議

### P0 — 部署流程手動 ref 未受限制（PR #4）

目前 `deploy-pages.yml` 的 `workflow_dispatch` 未見 main-only 條件。應在允許任何部署前先修正或明確關閉此風險。建議加上部署 job 的 ref guard，並對 GitHub Pages environment 設定核准保護。未修正前，不建議開放手動 dispatch。

### P1 — PR #2 workflow 具有 contents: write 與自動 push

`solar-term-validation.yml` 設定 `permissions: contents: write`，並使用 GITHUB_TOKEN 讓 Actions bot 產生資料、commit、rebase、push 回指定分支。此設計能自動維護候選資料，但擴大 CI 權限與供應鏈風險。

合併前需人工檢查：
- 是否能將產生資料與提交資料拆成不同 workflow／人工核准步驟。
- 寫入權限是否可縮小至必要 workflow、必要 ref。
- 第三方 actions 是否固定到可信的完整 commit SHA。
- rebase/push 失敗及並行執行是否有安全處理。
- 不應讓外部 pull request 的不可信程式碼取得寫入 token。

本分析不代表已發現 token 洩漏或已遭利用；這是權限設計風險。

### P1 — 單一 index.html 與 UI smoke test 持續累積

#2–#6 都直接改 `index.html`；五個 PR 都改 `python-tests.yml`，五個 PR 也都改 `validate_index_ui_smoke.mjs`。這使功能整合、測試失敗定位與後續維護成本集中在少數檔案。

建議：先保留現況；在產品架構階段定義模組界面與 UI 區塊責任，再以獨立重構 PR 處理。重構必須先有現有行為基準與回歸測試，不在此階段直接改寫。

### P1 — 來源證據與計算測試容易被誤讀為同一種驗收

#3 十神、#5 藏干／衍生十神、#6 基礎參考資料／大運都有程式測試，但其文獻校勘狀態仍有缺口。應在資料 schema、UI、JSON export、文件中持續保留候選狀態、來源 witness、版本與限制。

### P1 — 候選節氣資料被 Pages bundle 發布

#4 Pages bundle 會包含 #2 的候選節氣 JSON。這是可理解的研究預覽設計，但發布網站不等於資料已正式驗收。所有頁面與下載記錄必須清楚顯示 candidate 狀態、證據涵蓋年份與授權限制。不得僅因資料可被靜態網站讀取就稱為 production dataset。

### P2 — README 與產品承諾同步風險

README 被連續五個 PR 修改。應把產品支援範圍、資料狀態、正式／候選功能、未實作功能視為單一受控文件，避免不同段落過時。

### P2 — 下游功能在上游資料範圍外的部分狀態

大運需唯一的年柱、月柱、精確出生瞬間及資料範圍內相鄰節。十神需唯一日主與柱干。藏干十神需日主及有效柱支。這些條件必須在 UI 與 JSON 中保留 unavailable／partial 原因，不可為了畫面完整而補值。

## 7. 建議的整合順序

以下是風險導向的審查順序，不是要求立即合併：

1. **先審 #2**：核對節氣資料來源、授權、ΔT 範圍、候選資料標記，以及 workflow 寫入權限。#2 是所有下游計算的基礎。
2. **再審 #3**：完成透干十神原典／版本審查，確認映射表、API、候選標記與測試案例一致。
3. **再審 #4**：修正 Pages workflow 的 main-only 部署保護；核對網站支援範圍、隱私說明及靜態 bundle。
4. **再審 #5**：分開驗收藏干單一見證轉錄、跨版本校勘、藏干十神衍生規則、月令底本可讀性。不得把四者合併成一個「藏干完成」狀態。
5. **最後審 #6**：基礎參考資料逐表核對版本與流派；大運順逆、起運折算與公曆交運日期分開驗收。公曆交運維持 unavailable，直到有可重現規則與獨立案例。

任何合併仍須由專案負責人明確批准；本報告不授權合併、rebase、squash、關閉 PR 或部署。

## 8. 尚未完成的工作與限制

- 本輪檢視了 PR metadata、完整檔案清單、base/head compare 與部分關鍵檔案 patch；沒有逐行審閱 53 個 #2 檔案及所有其餘 PR 的全部 patch。
- GitHub compare 回報各堆疊 base/head 關係與每個 PR 的直接差異檔案統計；未執行本地完整 build、測試或安全掃描。
- 未檢查每個歷史 commit 的完整內容、所有 review comments、branch protection、GitHub Pages environment settings、授權法律文件或 Actions 執行環境的實際權限。
- PR body 所列 Actions run 與測試結果為提交者提供的紀錄，尚未在本次任務重跑。
- 本文件是第一版整合風險分析，不是程式碼審查核准，也不是正式系統驗收。

## 9. 結論

目前最重要的架構事實是：#2 建立核心計算與證據資料底層；#3、#5、#6 是依賴四柱輸出的候選資料／計算擴充；#4 是產品網站與部署管線。真正的整合風險集中在 `index.html`、CI workflow、候選資料發布邊界，以及來源校勘狀態容易被 UI 呈現淡化。

**建議結論：保留目前堆疊順序，不重排 PR；先處理 PR #4 的手動部署 ref 保護與 PR #2 的 CI 寫入權限審查，再依序完成來源與計算驗收。** 在這些審查完成前，不應把目前整個 PR stack 標示為正式可發布產品。

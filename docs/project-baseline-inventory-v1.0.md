# 現有專案基線與資產清冊 v1.0

- 盤點日期：2026-12-18
- 儲存庫：`avelynkids/global-divination-research`
- 盤點性質：唯讀基線盤點；本文件僅記錄盤點時可核對的狀態，不代表功能已通過正式驗收。
- 本文件所在分支：`docs/project-baseline-inventory-v1`
- 建立基準：`main` @ `661106e23a17435b8b529ede55238f96897d70ca`
- 變更邊界：本次只新增本文件，不修改既有程式、資料、研究文件、測試、分支內容或 PR；不合併、不部署。

## 1. 盤點原則與證據等級

本清冊區分下列狀態，避免把程式存在、測試通過、來源查證及產品驗收混為一談：

| 標記 | 意義 |
|---|---|
| 已存在 | 在指定分支的檔案或程式中可直接確認 |
| 已測試 | 有對應自動化測試或測試報告；只代表該測試範圍 |
| 來源已核對 | 有可識別的原典、版本、掃描件或官方資料作為證據 |
| 候選 | 規則或功能已有實作／研究，但尚未通過正式規則審查或驗收 |
| 待補 | 已知仍缺來源、授權、測試、規格或其他必要證據 |
| 未實作 | 目前未見可確認的正式模組 |
| 未核實 | 本輪盤點未取得足夠證據，不推定為完成或不存在 |

**重要區別：** CI 成功不等於傳統規則正確；有古籍記載不等於計算規則已完整重現；歷史存在與預測效力的科學驗證是不同問題。

## 2. 儲存庫與主線基準

### 2.1 主線狀態

- 預設分支：`main`
- 盤點時主線 HEAD：`661106e23a17435b8b529ede55238f96897d70ca`
- HEAD 訊息：`Record initial DE442s HKO validation results`
- HEAD 日期：2026-12-09 09:04:04 UTC
- 儲存庫公開且未封存。
- 主線檔案樹以 GitHub API recursive tree 盤點；此處列出主線當時實際存在的檔案，不把其他分支檔案誤算為主線資產。

### 2.2 主線檔案清單

```text
.github/
  workflows/
    python-tests.yml
    solar-term-validation.yml
.gitignore
README.md
data/
  stems.json
  ten_god_mapping.json
docs/
  calendar-research.md
  day-boundary.md
  day-hour-integration.md
  day-pillar-calculation.md
  hour-pillar-calculation.md
  phase-1-acceptance.md
  solar-term-engine-research.md
  solar-term-local-setup.md
engine/
  bazi_chart.py
  bazi_day_hour.py
  birth_time.py
  calendar_pillars.py
  day_boundary.py
  hour_pillar.py
  sexagenary_day.py
  solar_terms.py
  ten_god.py
index.html
requirements.txt
scripts/
  generate_solar_terms.py
  validate_hko_2026.py
tests/
  test_bazi_chart.py
  test_bazi_day_hour.py
  test_birth_time.py
  test_calendar_pillars.py
  test_day_boundary.py
  test_hour_pillar.py
  test_sexagenary_day.py
  test_solar_terms.py
  test_ten_god.py
```

主線已具備網站入口、Python 引擎、資料檔、研究文件、腳本及測試。主線檔案樹未顯示獨立的 `web/` 目錄、正式完整排盤資料集或多命理系統的引擎目錄；相關後續成果應以各功能分支實際內容為準。

## 3. 分支與 PR 基線

### 3.1 已盤點分支

| 分支 | HEAD | 用途／觀察 |
|---|---|---|
| `main` | `661106e` | 主線基準 |
| `fix/solar-term-hko-24-validation` | `9d3df96` | PR #2 節氣驗證及授權文件 |
| `feat/visible-stem-ten-gods` | `e810ee3` | PR #3 透干十神候選顯示 |
| `feat/first-release-site-shell` | `bc2c2b3` | PR #4 第一版網站導覽與範圍揭露 |
| `feat/hidden-stems-source-data` | `9003025` | PR #5 藏干來源見證資料 |
| `feat/foundational-bazi-reference-data` | `a74ba3a` | PR #6 八字基礎參照資料及大運候選 |
| `research/classical-text-collation` | `2ee022d` | 古籍版本與規則來源校勘研究 |
| `research/g02c-cd-methodology` | `3fb1d78` | G02-C 純雜研究方法及案例測試 |
| `fix/de442s-import-path` | `bcebfe4` | 節氣資料匯入路徑／精度聲明修正 |

以上 SHA 為盤點時讀取的分支 HEAD 短碼。分支不是同一成熟度；研究分支不應被視為已合併產品功能。

### 3.2 PR 狀態

| PR | 標題 | 狀態 | Base → Head | GitHub 顯示提交／檔案統計 |
|---|---|---|---|---|
| #2 | Validate solar-term engine and document source licensing | Open、非草稿、未合併 | `main` → `fix/solar-term-hko-24-validation` | 320 commits、53 files |
| #3 | Add candidate visible-stem ten-god display | Open、草稿、未合併 | #2 分支 → `feat/visible-stem-ten-gods` | 12 commits、7 files |
| #4 | Add first-release navigation and transparent website scope | Open、草稿、未合併 | #3 分支 → `feat/first-release-site-shell` | 8 commits、5 files |
| #5 | Add source-witnessed hidden-stem data | Open、草稿、未合併 | #4 分支 → `feat/hidden-stems-source-data` | 26 commits、12 files |
| #6 | Add foundational BaZi reference data | Open、草稿、未合併 | #5 分支 → `feat/foundational-bazi-reference-data` | 35 commits、11 files |

PR #2–#6 是堆疊式依賴鏈，並非五個互不相干、都直接以 main 為基礎的 PR。GitHub 顯示的 commits 數可能包含分支歷史，不能直接當成該 PR 新增的獨立工作量。

- PR #2： https://github.com/avelynkids/global-divination-research/pull/2
- PR #3： https://github.com/avelynkids/global-divination-research/pull/3
- PR #4： https://github.com/avelynkids/global-divination-research/pull/4
- PR #5： https://github.com/avelynkids/global-divination-research/pull/5
- PR #6： https://github.com/avelynkids/global-divination-research/pull/6

**盤點決策：** 不重排、不 squash、不合併、不關閉上述 PR；先保留依賴鏈，待完成分支差異與依賴審查後再提出整合方案。

## 4. 現有功能與研究資產盤點

### 4.1 八字曆法與四柱基礎

| 模組／能力 | 已知實作 | 驗證狀態與限制 |
|---|---|---|
| 出生時間標準化 | IANA 時區、DST gap/fold、時間精度處理 | 有 Python 測試；仍須確認各輸入精度對 UI 與排盤欄位的完整傳遞 |
| 日柱 | JDN 與六十甲子日序 | 有測試及錨點案例；正式依據、版本與測試向量應維持可追溯 |
| 時柱 | 五鼠遁 | 有測試；需保留日界設定與日柱依賴 |
| 年柱、月柱 | 立春年界、十二節換月、五虎遁候選規則 | 功能分支有實作及多年度驗證；須與來源審查分開標示 |
| 四柱整合 | Python 與瀏覽器 JavaScript 計算路徑 | 有跨語言日柱／時柱一致性測試；完整四柱全欄位 parity 仍須逐項確認 |
| 節氣引擎 | DE442s／Skyfield 生成事件及參考資料比對 | 有大量歷史與官方曆表比對；仍有精度、授權及資料正式化待辦 |

### 4.2 十神、藏干及參照資料

| 模組 | 已有資產 | 審查狀態 |
|---|---|---|
| 透干十神 | 天干映射與候選顯示 | 程式候選已建立；原典校勘與規則版本審查未完成 |
| 地支藏干 | 來源見證資料及掃描件資訊 | 目前有單一見證基線；不能視為已完成跨版本校勘 |
| 藏干十神 | 由十神映射衍生的候選欄位 | 需確認藏干順序、主次與所採見證版本；不得自動混用流派 |
| 天干地支參照 | 十天干、十二地支、五行、陰陽 | 已建立結構化資料及測試 |
| 納音 | 六十納音資料 | 已建立候選參照資料；需保存來源及版本 |
| 旬空 | 六旬空亡組 | 已建立候選參照資料；目前只表示一般旬空兩支 |
| 十二長生 | 十二階段資料 | 已建立候選參照資料；戊／己土長生採用戊寅、己酉的明示變體 |
| 五行表層次數 | 每個已知四柱各計透干五行與地支本氣五行一次 | 是計數摘要，不是旺衰、權重或喜忌判斷；不含藏干、納音、月令旺衰 |

### 4.3 大運候選模組

- 檔案：`web/major-luck.mjs`（PR #6 功能分支）。
- 規則版本：`sanming-tonghui-yuanhai-jie-interval-v0.1.0`。
- 狀態：`traditional_reference_candidate`，不是正式驗收模組。
- 已有函式：`determineMajorLuckDirection`、`calculateMajorLuckPillars`、`findAdjacentJie`、`convertJieIntervalToStartAge`、`calculateMajorLuck`。
- 候選方向規則：陽年男／陰年女順行；陰年男／陽年女逆行。缺少傳統規則所需性別輸入時，不輸出方向。
- 大運柱序：以月柱為基準，在六十甲子序列上按方向推進八柱，每柱十年。
- 起運間隔：候選規則以相鄰「節」計算，不以中氣替代；使用精確 UTC 出生瞬間。
- 候選換算：三日折一年、一日折四個月、兩小時折十日；採 360 日年、30 日月分解，保留餘數。
- 非精確出生時間：只有在年／月柱唯一時，才可能顯示方向與柱序；不得推估起運歲數。
- 公曆交運日期尚未實作；「內小六個月，即進六日」的現代解讀仍是待驗證假說，不可當作通用已定規則。
- 來源線索包括《三命通會》卷二〈論大運〉及《淵海子平》卷一〈論起大運法〉；版本逐字校勘尚未完整。
- 不輸出大運吉凶或 AI 詮釋。

### 4.4 古籍校勘與 G02-C 研究分支

**古籍校勘分支 `research/classical-text-collation`：**
- 已有《淵海子平》十神來源校勘及《子平真詮》版本／篇章差異研究文件。
- 有候選規則目錄及來源校勘狀態文件。
- 研究分支尚未建立 PR；不能視為正式產品功能。

**G02-C 方法研究分支 `research/g02c-cd-methodology`：**
- 已有純雜研究方法文件、六個來源案例、第一輪測試報告、第二輪案例邊界測試報告及來源範圍／風險／容量映射文件。
- 第一輪測試報告記錄八項測試通過；第二輪案例邊界測試報告記錄 12/12 通過。
- 引擎狀態仍為 `not_implemented`，分類結果保持 `null`。
- 正式純／雜判定規則尚未核准，G02 整體驗收未通過，G03 維持暫停。
- 不可因案例測試通過而推定分類理論已驗證。

## 5. 節氣引擎驗證基線與未決事項

PR #6 研究文件記錄的驗證範圍包括：

- DE442s／Skyfield 1.55 生成 2013–2028 年 384 個節氣事件。
- HKO 九個選定年度共 216 項分鐘級參考，通過 60 秒容差。
- CWA 2017–2026 共 240 項分鐘級參考，通過 60 秒容差。
- 臺北市政府 2012 年曆象表 24 項分鐘級參考，通過 60 秒容差。
- HKO 1969 年 24 項日期級參考相符。
- HKO 1970–2011 年 1,008 項日期級參考中，1,007 項相符；另 1 項列為近午夜邊界不確定。

上述是分支研究文件記錄的驗證結果，不等於全部已在主線交付或完成正式驗收。

待處理事項：
1. 1970–2011 年逐年官方分鐘級交節時刻資料仍不足。
2. 正式 `data/solar_terms.json` 尚未核准；候選資料集不可冒稱正式資料。
3. 2027 年 1 月以後 ΔT／UTC 精度仍需驗收。
4. HKO 資料正式產品使用授權尚未完成。
5. CWA 與臺北市資料的產品使用條件及歸屬審查仍需完成。
6. 近午夜邊界個案應保留不確定標記，不可用推測值覆蓋。

## 6. 自動化測試與 CI

### 6.1 主線測試檔案

主線目前有九個 Python 測試檔：
- `test_bazi_chart.py`
- `test_bazi_day_hour.py`
- `test_birth_time.py`
- `test_calendar_pillars.py`
- `test_day_boundary.py`
- `test_hour_pillar.py`
- `test_sexagenary_day.py`
- `test_solar_terms.py`
- `test_ten_god.py`

另有兩個 GitHub Actions workflow：
- `.github/workflows/python-tests.yml`
- `.github/workflows/solar-term-validation.yml`

### 6.2 PR #6 候選分支測試

已知最新文件提交 `a74ba3a` 的 GitHub Actions run `50251843116` 曾回報成功，記錄涵蓋：
- Python 單元測試
- 瀏覽器 JavaScript 語法
- 透干十神映射
- 藏干來源資料
- 單一見證《子平真詮》基線政策
- 衍生藏干十神映射
- 八字基礎參照資料
- 大運候選規則
- 瀏覽器表單 smoke test
- GitHub Pages 靜態網站 bundle
- Python／瀏覽器日柱與時柱 parity

另有歷史記錄指出 Python 測試曾有 58 項通過。由於本文件未在本輪重新執行測試，以上只記錄已取得的 CI 證據；日後應以對應 SHA、workflow run 及 job 結果重新核對。

**測試通過範圍不等於功能正式驗收。** 測試可能只證明實作符合當前候選規則，不能代替原典校勘、曆表授權審查或跨版本驗證。

## 7. 網站與產品現況

- 主線有 `index.html`，以及 Python／瀏覽器計算相關資產。
- PR #4 顯示網站導覽及產品範圍透明化已在功能分支開發。
- PR #6 CI 曾驗證 GitHub Pages 靜態網站 bundle。
- PR #2–#6 未合併，因此不得將功能分支中的 UI、計算能力或候選資料描述為已正式發布。
- 目前可確認的產品核心仍以八字為主。
- 本輪未發現已完成的全球命理系統目錄、其他文化系統的正式計算引擎或跨系統統一資料契約。

## 8. 未完成的產品級能力

以下為基於現有檔案與研究狀態辨識出的規劃缺口；「未見」表示本輪未找到可核對的正式交付物，不等於斷言未來不會採用：

1. 全球命理系統分類、起源地域及收錄／排除政策。
2. 每套系統獨立的來源、流派、版本、規則及授權資料模型。
3. 跨系統共通的輸入標準化、時間／地理／曆法參數契約。
4. 各引擎的 deterministic 計算介面、版本鎖定與計算軌跡格式。
5. 出生時間精度及缺失資料的跨系統能力矩陣。
6. 傳統規則資料庫與 AI 詮釋層之間的可追溯引用契約。
7. 使用者資料、隱私、資料保留與刪除政策。
8. 正式驗收、回歸測試、部署及回滾政策。
9. 授權審查、資料來源歸屬及第三方依賴盤點。
10. 全球化語言、文化脈絡及術語標準化策略。

## 9. 風險與保護措施

| 風險 | 影響 | 建議控制 |
|---|---|---|
| 堆疊 PR 依賴未釐清 | 錯誤合併順序或重複引入變更 | 先畫出 PR 依賴圖及逐層 diff |
| 主線與功能分支狀態混淆 | 對外錯誤宣稱功能已發布 | 所有狀態標明 branch、SHA、PR |
| 候選規則被誤當定論 | 命盤結果不可追溯或跨派混算 | 規則版本與審查狀態必須顯示 |
| 單一版本／單一見證 | 無法代表完整傳統或流派共識 | 保留見證身分，待多版本校勘 |
| 曆法資料授權不明 | 發布與商業使用風險 | 授權未核准前不得標記可商用 |
| Python／JS 雙份實作漂移 | 相同輸入產生不同結果 | 固定測試向量與跨語言 parity |
| 重新架構造成既有成果損失 | 已完成工作被覆蓋 | 新架構先映射，避免先重構 |
| 測試通過被誤當理論驗證 | 將程式正確性誤稱歷史／科學證據 | 分開標示測試、文獻與科學證據 |

本專案後續工作遵守：
- 不覆寫既有程式與公式；除非有可重現錯誤證據及明確修正紀錄。
- 不刪除既有研究文件、來源連結、測試案例或 Git 歷史。
- 先新增規格及映射文件，再考慮重構。
- 新工作在獨立 feature branch 進行。
- 保留原測試並新增回歸測試。
- 不自動合併 PR、不推送 main、不部署。
- 不把未完成的研究標成已完成。
- 不引入付費服務作為必要依賴。

## 10. 下一階段工作建議

基於本次基線，建議依序執行：

| 順序 | 交付物 | 目的 |
|---|---|---|
| 1 | PR／分支差異及依賴圖 | 釐清堆疊 PR 的實際變更、重複與先後關係 |
| 2 | 產品目標與需求規格 v1.0 | 界定使用者、功能、排除項目及成功條件 |
| 3 | 全球命理系統分類與收錄政策 | 建立候選研究、資料待補、規則待驗證、測試中、正式驗收、排除等狀態 |
| 4 | 總體系統架構 v1.0 | 定義資料、規則、引擎、詮釋、網站及 AI 邊界 |
| 5 | 模組清單與依賴關係 | 將現有八字功能逐項映射，不重寫既有成果 |
| 6 | 品質與驗收標準 | 建立來源、計算重現、測試、授權及發布門檻 |
| 7 | 里程碑與路線圖 | 依實際依賴安排可獨立交付的模組 |

### 基線結論

本專案並非從零開始：八字時間／曆法／四柱基礎、節氣驗證、網站雛形、十神／藏干及參照資料均已有可辨識成果；同時，這些成果分散在主線、堆疊 PR 與獨立研究分支，成熟度並不一致。

**最適當的下一步不是開發更多命理功能，也不是立即重構，而是先完成 PR 差異／依賴盤點及產品需求規格。** 這兩項工作將以本清冊為基準，保持既有程式、公式、研究資料及 Git 歷史不變。

---

## 附錄 A：本次盤點邊界

- 本文件依盤點日可取得的 GitHub 主線檔案樹、分支 HEAD、PR metadata、既有研究摘要及已記錄 CI 結果編寫。
- 本次沒有重新執行完整測試套件。
- 本次沒有逐一審讀所有分支的每一個檔案或每一筆來源資料。
- 本文件不是程式碼安全審查、完整授權法律意見或命理理論的最終學術審查。
- 未在本文件列出的資產不得推定不存在；應在後續逐分支 diff 與檔案盤點時補充。

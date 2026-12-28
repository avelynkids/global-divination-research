# DAY-PILLAR-JDN-001 黃金測試與執行紀錄 v0.1

- 執行日期：2026-12-28
- 測試分支：`test/day-pillar-jdn-v0.1`
- 規則 ID／版本：`DAY-PILLAR-JDN-001`／`1.0.0`
- 本文件性質：固定測試資料與 GitHub Actions 實際執行紀錄
- 模組審查狀態：仍為 `implementation_candidate`；本次測試通過不代表規則正式驗收

## 1. 本次變更範圍

新增三項測試資產：

1. `tests/fixtures/day_pillar_jdn_v0.1.json`：14 筆固定日期／JDN／日干支向量，以及一組完整 60 日序列。
2. `tests/test_day_pillar_jdn_golden.py`：黃金向量、獨立 JDN 交叉計算、六十甲子循環、閏年與支援範圍測試。
3. `.github/workflows/day-pillar-jdn-tests.yml`：只在本測試分支 push 時執行完整 Python unittest 套件，並保存測試日誌 artifact。

未修改 `engine/sexagenary_day.py`、任何計算引擎、來源登錄 JSON 或規則狀態。

## 2. 固定資料內容

### 2.1 核心官方錨點

| 日期 | JDN | 日干支 | 證據性質 |
|---|---:|---|---|
| 2022-10-10 | 2459863 | 丙申 | CWA《天文日曆》2022 印刷頁 6／PDF 頁 11 直接錨點 |

### 2.2 相鄰日與曆法邊界向量

固定資料共 14 筆，涵蓋：
- 1801-01-01 與 2149-12-31：既有程式支援範圍兩端。
- 1900-02-28／03-01：世紀年非閏年。
- 2000-02-28／29／03-01：400 年倍數世紀閏年。
- 2022-10-09／10／11：官方錨點前後連續日。
- 2024-02-28／29／03-01：一般閏年。
- 2100-01-01：USNO 簡化公式明示範圍 2099 年以外的專案支援範圍案例。

相鄰日的干支值由六十日連續序列推導，沒有將它們誤標成 CWA 的獨立官方錨點。

### 2.3 獨立 JDN 交叉計算

測試 oracle 使用 Python 標準函式庫 Gregorian ordinal 關係：

`JDN = date.toordinal() + 1,721,425`

其計算路徑與正式引擎採用的年月日算術公式不同。這是獨立軟體計算交叉檢查，不是新增的歷史曆書見證，也不取代 CWA 的干支日序錨點。

USNO 頁面所列簡化公曆日期轉 JD 公式僅標示適用於 AD 1801–2099；因此測試沒有宣稱該簡化公式已驗證 2100–2149。專案既有 1801–2149 支援範圍仍屬產品程式範圍政策，須與來源公式適用範圍分開記錄。

## 3. 實際執行紀錄

| 欄位 | 結果 |
|---|---|
| CI 平台 | GitHub Actions |
| Runner | Ubuntu 26.04 |
| Python | CPython 3.11.18 |
| Workflow | DAY-PILLAR-JDN deterministic tests |
| Workflow Run ID | 52259974735 |
| Job ID | 161611170964 |
| 觸發事件 | push |
| 執行 commit | `09e46ab61b47200899ef9608c697e205f2e2c96a` |
| 開始時間 | 2026-12-28 08:49:02 UTC |
| 完成時間 | 2026-12-28 08:49:09 UTC |
| Workflow 結果 | `success` |
| unittest 結果 | `Ran 45 tests`；`OK` |
| 新增黃金測試 | 6 項 |
| 既有測試 | 39 項 |
| 失敗 | 0 |
| 阻塞 | 0 |

執行命令：

```bash
python -m unittest discover -s tests -v
```

GitHub Actions 工作日誌逐項列出 45 項測試均為 `ok`，最後輸出：

```text
Ran 45 tests in 0.060s

OK
```

### 可追溯執行資源

- Workflow 執行頁：https://github.com/avelynkids/global-divination-research/actions/runs/52259974735
- Job 執行頁：https://github.com/avelynkids/global-divination-research/actions/runs/52259974735/job/161611170964
- 測試日誌 Artifact ID：`18034794287`
- Artifact：https://github.com/avelynkids/global-divination-research/actions/runs/52259974735/artifacts/18034794287

## 4. 本次通過項目

- 14 筆固定日期的 JDN 與日干支預期值均符合引擎輸出。
- 14 筆日期的獨立 Gregorian ordinal oracle 均與固定 JDN 相符。
- 2022-10-10 → JDN 2459863 → 丙申官方錨點通過。
- 以固定預期序列驗證完整 60 個干支日，並驗證第 60 日後回到循環起點。
- 1900、2000、2024 年的二月／三月日期連續性通過。
- 1801-01-01 與 2149-12-31 支援範圍端點通過；範圍外日期被拒絕。
- 日期型別錯誤被拒絕。
- 同一 workflow 同時執行既有完整測試套件，45 項全數通過。

## 5. 未完成事項與限制

1. 本次是所選 Gregorian 日期輸入範圍及日序映射的程式測試；不等於驗證所有歷史地區的曆法改制、地方日期或歷史紀日。
2. CWA 只提供本次直接錨點；其他固定向量是由獨立日期計算及連續六十日規則推導，不能寫成額外官方錨點。
3. Python ordinal oracle 是第二條軟體計算路徑，不是第二份獨立天文年曆或歷史干支紀日文獻。
4. USNO 簡化公式的 1801–2099 年適用範圍，與專案程式 1801–2149 年支援政策仍需在正式規格中保持清楚區隔。
5. 權利審查尚未完成。
6. 來源證據仍為 B 級部分審查；沒有完成其他古籍或歷史日期校勘。
7. 未修改計算引擎，也未提升規則狀態；未建立 PR、未合併任何分支。

## 6. 結論

**測試結果：本次 DAY-PILLAR-JDN-001 固定案例及完整既有 unittest 套件通過。**

這只確認目前程式在本次固定測試範圍內符合所選 JDN 算術與六十甲子映射。模組仍維持 `implementation_candidate`，不得標示為正式驗收；正式驗收仍需完成規則來源、日期／JDN 型別政策、歷史曆法支援範圍及權利審查等獨立門檻。

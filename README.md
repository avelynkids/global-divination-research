# Global Divination Research & Development

全球命理研究與開發。本儲存庫以來源可追溯、規則可重現、結果可驗證為原則，目標是建立可實際使用的八字排盤與命理分析網站。

## 網站目前狀態

- 根目錄 `index.html`：出生資料輸入介面原型，可選擇確切時間、約略時間、只知時辰或時間不詳。
- 目前介面可計算日柱及在出生時間足夠明確時推算時柱；**年柱、月柱尚未計算，因此仍不是完整四柱排盤**。
- 日柱換日規則已選定為子正（00:00），並有獨立函式與邊界測試；曆法、節氣、時區及歷史夏令時間仍未完成驗證，因此不輸出未驗證干支。
- 出生資料目前只在瀏覽器頁面記憶體中處理，不傳送伺服器、不寫入資料庫。

## 第一版目標

1. 出生資料輸入及不確定性管理。
2. 可驗證的曆法與四柱計算引擎。
3. 四柱、藏干、十神與干支關係呈現。
4. 以《子平真詮》月令格局法作為第一版格局分析主體。
5. 完整命盤報告，標示規則版本、來源與計算限制。

## 已定案的第一版排盤規則

- 日柱採子正換日（出生地當地民用時間 00:00）。
- 23:00–23:59 為晚子時，日柱仍屬當日；00:00 起屬新民用日期。
- 規則文件：`docs/day-boundary.md`；純函式：`engine/day_boundary.py`；測試：`tests/test_day_boundary.py`。
- 日干支候選算法已按中央氣象署 2022 年《天文日曆》的 JDN 減 10 取 60 餘數規則實作；2022-10-10 丙申官方錨點測試通過。這不代表年柱、月柱、時柱或完整四柱已驗收。

## 日柱與時柱整合\n\n- 統一入口：`engine/bazi_day_hour.py`。\n- 測試：`tests/test_bazi_day_hour.py`，覆蓋 23:59 與次日 00:00 的子時跨日案例。\n- 詳細規格：`docs/day-hour-integration.md`。\n\n## 時柱計算

- 規格：`docs/hour-pillar-calculation.md`。
- 實作：`engine/hour_pillar.py`，依五鼠遁由日干起時干。
- 測試：`tests/test_hour_pillar.py`。
- 子時跨越午夜，先依子正規則確定當地日期與日干，再起時干；整合案例仍待完整驗收。

## 日柱干支計算

- 規格：`docs/day-pillar-calculation.md`。
- 實作：`engine/sexagenary_day.py`。
- 測試：`tests/test_sexagenary_day.py`。
- 初始支援範圍：1801–2099 年公曆日期；超出範圍拒絕。

## 年柱與月柱計算

- 規格：docs/solar-term-engine-research.md。
- 實作：engine/solar_terms.py、engine/calendar_pillars.py、engine/birth_time.py。
- 資料生成：scripts/generate_solar_terms.py，需本機 Skyfield 與 DE440s，程式不自動下載。
- 測試：tests/test_solar_terms.py、tests/test_calendar_pillars.py、tests/test_birth_time.py。
- 天文計算尚未以 DE440s 實際執行並與官方年曆完成交叉驗證，年柱、月柱仍為候選實作。

## 四柱整合（精確出生時間）

- 統一入口：engine/bazi_chart.py。
- 此入口先將出生地當地民用時間依 IANA 時區轉成 UTC，再以節氣事件求年柱、月柱；日柱依子正規則，時柱依五鼠遁。
- 必須提供已生成並驗證的節氣事件；未提供時不會猜測年柱、月柱。
- 測試：tests/test_bazi_chart.py。

## 年柱與月柱研究

- 研究文件：`docs/solar-term-engine-research.md`。
- 候選方案：Skyfield + JPL DE440s 預先計算 24 節氣瞬間，再以立春定年界、十二節定月界。
- 尚未產生節氣資料集，也未通過官方年曆逐項驗證；因此年柱、月柱仍未實作。

## 目前研究資料

- `data/stems.json`：十天干基本資料。
- `data/ten_god_mapping.json`：100 組十神映射驗收資料。
- `engine/ten_god.py`：十神映射純函式。
- `tests/test_ten_god.py`：十神映射測試。
- `docs/phase-1-acceptance.md`：十神映射規格與來源狀態。

## 免費工具原則

目前不使用付費 API、付費資料庫、付費雲端主機、免費試用或可能產生額外帳單的服務。網站原型為靜態 HTML/CSS/JavaScript，可下載後在本機瀏覽器開啟。

## 本機測試十神引擎

需要 Python 3.10 或以上版本：

```bash
python -m unittest discover -s tests -v
```

## 研究與驗收聲明

十神映射是目前採用的規則規格，不代表古籍版本校勘已完成，也不代表命理預測能力已獲科學驗證。完整四柱引擎在通過曆法測試案例前，不得標示為正式排盤完成。

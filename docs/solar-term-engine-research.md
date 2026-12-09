# 年柱、月柱與節氣計算研究

更新日期：2026-12-09
狀態：研究規格草案，尚未進入正式計算驗收

## 1. 傳統規則依據

### 年干支與月干支的推排

明代萬民英《三命通會》卷二〈論遁月時〉明言「遁月從年」，並列出五虎遁歌訣：
- 甲己之年丙作首
- 乙庚之歲戊為頭
- 丙辛之歲尋庚上
- 丁壬壬位順行流
- 戊癸之年甲寅起

此段支持「月干由年干起算」的傳統規則。來源轉錄可參照：
https://wk.100ke.info/zh-hant/三命通會/卷二
https://taodial.com/zh-hant/learn/classics/san-ming-tong-hui/read/015/

### 十二節換月

《淵海子平評註》卷一〈論節候歌〉所列正月立春、二月驚蟄、三月清明、四月立夏等節候次序，可作為月令與節令對應的文獻線索；該資料為圖書館掃描本的 OCR/整理內容，正式引用前仍須人工核對原頁字形與版次：
https://upload.wikimedia.org/wikipedia/commons/f/fa/NTL-9900014379_%E6%B7%B5%E6%B5%B7%E5%AD%90%E5%B9%B3%E7%9C%9F%E8%A9%AE_v.1.pdf#page=52

本專案候選月界採十二「節」：立春、驚蟄、清明、立夏、芒種、小暑、立秋、白露、寒露、立冬、大雪、小寒。交節前後以實際交節瞬間判定，不以農曆初一或公曆每月一日換月。

### 年柱界線

第一版候選採立春交節瞬間換年。交立春前屬前一干支年，交立春後屬新干支年。此項須再以所選子平文獻版本與跨年節氣案例完成審查，不將春節日期當作立春日期。

## 2. 天文資料來源

### 官方曆書與交叉核對

- 香港天文台二十四節氣資料說明，其天文資料以英國 HM Nautical Almanac Office 及美國 USNO 提供的天文資料為基礎，公布時間為香港時間 UTC+8：https://www.hko.gov.hk/en/gts/astronomy/Solar_Term.htm
- 台灣中央氣象署《天文日曆》刊載節氣與儒略日等資料；產品說明指出天文數據參考美國海軍天文台 MICA 軟體及日本國立天文台曆象資料：https://www.cwa.gov.tw/Data/data_catalog/8-4-1.pdf
- 2022 年《天文日曆》可用作逐年節氣時刻的官方核對樣本：https://www.cwa.gov.tw/Data/service/notice/download/Publish_20211102103527.pdf

官方年曆是驗證資料，不應被誤當成一套涵蓋所有歷史年份的永久節氣資料庫。

## 3. 候選天文計算方案

候選採用 Skyfield（MIT License）搭配 NASA/JPL DE440s 行星星曆：
- Skyfield 為免費開源 Python 天文計算套件，MIT 授權。
- DE440s 覆蓋約 1849–2150 年，檔案約 32 MB。
- 以地心觀測的視太陽黃經求解每 15° 的交點，得到 24 節氣瞬間。
- 儲存時統一使用 UTC ISO 8601 時間戳；排盤時再依出生地 IANA 時區轉換比較。
- 將 12 個「節」事件作為月柱切換點，立春事件同時作為年柱切換點。

參考：
- Skyfield MIT 授權與套件說明：https://pypi.org/project/skyfield/
- Skyfield 星曆選擇與 DE440s 範圍：https://rhodesmill.org/skyfield/planets
- Skyfield 天文事件計算文件：https://rhodesmill.org/skyfield/almanac.html
- JPL 行星星曆資料說明：https://ssd.jpl.nasa.gov/planets/eph_export.html

## 4. 為何不直接採用簡化太陽公式

USNO 提供的簡化太陽座標公式精度約為 1 角分，適合一般近似用途；但太陽黃經每分鐘約變化 0.01° 左右，1 角分可能對應數分鐘的交節時間差。對出生時刻接近交節邊界的命盤，這可能造成月柱或年柱誤判。因此此簡化公式不作為正式排盤的唯一依據，只能作為獨立粗略交叉檢查。

來源：https://aa.usno.navy.mil/faq/sun_approx

## 5. 版本及測試規格

每筆節氣事件資料至少保存：
- term_id、term_name、solar_longitude_degrees
- instant_utc
- ephemeris_name、ephemeris_version
- calculation_library、library_version
- time_scale / apparent-geocentric convention
- source_validation_refs、validation_status

測試至少包含：
1. 以 HKO/CWA 官方年度曆書核對指定年份的 24 節氣時刻。
2. 每個節氣交點前一秒、交點瞬間、後一秒的分類測試。
3. 立春前後年柱切換測試。
4. 十二節前後月柱切換測試。
5. UTC 與出生地時區轉換測試，包括跨日、夏令時間及歷史時區。
6. 同一輸入、同一星曆及規則版本必須得到相同結果。

## 6. 暫不宣稱完成

目前尚未生成 DE440s 節氣資料檔，亦未完成 Skyfield 計算與官方年曆逐項交叉驗證。因此年柱、月柱仍未實作。不得用固定公曆日期或網路萬年曆結果代替精確交節瞬間。

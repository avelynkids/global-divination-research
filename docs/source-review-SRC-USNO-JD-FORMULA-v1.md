# 來源逐筆審查紀錄：SRC-USNO-JD-FORMULA

- 審查日期：2026-12-21
- 審查狀態：部分完成（官方技術頁面已核對）
- 證據等級：B（官方網頁）
- 原始來源：[U.S. Naval Observatory — Converting Between Julian Dates and Gregorian Calendar Dates](https://aa.usno.navy.mil/faq/JD_formula.html)

## 一、來源與範圍

頁面標題為「Converting Between Julian Dates and Gregorian Calendar Dates」，屬於 USNO 的天文資訊技術說明。其內容包含 JD 定義、公曆日期轉 JD 公式、公式適用範圍、示例，以及 Fliegel–van Flandern 的整數轉換程式。

## 二、已核實內容

1. JD 是從指定紀元起連續計算的日數，起算參考點為格林威治平正午（12h UT1）。
2. 頁面示例：AD 1978-01-01 00:00 UT1 = JD 2443509.5。
3. 頁面列出的公式適用於 AD 1801–2099，時間參數為 UT1 小時。
4. USNO 說明該公式取自 1990 年版 *U.S. Naval Observatory's Almanac for Computers*。
5. 頁面另列 Fliegel 與 van Flandern（1968）的整數轉換演算法，程式註解說明指定年月日的 JD 為格林威治正午對應值。
6. 頁面列出參考文獻：Fliegel, H. F. & van Flandern, T. C. 1968, *Communications of the ACM*, 11, 657。

## 三、對八字計算引擎的意義

必須把下列概念分開定義：

- **JD**：可含小數部分，表達一天中的時間位置。
- **JDN**：日序整數；必須明確指定採用的整數化／正午界定慣例。
- **時區與時間基準**：出生地民用時間、UTC、UT1 不是可互換的欄位。若採用需要 UT1 的公式，必須明確記錄時間尺度轉換及精度。
- **干支日序**：JDN 與六十甲子序號的對應，是另一層規則；USNO 不提供中國干支偏移值。
- **八字日界**：子初、子正等流派選擇不由 USNO 的天文公式決定。

## 四、不可超出來源的結論

此來源不能單獨證明：
- 中國傳統干支日序的起算偏移。
- 任何八字流派的換日規則。
- 以地方民用日期直接代替 UT1 日期的正確性。
- 1801–2099 年以外所列簡化公式的適用性。

## 五、審查狀態

- 來源標題、機構及技術內容：已核實。
- 公式適用範圍與 UT1 時間參數：已核實。
- 本專案實際採用的 JD/JDN 整數化與時區轉換規格：尚待引擎規格明確化及獨立測試。
- 權利狀態：尚未完成網站再利用授權審查。
- 是否可作日期轉換技術參考：可以；不可作干支或八字換日規則的唯一依據。

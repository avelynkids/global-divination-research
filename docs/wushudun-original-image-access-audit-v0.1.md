# 五鼠遁原葉影像取得與館藏查核補充紀錄 v0.1

- 日期：2027-01-01（Asia/Taipei）
- 研究分支：`research/wushudun-three-column-record-v0.1`
- 基底來源：PR #7 head `26abbad7bf9ae945c9191274ff96dc878ab88acc`
- 目的：記錄實際查詢 IA 06056502.cn、06067679.cn、NDL IIIF、NCL 古籍影像檢索的可重現證據與工具限制。
- 重要聲明：本次沒有取得任何目標原葉的可視像素；沒有進行字形裁切、沒有計算對照實例數量、沒有判定巳／己。本文不把 OCR 當字形證據，不提供猜測的葉碼或裁切座標。

## 1. 三欄當前可驗收狀態

| 欄位 | 本次結論 | 依據與限制 |
|---|---|---|
| rule_status | 依既有測試紀錄：子正換日 54/54、五鼠遁 120 組、完整測試 62 項 0 失敗；registry 狀態仍為 `implementation_candidate` | 本次未重新執行 CI；未修改任何引擎、規則、測試預期值或 registry。測試通過是候選程式規則的一致性證據，不等於歷史原葉校勘完成。 |
| reading_status | 文意讀作「甲己」 | 依專案負責人指定。引用時仍須保留各見證原字並加註讀法，不得靜默改字。 |
| glyph_witness | A、B、C 三見證均未完成原葉像素核讀；目前沒有可定案的字形結果 | 因工具無法交付可視原葉像素，尚未進入使用者指定的二分判定。紀錄狀態為 `assessment_status: blocked_before_image_review`、`glyph_result: not_assessed`。這不是新增的字形判定類別，也不是 `undetermined_reason: image_quality`；因為尚未看見影像，不能聲稱影像品質不足。 |

## 2. A 欄：IA 06056502.cn 與 06067679.cn

### 2.1 06056502.cn：已取得的實際檔案清單與元資料

可直接開啟：
- 項目頁：[https://archive.org/details/06056502.cn](https://archive.org/details/06056502.cn)
- metadata JSON：[https://archive.org/metadata/06056502.cn](https://archive.org/metadata/06056502.cn)
- OCR TXT：[https://archive.org/download/06056502.cn/06056502.cn_djvu.txt](https://archive.org/download/06056502.cn/06056502.cn_djvu.txt)
- Scandata XML：[https://archive.org/download/06056502.cn/06056502.cn_scandata.xml](https://archive.org/download/06056502.cn/06056502.cn_scandata.xml)
- Page-number JSON：[https://archive.org/download/06056502.cn/06056502.cn_page_numbers.json](https://archive.org/download/06056502.cn/06056502.cn_page_numbers.json)
- OCR DjVu XML：[https://archive.org/download/06056502.cn/06056502.cn_djvu.xml](https://archive.org/download/06056502.cn/06056502.cn_djvu.xml)

metadata 實際回傳：
- title：欽定協紀辨方書·卷一
- contributor：浙江大学图书馆
- scanningcenter：浙江大学
- sponsor：China-America Digital Academic Library (CADAL)
- subject：四庫全書／子部／術數類／清
- description：本书36卷，拆分成26冊；「欽定四庫全書·子部七·術數類」
- PPI：600
- imagecount：237
- BookReader data node：`ia800705.us.archive.org`（alternate `ia600705.us.archive.org`）
- `06056502.cn_tif.zip`：11,975,162 bytes；237 個 TIFF 頁；SHA-1 `69682edfee7171d2f25f81698594220ee22512e9`
- `06056502.cn_cnbook.zip`：19,104,457 bytes；479 個檔案；SHA-1 `37058ce54c5d836ca235bc8857ba7e502c121510`
- `06056502.cn.pdf`：8,582,736 bytes，Internet Archive 標示為 Text PDF
- `06056502.cn_djvu.xml`：1,530,459 bytes
- `06056502.cn_scandata.xml`：76,234 bytes
- Page-number JSON confidence：0；頁碼辨識沒有可信的自動頁碼結果。

IA 項目頁可核對以上基本書目欄位與 237 pages／600 PPI，並提供 BookReader 預覽及下載清單。

### 2.2 實際嘗試的下載／BookReader 路徑與結果

| 嘗試 | URL／操作 | 工具實際回應 | 可得結論 |
|---|---|---|---|
| IA 原始項目 metadata | `https://archive.org/metadata/06056502.cn` | 成功回傳 JSON，含檔案清單、data node、SHA-1、頁數 | 已取得檔案存在及數量資訊，未取得二進位內容 |
| IA OCR TXT | `https://archive.org/download/06056502.cn/06056502.cn_djvu.txt` | 成功回傳文字；OCR 大量錯亂，無法穩定命中「五鼠遁」「甲己日起甲子時」等關鍵字 | 只可作為不可靠導航嘗試，不可用於字形或精確頁碼判定 |
| IA Scandata XML | `https://archive.org/download/06056502.cn/06056502.cn_scandata.xml` | 可列為 metadata 檔案，但本次抓取未能輸出可用的逐葉影像 URI 對照 | 未得到目標葉 index |
| IA page-number JSON | `https://archive.org/download/06056502.cn/06056502.cn_page_numbers.json` | 成功回傳 237 個 leafNum；各頁 pageNumber 空白、confidence null，整體 confidence 0 | 不能由該 JSON 反推古籍葉碼 |
| IA BookReader 項目頁 | `https://archive.org/details/06056502.cn/page/n100/mode/1up` | 可讀項目頁，BookReader 預覽區由 JavaScript 載入 | 抽取器未取得預覽影像 |
| IA BookReaderJSIA | data node `ia800705.us.archive.org`，帶 id、itemPath、server、subPrefix、format=jsonp 參數 | JSIA wrapper 頁可讀到其會再發出 JSONP 請求；直接呼叫 JSONP 端點回 HTTP 400 | 沒有取得頁面 manifest／index-to-leaf mapping |
| IA BookReaderImages | data node `ia800705.us.archive.org` 的 BookReaderImages.php，測試 JP2／TIFF 檔案請求 | 回 HTTP 500 | 沒有取得 JPEG 頁面影像 |
| IA 單頁路徑 | `https://archive.org/download/06056502.cn/page/n100.jpg` 及 IIIF-like page 路徑 | fetch_content 回 `empty_content` | 未能將二進位頁面影像交給像素檢視工具 |
| IA ZIP 下載 | `06056502.cn_tif.zip`、`06056502.cn_cnbook.zip` | container download 無法下載；web open 對二進位檔回 inaccessible | 沒有 ZIP 可供解壓或產生裁切 |

**重要：** `n100` 只是端點測試用頁序，不是〈五鼠遁〉所在頁。不得把它報成目標葉。由於 OCR 與 page-number JSON 都不能定位，現階段無法提供目標葉序號、原葉頁 URL 或可信裁切座標。

### 2.3 06067679.cn：實際取得的 metadata

可直接開啟：
- 項目頁：[https://archive.org/details/06067679.cn](https://archive.org/details/06067679.cn)
- metadata JSON：[https://archive.org/metadata/06067679.cn](https://archive.org/metadata/06067679.cn)
- OCR TXT：[https://archive.org/download/06067679.cn/06067679.cn_djvu.txt](https://archive.org/download/06067679.cn/06067679.cn_djvu.txt)
- Scandata XML：[https://archive.org/download/06067679.cn/06067679.cn_scandata.xml](https://archive.org/download/06067679.cn/06067679.cn_scandata.xml)

metadata 實際回傳：
- title：欽定協紀辨方書·卷一
- contributor：浙江大学图书馆
- scanningcenter：浙江大学
- sponsor：China-America Digital Academic Library (CADAL)
- subject：四庫全書／子部／術數類／清
- description：本书36卷，拆分成23冊；「欽定四庫全書·子部七·術數類」
- PPI：600
- imagecount：234
- BookReader data node：`ia800705.us.archive.org`（alternate `ia600705.us.archive.org`）
- `06067679.cn_tif.zip`：11,383,999 bytes；234 頁；SHA-1 `f8810c0fe55f89ebd171e5766a01f4dd6355583b`
- `06067679.cn_cnbook.zip`：18,050,260 bytes；SHA-1 `8b1e0636fe306c8bf8ce5d5ced7b675a6ecd3835`
- `06067679.cn.pdf`：8,252,151 bytes；SHA-1 `27a6d9d8209ce9194d9ac6743222a2f9c38f942d`
- `06067679.cn_scandata.xml`：75,271 bytes
- Page-number JSON confidence：0。

### 2.4 兩個 IA 項目的關係判定

**已證實的相同處：**
- 兩個項目皆著錄為《欽定協紀辨方書·卷一》。
- 兩者皆由浙江大學圖書館提供、浙江大學掃描。
- 兩者皆標示 600 PPI。
- 兩者皆標示四庫全書／子部七／術數類。

**已證實的不同處：**
- 06056502.cn 為 237 頁、拆分 26 冊；06067679.cn 為 234 頁、拆分 23 冊。
- 兩者的原始 China Book ZIP SHA-1 不同；TIFF ZIP SHA-1 也不同。
- 兩者是不同 Internet Archive identifier 與不同數位檔案，不是同一個檔案的重複 URL。

**仍未能證實：**
- 是否同一版次／同一四庫抄本系統的不同掃描。
- 是否掃描同一實體本、不同實體本，或不同拆冊組合。
- 版心／書口是否有「欽定四庫全書」。
- 行款與朱墨套印情況。
- 〈五鼠遁〉所在目標葉是否在兩個項目都存在，以及葉序是否相同。

**暫定判定：** 兩項在目錄描述層級均屬四庫全書子部術數類數位化資料；不能僅憑相同 title／contributor／subject 就宣稱同版同本。原葉指紋核驗尚未完成。

### 2.5 對照實例清點

本次可視原葉影像數量：0。
因此己組與巳組的原葉對照實例數量均為 0（不是原書中不存在，而是本次沒有可讀影像供清點）。

| 組別 | 指定對照語 | 原葉實例數 | 葉序／位置 | 裁切 |
|---|---|---:|---|---|
| 己組 | 甲與己合 | 0 | 未定位 | 無 |
| 己組 | 己日子時 | 0 | 未定位 | 無 |
| 己組 | 從甲至己越五日 | 0 | 未定位 | 無 |
| 巳組 | 巳與申合 | 0 | 未定位 | 無 |
| 巳組 | 巳酉丑合金局 | 0 | 未定位 | 無 |

沒有任何同倍率裁切圖、像素座標或裁切連結。故不得作 `glyph_not_distinguished` 或「穩定歸入己／巳組」判定。

## 3. B 欄：乾隆內府本《欽定協紀辨方書》

### 3.1 先修正 NDL 識別碼層級

- NDL parent/aggregate record：`pid/2609626`，NDL 書誌記錄標示 15 冊。
- 透過 NDL Search 的卷號列表，實際找到卷冊 [1] 的個別數位紀錄：`pid/2574119`。
- 卷冊 [1] 詳目：[https://ndlsearch.ndl.go.jp/books/R100000039-I2574119](https://ndlsearch.ndl.go.jp/books/R100000039-I2574119)。
- 卷冊 [1] viewer：[https://dl.ndl.go.jp/pid/2574119](https://dl.ndl.go.jp/pid/2574119)。
- 卷冊 [1] IIIF manifest：[https://dl.ndl.go.jp/api/iiif/2574119/manifest.json](https://dl.ndl.go.jp/api/iiif/2574119/manifest.json)。
- Parent pid/2609626 所列 manifest URL：[https://dl.ndl.go.jp/api/iiif/2609626/manifest.json](https://dl.ndl.go.jp/api/iiif/2609626/manifest.json)；本次直接取回回 HTTP 404。卷冊影像需使用個別 pid，而非 parent pid。

### 3.2 實際取得的 IIIF manifest 資訊

卷冊 [1] manifest 由 fetch_content 成功讀取，標示：
- label：欽定協紀辨方書36卷. [1]
- Persistent ID：info:ndljp/pid/2574119
- Publisher：內府刊朱墨套印
- Publication Date：乾隆6（1741）
- Call Number：さ-88
- Bibliographic ID：000007567664
- Access restrictions：PDM
- Sequence：individuals
- 每一 canvas 影像尺寸：6508 × 6116 pixels
- manifest 有連續 canvas；viewer 頁面顯示總數 155 コマ。
- IIIF image URL 格式例如：
  - 第 1 個 canvas：[https://dl.ndl.go.jp/api/iiif/2574119/R0000001/full/full/0/default.jpg](https://dl.ndl.go.jp/api/iiif/2574119/R0000001/full/full/0/default.jpg)
  - 第 2 個 canvas：[https://dl.ndl.go.jp/api/iiif/2574119/R0000002/full/full/0/default.jpg](https://dl.ndl.go.jp/api/iiif/2574119/R0000002/full/full/0/default.jpg)
  - 第 3 個 canvas：[https://dl.ndl.go.jp/api/iiif/2574119/R0000003/full/full/0/default.jpg](https://dl.ndl.go.jp/api/iiif/2574119/R0000003/full/full/0/default.jpg)

這些是可直接開啟的影像服務 URL 範例，但不是〈五鼠遁〉目標葉的定位結果。

### 3.3 為何尚未定位目標葉

- NDL viewer `pid/2574119` 頁面可讀，顯示總計 155 コマ、網際網路公開、可選 JPG／PDF 及普通／高解析度下載。
- NDL manifest 只給 canvas 序號與影像 URI；目前取得的 manifest 沒有葉碼、頁面文字或章節標籤。
- NDL plain-text record `https://mina.ndl.go.jp/books/R100000039-I2574119` 顯示「未校正」文字資料需登入後下載；未取得完整可搜尋文字。
- 本次直接開啟 NDL IIIF JPEG URL，web 工具回報 inaccessible；fetch_content 能解析 manifest JSON，不能把 JPEG 像素傳回供本次視覺檢查。
- 因此尚不能把 canvas 1–155 中任一張指認為卷一〈五鼠遁〉葉；不得猜 canvas 編號或裁切座標。

### 3.4 朱墨套印與行款指紋

書誌／manifest 層級已明確標示「內府刊朱墨套印」、乾隆六年；這支持版本描述屬內府本候選。
但目標葉本身是否能看見朱墨套印、版心／書口文字、每半葉行數、每行字數，仍未目視核讀。

| 指紋 | 書誌／manifest 證據 | 原葉目視 |
|---|---|---|
| 朱墨套印 | 明確著錄內府刊朱墨套印 | 未核讀 |
| 乾隆六年 | 明確著錄 | 未核讀原葉序跋 |
| 版心／書口 | 無可用書誌值 | 未核讀 |
| 行款 | 無可用書誌值 | 未核讀 |
| 五鼠遁目標字 | 無 | 未定位、未裁切 |

### 3.5 CiNii 16 冊與 NDL 15 冊

- CiNii `BB20251853` 頁：[https://ci.nii.ac.jp/ncid/BB20251853](https://ci.nii.ac.jp/ncid/BB20251853)。
- CiNii 實際著錄：乾隆六年序、內府、朱墨套印、16 冊；所列大學圖書館館藏為大阪府立中之島圖書館，冊次以卷1、卷2–3等 16 個分冊單位列出。
- NDL parent `pid/2609626` 實際著錄：15 冊；所藏機構為日本國立國會圖書館，請求記號 さ-88。
- NDL 的卷冊 [1] `pid/2574119` 亦歸屬其 parent `pid/2609626`。

**處理方式：**
1. 16 冊與 15 冊是兩個館藏書誌紀錄的冊數描述，不可相加、平均或直接視為互相矛盾的同一件實物。
2. CiNii 所列大阪府立中之島圖書館與 NDL 自藏 さ-88 應分作不同館藏 copy records。
3. 冊數差異可能來自裝訂／合冊／分冊方式，但目前沒有兩館實物逐冊對照證據，故具體原因標記 `undetermined`。
4. 版本層級可暫記同為乾隆六年內府刊朱墨套印的書目描述；不能推定兩館是同一份實物或同一套影像。

### 3.6 新文豐《珍本術數叢書》65–66

CiNii `BA65332790`：[https://ci.nii.ac.jp/ncid/BA65332790](https://ci.nii.ac.jp/ncid/BA65332790)。

目前能確認的是 1995 年新文豐出版的影印叢書書誌；尚未取得該冊版權頁、底本說明或可供比對的目標原葉影像。因此：
- 底本：**未查證**。
- 不得引用為乾隆內府原刻見證。
- 不得只因叢書總介或其他卷冊可能使用四庫本，就把本冊指定為文淵閣四庫本或內府本。
- 後續需取得影印本版權頁／編例／底本說明，並以朱墨套印及行款指紋核對。

## 4. C 欄：國家圖書館 rbook.ncl.edu.tw

### 4.1 實際查到的入口與檢索表單

- 古籍影像檢索入口：[https://rbook.ncl.edu.tw/NCLSearch/Search/Index/1](https://rbook.ncl.edu.tw/NCLSearch/Search/Index/1)。
- 入口頁可讀，並可取得 HTML 表單。表單 action 為 `POST /NCLSearch/Search/SearchResult/1`。
- 簡易查詢欄位包括：
  - `Title_Main`（題名）
  - `Description_Edition`（版本）
  - `HasImage`（是否有影像）
- 進階查詢包括 `All2`、`Keyword_1`、`Field_1` 等欄位；可選「題名」及「版本」欄位。
- 此表單有動態 anti-forgery token；目前只讀網頁工具可讀表單 HTML，但不能送出該 POST 查詢。

### 4.2 本次實際檢索結果

- 以公開網頁搜尋 `site:rbook.ncl.edu.tw` 搭配《御定星曆考原》、康熙五十二年、銅活字本及〈五鼠遁〉，沒有取得可核實的書目詳目或影像頁。
- 目前未取得 NCL 的具體館藏書目 ID、影像頁 URL、頁數／葉碼或 IIIF manifest。
- 因此不能宣稱已在 NCL 找到該康熙銅活字本的線上原葉影像。

### 4.3 可複核的人工檢索路徑

在入口頁：
1. 開啟「簡易查詢」。
2. 題名欄 `Title_Main` 輸入「御定星曆考原」。
3. 版本欄 `Description_Edition` 輸入「康熙五十二年」或「銅活字本」；若無結果，再分別只輸入其中一個詞。
4. 勾選 `HasImage`（是否有影像）。
5. 查詢後逐筆檢查館藏地、版本描述、冊數、影像標記與原始書影；需進入書影查看卷一〈五鼠遁〉及相鄰葉。
6. 若搜尋結果只顯示目錄文字，或只有影像標記但影像無法開啟，均不得標示已取得原葉。

**本次狀態：未查證（查詢表單已定位，但因 POST 操作工具限制未送出查詢）。**

## 5. 使用者指定的字形判定二分法：本次尚未進入

本次不能以 `image_not_acquired` 作為新增的最終字形理由，也不能把它偽裝成 `image_quality`。

使用者指定的最終判定規則原樣保留：
- 影像解析度／墨色不足以判讀：`glyph_result: undetermined`，`undetermined_reason: image_quality`。
- 影像清晰，且同葉及相鄰葉多個對照實例穩定無系統性區別：`glyph_result: glyph_not_distinguished`，範圍僅限該份見證。
- 目標字穩定歸入己組或巳組：對該份見證的該一字定案，必附同倍率裁切及多例對照依據。

**本次三份原葉像素均未進入視覺檢查，故不符合上述任何一個最終判定條件。** 應標為「校勘程序尚未進入影像判讀階段」，不是將字形結論改為第三種值。

## 6. 申請稿狀態

三份單葉數位化申請稿已備妥於：
- [三欄校勘紀錄 v0.1](https://github.com/avelynkids/global-divination-research/blob/research/wushudun-three-column-record-v0.1/docs/wushudun-three-column-collation-record-v0.1.md)

收件對象：
1. 韓國國立中央圖書館：CNTS-00115845363。
2. 國立故宮博物院：故殿006973–006974。
3. 中央研究院傅斯年圖書館：條碼106804。

三份均為草稿，未寄出、未提交線上表單、未請館方調件。

## 7. 需要補上的實際材料

### A. IA 06056502.cn／06067679.cn
- 可讀原葉像素，或原始 TIFF／JP2／PDF 檔案可下載副本。
- BookReader page index 到原始 leaf number 的映射。
- 卷一〈五鼠遁〉所在掃描頁序號及實體葉碼。
- 目標葉及相鄰葉完整彩色影像。
- 版心／書口、行款、朱墨套印目視指紋。
- 同倍率目標字與五組對照字裁切，附原圖座標、倍率、來源頁與對照數量。

### B. NDL 內府本
- 從卷冊 [1] 155 個 canvas 中定位〈五鼠遁〉的 canvas 序號及實體葉碼。
- 下載或可視化 NDL IIIF image service 的原頁像素。
- 目標葉與相鄰葉裁切及指紋記錄。
- 若要釐清 15／16 冊，需取得 NDL 與大阪府立中之島圖書館的逐冊裝訂／館藏資料。

### C. NCL 康熙銅活字本
- 送出題名／版本／有影像篩選查詢（或以人工瀏覽器執行）。
- 找到書目詳目、館藏號及影像頁。
- 實際開啟卷一目標葉及相鄰葉。

## 8. GitHub 與專案邊界核對

- PR #7：仍為 open、非 draft、未合併；base `test/hour-pillar-wushudun-v0.1`；head `research/wushudun-witness-collation-v0.1`；head SHA `26abbad7bf9ae945c9191274ff96dc878ab88acc`。
- 新分支 `research/wushudun-three-column-record-v0.1` 已存在。
- GitHub 對該分支名稱的 PR 搜尋結果為空；本次沒有為新分支建立 PR。
- 本次所有 GitHub 寫入只新增／修正文獻紀錄文件；未改引擎、規則、測試預期值、registry 或專案指令。
- `HOUR-PILLAR-WUSHUDUN-001` 狀態維持 `implementation_candidate`。
- 三份館藏申請稿未送出。
- 沒有合併 PR #7。

## 9. 行數差異說明

GitHub compare 對新增文件回報 304 additions；GitHub API 取回檔案文字後，以 JavaScript `split("\\n").length` 計算為 305。

原因：檔案最後有一個結尾換行字元。以換行字元分割時，結尾換行後會多出一個空字串元素，因此陣列長度為 305；實際新增的文字行／換行計數是 304。這是計數口徑差異，不是多出一行正文。

## 10. 本次結論

本次完成的是**原始數位資源與館藏入口的實際追查**，並取得 IA 兩個 item 的檔案 metadata、NDL 第一冊 IIIF manifest 及 NCL 搜尋表單結構。這些證據讓後續定位路徑更具體，但尚未取得任何一張目標原葉像素。

因此，這份補充紀錄仍不能作為「巳／己字形校勘已驗收」的證明。不得宣稱已有版心／行款／朱墨判定、對照字裁切、實例清點或字形定案。

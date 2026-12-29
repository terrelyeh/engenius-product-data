# engenius-product-data

EnGenius 產品資料的公開版：產品規格（給程式讀）、產品 icon、去背產品照、Logo、共用圖示。網頁、工具、報表直接從這裡讀最新的，不用每次重新打包。

- **正本**：產品照、產品 icon、Logo 的正本在私有的品牌素材庫，這裡放的是可以公開、縮成網頁尺寸的版本。要改圖先改品牌素材庫，再同步過來。
- **規格檔**：`data/` 的正本就在這裡。
- **維護**：Terrel（terrelyeh）

## 怎麼讀

推上 `main` 約 5 分鐘內生效：

```
https://raw.githubusercontent.com/terrelyeh/engenius-product-data/main/data/cameras.json
https://raw.githubusercontent.com/terrelyeh/engenius-product-data/main/product-icons/ecc100_iso.png
```

瀏覽器可以直接 `fetch()`（允許跨網域）。讀不到時請用程式內建的備份，不要讓畫面壞掉。

## 資料夾

```
data/
  cameras.json        攝影機規格：視角、解析度、串流寬高、紅外線、DORI、對應的圖
schema/
  cameras.schema.json 欄位定義
product-icons/        產品 icon：<型號>_front.png 正面、<型號>_iso.png 斜角
                      大多來自公司 icon 簡報 V3.0；新型號用產品照片產生（.claude/skills/product-icon/）
product-photos/       去背產品照，多角度，長邊最多 1600 px：<類別>/<型號>_<角度>.png
line-art/             大線稿，每個型號一張：<型號>.svg（畫法與用法見 line-art/README.md）
line-art-iso/         等角斜視線稿：大圖、小圖，淺色、深色（見 line-art-iso/README.md）
logo/
  engenius/           公司 Logo：SVG＋PNG，black 用在淺底、white 用在深底
  engenius-cloud/     EnGenius Cloud Logo：只有 PNG
icons/
  icons.js            共用圖示原始碼（客製樣板用，v1.2）
                      只有最早的 15 個小圖示、7 張示意圖，其他只有 SVG 檔
  small/              24×24 小圖示 SVG，顏色跟著文字色（currentColor）
                      camera-dome／bullet／fisheye／generic：攝影機類型小圖（小尺寸按類型，不按型號）
                      網路、伺服器、使用者端設備、場所、狀態等常用圖示也在這裡；
  overview.svg        小圖示總覽，依用途分組、附檔名（tools/build_icon_overview.py 產生）
  illustrations/      96×96 設備示意圖 SVG（不是產品照，用的時候標「示意圖」）
                      desktop（桌機、管理端）、server（伺服器）是通用設備；跟 small/ 同名的是同一種設備
tools/check.py        檢查規格檔與圖檔
```

### 產品照的角度

| 檔名裡的字 | 意思 |
|---|---|
| `front` | 正面 |
| `front-top` | 正面，帶一點俯角 |
| `angle` / `angle-alt` | 斜側／另一側的斜側 |
| `side` | 側面 |
| `back` | 背面 |
| `ceiling` | 吸頂安裝的樣子 |

## 規格檔

- **版本**：檔案最上面的 `schema` 是格式版本。加型號、改數字不升版；改欄位名稱或意思才升，讀的程式看到不認得的版本就用內建備份。
- **視角**：定焦寫一個值，變焦寫 `[廣角, 望遠]`。
- **`resolution` 與 `stream`**：`resolution` 是規格書的最高解析度；`stream` 是 Cloud 即時影像實際的寬高，算 DORI 用這個（ECC100、ECC120 的感測器是 2592×1944，串流是 1600×1200）。
- **Z 型號**：沒有機身儲存，錄到外部儲存，鏡頭與規格跟同型號一樣，圖也共用。
- **來源**：EnGenius 產品技術規格（2026-12-09）。數字有疑問以官方規格頁為準。

## 規則

- **只放已發表的產品**：還沒發表的產品、Illustrator 原檔、品牌手冊不放這裡。
- **檔名一律小寫**：`<型號>_<角度>.png`。網站伺服器分大小寫。
- **推上去會自動檢查**：`python3 tools/check.py`，必填欄位、數字範圍、圖檔存在、檔名小寫。
- **每次加型號或改規格**：在 `CHANGELOG.md` 加一行。
- **新型號的圖**：先用 product-icon skill 從產品照片做產品 icon，再用 line-art skill 畫線稿。

- **加小圖示**：24×24、線寬 1.6、圓角線頭、正面視角、只用 `currentColor`；自己畫，不從別的圖示庫複製。加完把名稱寫進 `tools/build_icon_overview.py` 的分組並跑一次，`tools/check.py` 會檢查有沒有漏。

## 使用範圍

圖片與 Logo 的著作權屬於 EnGenius，只用在介紹或使用 EnGenius 產品的地方。Logo 照原樣使用，不改顏色、比例、字距。

---
name: line-art
description: 幫 EnGenius 產品畫「大線稿」SVG（每個型號一張，96×96、線寬 1.6、顏色用 --ill-* 變數，跟共用圖示庫的示意圖同一套畫法），放進這個 repo 的 line-art/；另有等角斜視的 iso 類（line-art-iso/，大圖 240、小圖 96，給產品頁、規格書、簡報）。只要使用者想補線稿、幫某個型號或某一類產品（AP、交換器、Gateway、攝影機…）畫線稿、新型號要有線稿、改某張線稿、換線稿的色調或看不同色調的效果、做線稿的變形版，都用這個 skill，即使沒說「line art」或「線稿」而是說「示意圖」「線條圖」「icon 的線條版」。不適用：24 px 的類型小圖（icons/small/）、產品照或產品 icon 本身。
---

# 大線稿

每個型號一張手寫 SVG，看產品 icon 畫，不是自動描線（自動描出來的線會有毛邊、雜線，2026-12 試過被退回）。

畫法的細節在 `references/style.md`，**動筆前先讀**；那裡有顏色怎麼分、角度怎麼抓、各類產品怎麼畫、同系列怎麼分。

## 要從使用者那裡拿到什麼

- **只要型號或類別的名字**（例如「ECW220」「所有交換器」）：repo 的 `product-icons/` 已經有那個型號的圖，就照圖畫，不用再要圖。
- **repo 沒有那個型號的圖**（新型號）：請使用者給一張參考圖，產品 icon（正面＋斜角）最好，產品照或規格書截圖也行。新型號的 icon 應該先放進 `product-icons/`（之後別的地方也要用），再畫線稿。
- **只有文字描述、沒有圖**：不要憑文字畫。外型、比例、埠的排法用猜的，畫出來會跟實機對不上；跟使用者說要一張圖。
- **可以順便問的**（使用者沒說就照規則）：哪些特徵最重要、跟哪一款要分得開、要不要變形版。

## 流程

### 1. 確認要畫哪些

- 使用者說一類（例如「AP」），就從 `product-icons/` 找出那一類的型號（看檔名開頭：ECW=AP、ECS=交換器、ESG=Gateway、ECC=攝影機、EVS=NVS、EOC／ENH／ENS=戶外橋接、EXT／EPC／ECP=PoE 擴充與 PDU）。
- 列出型號、哪些已經有線稿（`line-art/` 裡有同名檔）、哪些沒有，先跟使用者確認範圍。已經有的不要重畫，除非使用者要改。
- 型號多（超過 8 張）就分批，一批一個系列，畫完一批讓使用者看過再繼續。這樣規則有問題時只要重畫一批。
- Z 型號（例如 ECC100Z）跟同型號共用一張，不另外畫。

### 2. 看圖、列特徵

先一次看整類的產品 icon，再挑範圍：

```bash
python3 .claude/skills/line-art/scripts/preview.py icons ecw --out /tmp/line-art-work/icons.png
```

它把型號開頭符合的 icon（斜角＋正面）拼成對照圖（一張 12 個型號，多的拆成 `icons-2.png`…；細長的設備加 `--per 4` 放大），用 Read 打開看；終端機會列出 **icon 檔案完全相同的型號**。icon 一樣的型號直接歸成一組、畫成一樣（我們只能照 icon 畫，icon 沒有差別就畫不出差別），在交付說明裡列出來。要看細節再 Read 單張的 `product-icons/<型號>_iso.png`、`_front.png`；`product-photos/<類別>/<型號>_*.png` 有的話也看，那是實拍照。

- **正面圖和斜角圖不一致時**：正面的長寬比、圓角、正面上的東西以正面圖為準；只有從側面或斜角才看得到的東西（厚度、側邊的埠、底部的燈）以斜角圖為準。不一致的地方寫進交付說明。

畫之前，先替這一批寫一張短表：型號 → 外型 → 3–6 個要畫的特徵 → 跟同系列哪一款差在哪。同系列的放在一起比，才不會畫完才發現兩張分不出來、或把一樣的畫成不一樣。

### 3. 畫

- 先畫在暫存資料夾（例如 `/tmp/line-art-work/`），不要直接寫進 `line-art/`，確認後才搬。預覽和檢查都可以用 `--dir` 指到這個資料夾。
- 照 `references/style.md`：根節點照抄、顏色只用五個變數、正面為主帶一點厚度、撐滿畫布。
- 同類先參考現有範例（style.md 第 8 節）的座標和比例，讓整套看起來是同一個人畫的。

### 4. 自己檢查

```bash
python3 .claude/skills/line-art/scripts/check_svg.py /tmp/line-art-work
python3 .claude/skills/line-art/scripts/preview.py sheet <型號>... --dir /tmp/line-art-work --out /tmp/line-art-work/sheet.png
```

- 型號清單裡可以加 repo 已經有的同類線稿（例如 `ecw220`）：`--dir` 找不到就讀 `line-art/`，新舊並排才看得出風格有沒有一致。
- `check_svg.py`：檢查畫布、線寬、顏色變數、不該出現的元素。有 ✗ 一定要修；有 ! 看情況。
- `preview.py sheet`：產生對照圖（每張 4 個型號，多的會拆成 `sheet-2.png`…），左邊是產品 icon、右邊是線稿的淺色、深色和 48 px。**用 Read 打開 PNG 真的看一次**，問自己：
  - 外型、長寬比跟產品 icon 對得上嗎？
  - 同系列並排，分得出來嗎？
  - 48 px 時還看得出是什麼嗎？
  - 有沒有線歪掉、重疊、超出邊界？
- 看到問題就改，再產生一次。通常要來回一兩次。

### 5. 給使用者看

```bash
python3 .claude/skills/line-art/scripts/preview.py page <型號>... --dir /tmp/line-art-work --out /tmp/line-art-work/preview.html
```

頁面上可以切換色調（`scripts/palettes.json` 的預設、深色、品牌藍、冷灰、單色列印），每張旁邊有產品 icon。把頁面連結給使用者，並說明：

- 這批畫了哪些、各自強調哪些特徵。
- 哪幾張你自己沒把握（產品 icon 看不清楚、同系列分不出來）。

### 6. 收進 repo

使用者看過、說可以之後：

1. 把 SVG 搬到 `line-art/<型號>.svg`（小寫）。
2. 攝影機：在 `data/cameras.json` 對應型號（含 Z 型號）填上 `images.line`。其他類別目前沒有規格檔，程式照檔名找。
3. 更新 `line-art/README.md` 的「目前有」，`CHANGELOG.md` 補一行。
4. 跑 `python3 tools/check.py` 和 `check_svg.py`，都要通過。
5. 開分支、commit、開 PR；不要直接推 main，除非使用者說可以。

## 色調

線稿不寫死顏色，所以**換色調不用重畫**：

- 要看不同色調：用 `preview.py page`，頁面上切換。
- 要新增一組色調：在 `scripts/palettes.json` 加一組（`bg`、`line`、`top`、`fill`、`detail`、`led`），頁面會自動多一個按鈕。
- 要在網頁上用某組色調：在外層設 CSS 變數，例如 `.dark { --ill-line:#c9d2e0; --ill-top:#2f3a4f; … }`。

## iso 類（等角斜視）

另一類線稿：看得到頂面、正面、側面三面，比例照實機，給產品頁、規格書、簡報這類大尺寸的地方。使用者說「iso」「等角」「斜角線稿」「擬真版」「立體的線稿」就是這類。**動筆前先讀 `references/iso.md`**（角度與座標換算、大小圖各畫什麼、線寬、各產品線的特徵）。

- **每個型號一個描述檔** `line-art-iso/src/<型號>.py`（一個 `draw(d)` 函式，座標用參考圖的像素），由 `scripts/iso.py` 算成兩張：`line-art-iso/large/<型號>.svg`（240×240，細節完整）、`line-art-iso/small/<型號>.svg`（96×96，細節精簡：埠畫成實心塊、燈留位置、標誌留著）。大小圖用同一份描述，`d.big` 決定細節等級。SVG 不手改。
- **iso.py 提供**：外型 `d.box()`（盒子）、`d.plate()`（圓角板 AP）、`d.dome()`（半球攝影機），會自動縮放置中並畫好三個面；正面畫筆 `ports()`（會檢查留縫）、`console()`、`sfp()`、`usb()`、`led()`、`dot()`、`dash()`、`cloud()`、`rect(role=…)`。完整說明與範例在 `references/iso.md` 第 8 節。
- **顏色寫死的版本**（淺色、深色，給 PowerPoint、Figma）由 `tools/build_iso_exports.py` 產生到 `line-art-iso/export/{light,dark}/{large,small}/`，不要手改。
- 流程跟正面線稿一樣（列特徵 → 先輸出到暫存資料夾 → 檢查 → 給使用者看 → 收進 repo），參考圖用 `product-icons/<型號>_iso.png`、`_front.png`；沒有 icon 就看 `product-photos/` 的照片。

```bash
python3 .claude/skills/line-art/scripts/iso.py line-art-iso/src/<型號>.py --out /tmp/line-art-work   # 試畫
python3 .claude/skills/line-art/scripts/iso.py --all                                                 # 寫進 repo
python3 .claude/skills/line-art/scripts/check_svg.py line-art-iso/large line-art-iso/small
python3 tools/build_iso_exports.py
python3 tools/check.py
```

`check_svg.py` 對 `large/` 資料夾裡的檔案（`line-art-iso/large/` 或試畫的 `<暫存>/large/`）改用 240 的畫布檢查；`tools/check.py` 會確認 SVG 與匯出檔都是最新的。

## 變形

變形是另外畫一張，只在使用者要時才做：

- **檔名**：`<型號>--<變形>.svg`，例如 `ecw536--simple.svg`（兩個連字號，因為型號本身可能有連字號）。
- **常見變形**：
  - `simple`：精簡版，只留外框和最主要的 1–2 個特徵，給 48 px 左右用。
  - `ceiling`、`wall`：安裝姿勢（吸頂、壁掛）。
  - `back`：背面（看網路埠、電源孔）。
- 畫法規則跟一般線稿一樣，也要跑檢查和預覽。

## 為什麼這樣定

- **一種角度**：用得到線稿的地方（選單、說明頁、平面圖、列印的安裝圖）都是「認出是哪一台」，一種角度就夠；要看其他角度有產品照。
- **小尺寸另外有類型小圖**：96 px 的線稿縮到 32 px 以下會糊；地圖、清單上用 `icons/small/` 的類型小圖（按類型不按型號）。
- **手寫不描線**：自動描線的線條有毛邊、Logo 變雜線；手寫 SVG 乾淨、檔案小（每張 1 KB 左右）、之後好改。

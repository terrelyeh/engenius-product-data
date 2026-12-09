---
name: product-icon
description: 用產品照片產生 EnGenius「產品 icon」：正面（<型號>_front.png）和斜角（<型號>_iso.png）兩張透明 PNG，畫風跟 product-icons/ 現有的一致，用 genimg（Codex 內建產圖）以照片和同產品線的現有 icon 當參考圖。只要使用者要幫新型號做產品 icon、缺 icon 要補、icon 上的型號或零件畫錯要重做、有了產品照片想轉成 icon，或新產品上市要準備圖，都用這個 skill，即使只說「把照片轉成 icon」「做 product icon」「產品圖」。做完 icon 可以接著用 line-art skill 畫線稿。不適用：線稿（line-art skill）、24 px 類型小圖（icons/small/）、行銷情境圖。
---

# 產品 icon

新產品上市時一定有產品照片，其他圖都從照片生出來：照片 → 產品 icon（這個 skill）→ 線稿（line-art skill）。

產圖用 `genimg`（`genimg --help`；不能用先跑 `genimg --doctor`）。每張約 1 分鐘，同時最多 4 張。

## 要從使用者那裡拿到什麼

- **產品照片**：至少一張斜角、一張正面，去背或白底都行。只有斜角也可以，正面要在指令裡寫清楚怎麼看（攝影機就是這樣做的）。
- **型號和產品類型**：決定要用哪條產品線的角度和畫風（`references/prompts.md`）。
- **沒有照片、只有文字或規格書**：不要產。AI 會自己補零件，畫出來跟實機對不上；請使用者給照片。

## 流程

### 1. 準備參考圖

```bash
uv run --no-project --with pillow python .claude/skills/product-icon/scripts/prep_refs.py <工作資料夾> \
  photo_angle=<照片斜角> photo_front=<照片正面> <型號A>_iso=product-icons/<型號A>_iso.png ...
```

- 把照片和參考 icon 都放到白底、長邊 1024，存進 `<工作資料夾>/refs/`。透明 PNG 直接給 genimg，背景會被讀成黑色。
- **風格參考挑同產品線的 2 款現有 icon**（AP 挑 AP、交換器挑交換器）。重做已經有官方 icon 的型號時，不要附它自己的 icon。
- **有姊妹機種就附它**（例如 EVS1002D 附 EVS1004D），並在指令裡點名「它是第 2 張圖的 2 槽版」。這比描述角度更有效。

### 2. 看照片、列零件清單

逐項列出：埠的種類和數量、分組、燈號、按鈕、天線、接頭、Logo 位置、機身顏色、照片上看得清楚的小字。這份清單同時是指令的內容，也是第 4 步的檢查表。

### 3. 寫指令、產圖

照 `references/prompts.md` 組指令：

- **開頭**：說明要重畫哪一張照片、型號、產品類型。
- **零件**：數量用大寫寫死（exactly EIGHT ports）；看得到的小字逐字寫出來，不然它會自己編。
- **角度**：依產品線選對應那段。
- **畫風**：依產品線選對應那段，加上機身顏色。

把每張的輸出檔、參考圖、指令寫成 jobs.json，然後執行：

```bash
uv run --no-project python .claude/skills/product-icon/scripts/gen.py <jobs.json>
```

- 每張旁邊會存一份 `.prompt.txt`，記下完整指令和參考圖，方便重跑和回頭查。
- **斜角每次產 2 張來挑**：同一段指令重跑，角度會不一樣。

### 4. 檢查

打開每一張看，對照第 2 步的清單：

- 零件數量和位置
- 字樣有沒有寫錯
- 角度是否看得到頂面、是否跟同產品線一致
- 機身顏色是否跟照片一樣（淺色和深色容易對調）
- 線條和漸層有沒有照該產品線的畫風

不對就改指令再產。每張最多 3 輪；第 3 輪還不對，就把問題告訴使用者，不要硬交。常見問題和修法見 `references/prompts.md` 最後一節。

### 5. 去背、裁切

```bash
uv run --no-project --with pillow --with numpy python .claude/skills/product-icon/scripts/cut.py <輸入> <輸出> [thresh]
```

- **thresh**：白色或淺色機身用 20，深色機身用 40。白色機身用 40，邊緣會被吃出缺口。
- 腳本會補 1–2px 的缺口、清掉雜點、柔化邊緣，最後裁到內容邊界。

### 6. 給使用者看

```bash
uv run --no-project --with pillow python .claude/skills/product-icon/scripts/sheet.py <輸出.png> \
  <型號>:<照片>:<工作資料夾> ...
```

- 對照圖每列一款：照片、現有斜角、新的斜角、現有正面、新的正面。`product-icons/` 裡沒有該型號，現有那兩欄會留空。
- 同一系列的要並排比較，例如 EVS1002D 放在 EVS1004D 旁邊。
- **使用者說可以才放進 repo**。

### 7. 放進 repo

- 存成 `product-icons/<型號小寫>_front.png`、`<型號小寫>_iso.png`。
- 產品 icon 的正本在私有的品牌素材庫（見根目錄 README），要提醒使用者把新圖同步過去，不然下次同步會被蓋掉。
- 照根目錄 README 的規則更新 CHANGELOG。
- 要線稿就接著用 line-art skill；它會照這兩張 icon 畫。

## 不要做的

- **不要用產好的 icon 當下一款的唯一參考**：誤差會一路累積。風格參考一律用 `product-icons/` 裡已經確認過的。
- **不要修改 genimg 產出的零件或字樣再當成實拍**：icon 是示意圖，有錯就重產。
- **不要放未發表產品**：公開 repo 不收（見根目錄 README）。

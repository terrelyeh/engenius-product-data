# iso 線稿畫法（等角斜視）

跟 `style.md` 的正面線稿是兩類：正面線稿給 application diagram 這類小圖用；iso 是「看得到頂面、正面、側面三面」的擬真版，給產品頁、規格書、簡報用。顏色變數、不畫什麼、標誌怎麼畫，都照 `style.md`；這份只寫 iso 不一樣的地方。

**SVG 不手寫座標**：每個型號寫一個描述檔 `line-art-iso/src/<型號>.py`，用 `scripts/iso.py` 算成大圖和小圖。描述檔用參考圖的像素座標，換算、置中、線寬、留縫檢查都由 iso.py 處理（第 8 節）。

範例（2026-12 樣張）：`line-art-iso/src/` 的 `ecw536`（AP）、`ecs2510fp`（交換器）、`esg320`（Gateway）、`ecc100`（半球攝影機）、`evs1004d`（NVS）。

## 目錄

1. 檔案與尺寸
2. 角度與座標換算
3. 構圖與留白
4. 線寬
5. 填色角色
6. 大圖、小圖各畫什麼
7. 各產品線的特徵
8. 用 iso.py 畫一個型號
9. 做完要跑的程式

## 1. 檔案與尺寸

| 檔案 | 畫布 | 用在 |
|---|---|---|
| `line-art-iso/src/<型號>.py` | — | 描述檔（真正要改的地方） |
| `line-art-iso/large/<型號>.svg` | `viewBox="0 0 240 240"`、width／height 240 | 產品頁、規格書、簡報；細節完整 |
| `line-art-iso/small/<型號>.svg` | `viewBox="0 0 96 96"`、width／height 96 | 清單、卡片；細節精簡，縮小也要清楚 |
| `line-art-iso/export/{light,dark}/{large,small}/<型號>.svg` | 同上 | 顏色寫死的版本，給 PowerPoint、Figma；**由程式產生，不要手改** |

原稿只有一份描述檔，產生的 SVG 用 CSS 變數；`large/`、`small/` 的 SVG 也是產生的，不要手改。根節點跟正面線稿一樣，只換畫布大小：

```xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 240" width="240" height="240" fill="none" stroke="var(--ill-line, #4a5568)" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
```

## 2. 角度與座標換算

角度照產品 icon 的斜角圖：**正面朝右下，長邊往右上 30°，厚度（深度）往左上 30°，高度垂直**。看得到頂面、正面、左側面。所有產品同一個方向，並排才協調。

座標：設正面左下角在螢幕 `(ox, oy)`，產品的寬 `x`（往右上）、深 `d`（往後、左上）、高 `z`（往上），C = cos30° ≈ 0.866：

```
螢幕 X = ox + (x − d) × 0.866
螢幕 Y = oy − (x + d) × 0.5 − z
```

正面上的東西（埠、燈、標誌）先在**正面圖**上量位置，換成正面本地座標 `(p, q)`（p 從正面左緣往右、q 從正面上緣往下，單位同畫布），再換到螢幕：

```
螢幕 X = ox + p × 0.866
螢幕 Y = oy − H + q − p × 0.5        （H＝正面高度）
```

iso.py 已經做好這些換算，下面是給要擴充 iso.py 的人看的：

- 正面上的長方形會變成平行四邊形，直的邊保持垂直、橫的邊往右上 30°。**直接寫換算後的座標**，不要用 `transform="matrix(…)"` 斜切：斜切會讓斜面上的線變細，放大使用時粗細不一致。
- 圓角、圓（按鈕、AP 的圓角）：在本地座標寫成三次貝茲曲線，把控制點一起換算（仿射換算保留貝茲曲線）。
- 雲標誌：把 `style.md` 的雲路徑在本地座標放大後取樣成折線（每段弧 8–12 點），再換算。
- 水平的圓（攝影機的座、透明罩底）在螢幕上是橢圓：`rx = 1.2247R`、`ry = 0.7071R`；球的外輪廓是半徑 `1.2247R` 的圓。
- 比例照實機：寬、深、高先從產品 icon 的斜角圖量（正面長度：側面長度），正面的長高比以正面圖為準；量不到深度（只有照片）就估，寫進交付說明。

## 3. 構圖與留白

- 整台置中、自動縮放到畫布的 0.9 倍（`fit`，攝影機 0.84）：`ox = (畫布 − (W + D) × 0.866) / 2 + D × 0.866`，`oy = 畫布/2 + ((W + D) × 0.5 + H) / 2`。
- 四邊至少留 8（大圖）／4（小圖）。撐滿畫布的是比較長的那一邊：扁長的交換器、Gateway 會以寬度撐滿、上下留白多，這是正常的，不要為了撐高而改比例。
- 小圖用同一個角度、同一個比例，整台大約是大圖的 0.4 倍。

## 4. 線寬

| 線 | 寬度 |
|---|---|
| 外輪廓（整台的剪影） | 1.6（根節點預設） |
| 面跟面的交界稜線（頂面／正面、頂面／側面、正面／側面） | 1.1、`--ill-line` |
| 面板上的線：凹槽面板、埠框、Console、SFP、按鈕、字樣短線 | 1.1、`--ill-detail` |
| 埠的開口、SFP 內槽、標籤條、硬碟托盤上的線 | 0.8、`--ill-detail` |
| 小燈（短橫條） | 1.4；AP 的直條燈 2.6（小圖 2） |

先畫三個面的填色（`stroke="none"`），再畫稜線，再畫外輪廓，最後畫面板上的細節。

**留縫**：相鄰的框之間看得到的空隙至少 1.2。框用 1.1 的線時，兩框座標間距至少 2.3；0.8 的線至少 2.0。小圖也一樣，擠就少畫格數或改成實心塊（見第 6 節）。

## 5. 填色角色

iso 不需要新的顏色角色，用原本五個：

| 變數 | 在 iso 上用在 |
|---|---|
| `--ill-line` | 外輪廓、稜線；鏡頭中心點 |
| `--ill-fill` | 正面；埠框、Console 框、硬碟托盤、攝影機外殼和透明罩 |
| `--ill-top` | 頂面、側面；埠的開口、埠槽、凹槽面板（NVS 硬碟槽）、攝影機的下緣環面 |
| `--ill-detail` | 面板上的線；小圖裡的實心埠塊 |
| `--ill-led` | 指示燈，一張一兩處（一排燈算一處）；其他燈用 `--ill-detail` |

深色就是 `scripts/palettes.json` 的 `dark` 那組（頂面、側面比正面亮一階，跟淺色一樣分得出三面）。顏色寫死的檔案由 `tools/build_iso_exports.py` 從 `default`（light）與 `dark` 產生。要加新的顏色角色時，`palettes.json` 每一組都要加、`check_svg.py` 的 `VARS` 也要加，否則匯出程式會擋下來。

## 6. 大圖、小圖各畫什麼

| | 大圖 240 | 小圖 96 |
|---|---|---|
| 外型、三個面、稜線 | 要 | 要 |
| 埠的數量與分組 | 照實數；每個埠畫框＋開口，RJ45 畫兩肩和卡榫缺口 | 照實數、分組留著；每個埠畫成**實心塊**（`--ill-detail`、無外框），一組埠底下墊一塊 `--ill-top` 的埠槽讓分組分得開 |
| SFP | 籠子＋內槽＋拉環 | 一塊比 RJ45 扁寬的實心塊；不畫拉環 |
| Console、USB | 框＋開口 | 實心塊 |
| 指示燈 | 每顆都畫（短橫條或小圓點） | 留位置：一排燈縮成一兩顆點，第一顆用 `--ill-led` |
| 按鈕、Reset 孔 | 畫 | 可省；NVS 的電源鍵留一個圈 |
| 標誌 | 雲（有雲的產品）或字樣短線 | 同大圖，雲縮小（約 0.6 倍的大雲） |
| 凹槽面板、標籤條、導角線 | 畫 | 不畫 |
| 硬碟托盤 | 框＋上方鉸鏈線＋兩條把手線＋下方通風口 | 框＋下方實心通風口 |

## 7. 各產品線的特徵

角度一律照第 2 節；下面是各類要量、要畫的東西（`style.md` 第 6 節的特徵也適用）。

| 類別 | 外型與比例（範例） | 正面要畫 |
|---|---|---|
| 吸頂 AP | 直立的薄板（像掛在牆上），圓角方形；厚度約邊長 0.14（ECW536）。正面跟頂面、側面之間是一條連續的圓角帶，剪影由前後兩個圓角方形加兩條切線組成（切點在右上角與左下角圓弧的 45° 處） | 雲標誌在中間偏上（約 44%）、下方字樣短線；燈照 icon（ECW536 是下緣正中的直條）。大圖加一圈 0.8 的導角線 |
| 交換器 | 扁盒；ECS2510FP 寬：深：高 ≈ 1 : 0.52 : 0.13 | 凹槽面板、左邊 Console＋燈、RJ45 照組（4＋4，每組墊 `--ill-top` 的底）、SFP 在右、字樣短線。機架型另加耳朵（iso.py 還沒有 helper） |
| Gateway | 扁盒；ESG320 ≈ 1 : 0.66 : 0.17 | Console（卡榫缺口朝下）、USB 直立、SFP、LAN 埠在 `--ill-top` 的埠槽裡、左邊一排燈和 Reset |
| NVS | 直立的箱子；EVS1004D 寬：深：高 ≈ 1 : 0.75 : 0.84（深度是估的，取正面比左側面大） | 左邊一排燈、兩個圓鍵、USB；右邊 `--ill-top` 的硬碟槽，托盤照實數。不畫腳墊 |
| 半球攝影機 | 吸頂，從斜下方看（把等角座標上下翻轉）：上方是外殼（剪影是頂座圓的前半弧），往下是下緣環面（`--ill-top`）、透明罩（球的下半圓＋底圓上半）。ECC100 外殼高約頂座半徑 0.62、罩半徑 0.72 | 鏡頭朝觀看者：外圈（`--ill-detail`、填 `--ill-top`）＋鏡頭（`--ill-line`）＋實心中心點，**不加其他線**；外殼右上放雲標誌 |
| 橋接（EOC） | 直立長柱 EOC600 用 `d.column`（寬：深：高 ≈ 1 : 0.49 : 3.1、前兩角圓角 0.22）；圓盤 EOC610 用 `d.shell(r=0.5, base=…)`，底座要夠厚（約 0.34）才會從盤的左上方露出來；圓角方形機身 EOC655 用 `d.housing`（前框＋略內縮的後殼，各厚約 0.12，底部接頭用 `.block()`）；外接天線板 EOC655-C23 用 `d.shell`（厚約 0.06） | 只有字樣短線、不畫雲。散熱格柵用 `f.vlines` 畫幾條代表（大圖上下各約 10 條、小圖約 6 條）；中間橫帶 `rect(…, "pad")`，字樣短線放在橫帶裡；前框內緣 `rect(…, "panel")` 只畫在大圖。天線板中間的大圓用 `circle(…, "panel")` |
| 槍型攝影機、戶外 AP | 還沒畫樣張 | 先畫一張給使用者看再定規則 |

產品 icon 上只有字樣、沒有雲的（交換器、Gateway、NVS），照 `style.md` 用一條短線表示字樣，不畫雲、不畫 G。

## 8. 用 iso.py 畫一個型號

### 步驟

1. 看 `product-icons/<型號>_iso.png` 量比例（寬：深：高），看 `_front.png` 量正面上每個東西的像素座標（沒有 icon 用 `product-photos/` 的正面照）。
2. 寫 `line-art-iso/src/<型號>.py`，裡面一個 `draw(d)`。同一份描述畫大圖和小圖：`d.big` 是 True 時畫完整細節，False 時照第 6 節精簡。
3. 先輸出到暫存資料夾看：`python3 .claude/skills/line-art/scripts/iso.py line-art-iso/src/<型號>.py --out /tmp/line-art-work`。
4. 看過沒問題再輸出到 repo（不加 `--out`），跑第 9 節的程式。

### 外型（擇一，會自動縮放置中並畫好三個面、稜線、外輪廓）

| 函式 | 用在 | 參數 |
|---|---|---|
| `d.box(w, depth, h)` | 交換器、Gateway、NVS、PoE 擴充 | 實機比例；回傳盒子，`.front(px_w, px_top=0, px_left=0)` 取正面畫筆 |
| `d.plate(w, h, depth, r)` | 吸頂 AP（直立圓角板） | 正面寬高、厚度、圓角（比例）；`.front(px_w)` 取正面畫筆、`.bevel(inset)` 導角線 |
| `d.dome(height, rim, bubble)` | 半球攝影機 | 以頂座半徑為 1；`.lens(dx, dy)`、`.cloud(dx, dy)`；變焦機種用 `.lens_zoom(...)`（切角方框外圈，例 `ecc500`） |
| `d.shell(w, h, depth, r, bulge=0, base=None)` | 枕形、圓形、背後有底座的吸頂 AP | 用法同 `plate`；`bulge>0` 四邊微鼓、`r=0.5` 圓形、`base=(內縮, 厚度)` 背後底座（例 `ecw130`、`ecw120`） |
| `d.slab(w, depth, h, r)` | 平放的圓角扁盒（桌上型 AP） | `.top(px_w, px_top, px_left)` 畫頂面、`.front(...)` 畫靠觀看者的端面；頂面是主面，填 `--ill-fill`（例 `ecw215`） |
| `d.rack(w, depth, h, ear=0.045)` | 機架型交換器 | 同 `box`，左右多一片 `--ill-top` 耳朵，大圖有螺絲孔（例 `ecs1528p`） |
| `d.column(w, depth, h, r)` | 直立長柱、前兩條直立稜線是圓角（橋接 EOC600） | 左側平面填 `--ill-top`，圓角＋正面連成一片填 `--ill-fill`，交界一條 1.1 直線；`.front(px_w)` 畫正面（例 `eoc600`） |
| `d.housing(w, h, depth, r, base=None, top=0, bottom=0)` | 前框＋後殼、底下有接頭的直立板（橋接 EOC655） | 同 `shell`，多了 `top`、`bottom` 一起算進縮放置中，可用 `.block()`、`.antenna()`（例 `eoc655`） |
| `d.bullet(**kw)` | 槍型攝影機 | 壁座→支臂→機身→前遮罩；`.front(px_w)` 取鏡頭面畫筆、`.side_dash()`、`.side_dot()` 畫側面字樣與燈（例 `ecc120`） |

`box`、`plate` 可加 `top=`、`bottom=`：機身上下多出來的高度（天線、接頭），一起算進縮放置中。戶外 AP 用 `body.antenna(fx, fd, length, up=True)` 畫天線（`fx`、`fd` 是寬度、厚度上 0–1 的位置，`length` 以機身高為 1）、`body.block(...)` 畫防水接頭；4 款戶外 AP 共用 `src/_outdoor.py`（`_` 開頭的檔不會被當成型號）。

`front(px_w, px_top)`：`px_w` 是正面圖上正面的寬（像素），`px_top` 是正面上緣在圖上的 y。之後所有座標都直接用正面圖的像素。

### 正面畫筆（座標都是正面圖的像素）

| 函式 | 畫什麼 |
|---|---|
| `f.ports(groups, y0, y1, w, group=…)` | 一組或幾組埠。`groups` 是每組埠中心 x 的列表；`w` 埠寬。大圖預設畫 RJ45 開口（兩肩＋卡榫缺口），小圖預設實心塊。`group`：`"pad"`（`--ill-top` 底、無線）、`"slot"`（`--ill-top` 底＋細框）、`"frame"`（白底細框）、`None`。**會檢查留縫**：埠和埠、埠和組框、組和組之間不夠 1.2 就丟錯，訊息會說差多少 |
| `f.console(x0, y0, x1, y1, down=False)` | Console：框＋RJ45 開口（`down=True` 缺口朝下）；小圖自動變實心塊 |
| `f.sfp(x0, y0, x1, y1, tab_y=None)` | SFP：籠子＋內槽＋拉環；小圖自動變實心塊 |
| `f.usb(x0, y0, x1, y1)` | USB：框＋舌片；小圖自動變實心塊 |
| `f.rect(x0, y0, x1, y1, role, r=0)` | 長方形，`role` 決定顏色與線寬：`frame`（白框 1.1）、`hole`（開口 0.8）、`panel`（凹槽面板 1.1，只有線）、`recess`（凹槽 1.1、`--ill-top` 底）、`slot`（埠槽 0.8）、`fine`（細線框）、`card`（白底細線框）、`block`（實心）、`pad`（`--ill-top` 底、無線） |
| `f.circle(cx, cy, r, role="frame")` | 按鈕 |
| `f.led(x0, x1, y, on=False)` | 短橫條燈；`on=True` 用 `--ill-led`（一張一兩處） |
| `f.dot(x, y, r=None, on=False)` | 圓點燈、Reset 孔（`r` 是畫布單位） |
| `f.bar(x, y0, y1)` | 直條燈（AP 下緣） |
| `f.dash(x0, x1, y)` | 字樣短線（Logo 字、型號字） |
| `f.cloud(cx, cy, width)` | 雲標誌＋下方字樣短線（`wordmark=False` 不加） |
| `f.line(x0, y0, x1, y1, w=0.8)` | 細線（鉸鏈、把手） |
| `f.hbar(x0, x1, y, on=True)` | AP 上緣的長橫條燈 |
| `f.port_rows(xs, rows, w, group="slot")` | 多列埠共用一個埠槽；`rows` 是 `[(y0, y1, down), …]`，`down=True` 那列缺口朝下（例 `esg620`） |
| `f.vlines(xs, y0, y1, w=0.8)` | 幾條直的細線（散熱格柵用幾條代表，不每條畫）；相鄰兩條不夠留縫會丟錯（例 `eoc655`） |
| `f.grid(x0, y0, x1, y1, cols, rows=1, bar=None, small=None)` | 兩列的密集埠畫成一整格：外框＋直分隔線，`bar=(y0, y1)` 中間燈條；小圖改成 `small` 格實心塊（例 `ecs1552p`）。會檢查留縫 |

框裡的開口（Console、SFP、USB）會自動縮到留得出縫，放不下就只畫框。

### 完整的小範例

```python
# line-art-iso/src/esg320.py
"""ESG320：Gateway。參考 product-icons/esg320_iso.png、_front.png（正面圖 1245 寬，正面上緣 y=168）。"""


def draw(d):
    b = d.box(w=1, depth=0.66, h=0.17)               # 斜角圖量的比例
    f = b.front(px_w=1245, px_top=168)
    f.dash(47, 143, 222)                             # Logo 字樣
    if d.big:
        f.rect(22, 188, 1222, 350, "panel", r=12)    # 凹槽面板（只有大圖）
        for i, y in enumerate((219, 250, 280, 311)):
            f.led(188, 203, y, on=i == 0)            # 一排燈，第一顆用 led 色
        f.console(307, 228, 413, 333, down=True)
        f.sfp(553, 285, 640, 330)
        f.ports([[719, 821, 923, 1025]], 228, 312, 80, group="slot")
    else:
        f.dot(196, 222, on=True)                     # 一排燈縮成兩顆點
        f.dot(196, 300)
        f.console(312, 236, 408, 326)                # 自動變實心塊
        f.sfp(553, 285, 640, 326)
        f.ports([[719, 821, 923, 1025]], 240, 314, 66, group="pad")
```

```bash
python3 .claude/skills/line-art/scripts/iso.py line-art-iso/src/esg320.py --out /tmp/line-art-work
# → /tmp/line-art-work/large/esg320.svg、/tmp/line-art-work/small/esg320.svg
```

（`line-art-iso/src/esg320.py` 是完整版，多了 USB、Reset、Speed／Link 燈。）

### 小圖的尺寸要另外抓

小圖的畫布單位只有大圖的 0.4 倍，同樣的像素寬度在小圖上可能留不出縫，`ports()` 會丟錯。這時把小圖的 `w` 改小（例如 ESG320 大圖 80、小圖 66），或少畫格數。換算：小圖 1 像素 ≈ `大圖畫布寬 × 0.4 / px_w` 畫布單位；也可以直接改到不丟錯為止。

### iso.py 還沒有 helper 的東西

抱桿支架、抱桿夾（EOC 批還沒遇到）。碟形天線：EOC610 這種圓盤用 `d.shell(r=0.5, base=…)` 就畫得出來。第一次遇到時先在 iso.py 加 helper（外型類別掛在 `Drawing` 底下、正面元件掛在 `Face` 底下，放在「執行描述檔」那段之前），畫一張給使用者看過，再把規則補進這份文件。

### 同款畫成一樣

正面線稿畫成一樣的型號，描述檔直接載入另一份（例 `ecw230.py` 載入 `ecw220.py`、`esg610.py` 載入 `esg510.py`），不要複製兩份。

## 9. 做完要跑的程式

```bash
python3 .claude/skills/line-art/scripts/iso.py --all                         # 描述檔 → SVG
python3 .claude/skills/line-art/scripts/check_svg.py line-art-iso/large line-art-iso/small
python3 tools/build_iso_exports.py                                           # 產生顏色寫死的版本
python3 tools/check.py                                                       # 會確認 SVG 與匯出檔都是最新的
```

改了描述檔、iso.py 或 `palettes.json` 沒重跑，`tools/check.py` 會失敗。

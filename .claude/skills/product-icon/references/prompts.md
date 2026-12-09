# 指令寫法

2026-12-09 用 EVS1004D、EVS1002D、ECW536、ECS2510FP、ECC120、ECW260 試出來的寫法。這 6 款各跑 1–3 輪，每款都做出來了，零件數量沒有錯過。

## 1. 參考圖順序

第 1 張放照片，第 2、3 張放風格參考（同產品線的現有 icon，或姊妹機種）。指令裡用「the FIRST reference image」「the 2nd image」來點名。

## 2. 開頭

斜角：

```
Redraw the device in the FIRST reference image (an EnGenius <型號> <產品類型>) as a product icon.
```

正面：

```
Redraw the device in the FIRST reference image (an EnGenius <型號> <產品類型>) as a front view product icon, like the reference front icons (a thin sliver of the top face visible above the front).
```

姊妹機種多加一句：

```
It is the 2-bay sibling of the EVS1004D in the 2nd image: same body, same colors, same drawing style, same camera angle, just narrower with two trays.
```

## 3. 零件

```
Keep its exact parts: <逐項，數量大寫>. Print the small labels exactly: '<照片上的字>'.
```

- **數量**：寫 exactly TWO trays、EIGHT RJ45 ports in two groups of four、FOUR thin rod antennas。
- **位置**：照面板從左到右、從上到下寫。
- **小字**：沒寫出來它會自己編。例如沒寫時，ECS2510FP 的「1Gbps / 10Gbps」被寫成「10Gbps / 10Gbps」。

## 4. 角度（依產品線）

**箱型（交換器、Gateway、NVS、PoE 延伸器）**

```
CAMERA ANGLE: the same elevated isometric view as the reference icons — seen from above and front-left, so the TOP face is clearly visible, the front face runs up to the right, and the left side face is visible and darker.
```

角度太平、看不到頂面時，再加：

```
CAMERA HEIGHT: seen from much higher above, exactly like the 2nd and 3rd images: the top face is a large parallelogram that takes up about half of the drawing's height, and the front panel runs diagonally up to the right at about 25-30 degrees.
```

**吸頂、壁掛 AP（板狀）**

```
CAMERA ANGLE: the same view as the reference icons — the access point stands upright like a tile, its logo face turned toward the viewer and to the right, and its thick left edge visible as a darker grey band.
```

**戶外 AP（直立加天線）**

```
CAMERA ANGLE: the same view as the reference icons — the device stands upright, its logo face turned toward the viewer and to the right, its left side visible as a darker grey band.
```

**槍型攝影機：斜角**

```
CAMERA ANGLE: three-quarter side view — the camera points to the right and slightly toward the viewer, so the long white side with the wordmark is visible and the black front hood and lens are partly visible on the right; the mounting arm and round base are on the left.
```

**槍型攝影機：正面**

只寫「front view」會畫成透視角，要寫死成正對鏡頭：

```
Draw ... as a front view product icon: looking EXACTLY along the camera's axis, straight into the lens, perfectly symmetric. Only the front end is visible: <遮光罩、鏡頭>. The white body, the mount and the wordmark are hidden behind the hood and must not be visible; no side faces, no perspective.
```

## 5. 畫風（依產品線）

現有 icon 分兩種畫風，要跟同產品線一致：

| 產品線 | 線條 | 上色 |
|---|---|---|
| AP、攝影機 | 沒有外框線 | 柔和漸層 |
| 交換器（ECS2310FP、2512FP 等） | 沒有外框線 | 平塗 |
| NVS（EVS）、PoE 延伸器、Gateway（ESG） | 細的深藍外框線 | 平塗 |

共用的結尾（把 `<LINES>`、`<BODY>` 換成該產品線的寫法）：

```
Match the art style of the reference icons (the 2nd and 3rd images) exactly: flat vector illustration, <LINES>, no photo texture, no shadows, no reflections. Body color: <BODY>. Small, fine label text. Plain pure white background, the device alone, centered, with generous empty margin around it.
```

`<LINES>` 的三種寫法：

- **細外框**：`THIN dark navy outlines (much thinner than a cartoon), flat fills, no gradients`
- **無外框、平塗**：`no outlines (edges shown by face color only), flat fills, no gradients`
- **無外框、漸層**：`no outlines at all (edges are shown only by the darker side face), smooth subtle soft gradient shading on the faces exactly like the references`

`<BODY>`：寫照片上的實機顏色，並指明像哪張參考，例如 `dark charcoal grey, the same as the reference EVS1004D icons (2nd and 3rd images)`、`very light cool white-lavender with soft grey shading, exactly like the reference AP icons`。

## 6. 常見問題與修法

| 問題 | 修法 |
|---|---|
| 正面那張的機身變淺灰（實機是深色） | 在 `<BODY>` 寫明顏色並加 NOT light grey；附一張深色的參考圖 |
| 線條太粗、像卡通 | 寫 THIN ... much thinner than a cartoon |
| 角度太低，看不到頂面 | 加箱型那段的 CAMERA HEIGHT |
| 側面跟正面同色 | 只寫「側面要暗一點」第一次會被忽略；改成點名參考圖「exactly like the 2nd image」，並寫 left side face and top face are clearly DARKER |
| 同一段指令重跑，角度不一樣 | 正常現象；每次產 2 張來挑，或在指令裡寫出具體比例 |
| 小字寫錯 | 在零件那段逐字寫出照片上的字 |
| 攝影機正面變成透視角 | 用攝影機正面那段，寫明機身和支架要藏起來 |
| Logo 位置或大小跟官方 icon 有點差 | 可以接受；要對齊就在零件裡寫出位置 |

# 等角斜視線稿

跟產品 icon 斜角圖同一個角度：看得到頂面、正面、側面三面，比例照實機。用在產品頁、規格書、簡報這類大尺寸的地方；application diagram 和小圖示還是用 `../line-art/` 的正面線稿。

## 用哪個檔

| 要用在 | 拿這個 |
|---|---|
| PowerPoint、Figma、Keynote，淺色背景 | `export/light/large/<型號>.svg` |
| 同上，深色背景 | `export/dark/large/<型號>.svg` |
| 卡片、清單裡的小圖 | `export/light/small/`、`export/dark/small/` |
| 網頁，想用 CSS 換色 | `large/`、`small/`（顏色是 CSS 變數，預設是淺色） |

- **兩種尺寸**：大圖 240×240，細節完整（RJ45 開口、SFP、指示燈、按鈕）；小圖 96×96，細節精簡（埠變實心塊、燈留一兩顆），縮小也看得清楚。
- **兩種顏色**：淺色、深色。`export/` 裡的顏色是寫死的，任何軟體都能直接用；配色來自 `.claude/skills/line-art/scripts/palettes.json` 的 `default` 和 `dark`。
- **目前有**：AP 19 款、交換器 22 款、Gateway 4 款、攝影機 3 款（ECC100、ECC500 半球，ECC120 槍型）、NVS 2 款、戶外橋接 5 款（EOC600、610、655、655-C18、655-C23）、PoE 延伸器 3 款（EXT1105P、1106、1109P）。

![AP](overview/ap.svg)
![交換器](overview/switch.svg)
![Gateway](overview/gateway.svg)
![攝影機](overview/camera.svg)
![NVS](overview/nvs.svg)
![戶外橋接](overview/bridge.svg)
![PoE 延伸器](overview/extender.svg)

## 怎麼畫、怎麼改

不要手改 SVG。每個型號有一份描述檔 `src/<型號>.py`，由 `.claude/skills/line-art/scripts/iso.py` 換算成 SVG；畫法規則在 `.claude/skills/line-art/references/iso.md`。改完依序跑：

```bash
python3 .claude/skills/line-art/scripts/iso.py --all   # 描述檔 → large/、small/
python3 tools/build_iso_exports.py                     # → export/
python3 tools/build_overview.py                        # → overview/
python3 tools/check.py                                 # 任何一步沒跑都會失敗
```

## 畫成一樣的型號

跟正面線稿一樣，產品 icon 分不出差別的畫成同一張：ECW220／220S／230／230S／336、ECW212L／516L、ECW526／536、ECW201L-AC／201L-POE、ECS2512／5512、ECS2512FP／5512FP、ECS1528P／1528FP、ECS1552P／1552FP／2552FP、ESG510／610、EOC655／655-C18。

## 估出來的地方

產品 icon 是透視圖，量不準深度。以下是估的，之後有實機尺寸可以改描述檔裡的數字：機架型交換器的厚度（照正面圖算成 1U，比 icon 扁）、ECS6824F／8830F／8854F 的深度、戶外 AP 與 ECW201L 的厚度、NVS 的深度、EOC 各款的厚度、EXT 各款的深度。

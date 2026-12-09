# 產品線稿

線稿分兩套（2026-12-09 定案）：大線稿每個型號一張；小圖按類型畫，不按型號。

## 大線稿：每個型號一張

- **檔名**：`<型號>.svg`（例如 `ecc100.svg`），Z 型號跟同型號共用。規格檔 `images.line` 指到這裡。
- **畫法**：96×96、線寬 1.6、圓角線頭；顏色用 CSS 變數，深色底可以換：`--ill-line`（外框）、`--ill-top`（頂面）、`--ill-fill`（機身）、`--ill-detail`（細節線）、`--ill-led`（指示燈）。跟 `icons/illustrations/` 的通用示意圖同一套畫法。
- **用在哪**：型號沒有產品照時的備用圖、規劃工具與文件。產品照有的話優先用產品照。
- **不要直接縮小**：縮到 32 px 以下就糊成一團，小尺寸改用下面的類型小圖。
- **怎麼畫**：用 repo 裡的 skill `.claude/skills/line-art/`（畫法細節在 `references/style.md`），照產品 icon 手寫 SVG，不自動描線。標誌畫雲的輪廓；鏡頭最多兩圈加中心點。
- **目前有**：攝影機 ECC100、ECC120、ECC500；AP 全部 19 款（ECW120、130、160、201L-AC、201L-POE、210L、212L、215、220、220S、230、230S、260、270、336、516L、526、536、560）；交換器全部 22 款；Gateway 全部 4 款（ESG320、510、610、620）；NVS EVS1002D、EVS1004D（沒有產品 icon，照去背照片畫）；戶外橋接 EOC600、610、655、655-C18、655-C23；PoE 延伸器 EXT1105P、1106、1109P。
- **總覽圖**：每條產品線一張，放在 `overview/`，由 `tools/build_overview.py` 產生（新增或修改線稿後跑一次，`tools/check.py` 會檢查有沒有過期）。

  ![AP](overview/ap.svg)
  ![交換器](overview/switch.svg)
  ![Gateway](overview/gateway.svg)
  ![NVS](overview/nvs.svg)
  ![戶外橋接](overview/bridge.svg)
  ![PoE 延伸器](overview/extender.svg)
  ![攝影機](overview/camera.svg)

- **產品 icon 一樣的型號畫成一樣**：ECW220S／230S／336、ECW212L／516L、ECW526／536、ECW201L-AC／201L-POE 的 icon 是同一張，線稿也一樣。交換器 ECS2512／5512、ECS2512FP／5512FP、ECS1528P／1528FP、ECS1552P／1552FP／2552FP、ESG510／610、EOC655／655-C18 在 96 px 分不出差別，也畫成一樣。
- **埠很多的交換器**：列數與分組照實機，每組格數照比例減少；光纖埠、Console 照實際數量。
- **天線縮短**：戶外 AP 的天線縮到機身高度的三分之一到一半，支數與位置照實機。
- **對不到的型號**（第三方、還沒畫的）：用 `../icons/illustrations/` 的通用示意圖。

## 小圖：按類型畫

- **為什麼按類型**：16 px 時同類型的型號（例如 ECC100 和 ECC500）分不出來；地圖上使用者要知道的是半球、槍型還是魚眼，型號看名稱就好。
- **檔案**：`../icons/small/camera-dome.svg`（半球）、`camera-bullet.svg`（槍型）、`camera-fisheye.svg`（魚眼）、`camera-generic.svg`（通用）。24×24、線寬 1.6、顏色跟著文字色（`currentColor`）。
- **用哪一張**：規格檔有 `type` 就照類型；沒有（第三方、對不到型號）而且使用者沒選過類型，用通用。`turret`、`ptz` 還沒有小圖，先用通用。
- **通用為什麼不用 `camera.svg`**：`camera.svg` 是客製樣板的攝影機圖示，長得像半球；第三方攝影機用它會被誤認成半球，所以另外畫一張看不出類型的。
- **用在哪**：3D 攝影機播放器的地圖圖示（3D 與 2D）。

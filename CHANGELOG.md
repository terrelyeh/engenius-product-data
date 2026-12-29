# 更新紀錄

- 2026-12-29：共用示意圖加 2 張通用設備：`icons/illustrations/desktop.svg`（桌機、管理端）、`server.svg`（伺服器，三台疊放的機架主機，跟直立的 `nvs.svg` 分開），跟 `icons/small/` 的同名小圖示是同一種設備；只有 SVG 檔，`icons.js` 沒改。
- 2026-12-29：補 29 個常用小圖示（`icons/small/`）：使用者端設備、網路與連線、伺服器與儲存、場所、安全狀態，以及戶外橋接、PoE 延伸器；加總覽圖 `icons/overview.svg`（`tools/build_icon_overview.py` 產生，`tools/check.py` 會檢查有沒有過期、漏列）。原有的圖示沒有改。
- 2026-12-09：加 product-icon skill（`.claude/skills/product-icon/`）：用產品照片產生產品 icon，正面與斜角各一張，指令寫法依產品線分開；補 EVS1002D、EVS1004D 的產品 icon（原本沒有，用這個 skill 從照片產生）。
- 2026-12-09：加 PoE 延伸器 EXT 線稿 3 款（EXT1105P、1106、1109P），正面與等角斜視都有，加 `extender` 總覽圖。ENH500-AX、ENStation6、ECP106-int／212-int 已 EOL、EPC 是軟體，不畫。
- 2026-12-09：加戶外橋接 EOC 線稿 5 款（EOC600、610、655、655-C18、655-C23），正面與等角斜視都有，加 `bridge` 總覽圖；`iso.py` 加直立柱、帶接頭的機身與格柵線三個畫法。
- 2026-12-09：加等角斜視線稿 `line-art-iso/`：50 款（AP、交換器、Gateway、攝影機、NVS），大圖 240／小圖 96，`export/` 有淺色、深色兩套顏色寫死的檔；描述檔由 `iso.py` 換算，畫法在 skill 的 `references/iso.md`；總覽圖也涵蓋 iso。
- 2026-12-09：加 NVS 線稿 2 款（EVS1002D、EVS1004D，照去背照片畫）與總覽圖；skill 補 NVS 的畫法。
- 2026-12-09：加 Gateway 線稿 4 款（ESG320、510、610、620）與總覽圖；交換器 22 款重排埠距，面板上的線一律 1.1 以下、埠與埠之間至少留 1.2 的縫，skill 寫進這條規則。
- 2026-12-09：補完交換器線稿 22 款（含重畫 ECS2510FP）：機身改扁、厚度改成往左上的頂面與左側面，跟 AP 的厚度同在左邊；加產品線總覽圖 `line-art/overview/`（`tools/build_overview.py` 產生，`tools/check.py` 會檢查是否過期）。
- 2026-12-09：補完 AP 線稿（枕形、桌上、壁插、戶外共 10 款），AP 19 款都有了；skill 補上這幾類的畫法。
- 2026-12-09：加線稿 skill（`.claude/skills/line-art/`：畫法、5 組色調、檢查與預覽腳本）；補 8 個吸頂 AP 的線稿；標誌改成雲的輪廓、半球攝影機鏡頭簡化、ECW536 改正方形。
- 2026-12-09：線稿定案分兩套：大線稿每個型號一張（ECC100、ECC120、ECC500、ECW536、ECS2510FP，Z 型號共用），規格檔 `images.line` 指過去；小圖按類型畫（`icons/small/camera-dome／bullet／fisheye／generic.svg`），因為小尺寸時同類型的型號分不出來。
- 2026-12-09：補 5 個型號的產品 icon（ECS2310FP、ECS6824F、ECS8830F、ECS8854F、ECW560），之後的 icon 都用 AI 生成，不再分官方與 AI。
- 2026-12-09：線稿資料夾 `product-lines/` 改名 `line-art/`，避免跟「產品線」混淆。
- 2026-12-09：建立。攝影機規格 6 款（ECC100、ECC100Z、ECC120、ECC120Z、ECC500、ECC500Z）；官方產品 icon 58 款；去背產品照 28 張（AP、攝影機、NVS、PoE 交換器，縮到長邊 1600 px）；EnGenius 與 EnGenius Cloud Logo；共用圖示 v1.2（15 個小圖示、7 個示意圖）。

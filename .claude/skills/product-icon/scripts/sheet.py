"""對照圖：每列一款，欄依序是照片、現有斜角、新的斜角、現有正面、新的正面。

用法：sheet.py <輸出.png> <型號>:<照片>:<工作資料夾> [...]
「現有」讀 product-icons/<型號>_*.png（沒有就留空），「新的」讀 <工作資料夾>/<型號>_iso.png、_front.png。
在 repo 根目錄執行。
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

if len(sys.argv) < 3:
    sys.exit(__doc__)
out, rows = sys.argv[1], [r.split(":", 2) for r in sys.argv[2:]]
FONT = "/System/Library/Fonts/Hiragino Sans GB.ttc"
try:
    f, fb = ImageFont.truetype(FONT, 22), ImageFont.truetype(FONT, 26)
except OSError:
    f = fb = ImageFont.load_default()
cols = ["照片", "現有 斜角", "新的 斜角", "現有 正面", "新的 正面"]
C, LH, HW = 300, 40, 190
img = Image.new("RGB", (HW + C * 5, 50 + len(rows) * (C + LH)), "white")
d = ImageDraw.Draw(img)
for i, c in enumerate(cols):
    d.text((HW + i * C + 10, 10), c, fill=(44, 51, 69), font=fb)


def put(path, x, y):
    if not path or not os.path.exists(path):
        d.rectangle((x + 10, y + 10, x + C - 10, y + C - 10), outline=(220, 220, 220))
        d.text((x + C // 2 - 30, y + C // 2 - 12), "（無）", fill=(160, 160, 160), font=f)
        return
    im = Image.open(path).convert("RGBA")
    box = im.getchannel("A").getbbox()
    im = im.crop(box) if box else im
    im.thumbnail((C - 24, C - 24))
    bg = Image.new("RGBA", (C - 4, C - 4), (244, 246, 249, 255))
    bg.alpha_composite(im, ((C - 4 - im.width) // 2, (C - 4 - im.height) // 2))
    img.paste(bg.convert("RGB"), (x + 2, y + 2))


for r, (model, photo, work) in enumerate(rows):
    y = 50 + r * (C + LH)
    d.text((10, y + C // 2 - 14), model.upper(), fill=(44, 51, 69), font=fb)
    cells = [photo, f"product-icons/{model}_iso.png", f"{work}/{model}_iso.png",
             f"product-icons/{model}_front.png", f"{work}/{model}_front.png"]
    for i, p in enumerate(cells):
        put(p, HW + i * C, y)
img.save(out)
print(out)

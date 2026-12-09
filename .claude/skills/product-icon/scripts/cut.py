"""去背並裁切：從四個角把白底填成透明，補 1–2px 缺口、清雜點、柔化邊緣，裁到內容邊界。

用法：cut.py <輸入> <輸出> [thresh]
thresh：白色或淺色機身用 20，深色機身用 40（預設）。
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

if len(sys.argv) < 3:
    sys.exit(__doc__)
src, dst = sys.argv[1], sys.argv[2]
thresh = int(sys.argv[3]) if len(sys.argv) > 3 else 40

im = Image.open(src).convert("RGB")
w, h = im.size
work = im.copy()
MAG = (255, 0, 255)
for xy in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
    if work.getpixel(xy) != MAG:
        ImageDraw.floodfill(work, xy, MAG, thresh=thresh)
a = np.array(work)
fg = ~((a[:, :, 0] == 255) & (a[:, :, 1] == 0) & (a[:, :, 2] == 255))
mask = Image.fromarray((fg * 255).astype("uint8"))
mask = mask.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))  # 補淺色邊緣被吃掉的小缺口
mask = mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))  # 清掉 1px 雜點
mask = mask.filter(ImageFilter.GaussianBlur(0.8))
out = im.convert("RGBA")
out.putalpha(mask)
box = mask.point(lambda v: 255 if v > 8 else 0).getbbox()
out.crop(box).save(dst)
print(dst, out.crop(box).size)

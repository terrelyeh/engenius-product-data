"""ECC100：吸頂半球攝影機，從斜下方看。參考 product-icons/ecc100_iso.png。"""


def draw(d):
    c = d.dome(height=0.62, rim=0.9, bubble=0.72)
    c.lens(dx=0.12, dy=0.44)      # 鏡頭朝觀看者，略偏右下
    c.cloud(dx=0.66, dy=-0.12)    # 外殼右上的雲標誌

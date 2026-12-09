"""ECC500：吸頂半球攝影機（變焦機種），從斜下方看。參考 product-icons/ecc500_iso.png、_front.png、line-art/ecc500.svg。
跟 ECC100 比：外殼較高、透明罩較小，鏡頭外圈畫成切角方框。"""


def draw(d):
    c = d.dome(height=0.72, rim=0.86, bubble=0.64)
    c.lens_zoom(dx=0.1, dy=0.40, half=0.27, cut=0.3, lens=0.17)   # 鏡頭朝觀看者，略偏右下
    c.cloud(dx=0.62, dy=-0.06)                         # 外殼右上的雲標誌

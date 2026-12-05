"""从拼豆 221 色色号图截图中采样每个色块颜色，生成 palette221.json。

用法：
    python tools/extract_palette.py <色号图.jpg> data/palette221.json

采样依据：色块按列 A/B/C/D/E/F/G/H/M 排列，行高约 46px，
首行色块顶部 y=153（针对本次 1290x2796 截图裁剪后的坐标）。
脚本先裁掉手机界面黑边，再按固定列中心与行高取色块区域中位色，
以避开色号文字和压缩噪点。
"""

import json
import statistics
import sys
from pathlib import Path

from PIL import Image

COLUMNS = [
    ("A", 26, 55),
    ("B", 32, 194),
    ("C", 29, 330),
    ("D", 26, 467),
    ("E", 24, 604),
    ("F", 25, 741),
    ("G", 21, 879),
    ("H", 23, 1016),
    ("M", 15, 1153),
]
ROW_TOP = 153
ROW_HEIGHT = 46
CROP_BOX = (40, 600, 1250, 2400)
PATCH_X = 30
PATCH_Y0 = 8
PATCH_Y1 = 38


def median_color(im, cx, cy):
    pixels = []
    for x in range(cx - PATCH_X, cx + PATCH_X + 1):
        for y in range(cy - (PATCH_Y1 - PATCH_Y0) // 2, cy + (PATCH_Y1 - PATCH_Y0) // 2 + 1):
            pixels.append(im.getpixel((x, y)))
    return tuple(int(statistics.median(p[i] for p in pixels)) for i in range(3))


def main():
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("palette.jpg")
    dst = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("data/palette221.json")
    im = Image.open(src).convert("RGB").crop(CROP_BOX)

    palette = []
    for letter, count, cx in COLUMNS:
        for i in range(1, count + 1):
            cy = ROW_TOP + ROW_HEIGHT * (i - 1) + ROW_HEIGHT // 2
            r, g, b = median_color(im, cx, cy)
            palette.append({
                "code": f"{letter}{i}",
                "r": r,
                "g": g,
                "b": b,
                "hex": f"#{r:02X}{g:02X}{b:02X}",
            })

    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(palette, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {len(palette)} colors to {dst}")
    for item in palette[:5]:
        print(item)


if __name__ == "__main__":
    main()

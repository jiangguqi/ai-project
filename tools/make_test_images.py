# -*- coding: utf-8 -*-
"""生成用于测试拼豆图纸网页的示例图片。

设计原则：
1. 每张图针对一个具体功能点，便于逐项验证；
2. 图案用到的颜色全部取自 MARD 221 色表，理想情况下网页应映射回相同色号，
   因此可以直接检验色表采样与 LAB 匹配的准确性；
3. 同时覆盖透明底、纯色底、连续渐变、复杂场景等典型输入。

输出目录：data/test_images/
"""
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
PALETTE = json.loads((ROOT / "data/palette221.json").read_text(encoding="utf-8"))
OUT = ROOT / "data/test_images"
OUT.mkdir(parents=True, exist_ok=True)


def nearest(target):
    """返回色表中与目标 RGB 最接近的一条记录。"""
    best, bd = None, 1e18
    for p in PALETTE:
        d = sum((p[k] - t) ** 2 for k, t in zip(("r", "g", "b"), target))
        if d < bd:
            bd, best = d, p
    return best


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# 目标色 -> 色表真实色，记录色号用于对照验证
C = {}
for name, rgb in {
    "black": (0, 0, 0), "white": (255, 255, 255), "red": (220, 45, 55),
    "orange": (240, 140, 40), "yellow": (250, 225, 70), "green": (70, 165, 80),
    "teal": (60, 175, 175), "blue": (55, 110, 205), "purple": (135, 85, 180),
    "pink": (240, 150, 180), "brown": (140, 90, 55), "skin": (245, 205, 175),
    "sky": (175, 220, 245), "grass": (120, 195, 95), "gray": (160, 165, 170),
    "darkgreen": (40, 110, 60), "navy": (35, 55, 95), "cream": (250, 245, 220),
}.items():
    p = nearest(rgb)
    C[name] = {"rgb": hexrgb(p["hex"]), "code": p["code"], "hex": p["hex"]}

info = {}


def save(name, img, desc, expected):
    path = OUT / name
    img.save(path)
    info[name] = {
        "desc": desc,
        "expected_codes": expected,
        "size": list(img.size),
        "mode": img.mode,
    }
    print(f"  {name:34s} {img.size} {img.mode}  {desc}")


def grid_canvas(gw, gh, scale, bg=(0, 0, 0, 0)):
    """创建低分辨率逻辑画布，最后用最近邻放大得到硬边像素感。"""
    small = Image.new("RGBA", (gw, gh), bg)
    return small, ImageDraw.Draw(small), scale


def finish(small, scale):
    return small.resize((small.width * scale, small.height * scale), Image.NEAREST)


# ---------------------------------------------------------------- 01 透明单色爱心
def make_heart():
    small, d, scale = grid_canvas(32, 32, 8)
    red = C["red"]["rgb"] + (255,)
    for gy in range(32):
        for gx in range(32):
            x = (gx - 15.5) / 10.0
            y = -(gy - 16.5) / 10.0
            if (x * x + y * y - 1) ** 3 - x * x * y ** 3 <= 0:
                d.point((gx, gy), fill=red)
    img = finish(small, scale)
    save("01_heart_transparent.png", img,
         "透明底 · 单色红爱心（RGBA，背景 alpha=0）。验证透明识别、AI 自动识别应推荐 1 色、用量统计。",
         [C["red"]["code"]])
    return img


# ---------------------------------------------------------------- 02 透明底四色小猫
def make_cat():
    small, d, scale = grid_canvas(32, 32, 8)
    K = lambda n: C[n]["rgb"] + (255,)
    # 耳朵（黑色外 + 粉色内）
    d.polygon([(5, 10), (8, 3), (13, 8)], fill=K("black"))
    d.polygon([(19, 8), (24, 3), (27, 10)], fill=K("black"))
    d.polygon([(7, 9), (8, 6), (11, 8)], fill=K("pink"))
    d.polygon([(21, 8), (24, 6), (25, 9)], fill=K("pink"))
    # 黑色轮廓 + 白色脸（内部浅色，用来回归验证泛洪去背景不误删）
    d.ellipse((3, 7, 28, 30), fill=K("black"))
    d.ellipse((5, 9, 26, 28), fill=K("white"))
    # 眼睛
    d.ellipse((9, 14, 13, 18), fill=K("yellow"))
    d.ellipse((18, 14, 22, 18), fill=K("yellow"))
    d.ellipse((10, 15, 12, 17), fill=K("black"))
    d.ellipse((19, 15, 21, 17), fill=K("black"))
    # 鼻子、嘴
    d.polygon([(14, 20), (18, 20), (16, 22)], fill=K("pink"))
    d.line([(16, 22), (16, 24)], fill=K("black"))
    d.arc((12, 22, 16, 26), 0, 180, fill=K("black"))
    d.arc((16, 22, 20, 26), 0, 180, fill=K("black"))
    # 胡须
    for dy in (-1, 2):
        d.line([(5, 20 + dy), (10, 21 + dy)], fill=K("black"))
        d.line([(22, 21 + dy), (27, 20 + dy)], fill=K("black"))
    img = finish(small, scale)
    save("02_cat_4colors.png", img,
         "透明底 · 4 色小猫（黑/白/粉/黄）。关键回归：白色脸蛋在图案内部，不能被「去除背景」误删；AI 应推荐约 4 色。",
         [C[n]["code"] for n in ("black", "white", "pink", "yellow")])
    return img


# ---------------------------------------------------------------- 03 四色等面积方块
def make_blocks():
    small, d, scale = grid_canvas(32, 32, 8)
    quads = [(0, 0, "red"), (16, 0, "yellow"), (0, 16, "blue"), (16, 16, "green")]
    for x0, y0, name in quads:
        d.rectangle((x0, y0, x0 + 15, y0 + 15), fill=C[name]["rgb"] + (255,))
    img = finish(small, scale).convert("RGB")
    save("03_four_blocks.png", img,
         "2×2 四色等面积方块（无背景）。四色用量应大致相等，用来检验色号映射与用量统计的准确性。",
         [C[n]["code"] for n in ("red", "yellow", "blue", "green")])
    return img


# ---------------------------------------------------------------- 04 连续彩虹渐变
def make_gradient():
    w = h = 256
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    stops = [
        (0.00, (230, 60, 70)), (0.17, (245, 160, 55)), (0.34, (250, 230, 80)),
        (0.50, (110, 200, 100)), (0.67, (70, 170, 215)), (0.84, (90, 100, 205)),
        (1.00, (185, 95, 190)),
    ]
    for x in range(w):
        t = x / (w - 1)
        for i in range(len(stops) - 1):
            if stops[i][0] <= t <= stops[i + 1][0]:
                a, ca = stops[i]; b, cb = stops[i + 1]
                f = (t - a) / (b - a)
                col = tuple(round(ca[j] + (cb[j] - ca[j]) * f) for j in range(3))
                break
        else:
            col = stops[-1][1]
        d.line([(x, 0), (x, h)], fill=col)
    save("04_rainbow_gradient.png", img,
         "连续彩虹渐变（颜色数极多）。用来对比「色号数量」8 / 16 / 32 档与 AI 自动识别的差异，以及图纸下方色号-豆数清单。",
         ["连续色，无单一色号"])
    return img


# ---------------------------------------------------------------- 05 复杂像素风景（非正方形）
def make_landscape():
    small, d, scale = grid_canvas(40, 30, 8, C["sky"]["rgb"] + (255,))
    K = lambda n: C[n]["rgb"] + (255,)
    # 太阳与云
    d.ellipse((31, 2, 37, 8), fill=K("yellow"))
    for box in [(3, 3, 11, 5), (6, 2, 12, 4), (16, 5, 24, 7), (19, 4, 26, 6)]:
        d.rectangle(box, fill=K("white"))
    # 远山
    d.polygon([(0, 18), (9, 9), (18, 18)], fill=K("teal"))
    d.polygon([(13, 18), (23, 8), (34, 18)], fill=K("darkgreen"))
    d.polygon([(6, 12), (9, 9), (12, 12)], fill=K("white"))
    d.polygon([(20, 11), (23, 8), (26, 11)], fill=K("white"))
    # 草地
    d.rectangle((0, 18, 39, 29), fill=K("grass"))
    d.rectangle((0, 24, 39, 29), fill=K("darkgreen"))
    # 房子
    d.rectangle((13, 17, 26, 27), fill=K("cream"))
    d.polygon([(11, 17), (19, 11), (28, 17)], fill=K("red"))
    d.rectangle((16, 20, 19, 23), fill=K("sky"))
    d.rectangle((21, 20, 24, 23), fill=K("sky"))
    d.rectangle((18, 23, 21, 27), fill=K("brown"))
    # 树
    d.rectangle((32, 20, 34, 27), fill=K("brown"))
    d.ellipse((29, 13, 37, 22), fill=K("darkgreen"))
    # 小花
    for x, y, c in [(4, 26, "pink"), (8, 22, "yellow"), (27, 26, "white"), (36, 27, "purple")]:
        d.rectangle((x, y, x + 1, y + 1), fill=K(c))
    img = finish(small, scale).convert("RGB")
    save("05_pixel_landscape.png", img,
         "320×240 非正方形 · 约 12 色像素风景（天空/太阳/云/山/房子/树/花）。验证复杂图案、行列坐标、色号用量条，以及自定义宽高。",
         ["约 12 色，见下方色卡"])
    return img


# ---------------------------------------------------------------- 06 淡蓝底熊猫（去背景）
def make_panda():
    small, d, scale = grid_canvas(32, 32, 8, C["sky"]["rgb"] + (255,))
    K = lambda n: C[n]["rgb"] + (255,)
    # 身体与头（白色，内部浅色，必须保留）
    d.ellipse((7, 17, 25, 31), fill=K("white"))
    d.ellipse((5, 3, 27, 24), fill=K("white"))
    # 耳朵
    d.ellipse((4, 2, 11, 9), fill=K("black"))
    d.ellipse((21, 2, 28, 9), fill=K("black"))
    # 黑眼圈
    d.ellipse((8, 10, 15, 18), fill=K("black"))
    d.ellipse((17, 10, 24, 18), fill=K("black"))
    # 眼睛
    d.ellipse((10, 12, 13, 15), fill=K("white"))
    d.ellipse((19, 12, 22, 15), fill=K("white"))
    d.ellipse((11, 13, 12, 14), fill=K("black"))
    d.ellipse((20, 13, 21, 14), fill=K("black"))
    # 鼻子与嘴
    d.ellipse((14, 17, 18, 20), fill=K("black"))
    d.arc((13, 19, 19, 23), 0, 180, fill=K("black"))
    # 手脚
    d.ellipse((5, 22, 10, 27), fill=K("black"))
    d.ellipse((22, 22, 27, 27), fill=K("black"))
    img = finish(small, scale).convert("RGB")
    save("06_panda_blue_bg.png", img,
         "淡蓝纯色底 · 熊猫（白/黑/淡蓝）。验证「去除背景」四边泛洪：淡蓝底应被去掉、熊猫白色部分完整保留；AI 应推荐约 3 色。",
         [C[n]["code"] for n in ("black", "white", "sky")])
    return img


def make_contact_sheet(images):
    cols, cell, label_h, pad = 3, 210, 34, 12
    rows = math.ceil(len(images) / cols)
    W = cols * (cell + pad) + pad
    H = rows * (cell + label_h + pad) + pad
    sheet = Image.new("RGB", (W, H), "#f4f6f8")
    d = ImageDraw.Draw(sheet)
    font, small_font = None, None
    for fp in [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simhei.ttf"]:
        try:
            font = ImageFont.truetype(fp, 15)
            small_font = ImageFont.truetype(fp, 11)
            break
        except Exception:
            continue
    titles = [
        "01 透明单色爱心", "02 透明四色小猫", "03 四色等面积方块",
        "04 连续彩虹渐变", "05 像素风景(非正方)", "06 淡蓝底熊猫",
    ]
    for i, (im, title) in enumerate(zip(images, titles)):
        cx = pad + (i % cols) * (cell + pad)
        cy = pad + (i // cols) * (cell + label_h + pad)
        thumb = im.copy()
        if thumb.mode == "RGBA":
            bg = Image.new("RGBA", thumb.size, "#ffffff")
            bg.alpha_composite(thumb)
            thumb = bg.convert("RGB")
        thumb.thumbnail((cell, cell), Image.LANCZOS)
        sheet.paste(thumb, (cx + (cell - thumb.width) // 2, cy + (cell - thumb.height) // 2))
        label = title if font else f"{i+1}"
        d.text((cx + 4, cy + cell + 6), label, fill="#222222", font=font or small_font)
    path = OUT / "00_测试图总览.png"
    sheet.save(path)
    print(f"  {path.name:34s} {sheet.size} 总览图")
    return sheet


def main():
    print("测试图使用的色表色号：")
    for name, v in C.items():
        print(f"  {name:10s} -> {v['code']:4s} {v['hex']}")
    print("\n生成图片：")
    imgs = [make_heart(), make_cat(), make_blocks(), make_gradient(), make_landscape(), make_panda()]
    make_contact_sheet(imgs)
    (OUT / "README.md").write_text(
        "# 网页测试图片\n\n"
        "这些图片用于逐项验证 `index.html` 的功能。所有图案颜色均取自 MARD 221 色表，\n"
        "理想情况下生成图纸应映射回相同色号，可据此判断色表与 LAB 匹配是否准确。\n\n"
        "| 文件 | 用途 |\n| --- | --- |\n"
        + "\n".join(
            f"| `{k}` | {v['desc']}（期望色号：{', '.join(v['expected_codes'])}） |"
            for k, v in info.items()
        )
        + "\n\n使用方法：打开网页 → 上传任一图片 → 设置尺寸（建议 29 或 52）→ 生成图纸。\n"
        "建议先保持「色号数量 = AI 自动识别」，再分别试 8 / 16 / 32 色对比效果。\n",
        encoding="utf-8",
    )
    (OUT / "colors.json").write_text(json.dumps(C, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\n完成，输出目录：", OUT)


if __name__ == "__main__":
    main()

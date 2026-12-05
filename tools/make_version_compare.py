# -*- coding: utf-8 -*-
"""把两版三联对比图各取第一行，拼成「合成训练图 vs AI 写实插画」对照图。

输入：
  data/eval/comparison.png       合成版（8 张，每格 128px）
  data/eval/comparison_real.png  写实版（3 张，每格 256px）
输出：
  data/eval/comparison_versions.png
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
EVAL = ROOT / "data" / "eval"
HEADER, PAD, LABEL_H, DISP = 40, 10, 20, 256


def first_row(path, cell, row=0):
    """取对比图第 row 行的三张图（行号从 0 开始）。"""
    img = Image.open(path).convert("RGB")
    y0 = HEADER + PAD + row * (LABEL_H + cell + PAD) + LABEL_H
    return [img.crop((PAD + j * (cell + PAD), y0,
                      PAD + j * (cell + PAD) + cell, y0 + cell))
            for j in range(3)]


def load_font():
    for fp in [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simhei.ttf"]:
        try:
            return ImageFont.truetype(fp, 15), ImageFont.truetype(fp, 12)
        except Exception:
            continue
    return None, None


def main():
    font, small = load_font()
    rows = [
        # 合成版取 Sample 2（彩色几何图形），比纯渐变更能代表训练数据
        first_row(EVAL / "comparison.png", 128, row=1),
        first_row(EVAL / "comparison_real.png", 256),
    ]
    rows = [[im.resize((DISP, DISP), Image.LANCZOS if j == 0 else Image.NEAREST)
             for j, im in enumerate(r)] for r in rows]

    labels = (["A  合成训练图（训练分布内）", "B  AI 写实插画（分布外）"] if font
              else ["A  Synthetic (in-distribution)", "B  Realistic (out-of-distribution)"])
    heads = ["Input", "CNN Output", "Bead Pattern"]

    W = DISP * 3 + PAD * 4
    row_h = 28 + DISP + PAD
    H = 34 + row_h * 2 + PAD
    canvas = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(canvas)
    for j, t in enumerate(heads):
        d.text((PAD + j * (DISP + PAD), 10), t, fill="black", font=small)
    for i, (row, label) in enumerate(zip(rows, labels)):
        y = 34 + i * row_h
        d.text((PAD, y), label, fill="#222222", font=font)
        for j, im in enumerate(row):
            canvas.paste(im, (PAD + j * (DISP + PAD), y + 28))
    out = EVAL / "comparison_versions.png"
    canvas.save(out)
    print("已生成:", out, canvas.size)


if __name__ == "__main__":
    main()

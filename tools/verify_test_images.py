# -*- coding: utf-8 -*-
"""用网页同款 LAB 匹配 + 肘部法验证测试图片。

复刻 app.js 中的 rgbToLab / nearestIndex / detectColorCount，
把测试图按 52×52 重采样后检查：
  1. 图案颜色能否准确映射回色表中的原始色号；
  2. 「AI 自动识别」推荐多少色，是否与设计色数接近。
"""
import json
import math
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PAL = json.loads((ROOT / "data/palette221.json").read_text(encoding="utf-8"))
TEST = ROOT / "data/test_images"
COLORS = json.loads((TEST / "colors.json").read_text(encoding="utf-8"))


def linear(v):
    v /= 255.0
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def rgb_to_lab(r, g, b):
    R, G, B = linear(r), linear(g), linear(b)
    x = (R * 0.4124564 + G * 0.3575761 + B * 0.1804375) / 0.95047
    y = (R * 0.2126729 + G * 0.7151522 + B * 0.0721750) / 1.0
    z = (R * 0.0193339 + G * 0.1191920 + B * 0.9503041) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    fx, fy, fz = f(x), f(y), f(z)
    return (116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz))


LAB = [rgb_to_lab(p["r"], p["g"], p["b"]) for p in PAL]


def nearest(rgb):
    lab = rgb_to_lab(*rgb)
    best, bd = 0, 1e18
    for i, l in enumerate(LAB):
        d = (l[0] - lab[0]) ** 2 + (l[1] - lab[1]) ** 2 + (l[2] - lab[2]) ** 2
        if d < bd:
            bd, best = d, i
    return best


def detect_color_count(pixels, max_k=24):
    if len(pixels) < 2:
        return 1
    step = max(1, len(pixels) // 2000)
    rgb_pts = [pixels[i] for i in range(0, len(pixels), step)]
    pts = [rgb_to_lab(*p) for p in rgb_pts]
    n = len(pts)

    # 纯色 / 少色图案直接返回显著色号数，避免肘部法在平坦曲线上误判
    sig = Counter(nearest(p) for p in rgb_pts)
    significant = sum(1 for c in sig.values() if c >= n * 0.02)
    if 1 <= significant <= 3:
        return significant

    kmax = min(max_k, max(2, n // 12))

    def sse_for_k(k):
        centers = [pts[int((i + 0.5) * n / k)][:] for i in range(k)]
        assign = [0] * n
        for _ in range(10):
            sums = [[0.0, 0.0, 0.0, 0] for _ in range(k)]
            for i, p in enumerate(pts):
                best, bd = 0, 1e18
                for c, q in enumerate(centers):
                    d = (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2
                    if d < bd:
                        bd, best = d, c
                assign[i] = best
                s = sums[best]
                s[0] += p[0]; s[1] += p[1]; s[2] += p[2]; s[3] += 1
            moved = False
            for c in range(k):
                s = sums[c]
                if s[3] > 0:
                    nc = [s[0] / s[3], s[1] / s[3], s[2] / s[3]]
                    if any(abs(nc[j] - centers[c][j]) > 0.01 for j in range(3)):
                        moved = True
                    centers[c] = nc
            if not moved:
                break
        return sum(
            (p[0] - centers[assign[i]][0]) ** 2 +
            (p[1] - centers[assign[i]][1]) ** 2 +
            (p[2] - centers[assign[i]][2]) ** 2
            for i, p in enumerate(pts)
        )

    sse = [sse_for_k(k) for k in range(1, kmax + 1)]
    x1, y1, x2, y2 = 1, sse[0], kmax, sse[kmax - 1]
    denom = math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2) or 1
    best_k, best_d = min(6, kmax), -1
    for k in range(2, kmax):
        y = sse[k - 1]
        dist = abs((x2 - x1) * (y1 - y) - (x1 - k) * (y2 - y1)) / denom
        if dist > best_d:
            best_d, best_k = dist, k
    return max(1, min(221, best_k))


EXPECT = {
    "01_heart_transparent.png": ["F4"],
    "02_cat_4colors.png": ["H7", "H2", "E12", "A8"],
    "03_four_blocks.png": ["F4", "A8", "C7", "B8"],
    "04_rainbow_gradient.png": None,
    "05_pixel_landscape.png": None,
    "06_panda_blue_bg.png": ["H7", "H2", "C21"],
}


def main():
    results = {}
    for name, expected in EXPECT.items():
        im = Image.open(TEST / name).convert("RGBA")
        small = im.resize((52, 52), Image.BILINEAR)
        pixels = [(p[0], p[1], p[2]) for p in small.getdata() if p[3] >= 128]
        # 统计每种原始颜色映射到的色号（按出现次数计）
        hits = Counter(PAL[nearest(c)]["code"] for c in pixels)
        main_codes = [c for c, _ in hits.most_common(12)]
        k = detect_color_count(pixels)
        exact = None
        if expected:
            exact = all(c in hits for c in expected)
        results[name] = {
            "resampled_pixels": len(pixels),
            "mapped_codes_top": main_codes,
            "ai_suggested_k": k,
            "expected_codes": expected,
            "all_expected_hit": exact,
        }
        exp_txt = "、".join(expected) if expected else "连续/多色"
        print(f"{name:30s} 像素 {len(pixels):5d} · 映射色号 {','.join(main_codes[:8]):28s} "
              f"· AI 推荐 {k:2d} 色 · 期望 {exp_txt}")
        if exact is not None:
            print(f"{'':30s} 期望色号全部命中: {'是 ✓' if exact else '否 ✗'}")

    (TEST / "verification.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

    # 把验证结论追加到测试图说明
    readme = TEST / "README.md"
    text = readme.read_text(encoding="utf-8")
    text += "\n## 算法验证结果（52×52 重采样，LAB 匹配）\n\n"
    text += "| 图片 | 映射到的色号 | AI 自动识别推荐 | 期望色号是否全部命中 |\n| --- | --- | --- | --- |\n"
    for name, r in results.items():
        hit = "—" if r["all_expected_hit"] is None else ("✓ 是" if r["all_expected_hit"] else "✗ 否")
        text += (f"| `{name}` | {', '.join(r['mapped_codes_top'][:8])} | "
                 f"{r['ai_suggested_k']} 色 | {hit} |\n")
    text += "\n复现命令：`.venv/Scripts/python.exe tools/verify_test_images.py`\n"
    readme.write_text(text, encoding="utf-8")
    print("\n验证结果已写入 data/test_images/verification.json 与 README.md")


if __name__ == "__main__":
    main()

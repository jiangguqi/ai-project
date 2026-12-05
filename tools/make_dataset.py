"""生成自监督训练用的合成图片，放入 data/photos/。

这些图片仅作为课程演示数据：网络学习「原图 -> 像素风目标图」的映射，
目标图由 dl/dataset.py 自动从原图生成，无需人工标注。
"""

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parents[1] / "data" / "photos"
OUT.mkdir(parents=True, exist_ok=True)
SIZE = 256
RNG = random.Random(20261205)


def new(seed):
    r = random.Random(seed)
    img = Image.new("RGB", (SIZE, SIZE), (255, 255, 255))
    return img, r


def gradient(seed):
    img, r = new(seed)
    c1 = tuple(r.randrange(256) for _ in range(3))
    c2 = tuple(r.randrange(256) for _ in range(3))
    horizontal = r.random() < 0.5
    px = img.load()
    for y in range(SIZE):
        for x in range(SIZE):
            t = (x if horizontal else y) / (SIZE - 1)
            # 偶尔用非线性渐变，增加色簇层次
            if seed % 3 == 0:
                t = t * t
            px[x, y] = tuple(int(c1[i] * (1 - t) + c2[i] * t) for i in range(3))
    return img


def shapes(seed):
    img, r = new(seed)
    d = ImageDraw.Draw(img)
    bg = tuple(r.randrange(180, 256) for _ in range(3))
    d.rectangle([0, 0, SIZE, SIZE], fill=bg)
    palette = [tuple(r.randrange(256) for _ in range(3)) for _ in range(r.randint(3, 6))]
    for _ in range(r.randint(5, 12)):
        kind = r.choice(["rect", "ellipse", "poly"])
        fill = r.choice(palette)
        x1, y1 = r.randrange(SIZE), r.randrange(SIZE)
        x2, y2 = min(SIZE, x1 + r.randrange(30, 180)), min(SIZE, y1 + r.randrange(30, 180))
        if kind == "rect":
            d.rectangle([x1, y1, x2, y2], fill=fill)
        elif kind == "ellipse":
            d.ellipse([x1, y1, x2, y2], fill=fill)
        else:
            pts = [(r.randrange(SIZE), r.randrange(SIZE)) for _ in range(r.randint(3, 6))]
            d.polygon(pts, fill=fill)
    return img


def blobs(seed):
    img, r = new(seed)
    px = img.load()
    n = r.randint(4, 9)
    centers = [(r.randrange(SIZE), r.randrange(SIZE),
                tuple(r.randrange(256) for _ in range(3)),
                r.randrange(30, 90)) for _ in range(n)]
    for y in range(SIZE):
        for x in range(SIZE):
            best, bd = None, 1e18
            for cx, cy, col, rad in centers:
                d = (x - cx) ** 2 + (y - cy) ** 2
                if d < bd:
                    bd, best = d, col
            px[x, y] = best
    return img


def stripes(seed):
    img, r = new(seed)
    d = ImageDraw.Draw(img)
    n = r.randint(6, 16)
    palette = [tuple(r.randrange(256) for _ in range(3)) for _ in range(n)]
    vertical = r.random() < 0.5
    for i in range(n):
        a, b = int(i * SIZE / n), int((i + 1) * SIZE / n)
        if vertical:
            d.rectangle([a, 0, b, SIZE], fill=palette[i])
        else:
            d.rectangle([0, a, SIZE, b], fill=palette[i])
    return img


def noise(seed):
    img, r = new(seed)
    px = img.load()
    base = tuple(r.randrange(256) for _ in range(3))
    for y in range(SIZE):
        for x in range(SIZE):
            k = r.random() * 0.6 + 0.4
            px[x, y] = tuple(min(255, int(base[i] * k + r.randrange(-20, 21))) for i in range(3))
    return img


def radial(seed):
    img, r = new(seed)
    px = img.load()
    cx, cy = SIZE // 2 + r.randrange(-40, 40), SIZE // 2 + r.randrange(-40, 40)
    c1 = tuple(r.randrange(256) for _ in range(3))
    c2 = tuple(r.randrange(256) for _ in range(3))
    maxd = math.hypot(SIZE, SIZE) / 2
    for y in range(SIZE):
        for x in range(SIZE):
            t = min(1.0, math.hypot(x - cx, y - cy) / maxd)
            px[x, y] = tuple(int(c1[i] * (1 - t) + c2[i] * t) for i in range(3))
    return img


def main():
    generators = [gradient, shapes, blobs, stripes, noise, radial]
    count = 0
    for seed in range(1, 41):
        gen = generators[(seed - 1) % len(generators)]
        img = gen(seed * 7919)
        path = OUT / f"synthetic_{seed:03d}.png"
        img.save(path)
        count += 1
    print(f"已生成 {count} 张训练图片到 {OUT}")


if __name__ == "__main__":
    main()

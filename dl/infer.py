"""推理：照片 -> 像素风图片，供网页端继续生成拼豆图纸。

示例：
    python dl/infer.py photo.jpg stylized.png --checkpoint dl/checkpoint.pt
如果没有 checkpoint，会自动退化为经典像素化 + Kmeans 量化，保证 Demo 可运行，
且回退路径不需要安装 PyTorch。
"""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("input")
    p.add_argument("output")
    p.add_argument("--checkpoint", type=str, default="dl/checkpoint.pt")
    p.add_argument("--size", type=int, default=256)
    p.add_argument("--scale", type=int, default=6)
    p.add_argument("--colors", type=int, default=32)
    return p.parse_args()


def kmeans_colors(arr, k, iterations=8, seed=42):
    rng = np.random.default_rng(seed)
    data = arr.astype(np.float32)
    if len(data) <= k:
        return data
    centroids = data[rng.choice(len(data), k, replace=False)]
    labels = np.zeros(len(data), dtype=np.int32)
    for _ in range(iterations):
        dist = ((data[:, None, :] - centroids[None, :, :]) ** 2).sum(axis=2)
        new_labels = dist.argmin(axis=1)
        if np.array_equal(new_labels, labels):
            break
        labels = new_labels
        for c in range(k):
            mask = labels == c
            if mask.any():
                centroids[c] = data[mask].mean(axis=0)
    return centroids[labels]


def classic_pixel_art(image, scale, colors):
    w, h = image.size
    small = image.resize((max(1, w // scale), max(1, h // scale)), Image.BILINEAR)
    arr = np.asarray(small).reshape(-1, 3)
    q = kmeans_colors(arr, colors).reshape(small.height, small.width, 3).astype(np.uint8)
    return Image.fromarray(q).resize((w, h), Image.NEAREST)


def main():
    args = parse_args()
    image = Image.open(args.input).convert("RGB")
    ckpt = Path(args.checkpoint)

    if not ckpt.exists():
        print("未找到 checkpoint，使用经典像素化回退方案（仍可生成图纸）。")
        classic_pixel_art(image, args.scale, args.colors).save(args.output)
        print(f"已输出 {args.output}")
        return

    import torch
    from torchvision import transforms
    from model import PixelArtCNN

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = PixelArtCNN().to(device)
    state = torch.load(ckpt, map_location=device)
    model.load_state_dict(state["model"])
    model.eval()

    preprocess = transforms.Compose([
        transforms.Resize((args.size, args.size)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.5, 0.5, 0.5], std=[0.5, 0.5, 0.5]),
    ])
    x = preprocess(image).unsqueeze(0).to(device)
    with torch.no_grad():
        y = model(x).cpu().squeeze(0)
    arr = ((y.numpy().transpose(1, 2, 0) + 1) * 127.5).clip(0, 255).astype(np.uint8)
    Image.fromarray(arr).save(args.output)
    print(f"已输出 {args.output}")


if __name__ == "__main__":
    main()

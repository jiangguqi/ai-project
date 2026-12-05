"""自监督数据集：用原始照片和自动生成的像素风目标配对。

数据集构建思路：
1. 收集任意照片（课程作业可用公开数据集或自拍照片）放到 data/ 目录；
2. 对每张照片先缩小到 1/scale，再用 Kmeans 量化到 colors 种颜色；
3. 最近邻放大回原尺寸，得到像素风目标图；
4. 网络学习「原图 -> 像素风目标图」的映射。
"""

from pathlib import Path

import numpy as np
from PIL import Image
from torch.utils.data import Dataset
from torchvision import transforms

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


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


def make_pixel_art(image, scale=6, colors=32):
    w, h = image.size
    small = image.resize((max(1, w // scale), max(1, h // scale)), Image.BILINEAR)
    arr = np.asarray(small).reshape(-1, 3)
    quantized = kmeans_colors(arr, colors)
    q = quantized.reshape(small.height, small.width, 3).astype(np.uint8)
    return Image.fromarray(q).resize((w, h), Image.NEAREST)


class PixelArtDataset(Dataset):
    def __init__(self, image_dir, size=256, scale=6, colors=32):
        self.paths = sorted(
            p for p in Path(image_dir).rglob("*") if p.suffix.lower() in IMAGE_EXTS
        )
        if not self.paths:
            raise FileNotFoundError(f"没有在 {image_dir} 找到图片")
        self.size = size
        self.scale = scale
        self.colors = colors
        self.to_tensor = transforms.Compose([
            transforms.Resize((size, size)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.5, 0.5, 0.5], std=[0.5, 0.5, 0.5]),
        ])

    def __len__(self):
        return len(self.paths)

    def __getitem__(self, index):
        image = Image.open(self.paths[index]).convert("RGB")
        target = make_pixel_art(image, self.scale, self.colors)
        return self.to_tensor(image), self.to_tensor(target)

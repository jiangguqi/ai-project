"""训练照片 -> 像素风 CNN。

示例：
    python dl/train.py --data_dir data/photos --epochs 20 --out dl/checkpoint.pt
"""

import argparse
from pathlib import Path

import torch
from torch.utils.data import DataLoader

from dataset import PixelArtDataset
from model import PixelArtCNN, total_variation_loss


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--data_dir", type=str, default="data/photos")
    p.add_argument("--epochs", type=int, default=20)
    p.add_argument("--batch_size", type=int, default=8)
    p.add_argument("--lr", type=float, default=1e-3)
    p.add_argument("--size", type=int, default=256)
    p.add_argument("--scale", type=int, default=6)
    p.add_argument("--colors", type=int, default=32)
    p.add_argument("--tv_weight", type=float, default=0.02)
    p.add_argument("--device", type=str, default="auto")
    p.add_argument("--out", type=str, default="dl/checkpoint.pt")
    return p.parse_args()


def main():
    args = parse_args()
    device = torch.device(
        "cuda" if args.device == "auto" and torch.cuda.is_available()
        else ("cpu" if args.device == "auto" else args.device)
    )

    dataset = PixelArtDataset(args.data_dir, size=args.size, scale=args.scale, colors=args.colors)
    loader = DataLoader(dataset, batch_size=args.batch_size, shuffle=True, num_workers=0)
    model = PixelArtCNN().to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=args.lr)
    criterion = torch.nn.SmoothL1Loss()

    print(f"训练图片数: {len(dataset)} | 设备: {device} | 每个 epoch 批次数: {len(loader)}")
    for epoch in range(1, args.epochs + 1):
        model.train()
        total = 0.0
        for x, y in loader:
            x, y = x.to(device), y.to(device)
            out = model(x)
            loss = criterion(out, y) + args.tv_weight * total_variation_loss(out)
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            total += loss.item() * x.size(0)
        print(f"epoch {epoch:03d}/{args.epochs}  loss={total / len(dataset):.5f}")

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"model": model.state_dict(), "args": vars(args)}, out_path)
    print(f"模型已保存到 {out_path}")


if __name__ == "__main__":
    main()

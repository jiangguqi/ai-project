"""用训练好的 checkpoint 做评估，并生成论文/报告用的对比图与实验数值。

默认（不传参数）：
  python dl/evaluate.py
  -> data/eval/comparison.png   合成训练图 8 张的三联对比
  -> data/eval/metrics.json     真实实验数值

对另一批图片单独出一版对比：
  python dl/evaluate.py --photos data/real_photos --limit 3 \
      --comparison data/eval/comparison_real.png \
      --metrics data/eval/metrics_real.json --display 256 \
      --save-output data/real_photos/stylized

三联对比的每一列：原图 / 网络输出 / 拼豆图纸（映射到 MARD 221 色号）。
"""

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import torch
from torchvision import transforms

from model import PixelArtCNN
from dataset import make_pixel_art

ROOT = Path(__file__).resolve().parents[1]
CKPT = ROOT / "dl" / "checkpoint.pt"
TRAIN_PHOTOS = ROOT / "data" / "photos"
OUT = ROOT / "data" / "eval"
OUT.mkdir(parents=True, exist_ok=True)

EXTS = (".png", ".jpg", ".jpeg", ".webp", ".bmp")


def rgb_to_lab(rgb):
    rgb = np.asarray(rgb, dtype=np.float64) / 255.0
    lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    r, g, b = lin[..., 0], lin[..., 1], lin[..., 2]
    x = (r * 0.4124564 + g * 0.3575761 + b * 0.1804375) / 0.95047
    y = (r * 0.2126729 + g * 0.7151522 + b * 0.0721750)
    z = (r * 0.0193339 + g * 0.1191920 + b * 0.9503041) / 1.08883
    f = lambda t: np.where(t > 0.008856, np.cbrt(t), 7.787 * t + 16 / 116)
    fx, fy, fz = f(x), f(y), f(z)
    return np.stack([116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)], axis=-1)


def nearest_palette(arr, palette_rgb):
    """把图像颜色映射到最近的 MARD 色号，返回索引数组。"""
    lab = rgb_to_lab(arr)
    pLab = rgb_to_lab(np.asarray(palette_rgb, dtype=np.float64))
    d = ((lab[..., None, :] - pLab[None, None, :, :]) ** 2).sum(axis=-1)
    return d.argmin(axis=-1)


def run(model, pre, device, size, pal, pal_rgb, paths, save_output=None):
    """对给定图片逐张推理，返回面板、评估数值与网络输出。"""
    lab_diffs, color_counts, bead_counts, panels, outputs = [], [], [], [], []
    if save_output:
        save_output.mkdir(parents=True, exist_ok=True)

    with torch.no_grad():
        for path in paths:
            img = Image.open(path).convert("RGB")
            x = pre(img).unsqueeze(0).to(device)
            y = model(x).cpu().squeeze(0)
            out_arr = ((y.numpy().transpose(1, 2, 0) + 1) * 127.5).clip(0, 255).astype(np.uint8)
            out_img = Image.fromarray(out_arr)
            outputs.append((path, out_img))

            if save_output:
                out_img.save(save_output / f"{path.stem}_stylized.png")

            # 像素风参考目标（经典算法），作为 LAB 色差评估基准
            target = make_pixel_art(img, scale=6, colors=32).resize((size, size))
            target_arr = np.asarray(target)
            diff = np.linalg.norm(rgb_to_lab(out_arr) - rgb_to_lab(target_arr), axis=-1)
            lab_diffs.append(float(diff.mean()))

            # 映射到 221 色，统计图纸色号数与豆数
            idx = nearest_palette(out_arr, pal_rgb)
            color_counts.append(int(len(np.unique(idx))))
            bead_counts.append(int(idx.size))

            # 拼豆图纸缩略：52x52 网格
            step = max(1, size // 52)
            grid = idx[::step, ::step][:52, :52]
            sheet = np.zeros((52, 52, 3), dtype=np.uint8)
            for ci, p in enumerate(pal):
                sheet[grid == ci] = (p["r"], p["g"], p["b"])
            bead_img = Image.fromarray(sheet).resize((size, size), Image.NEAREST)

            panels.append((img.resize((size, size)), out_img, bead_img))

    return panels, lab_diffs, color_counts, bead_counts, outputs


def draw_comparison(panels, disp, path):
    # 每行留出独立的标签区，避免行号文字压在上一行图片底部
    cols, pad, header, label_h = 3, 10, 40, 20
    rows = len(panels)
    row_h = label_h + disp + pad
    canvas = Image.new("RGB", (disp * cols + pad * (cols + 1),
                               header + pad + rows * row_h + pad), "white")
    d = ImageDraw.Draw(canvas)
    for j, title in enumerate(["Input", "CNN Output", "Bead Pattern"]):
        d.text((pad + j * (disp + pad), 12), title, fill="black")
    for i, (orig, net, bead) in enumerate(panels):
        y_label = header + pad + i * row_h
        y_img = y_label + label_h
        d.text((pad, y_label + 2), f"Sample {i + 1}", fill="black")
        for j, im in enumerate([orig, net, bead]):
            resample = Image.LANCZOS if j == 0 else Image.NEAREST
            canvas.paste(im.resize((disp, disp), resample), (pad + j * (disp + pad), y_img))
    canvas.save(path)
    return canvas


def final_loss_from_log():
    log_path = ROOT / "dl" / "train_log.txt"
    final_loss = None
    if log_path.exists():
        for line in log_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            if "loss=" in line and "epoch" in line:
                try:
                    final_loss = float(line.split("loss=")[1].strip())
                except ValueError:
                    pass
    return final_loss


def main():
    ap = argparse.ArgumentParser(description="评估像素风 CNN 并生成三联对比图")
    ap.add_argument("--photos", default=str(TRAIN_PHOTOS), help="评估图片目录")
    ap.add_argument("--limit", type=int, default=8, help="最多评估几张")
    ap.add_argument("--comparison", default=str(OUT / "comparison.png"))
    ap.add_argument("--metrics", default=str(OUT / "metrics.json"))
    ap.add_argument("--display", type=int, default=0, help="对比图每格边长，0=使用模型尺寸")
    ap.add_argument("--save-output", default="", help="可选：保存网络输出图到该目录")
    args = ap.parse_args()

    photos = Path(args.photos)
    comparison_path = Path(args.comparison)
    metrics_path = Path(args.metrics)
    comparison_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_path.parent.mkdir(parents=True, exist_ok=True)
    save_output = Path(args.save_output) if args.save_output else None

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = PixelArtCNN().to(device)
    state = torch.load(CKPT, map_location=device)
    model.load_state_dict(state["model"])
    model.eval()
    size = state["args"].get("size", 256)
    disp = args.display or size

    pre = transforms.Compose([
        transforms.Resize((size, size)),
        transforms.ToTensor(),
        transforms.Normalize([0.5] * 3, [0.5] * 3),
    ])

    pal = json.loads((ROOT / "data" / "palette221.json").read_text(encoding="utf-8"))
    pal_rgb = np.asarray([[p["r"], p["g"], p["b"]] for p in pal], dtype=np.uint8)

    # 00_ 前缀是总览拼图，不参与评估
    paths = sorted([f for f in photos.iterdir()
                    if f.suffix.lower() in EXTS and not f.name.startswith("00_")])[:args.limit]
    if not paths:
        raise SystemExit(f"目录中没有可用图片: {photos}")

    panels, lab_diffs, color_counts, bead_counts, _ = run(
        model, pre, device, size, pal, pal_rgb, paths, save_output)
    draw_comparison(panels, disp, comparison_path)

    metrics = {
        "训练图片数量": len(list(TRAIN_PHOTOS.glob("*.png"))),
        "训练轮数 / batch size": f"{state['args'].get('epochs')} / {state['args'].get('batch_size')}",
        "最终训练损失": final_loss_from_log() or "见 train_log.txt",
        "评估数据集": str(photos.relative_to(ROOT)) if photos.is_relative_to(ROOT) else str(photos),
        "测试样本数": len(paths),
        "测试集平均色差（LAB）": round(float(np.mean(lab_diffs)), 3),
        "图纸使用色号数（平均）": round(float(np.mean(color_counts)), 1),
        "总豆数（单张 52x52 图纸）": 52 * 52,
        "设备": "CPU (torch 2.15.0+cpu)",
    }
    metrics_path.write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(metrics, ensure_ascii=False, indent=2))
    print(f"对比图已保存: {comparison_path}")


if __name__ == "__main__":
    main()

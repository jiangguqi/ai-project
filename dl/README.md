# 深度学习像素风预处理模块

这个模块完成「照片 → 像素风图像」，输出图片再上传到网页端生成 MARD 221 拼豆图纸。

## 环境

```bash
pip install -r dl/requirements.txt
```

## 1. 准备数据集

仓库已附带 40 张合成训练图（`data/photos/`，由 `tools/make_dataset.py` 生成）。也可把任意照片放到该目录（支持 jpg/png/webp）。数据集标签由脚本自动生成，不需要手工标注：

- 原图：照片本身
- 目标图：先缩小到 1/scale，再 Kmeans 量化到指定颜色数，最后最近邻放大

需要重新生成合成数据时：

```bash
python tools/make_dataset.py
```

## 2. 训练

```bash
python dl/train.py --data_dir data/photos --epochs 20 --size 128 --out dl/checkpoint.pt
```

仓库已附带训练好的 `checkpoint.pt`（CPU 上 20 轮约 6 分钟，最终 loss 0.01055），无需重新训练即可推理。

## 3. 推理

```bash
python dl/infer.py photo.jpg stylized.png --checkpoint dl/checkpoint.pt
```

如果没有训练出 checkpoint，直接运行也会退化为经典像素化，保证 Demo 可演示：

```bash
python dl/infer.py photo.jpg stylized.png
```

## 4. 评估

```bash
python dl/evaluate.py
```

生成 `data/eval/comparison.png`（原图 / 网络输出 / 拼豆图纸三联对比）和 `data/eval/metrics.json`（实验数值）。本次实测：测试集平均 LAB 色差 7.575，图纸平均使用 53.8 种色号。

评估脚本已参数化，可对任意一批图片单独出一版对比：

```bash
python dl/evaluate.py --photos data/real_photos --limit 3 \
    --comparison data/eval/comparison_real.png \
    --metrics data/eval/metrics_real.json --display 256 \
    --save-output data/real_photos/stylized
python tools/make_version_compare.py   # 合成版 vs 写实版并排对照
```

`--photos` 指定图片目录（`00_` 前缀的总览图会自动跳过），`--limit` 控制样本数，`--display` 控制对比图每格边长，`--save-output` 把网络输出另存以便直接上传网页。写实版实测平均 LAB 色差 7.509、图纸平均 49.7 色，与合成版接近。

## 网络与损失

- 网络：U-Net 风格轻量 CNN，3 层下采样 + 瓶颈 + 3 层上采样，跳跃连接保留细节
- 损失：SmoothL1 内容损失 + 0.02 × 全变分（TV）正则，抑制噪点、保持色块平坦
- 输入归一化到 [-1, 1]，输出用 Tanh 映射回图像范围

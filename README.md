# MARD 221 拼豆图纸生成器

把图片转换为 MARD 221 色号拼豆图纸的 AI 项目：网页端负责图纸生成，深度学习模块负责把照片预处理成像素风。

## 功能

- 上传图片（本地处理，不上传服务器），内置示例图可一键体验
- 尺寸可改：29 / 52 / 78 / 104 / 120 格快捷预设，也支持自定义宽高；默认不锁定比例，可按需开启
- LAB 色差匹配到 221 色，支持 RGB 模式对比
- 色号数量：AI 自动识别（默认，LAB 空间 Kmeans + 肘部法；少色图案直接返回显著色号数）或 8 / 16 / 32 色快捷档 + 自定义（0 = 不限）；生成后可点色号用量的「替换」一键全局换色，或点格子单独换色
- 亮度/饱和度调整
- 可选「去除背景」：从四边泛洪填充移除连通背景，保留图案内部浅色，预览为白色小方格，导出真实透明 PNG
- 网格预览（每格色号 + 四周行列坐标）、悬停查看、点击单格手动换色
- 图纸下方按用量排出每个色号及所需豆数（带对应颜色块），预览与导出一致
- 色号用量统计，导出 CSV 和带色号的 PNG 图纸，支持打印 / PDF
- 星露谷像素风主题（淡蓝到淡绿草地配色、像素小花和蝴蝶，右上角一键切换，不影响图纸参数）

## 目录结构

```
mard221-bead-pattern/
├── index.html              网页 Demo
├── styles.css              样式（含星露谷主题）
├── app.js                  图纸生成逻辑
├── data/
│   ├── palette221.json     MARD 221 色表（色号/RGB/HEX）
│   ├── palette221.js       网页直接加载的色表
│   ├── photos/             40 张合成训练图（可复现）
│   ├── real_photos/        3 张 AI 写实插画 + 总览 + stylized/ 网络输出
│   ├── eval/               两版三联对比、两版对照图与实验数值
│   └── test_images/        6 张网页测试图 + 总览 + 验证结果
├── dl/
│   ├── model.py            U-Net 风格像素风 CNN
│   ├── dataset.py          自监督数据集与像素风目标生成
│   ├── train.py            训练脚本
│   ├── infer.py            推理脚本（无模型时自动回退）
│   ├── evaluate.py         评估脚本：生成对比图与实验数值
│   ├── checkpoint.pt       已训练模型（7.4 MB，可直接推理）
│   ├── train_log.txt       20 轮训练日志
│   ├── requirements.txt    Python 依赖
│   └── README.md           模块说明
├── docs/
│   ├── REPORT.md           项目报告（GitHub 链接写在里面）
│   └── SUBMISSION_GUIDE.md GitHub 提交指南（按课程要求，含网页上传/命令行/Pages/邮件模板）
├── tools/
│   ├── extract_palette.py    从色号图截图提取色表
│   ├── make_dataset.py       生成合成训练图片
│   ├── make_test_images.py    生成网页测试图片
│   ├── verify_test_images.py  用 LAB 匹配验证测试图色号与 AI 推荐
│   └── make_version_compare.py 生成两版评估对照图
└── README.md
```

## 快速开始

### 网页

直接双击 `index.html`，或：

```bash
python -m http.server 8000
# 浏览器打开 http://localhost:8000
```

上传图片（或点「加载示例图」）→ 设尺寸 → 生成图纸 → 导出 PNG / CSV。

### 深度学习模块

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   /   macOS/Linux: source .venv/bin/activate
pip install -r dl/requirements.txt
python tools/make_dataset.py                    # 生成训练图（仓库已附带，可跳过）
python dl/train.py --data_dir data/photos --epochs 20 --size 128 --out dl/checkpoint.pt
python dl/infer.py photo.jpg stylized.png --checkpoint dl/checkpoint.pt
python dl/evaluate.py                           # 合成版：comparison.png + metrics.json

# 对另一批图片单独出一版对比（以 AI 写实插画为例）
python dl/evaluate.py --photos data/real_photos --limit 3 \
    --comparison data/eval/comparison_real.png \
    --metrics data/eval/metrics_real.json --display 256 \
    --save-output data/real_photos/stylized
python tools/make_version_compare.py            # 两版并排对照图
```

仓库已附带训练好的 `dl/checkpoint.pt`（40 张合成图、20 轮、最终 loss 0.01055），可直接推理。把 `stylized.png` 上传到网页即可生成图纸。没有 checkpoint 或未装 PyTorch 时 `infer.py` 会退化为经典像素化，Demo 依然可运行。

`dl/evaluate.py` 支持 `--photos / --limit / --comparison / --metrics / --display / --save-output`，换一批图片即可复用同一套评估流程。

## 测试图片

`data/test_images/` 提供了 6 张专门设计的测试图，打开 `00_测试图总览.png` 可一次看全。所有图案颜色都取自 221 色表，因此可用来检验色号映射是否准确。

| 图片 | 验证点 |
| --- | --- |
| `01_heart_transparent.png` | 透明底单色；透明识别、AI 应推荐 1 色 |
| `02_cat_4colors.png` | 透明底 4 色，白色脸在图案内部；验证去背景不误删内部浅色 |
| `03_four_blocks.png` | 四色等面积；验证用量统计是否均衡 |
| `04_rainbow_gradient.png` | 连续渐变；对比 8 / 16 / 32 色档与 AI 自动识别 |
| `05_pixel_landscape.png` | 320×240 非正方形复杂场景；验证行列坐标、色号-豆数清单、自定义宽高 |
| `06_panda_blue_bg.png` | 淡蓝纯色底熊猫；验证四边泛洪去背景、内部白色保留 |

完整说明见 `data/test_images/README.md`。用网页同款 LAB 算法验证的结果（`verification.json`）：4 张含明确期望色号的图**全部 100% 命中**；AI 自动识别分别推荐 1 / 4 / 4 / 5 / 6 / 3 色，与设计相符。

```bash
.venv/Scripts/python.exe tools/make_test_images.py     # 重新生成
.venv/Scripts/python.exe tools/verify_test_images.py   # 重新验证
```

## AI 写实插画与两版对比

`data/real_photos/` 里有 3 张 AI 生成的写实风格插画（橘猫特写、向日葵静物、日落湖景），用于检验模型在训练分布之外的表现。平台水印已裁除。

| 产物 | 说明 |
| --- | --- |
| `data/eval/comparison_real.png` | 写实版三联对比（原图 / 网络输出 / 拼豆图纸，3 组） |
| `data/eval/comparison_versions.png` | 两版并排对照：合成几何图 vs 写实橘猫 |
| `data/eval/metrics_real.json` | 写实版实验数值 |
| `data/real_photos/stylized/` | 3 张网络输出，可直接上传网页生成图纸 |

| 评估集 | 样本数 | 平均 LAB 色差 | 图纸平均色号数 |
| --- | --- | --- | --- |
| 合成训练图（分布内） | 8 | 7.575 | 53.8 |
| AI 写实插画（分布外） | 3 | 7.509 | 49.7 |

两版数值接近，说明模型对未见过的自然图像也能稳定输出像素风结果；写实图因含大量连续渐变，网络输出明显柔化，拼豆图纸以中间色块概括主体。写实类输入建议配合网页端的「色号数量」8 / 16 色档位使用，图纸更清爽好拼。

## 上传到 GitHub（按课程要求）

老师要求：项目报告、完整代码、最终 AI Demo 都放进同一个 GitHub 仓库；发给学委邮箱的**只有报告文件 + 报告里的仓库链接**，不用另发代码。完整手把手步骤见 **[docs/SUBMISSION_GUIDE.md](docs/SUBMISSION_GUIDE.md)**（含网页上传、命令行、GitHub Pages 在线 Demo、邮件模板和检查清单）。

命令行速览（网页拖拽上传方式见指南）：

```bash
git init
git add .                    # .gitignore 已排除 .venv/，但保留 dl/checkpoint.pt
git commit -m "Initial commit: MARD 221 bead pattern generator"
git branch -M main
git remote add origin https://github.com/<你的用户名>/mard221-bead-pattern.git
git push -u origin main
```

推送后在仓库 **Settings → Pages** 选 `main / (root)` 开启在线 Demo，得到 `https://<你的用户名>.github.io/mard221-bead-pattern/`。最后把 `docs/REPORT.md` 顶部的两行链接占位替换成真实地址并提交：

```bash
git add docs/REPORT.md
git commit -m "Add GitHub repository link to report"
git push
```

只把 `docs/REPORT.md` 作为报告文件发给学委邮箱即可。
# ai-project

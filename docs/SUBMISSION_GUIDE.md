# GitHub 提交指南（按课程要求）

> 老师要求：项目完成后，把**项目报告、完整代码、最终 AI 项目演示（Demo）**上传到自己的 GitHub 仓库；学委邮箱**只收报告文件 + 报告里的 GitHub 仓库链接**，链接写在项目报告里即可，不用发代码。
>
> 本指南把这件事拆成可以照着做的步骤。全程大约 10～15 分钟，不需要懂 Git 也能完成（用「方式 A：网页上传」）。

---

## 一、先确认要交的东西都在

项目根目录 `mard221-bead-pattern/` 自检结果（已完成）：

| 检查项 | 结果 |
| --- | --- |
| 项目报告 | `docs/REPORT.md`（含真实实验数值、对比图、结论） |
| 完整代码 | `index.html` / `styles.css` / `app.js`、`data/`、`dl/`、`tools/` 全部齐备 |
| 最终 AI Demo | `index.html` 双击即可运行；开启 GitHub Pages 后可在线访问 |
| 色表 | `data/palette221.json`，221 条 |
| 训练好的模型 | `dl/checkpoint.pt`，7.4 MB（保证 clone 后可直接推理） |
| 训练/评估记录 | `dl/train_log.txt`、`data/eval/metrics*.json`、两版三联对比图 |
| 文件总数 / 体积 | 86 个文件、约 14 MB（不含 `.venv`） |
| `.gitignore` | 已排除 `.venv/`（约几百 MB 的虚拟环境**绝对不要上传**），但保留 `*.pt` 权重 |

⚠️ 唯一还需要你做的：**把报告顶部两行占位链接换成真实地址**。见第五节。

---

## 二、方式 A：网页上传（推荐，不用装 Git）

### 1. 注册 / 登录

打开 <https://github.com>，用邮箱注册并登录（若已有账号直接登录）。

### 2. 创建仓库

1. 右上角 `+` → **New repository**；
2. **Repository name** 填 `mard221-bead-pattern`；
3. 选 **Public**（作业仓库一般公开，也才能免费开 GitHub Pages）；
4. **重要：不要勾选** `Add a README file`、`Add .gitignore`、license 任何一项——本地已经有这些文件，勾了会导致后续内容对不上；
5. 点 **Create repository**。

### 3. 上传文件

1. 在仓库首页点 **Add file → Upload files**；
2. 打开本项目的 `D:\mard221-bead-pattern\` 文件夹，把里面的内容拖进上传框：
   - 需要拖入：`index.html`、`styles.css`、`app.js`、`README.md`、`.gitignore`，以及 `data/`、`dl/`、`docs/`、`tools/` 四个文件夹；
   - **不要拖入 `.venv/`**（Python 虚拟环境，体积大且不该进仓库）；
3. 单次上传上限约 100 个文件，本项目 86 个，一次即可；若提示文件过多，分两批拖入（先拖根目录文件 + `dl/`、`docs/`、`tools/`，再拖 `data/` 里的内容）；
4. 下方 **Commit changes** 的标题可填 `Initial commit: MARD 221 bead pattern generator`，点 **Commit changes**。

> 小提示：`.gitignore` 是隐藏文件，如果资源管理器看不到，可在「查看」里勾选「隐藏的项目」；漏传它不影响本次上传，但以后用命令行推送时可能会把 `.venv` 误加进去，建议还是传上。

### 4. 复制仓库链接

仓库首页点绿色 **Code** 按钮 → **HTTPS** → 点右侧复制图标，得到类似：

```
https://github.com/<你的用户名>/mard221-bead-pattern
```

这就是要写进报告的链接（不加 `.git` 后缀）。

---

## 三、方式 B：命令行 git push（想顺便熟悉 Git 就用这个）

Windows 先安装 [Git for Windows](https://gitforwindows.org/)，然后在项目目录里打开 **Git Bash**，依次执行：

```bash
cd /d/mard221-bead-pattern

git init
git add .
git status                      # 确认列表里没有 .venv/
git commit -m "Initial commit: MARD 221 bead pattern generator"

# 第一次用 Git 时先配置身份（换成你自己的）
git config --global user.name "你的名字"
git config --global user.email "你的邮箱"

git branch -M main
git remote add origin https://github.com/<你的用户名>/mard221-bead-pattern.git
git push -u origin main
```

推送时若弹出浏览器登录 GitHub，按提示授权即可（Git for Windows 自带的凭据管理器会自动处理）。若提示输入密码，注意 GitHub **已不支持账号密码**，需要到 `Settings → Developer settings → Personal access tokens (classic)` 生成一个勾选 `repo` 的 token，用它代替密码。

> 二选一即可：用了方式 A 就不要再 `git init` 推送，避免两个初始提交冲突。

---

## 四、把 Demo 变成在线链接（GitHub Pages，强烈建议）

本项目是纯静态网页，开启 Pages 后老师点链接就能直接玩，最能体现「最终 AI 项目演示（Demo）」：

1. 仓库页 → **Settings** → 左侧 **Pages**；
2. **Source** 选 `Deploy from a branch`；
3. **Branch** 选 `main`，目录选 `/ (root)` → **Save**；
4. 等 1～2 分钟，刷新页面，顶部会出现：

```
https://<你的用户名>.github.io/mard221-bead-pattern/
```

5. 打开这个地址，上传 `data/test_images/` 里的测试图或点「加载示例图」，生成一张图纸验证 Demo 可用。

> 若网页用到 `data/palette221.js`，请确保 `data/` 文件夹已随仓库上传；开启 Pages 后不需要任何后端，图片全部在浏览器本地处理。

---

## 五、把链接写进项目报告（关键一步）

`docs/REPORT.md` 顶部目前是这样两行占位：

```markdown
> **GitHub 仓库链接（报告 + 完整代码 + Demo）：** `[待填写：https://github.com/<你的用户名>/mard221-bead-pattern]`
>
> **在线 Demo（GitHub Pages，开启后填写）：** `[待填写：https://<你的用户名>.github.io/mard221-bead-pattern/]`
```

两种改法，任选其一：

**改法 1（不用本地文件，推荐）**：在 GitHub 仓库里打开 `docs/REPORT.md` → 点右上角铅笔 **Edit this file** → 把 `<你的用户名>` 换成你的 GitHub 用户名、删掉「待填写」字样和方括号 → 底部 **Commit changes**。

**改法 2（本地改）**：用记事本/VS Code 改好 `docs/REPORT.md`，再按方式 A 重新上传这个文件覆盖，或在方式 B 下执行：

```bash
git add docs/REPORT.md
git commit -m "Add GitHub repository link to report"
git push
```

改完后报告顶部应类似：

```markdown
> **GitHub 仓库链接（报告 + 完整代码 + Demo）：** https://github.com/zhangsan/mard221-bead-pattern
>
> **在线 Demo（GitHub Pages）：** https://zhangsan.github.io/mard221-bead-pattern/
```

若没有开启 Pages，直接删掉第二行即可，仓库链接本身已满足老师要求。

---

## 六、发给学委什么

按老师要求：**只发报告文件，代码不用发，链接写在报告里**。

- 附件：`docs/REPORT.md` 一个文件（若学委要求 PDF，可先用 Word / 浏览器打印另存 PDF，内容不变，注意 GitHub 链接仍在首页）
- 邮件主题建议：`深度学习课程项目报告 - 图片转 MARD 221 拼豆图纸系统 - 姓名 学号`
- 正文模板：

```
老师/学委您好：

附件为本次课程的项目报告。按课程要求，项目报告、完整代码与最终 AI 项目演示（Demo）
均已上传至本人 GitHub 仓库，仓库链接已写在报告首页，代码不另行发送。

GitHub 仓库链接：https://github.com/<你的用户名>/mard221-bead-pattern
在线 Demo（GitHub Pages）：https://<你的用户名>.github.io/mard221-bead-pattern/

报告内含数据集、网络结构、损失函数、实验数值与对比图。请查收，谢谢！
姓名 / 学号 / 联系方式
```

---

## 七、提交前最后检查清单

- [ ] GitHub 仓库为 Public，`mard221-bead-pattern` 下能看到 `index.html`、`docs/REPORT.md`、`dl/`、`data/`
- [ ] 仓库里**没有** `.venv/` 文件夹
- [ ] `dl/checkpoint.pt`（7.4 MB）在仓库里，Demo 可复现推理
- [ ] `docs/REPORT.md` 顶部两行占位已换成真实链接，无「待填写」字样
- [ ] 报告里引用的 3 张对比图、`metrics*.json`、`train_log.txt` 等文件都能在仓库中对应找到
- [ ] GitHub Pages 打开后能正常上传图片并生成图纸（若已开启）
- [ ] 发给学委的只有 `docs/REPORT.md`，没有把整个项目压缩包发出去

---

## 八、常见问题

**Q：checkpoint 有 7.4 MB，会不会太大？**
不会。GitHub 单文件上限 100 MB，仓库建议 1 GB 以内，7.4 MB 完全没问题。保留它才能让老师 clone 后直接跑推理，体现「真实训练过的模型」。

**Q：`.venv` 里装了 PyTorch，要不要一起传？**
不要。虚拟环境有几百 MB 且与机器绑定，别人用 `pip install -r dl/requirements.txt` 自己装即可，README 和报告里都写了复现命令。

**Q：网页 Demo 需要服务器吗？**
不需要。直接双击 `index.html` 就能用；也可以 `python -m http.server 8000` 本地起服务；开启 GitHub Pages 后就是在线 Demo。

**Q：图片会上传到服务器吗？**
不会。图纸生成全部在浏览器本地 Canvas 完成，不联网、不上传，报告与 README 中均已说明。

**Q：报告里那些实验数字是真实的吗？**
是。由 `dl/train.py` 训练（40 张合成图、20 轮、最终 loss 0.01055）和 `dl/evaluate.py` 评估得出，日志在 `dl/train_log.txt`，机器可读数值在 `data/eval/metrics.json` 与 `metrics_real.json`，对比图在 `data/eval/`，可用报告第 8 节的命令完整复现。

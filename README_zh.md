# cs-paper-skills

[English](README.md) | [简体中文](README_zh.md)

一套干净、好记、开箱即用的计算机科学（CS）论文全流程 **Agent Skills**：**调研、写作、矢量绘图、自我审查、模拟审稿、回复审稿** 六件套，外加确定性 Python 校验脚本、Adobe Illustrator MCP 复刻绘图套件与对抗审稿子代理。

遵循通用 `skills/<name>/SKILL.md` 规范，可直接接入 Antigravity、Claude Code、Codex CLI、Cursor 等任意本地 Agent Harness。

## 6 个核心 Skills（怎么记、怎么用）

| 阶段 | 技能名 | 做什么 | 直接发给 Agent 的一句话 |
| :--- | :--- | :--- | :--- |
| **1. 调研** | `paper-survey` | Related Work 维度对比矩阵、基线定位 | 「用 `paper-survey` 帮我整理这批论文的对比矩阵和研究缺口」 |
| **2. 写作** | `paper-write` | 证据锁段落起草、顶会/顶刊规范与统计检验 | 「用 `paper-write` 按 IEEE 规范规划并起草 Method 节」 |
| **3. 绘图** | `paper-figure` | 参考图 1:1 纯矢量复刻、同骨架内容重构与顶刊数据图（**需配合 Adobe Illustrator + MCP**） | 「用 `paper-figure` 先 1:1 复现 `ref.pdf` 的 Fig. 1，确认后按同样风格替换成我们的方法图」 |
| **4. 自我审查** | `paper-check` | 一键 `check_all.py`（去 AI 味、数字一致、引文、审图） | 「用 `paper-check` 对 `main.tex` 和 `references.bib` 跑一遍自检」 |
| **5. 审稿** | `paper-review` | 隔离多席对抗审稿（`redteam-critic` + `formal-scholastic`）与二轮复审 | 「用 `paper-review` 对当前稿件做严格模拟审稿」 |
| **6. 回复审稿** | `paper-rebuttal` | 四步逐条回复（肯定→机理→证据→锚点）与难症处理 | 「用 `paper-rebuttal` 针对审稿人 1–3 的意见起草逐条回复」 |

## 安装方式

### 方式一：通用 Skills CLI（推荐）

```bash
# 全局安装全部 6 个技能
npx skills add Kylinxin/cs-paper-skills -g

# 查看列表或仅单装某一个技能（如仅装 paper-figure）
npx skills add Kylinxin/cs-paper-skills --list
npx skills add Kylinxin/cs-paper-skills --skill paper-figure -g
```

### 方式二：脚本安装（无需 Node.js）

```bash
git clone https://github.com/Kylinxin/cs-paper-skills.git
cd cs-paper-skills

./install.sh --target agy --with-agents      # Antigravity (~/.gemini/config/skills + agents)
./install.sh --target claude --with-agents   # Claude Code (~/.claude/skills + agents)
./install.sh --target codex                  # Codex CLI (~/.codex/skills)
./install.sh --target cursor                 # Cursor (./.cursor/skills)
./install.sh --target agents                 # 共享 ~/.agents/skills
```

可选：将 `rules/PAPER_ROUTER.md` 追加到你的 `AGENTS.md` / `CLAUDE.md`，Agent 会按阶段自动路由调用。

---

## 学术矢量绘图与 1:1 复刻重构（`paper-figure`）

传统让 AI 直接画论文架构图往往出现文字乱码、坐标重叠或过度堆砌。`paper-figure` 采用 **「两阶段解耦 + 6 步矢量工程闭环」**：

1. **阶段一（参考图 1:1 纯矢量复刻）**：逆向网格取样与 HEX 吸色（`ref_probe.py`）$\to$ LaTeX 公式批量转纯路径 SVG（`tex_math_batch.py`）$\to$ Python 生成严格对齐的 **5 层独立 SVG**（`01_bg` 背景、`02_containers` 框体、`03_connectors` 显式多边形箭头、`04_components` 图标子图、`05_text_math` 可编辑活文本）$\to$ L1 确定性碰撞/字体硬检（`svg_lint.py`，`0 error` 放行）$\to$ **Adobe Illustrator MCP** 串行分层装入、字体预检并导出 `.ai` + `.pdf` + 300 DPI `.png` $\to$ L2 并排与 50% 叠影差分精修（`visual_diff.py` + 多模态目视验收）。
2. **阶段二（同骨架 1:1 内容重构）**：直接复用阶段一验收通过的 Python 生成器骨架，锁定留白与文本密度预算，将模块、公式、拓扑 1:1 替换成自己论文的内容，再走 L1 门禁 + Illustrator 导出 + LaTeX 编译后实拍页面验收。

### 效果展示

**阶段一：公开顶会论文图 1:1 纯矢量复现对比**（原图 *UniDetect* Fig. 1 vs. Illustrator 2025 矢量复现）：

<img src="assets/demo_replication_compare.png" alt="阶段一：1:1 纯矢量复刻对比" width="760" />

**阶段二：同骨架内容重构效果**（由附带的通用示例脚本 [`skills/paper-figure/examples/build_demo_architecture.py`](skills/paper-figure/examples/build_demo_architecture.py) 直接生成并经 Illustrator 导出，可直接复现）：

<img src="assets/demo_refactor_pipeline.png" alt="阶段二：同骨架内容重构示例图" width="760" />

### 使用 `paper-figure` 需要安装哪些工具？

> **核心说明**：路线 A（架构图/概念图 1:1 复刻与重构）**必须依赖本机 Adobe Illustrator 桌面版 + `illustrator-mcp-server`**（详细四端配置与无 Illustrator 降级方案见 [`skills/paper-figure/references/SETUP.md`](skills/paper-figure/references/SETUP.md)）。

| 工具 / 依赖 | 级别 | 安装与配置方式 |
| :--- | :--- | :--- |
| **Adobe Illustrator 桌面版**（2024/2025，macOS / Windows） | **必需**（路线 A） | 安装桌面版 Adobe Illustrator，并在运行前启动 |
| **Node.js `>= 20`** + **`illustrator-mcp-server`** | **必需**（路线 A） | 在 Agent MCP 中配置 `npx -y illustrator-mcp-server`（开源地址：[ie3jp/illustrator-mcp-server](https://github.com/ie3jp/illustrator-mcp-server)） |
| **Python `>= 3.9`** + `pillow`、`numpy` | **必需**（路线 A & B） | `pip install pillow numpy` |
| `matplotlib` | **必需**（路线 B 数据图） | `pip install matplotlib`（配套 `mpl_pub_style.py` 期刊尺寸与色盲安全配色） |
| `playwright-core` + Chromium | 可选（推荐，L1 像素级碰撞检测） | `npm i -g playwright-core && npx playwright-core install chromium-headless-shell`（未安装时 `svg_lint.py` 自动降级为纯 Python `--static-only` 静态检查） |
| 本地 `TeX Live`（`latex + dvisvgm`）或 **Docker** `texlive/texlive` | 可选（复杂 LaTeX 公式转矢量路径） | `brew install --cask mactex-no-gui` 或 `docker pull texlive/texlive:latest` |
| `poppler`（`pdftoppm` / `pdfinfo`） | 可选（推荐，PDF 裁图与成品页实拍） | macOS：`brew install poppler`；Ubuntu：`sudo apt install poppler-utils` |

**MCP 配置示例**（Antigravity `~/.gemini/config/mcp_config.json` / Cursor `.cursor/mcp.json`；Claude Code / Codex 见 `SETUP.md`）：

```json
{
  "mcpServers": {
    "illustrator": {
      "command": "npx",
      "args": ["-y", "illustrator-mcp-server"]
    }
  }
}
```

**一键环境体检与最小示例验证**：

```bash
python3 skills/paper-figure/scripts/doctor_figure_env.py
python3 skills/paper-figure/examples/build_demo_architecture.py --out-dir /tmp/pf_demo
python3 skills/paper-figure/scripts/svg_lint.py --svg /tmp/pf_demo/demo_architecture_combined.svg
```

---

## 一键自我审查命令（`paper-check`）

全部脚本基于 Python 3 标准库（仅 `check_figures_vlm.py` 导出 PNG 预览可选依赖 `PyMuPDF` 或 `pdftoppm`）：

```bash
# 一条命令跑完 4 项检查：去 AI 味、正文/表格数字一致、多源在线引文、图表几何与预览
python3 -B skills/paper-check/scripts/check_all.py main.tex \
  --bib references.bib --results-dir ./results --strict --online --render-preview /tmp/figs
```

## 运行测试

```bash
python3 -m unittest discover -s tests -v
```

## 开源协议

基于 [MIT](LICENSE) 开源，致谢见 [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md)。

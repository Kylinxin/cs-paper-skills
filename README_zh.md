# cs-paper-skills

[English](README.md) | [简体中文](README_zh.md)

一套干净、好记、开箱即用的计算机科学（CS）论文全流程 **Agent Skills**：**调研、写作、自我审查、模拟审稿、回复审稿** 五件套，外加确定性 Python 校验脚本与对抗审稿子代理。

遵循通用 `skills/<name>/SKILL.md` 规范，可直接接入 Antigravity、Claude Code、Codex CLI、Cursor 等任意本地 Agent Harness。

## 5 个核心 Skills（怎么记、怎么用）

| 阶段 | 技能名 | 做什么 | 直接发给 Agent 的一句话 |
| :--- | :--- | :--- | :--- |
| **1. 调研** | `paper-survey` | Related Work 维度对比矩阵、基线定位 | 「用 `paper-survey` 帮我整理这批论文的对比矩阵和研究缺口」 |
| **2. 写作** | `paper-write` | 证据锁段落起草、期刊规范、矢量绘图与统计 | 「用 `paper-write` 按 IEEE 规范规划并起草 Method 节」 |
| **3. 自我审查** | `paper-check` | 一键 `check_all.py`（去 AI 味、数字一致、引文、审图） | 「用 `paper-check` 对 `main.tex` 和 `references.bib` 跑一遍自检」 |
| **4. 审稿** | `paper-review` | 隔离多席对抗审稿（`redteam-critic` + `formal-scholastic`）与二轮复审 | 「用 `paper-review` 对当前稿件做严格模拟审稿」 |
| **5. 回复审稿** | `paper-rebuttal` | 四步逐条回复（肯定→机理→证据→锚点）与难症处理 | 「用 `paper-rebuttal` 针对审稿人 1–3 的意见起草逐条回复」 |

## 安装方式

### 方式一：通用 Skills CLI（推荐）

```bash
# 全局安装全部 5 个技能
npx skills add Kylinxin/cs-paper-skills -g

# 查看列表或按需单装
npx skills add Kylinxin/cs-paper-skills --list
npx skills add Kylinxin/cs-paper-skills --skill paper-check -g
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

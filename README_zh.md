# cs-paper-skills

[English](README.md) | [简体中文](README_zh.md)

一套干净、轻量的计算机科学（CS）论文全流程 **Agent Skills**、确定性 Python 校验脚本与对抗审稿子代理配置，覆盖调研定位、证据锁起草、LaTeX 硬门禁、图表视觉自检、隔离对抗审稿与审稿回复。

严格遵循通用 `skills/<name>/SKILL.md` 目录规范，可直接接入 Antigravity、Claude Code、Codex CLI、Cursor 等本地 Agent Harness。

## 安装方式

### 方式一：通用 Skills CLI（推荐）

```bash
# 全局安装全部 6 个技能
npx skills add Kylinxin/cs-paper-skills -g

# 查看技能列表或按需安装单个技能
npx skills add Kylinxin/cs-paper-skills --list
npx skills add Kylinxin/cs-paper-skills --skill cs-latex-gate -g
```

### 方式二：脚本安装 / 直接拷贝（无需 Node.js）

```bash
git clone https://github.com/Kylinxin/cs-paper-skills.git
cd cs-paper-skills

./install.sh --target agy --with-agents      # Antigravity (~/.gemini/config/skills + agents)
./install.sh --target claude --with-agents   # Claude Code (~/.claude/skills + agents)
./install.sh --target codex                  # Codex CLI (~/.codex/skills)
./install.sh --target cursor                 # Cursor (./.cursor/skills)
./install.sh --target agents                 # 共享 ~/.agents/skills
```

可选：将 `rules/PAPER_ROUTER.md` 追加进本地 Harness 的 `AGENTS.md` / `CLAUDE.md`，即可按论文阶段自动路由调用。

## 包含内容

| 阶段 | 技能名称 | 核心用途 |
| :--- | :--- | :--- |
| **1. 调研定位** | `cs-research-survey` | 构建 Related Work 技术维度对比矩阵，客观定位基线边界（防稻草人批判）。 |
| **2. 结构起草** | `cs-paper-architect` | 证据锁 4 元组段落规划，适配 IEEE / ACM / 安全 / ML 常见规范。 |
| **3. 图表统计** | `cs-figure-viz` | 目标栏宽矢量图规范 + 3 步 VLM 视觉自检 + 统计显著性报告约定。 |
| **4. 确定性门禁** | `cs-latex-gate` | 4 个独立校验脚本（`deai_check.py`、`check_numbers.py`、`bib_verify.py`、`check_figures_vlm.py`）。 |
| **5. 对抗自审** | `cs-adversarial-review` | 隔离多席模拟审稿（`agents/redteam-critic.md`、`agents/formal-scholastic.md`）与二轮复审。 |
| **6. 审稿回复** | `cs-rebuttal-craft` | 四步逐条回复（肯定 -> 机理 -> 证据 -> 锚点）与难缠意见处理策略。 |

## 确定性校验脚本

纯 Python 3 标准库实现（仅 `check_figures_vlm.py` 导出 PNG 预览可选依赖 `PyMuPDF` 或 `pdftoppm`）：

```bash
S=skills/cs-latex-gate/scripts
python3 -B $S/deai_check.py main.tex --strict                           # D1-D6 去 AI 味与破折号检查
python3 -B $S/check_numbers.py main.tex --results-dir ./results         # 正文 <-> 表格 <-> 日志数字与加粗最优校验
python3 -B $S/bib_verify.py references.bib --tex main.tex --online      # 本地 + DBLP / OpenAlex / CrossRef 核验
python3 -B $S/check_figures_vlm.py main.tex --venue ieee --render-preview /tmp/fig_preview
```

## 运行测试

```bash
python3 -m unittest discover -s tests -v
```

## 开源协议

基于 [MIT](LICENSE) 协议发布。灵感致谢见 [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md)。

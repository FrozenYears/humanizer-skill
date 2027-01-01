# humanizer-skill

一个去 AI 味的 Agent Skill 和通用提示词。主要用来改中文技术文档（README、技术方案、申报书、ADR），写英文时按需切换到上游 [`blader/humanizer`](https://github.com/blader/humanizer) 的 26 条英文规则。

[改写对比](#改写对比) · [快速安装与使用](#快速安装与使用) · [7 条核心规则](#7-条核心规则) · [本地检查脚本](#本地检查脚本) · [仓库结构](#仓库结构) · [致谢与许可](#致谢与许可)

> [!TIP]
> `SKILL.md` 只有约 65 行（常驻 `description` 约 220 字符），平时只占很小一点上下文；词表、排版规范、英文规则和示例都放在子目录里，用到时才读。

## 改写对比

**Before**
<!-- humanizer-ignore -->
> 本轮已对冻结基线完成收口，全部 7 路门禁全绿，审计台账已对齐统一口径。查询按 `available_at <= as_of` 过滤，零外发解释助手支持本地模板与外部 API，已通过 SHA-256 校验（TODO：补压测图）。

**After**
> 当前版本已完成收尾，7 项自动检查（CI）全部通过，审计记录已按统一标准对齐。查询按数据公布时间过滤，回放历史日期不会混入后续信息；解释助手默认使用本地模板，也支持按需接入外部 API。

更多示例（README 三版演进、技术选型、申报书简介、ADR）见 [`examples/`](examples/README.md)。

## 快速安装与使用

### 1. 安装到 Agent 工具

支持 Claude Code、Codex、Gemini、Antigravity、OpenCode 等工具：

```bash
# macOS / Linux / WSL
git clone https://github.com/FrozenYears/humanizer-skill.git ~/.agents/skills/humanizer

# Claude Code 默认目录（如与上面分开维护）
git clone https://github.com/FrozenYears/humanizer-skill.git ~/.claude/skills/humanizer
```

```powershell
# Windows (PowerShell)
git clone https://github.com/FrozenYears/humanizer-skill.git "$HOME\.agents\skills\humanizer"
```

- **Claude Code 插件**：
  ```text
  /plugin marketplace add FrozenYears/humanizer-skill
  /plugin install humanizer@humanizer-skill
  ```
- **免 Git 安装**：去 [Releases 页面](https://github.com/FrozenYears/humanizer-skill/releases) 下载最新 `humanizer-skill-v*.zip`，解压后将 `humanizer/` 目录放到 `~/.agents/skills/` 或 `~/.claude/skills/` 即可。

<details>
<summary>后续更新命令</summary>

```bash
# macOS / Linux / WSL
git -C ~/.agents/skills/humanizer pull

# Windows (PowerShell)
git -C "$HOME\.agents\skills\humanizer" pull
```

</details>

### 2. 日常使用

- **直接改稿**：输入 `/humanizer` 并附上原文或文件路径。
- **只审不改**：加上一句“只审不改”，只会按位置列出问题和修改建议，不改原文件。
- **网页端或其他模型**：打开 [`references/universal-prompt.md`](references/universal-prompt.md)，复制版本 A（长文深改）或版本 B（日常精简）使用即可。

## 7 条核心规则

| # | 规则 | 解决什么问题 |
|---|---|---|
| 1 | **去掉 AI 黑话，换正常工程词** | 把 `台账`、`门禁`、`冻结基线`、`收口`、`口径`、`动线`、`底座`、`零xx` 换成符合实际机制的表达；词表见 [`references/chinese-lexicon.md`](references/chinese-lexicon.md) |
| 2 | **别装“说人话”，避开标语腔和讲解腔** | 避开 `大白话`、`不掺水分`、`一眼懂`、`包里有什么`、`……就行` 等腔调，保留背后功能，该用“即可”收尾就自然用“即可” |
| 3 | **别预设读者看过代码，清掉内部痕迹** | 清掉未解释的函数/变量名、内部模型代号、裸文件名、哈希背书和内部待办备注 |
| 4 | **把逻辑写顺，别压成电报也别注水** | 简介/方案/README 先交代场景与定位，PR/变更记录等短文直接切入主题，保留因果衔接 |
| 5 | **靠权衡和事实说话，别硬夸** | 选型从性能、占用、冗余和成本出发；不复读评分表或自夸加分项；删掉未要求的冗余栏位；如实说明实验局限 |
| 6 | **拆掉模板句、长定语和多余装饰** | 去掉无必要的 `不是…而是…`、套话转场、长定语堆叠、强制排比、机械粗体标签、段尾升华和 emoji；英文走 [`references/english-prose-patterns.md`](references/english-prose-patterns.md) |
| 7 | **图表排版清楚，多模型审稿别被带偏** | 用代码或专业工具画图，保证字号清晰、单位一致、表格留白充足；子模型只审事实，主控定文风；细则见 [`references/visual-and-doc-layout.md`](references/visual-and-doc-layout.md) |

## 本地检查脚本

仓库自带 [`scripts/lint_zh.py`](scripts/lint_zh.py)（无第三方依赖），用来快速扫一遍文档里的黑话、模板句、内部泄漏和单位混用：

```bash
# 扫描文件或目录（支持 .md / .tex / .txt）
python scripts/lint_zh.py docs/ README.md

# 直接通过管道检查剪贴板
Get-Clipboard | python scripts/lint_zh.py -   # Windows PowerShell
pbpaste | python scripts/lint_zh.py -         # macOS

# 常用参数：--json / --strict（命中退出码 1）/ --ignore unit-mix
python scripts/lint_zh.py docs/ --strict --ignore unit-mix
```

> [!NOTE]
> 遇到合法词（如安防文档里的 `门禁`、论文里的 `实证`、校验说明里的 `SHA-256`）时，在行尾或上一行加上 `<!-- humanizer-ignore -->`（或 `<!-- humanizer-ignore: buzzword -->`；LaTeX 用 `% humanizer-ignore`）即可跳过。

<details>
<summary>维护命令（同步上游英文规则、校验与测试）</summary>

```bash
# 检查并同步上游 blader/humanizer 英文规则（支持 --ref <sha>）
python scripts/sync_upstream_english.py --check
python scripts/sync_upstream_english.py

# 校验仓库结构、版本号与链接，并运行单元测试
python scripts/validate.py
python -m unittest discover -s tests -v
```

</details>

## 仓库结构

```text
humanizer-skill/
├── SKILL.md                             # 核心规则与按需路由
├── examples/                            # 4 组改写前后示例（README、选型、简介、ADR）
├── references/
│   ├── chinese-lexicon.md               # 中文替换词表与句式参考
│   ├── visual-and-doc-layout.md         # 图表、表格、LaTeX/Word 排版与审稿隔离
│   ├── english-prose-patterns.md        # 上游 blader/humanizer 英文 26 条规则（MIT）
│   └── universal-prompt.md              # 独立可用的通用 Prompt（版本 A / B）
├── scripts/
│   ├── lint_zh.py                       # 中文文本检查脚本（支持 stdin 与行内豁免）
│   ├── sync_upstream_english.py         # 同步上游英文规则
│   └── validate.py                      # 仓库结构、版本号与链接校验
├── tests/test_lint_zh.py                # 预检脚本与文档回归测试
├── .github/workflows/validate.yml       # GitHub Actions 校验与测试
├── .claude-plugin/                      # Claude Code 插件元数据
├── .cursor-plugin/                      # Cursor 插件元数据
├── agents/openai.yaml                   # Agent 界面展示信息
├── CHANGELOG.md                         # 版本变更记录
├── LICENSE                              # MIT 许可证
└── THIRD_PARTY_NOTICES.md               # 上游 blader/humanizer 声明
```

## 致谢与许可

英文规则 [`references/english-prose-patterns.md`](references/english-prose-patterns.md) 及部分事实保护原则改编自 Siqi Chen 维护的 **[`blader/humanizer`](https://github.com/blader/humanizer)**（MIT 协议，同步快照见 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)）。其余内容采用 [MIT License](LICENSE)。

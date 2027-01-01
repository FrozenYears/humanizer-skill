# humanizer-skill

面向中文技术文档与英文散文的去 AI 味 Agent Skill 与通用提示词仓库。

主干规则沉淀自多轮真实技术方案、README、申报书和架构决策记录（ADR）的打磨实践，重点处理**中文 AI 黑话、刻意装“说人话”、预设读者看过代码、压缩导致逻辑断层、防御性套话和图表字小压字**这几类问题。写英文时并行切换到 [`blader/humanizer`](https://github.com/blader/humanizer) 的 26 条英文写作规则（快照版本见 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)），两边互不干扰。

**目录**：[改写效果](#改写效果) · [7 条核心准则](#7-条核心准则) · [安装与使用](#安装与使用) · [静态预检与维护](#静态预检与维护) · [仓库结构](#仓库结构) · [致谢与许可](#致谢与许可)

> [!TIP]
> **怎么选最省事**：用 Claude Code / Codex / Gemini / Antigravity / OpenCode 的话，直接把本仓库装进全局 `skills/` 目录；在网页端或其他模型里临时改稿，打开 [`references/universal-prompt.md`](references/universal-prompt.md) 复制提示词就能用。

## 改写效果

**Before（黑话堆砌 + 代码视角 + 内部备注）：**
<!-- humanizer-ignore -->
> 本轮已对冻结基线完成收口，全部 7 路门禁全绿。查询按 `available_at <= as_of` 过滤，并用 `sqlglot` 自动解析建表语句和消息流生成血缘图；零外发 AI 助手默认走本地模板，也支持管理员接入外部 API 或企业本地部署模型，配套脱敏、合规拦截与数值溯源，并通过 SHA-256 校验与审计台账对齐统一口径（注：若赛方要求 MinIO 可切换）。

**After（平实、清楚、给陌生读者看）：**
> 当前版本已完成收尾，7 项自动化持续集成（CI）检查全部通过。查询全程按数据公布时间过滤，回放任意历史日期都不会混入未来信息；系统同时自动解析建表语句和消息流生成上下游血缘图。AI 解释助手默认使用本地模板运行，也支持管理员按需接入外部大模型接口（API）或企业本地部署模型，并配套脱敏、合规拦截与数值溯源校验，记录与实际行为保持一致。

更多脱敏场景（README 三版演进、技术选型、申报书简介、ADR）见 [`examples/`](examples/README.md)。

## 7 条核心准则

> [!NOTE]
> [`SKILL.md`](SKILL.md) 采用轻量渐进披露设计：常驻 `description` 约 220 字符，正文精简在约 65 行，只放核心 7 条准则与路由指针；黑话词表、图表排版规范、英文 26 条规则和示例都按需读取，平时不占无关任务的上下文。

| # | 核心准则 | 解决的问题 |
|---|---|---|
| 1 | **用正常工程表达替代 AI 黑话** | 把 `台账`、`门禁`、`冻结基线`、`收口`、`口径`、`动线`、`底座`、`零xx` 换成符合实际机制的工程表达；细表见 [`references/chinese-lexicon.md`](references/chinese-lexicon.md) |
| 2 | **平实克制，远离装“说人话”的标语腔** | 避开 `大白话`、`不掺水分`、`一眼懂`、`不编数字` 等口号腔，删标语词时保留真实功能；区分企业与开发团队主语 |
| 3 | **不预设读者看过代码，清掉内部痕迹** | 清掉未解释的函数/变量名、内部模型代号、裸文件名、哈希背书和给作者看的提醒/待办 |
| 4 | **篇幅服从逻辑，不压缩成电报也不注水** | 长文档先交代业务背景与定位，短文直接切入主题；保留因果衔接，按使用顺序合理分类 |
| 5 | **靠工程权衡与事实体现专业度** | 选型从性能、占用、冗余、成本出发；不复读评分表或自夸加分项；删未要求的冗余栏位；如实说明实验局限 |
| 6 | **拆掉中文模板句与冗余装饰** | 去掉无必要的 `不是…而是…`、套话转场、强制三段排比、机械粗体标签、单句升华和满屏 emoji；英文独立走 [`references/english-prose-patterns.md`](references/english-prose-patterns.md) |
| 7 | **图表可读性、排版与多模型审稿隔离** | 图表用代码/专业工具绘制并按版面设计字号、核对单位/舍入/表格行距、保留官方 Word 配色；子模型只审事实，主控定文风；细则见 [`references/visual-and-doc-layout.md`](references/visual-and-doc-layout.md) |

## 安装与使用

### 方式一：Git 安装到全局 Skills 目录

```bash
# macOS / Linux / WSL（通用 ~/.agents/skills）
git clone https://github.com/FrozenYears/humanizer-skill.git ~/.agents/skills/humanizer

# Claude Code 默认目录（如与上面分开维护）
git clone https://github.com/FrozenYears/humanizer-skill.git ~/.claude/skills/humanizer

# 后续更新
git -C ~/.agents/skills/humanizer pull
```

```powershell
# Windows (PowerShell)
git clone https://github.com/FrozenYears/humanizer-skill.git "$HOME\.agents\skills\humanizer"

# 后续更新
git -C "$HOME\.agents\skills\humanizer" pull
```

### 方式二：下载 Release 压缩包（免 Git）

从本仓库的 [Releases 页面](https://github.com/FrozenYears/humanizer-skill/releases) 下载最新 `humanizer-skill-v*.zip`，解压后将里面的 `humanizer/` 文件夹放到 `~/.agents/skills/` 或 `~/.claude/skills/` 下即可。

### 方式三：Claude Code 插件

```text
/plugin marketplace add FrozenYears/humanizer-skill
/plugin install humanizer@humanizer-skill
```

也可以按仓库根目录的 `.claude-plugin/plugin.json` 直接本地加载。

### 方式四：通用 Prompt（网页端 / 任意模型）

打开 [`references/universal-prompt.md`](references/universal-prompt.md)，按需要复制：
- **版本 A（完整版）**：写或深度改写方案、README、报告、申报书时贴进去。
- **版本 B（精简版）**：放进 System Prompt / Custom Instructions 做日常约束。

### 日常怎么叫它

- **改稿**：输入 `/humanizer` 并附上原文或文件路径，或者直接说“用 humanizer 改一下这份文档”。
- **只审不改**：加上一句“只审不改”，它会按位置列出问题、原因和改法，不动你的原文件。

## 静态预检与维护

仓库自带零第三方依赖的中文静态预检脚本 [`scripts/lint_zh.py`](scripts/lint_zh.py)，支持文件、目录和标准输入（`-`）：

```bash
# 扫描文档或目录（支持 .md / .tex / .txt；跳过非文本文件并提示）
python scripts/lint_zh.py docs/ README.md

# 直接检查剪贴板文本（PowerShell / macOS）
Get-Clipboard | python scripts/lint_zh.py -
pbpaste | python scripts/lint_zh.py -

# 支持 --json、--strict（命中时退出码 1）和 --ignore（逗号分隔类别）
python scripts/lint_zh.py docs/ --strict --ignore unit-mix
```

> [!NOTE]
> 遇到安防文档里的真 `门禁`、论文里的 `实证` 或校验说明里的 `SHA-256` 时，可以在行尾或上一行加上 `<!-- humanizer-ignore -->`（或指定类别 `<!-- humanizer-ignore: buzzword -->`；LaTeX 用 `% humanizer-ignore`）跳过该处检查。

同步上游英文规则与本地校验：

```bash
# 检查并同步上游 blader/humanizer 英文规则（也支持 --ref <sha>）
python scripts/sync_upstream_english.py --check
python scripts/sync_upstream_english.py

# 校验仓库结构、版本号、链接与单元测试
python scripts/validate.py
python -m unittest discover -s tests -v
```

## 仓库结构

```text
humanizer-skill/
├── SKILL.md                             # 主技能文件（中文主轨 + 路由 + 事实保护）
├── examples/                            # 4 组脱敏前后对照示例（README、选型、简介、ADR）
├── references/
│   ├── chinese-lexicon.md               # 中文黑话替换表与结构模板参考（按需读取）
│   ├── visual-and-doc-layout.md         # 图表、表格、LaTeX/Word 排版与审稿隔离（按需读取）
│   ├── english-prose-patterns.md        # 上游 blader/humanizer 英文 26 条规则（MIT）
│   └── universal-prompt.md              # 可直接复制粘贴的完整版 / 精简版通用 Prompt
├── scripts/
│   ├── lint_zh.py                       # 零依赖中文文档静态预检工具（含 stdin 与行内豁免）
│   ├── sync_upstream_english.py         # 同步上游英文规则（支持 --check 与 --ref）
│   └── validate.py                      # 零依赖结构、版本号、链接与致谢校验
├── tests/
│   └── test_lint_zh.py                  # lint_zh.py、示例终稿与 README 回归测试
├── .github/workflows/validate.yml       # GitHub Actions 自动校验与单测
├── .claude-plugin/                      # Claude Code 插件元数据
├── .cursor-plugin/                      # Cursor 插件元数据
├── agents/openai.yaml                   # Agent 界面展示信息
├── CHANGELOG.md                         # 版本变更记录
├── LICENSE                              # MIT 许可证
└── THIRD_PARTY_NOTICES.md               # 上游 blader/humanizer 版权与 MIT 声明
```

## 致谢与许可

本项目英文散文规则 [`references/english-prose-patterns.md`](references/english-prose-patterns.md) 及部分“事实保护”原则改编自 Siqi Chen 维护的开源项目 **[`blader/humanizer`](https://github.com/blader/humanizer)**（MIT 协议，当前同步快照版本号与提交见 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)）。

中文技术文档主干、7 条中文核心准则、图表排版规范、通用 Prompt 以及校验与同步脚本采用 [MIT License](LICENSE)。

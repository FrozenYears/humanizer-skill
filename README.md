# humanizer-skill

面向中文技术写作与英文散文的去 AI 味 Skill 与通用提示词仓库。

主干规则沉淀自多轮真实竞赛技术方案、README、申报书、ADR 和多模型交叉审稿实践，重点解决**中文 AI 黑话、刻意装“说人话”、预设读者看过代码、压缩导致逻辑断层、防御性废话和图表字小压字**这几类问题；同时并行保留 [`blader/humanizer`](https://github.com/blader/humanizer) 上游的 26 条英文写作规则（当前快照见 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)），写英文时按需读取，两边互不干扰。

**目录**：[改写效果](#改写效果) · [7 类核心模式](#7-类核心模式) · [仓库结构](#仓库结构) · [安装与使用](#安装与使用) · [静态预检与同步上游](#静态预检与同步上游英文规则) · [致谢与许可](#致谢与许可)

## 改写效果

**Before（黑话堆砌 + 代码视角 + 内部备注）：**
<!-- humanizer-ignore -->
> 本轮已对冻结基线完成收口，全部 7 路门禁全绿。查询按 `available_at <= as_of` 过滤，并用 `sqlglot` 自动解析建表语句和消息流生成血缘图；零外发 AI 助手默认走本地模板，也支持管理员接入外部 API 或企业本地部署模型，配套脱敏、合规拦截与数值溯源，并通过 SHA-256 校验与审计台账对齐统一口径（注：若赛方要求 MinIO 可切换）。

**After（平实、清楚、给陌生读者看）：**
> 当前版本已完成收尾，7 项自动化持续集成（CI）检查全部通过。查询全程按数据公布时间过滤，回放任意历史日期都不会混入未来信息；系统同时自动解析建表语句和消息流生成上下游血缘图。AI 解释助手默认使用本地模板运行，也支持管理员按需接入外部大模型接口（API）或企业本地部署模型，并配套脱敏、合规拦截与数值溯源校验，记录与实际行为保持一致。

更多场景（README 三版演进、技术选型、申报书简介、ADR）见 [`examples/`](examples/README.md)。

## 7 类核心模式

主文件 [`SKILL.md`](SKILL.md) 采用轻量渐进披露设计：常驻 `description` 约 200 字符，正文精简至约 65 行，只放核心 7 条准则与路由指针；词表、排版规范、英文 26 条规则和示例全部按需加载，不干扰日常开发任务。

| # | Pattern | 解决的问题 |
|---|---|---|
| 1 | **用正常工程表达替代 AI 黑话** | 把 `台账`、`门禁`、`冻结基线`、`收口`、`口径`、`动线`、`底座`、`零xx` 换成符合实际机制的工程表达；细表见 [`references/chinese-lexicon.md`](references/chinese-lexicon.md) |
| 2 | **平实克制，远离装“说人话”的标语腔** | 避免滑向 `大白话`、`不掺水分`、`一眼懂`、`不编数字` 等口号腔；区分企业与开发团队主语 |
| 3 | **不预设读者看过代码，清掉内部痕迹** | 清掉未解释的函数/变量名、内部模型代号、裸文件名、哈希背书和给作者看的提醒/待办 |
| 4 | **篇幅服从逻辑，不压缩成电报也不注水** | 先交代产品/业务背景再展开技术细节，保留因果衔接，按使用顺序合理分类 |
| 5 | **靠工程权衡与事实体现专业度** | 选型从性能、占用、冗余、成本出发；不复读评分表或自夸加分项；删未要求的冗余栏位；如实说明实验局限 |
| 6 | **拆掉中文模板句与冗余装饰** | 去掉无必要的 `不是…而是…`、套话转场、强制三段排比、机械粗体标签、单句升华和满屏 emoji；英文独立走 [`references/english-prose-patterns.md`](references/english-prose-patterns.md) |
| 7 | **图表可读性、排版与多模型审稿隔离** | 图表用代码/专业工具绘制并按版面设计字号、核对单位/舍入/表格行距、保留官方 Word 配色；子模型只审事实，主控定文风；细则见 [`references/visual-and-doc-layout.md`](references/visual-and-doc-layout.md) |

## 仓库结构

```text
humanizer-skill/
├── SKILL.md                             # 主技能文件（中文技术写作主轨 + 路由 + 事实保护）
├── examples/                            # 4 组脱敏前后对照示例（README、选型、简介、ADR）
├── references/
│   ├── chinese-lexicon.md               # 中文黑话替换表与结构模板参考（按需读取）
│   ├── visual-and-doc-layout.md         # 图表、表格、LaTeX/Word 排版与多模型审稿规范（按需读取）
│   ├── english-prose-patterns.md        # 上游 blader/humanizer v5.0.2 英文 26 条规则（MIT）
│   └── universal-prompt.md              # 可直接复制粘贴的完整版 / 精简版通用 Prompt
├── scripts/
│   ├── lint_zh.py                       # 零依赖中文文档去 AI 味静态预检工具
│   ├── sync_upstream_english.py         # 同步上游英文规则（支持 --check 与 --ref）
│   └── validate.py                      # 零依赖结构、版本号、链接与致谢校验
├── tests/
│   └── test_lint_zh.py                  # lint_zh.py 与示例终稿回归测试
├── .github/workflows/validate.yml       # GitHub Actions 自动校验与单测
├── .claude-plugin/                      # Claude Code 插件元数据
├── .cursor-plugin/                      # Cursor 插件元数据
├── agents/openai.yaml                   # Agent 界面展示信息
├── CHANGELOG.md                         # 版本变更记录
├── LICENSE                              # MIT 许可证
└── THIRD_PARTY_NOTICES.md               # 上游 blader/humanizer 版权与 MIT 声明
```

## 安装与使用

### 通用 Prompt（任意网页端 / CLI 模型）

直接打开 [`references/universal-prompt.md`](references/universal-prompt.md)，按需要复制：
- **版本 A（完整版）**：撰写或深度重写方案、README、报告、申报书时贴进去。
- **版本 B（精简版）**：放进 System Prompt / Custom Instructions 做日常约束。

### 作为 Agent Skill 安装

适合 Claude Code、Codex、Gemini、Antigravity、OpenCode 等支持全局 `skills/` 目录的工具：

```bash
# macOS / Linux / WSL
git clone https://github.com/FrozenYears/humanizer-skill.git ~/.agents/skills/humanizer

# 后续更新
git -C ~/.agents/skills/humanizer pull
```

```powershell
# Windows (PowerShell)
git clone https://github.com/FrozenYears/humanizer-skill.git "$HOME\.agents\skills\humanizer"

# 后续更新
git -C "$HOME\.agents\skills\humanizer" pull
```

- **Claude Code 插件**：按 `.claude-plugin/plugin.json` 直接加载本仓库根目录即可。

调用方式：直接输入 `/humanizer` 并附上原文或文件路径；想先查问题不想改原文件时，加一句“只审不改”即可。

## 静态预检与同步上游英文规则

```bash
# 扫描中文纯文本文档（支持 .md / .tex / .txt；跳过非文本文件并提示）
python scripts/lint_zh.py docs/ README.md

# 支持 --json、--strict（命中时退出码 1）和 --ignore（逗号分隔类别）
# 合法术语（如安防文档中的“门禁”或校验说明中的“SHA-256”）可在行尾或上一行加：
# <!-- humanizer-ignore --> 或 <!-- humanizer-ignore: buzzword -->（.tex 用 % humanizer-ignore）
python scripts/lint_zh.py docs/ --strict --ignore unit-mix

# 检查上游 blader/humanizer 是否有新版本
python scripts/sync_upstream_english.py --check

# 拉取上游最新 main（或指定 --ref <sha>）覆盖 references/english-prose-patterns.md
python scripts/sync_upstream_english.py

# 校验仓库结构、版本号、模式编号与本地链接，并跑单测
python scripts/validate.py
python -m unittest discover -s tests -v
```

## 致谢与许可

本项目英文散文规则 [`references/english-prose-patterns.md`](references/english-prose-patterns.md) 及部分“事实保护”原则改编自 Siqi Chen 维护的开源项目 **[`blader/humanizer`](https://github.com/blader/humanizer)**（MIT 协议，当前同步快照版本号与提交见 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)）。

中文技术文档主干、7 类中文模式、图表排版规范、通用 Prompt 以及校验与同步脚本采用 [MIT License](LICENSE)。

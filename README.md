# humanizer-skill

一个去 AI 味的 Agent Skill 与通用提示词，用于撰写和润色中文技术文档（README、技术方案、申报书、ADR）；写英文时则按需切换到上游 [`blader/humanizer`](https://github.com/blader/humanizer) 的 26 条英文规则。

[改写示例](#改写示例) · [安装与使用](#安装与使用) · [7 条核心规则](#7-条核心规则) · [目录结构](#目录结构) · [致谢与许可](#致谢与许可)

> [!NOTE]
> `SKILL.md` 保持精简（正文约 60 行，常驻 `description` 约 220 字符），详细替换词表、图表排版规范、英文规则与对照示例放在子目录中按需读取，减少对日常开发上下文的占用。

## 改写示例

**Before**
> 本轮已对冻结基线完成收口，全部 7 路门禁全绿，审计台账已对齐统一口径。查询按 `available_at <= as_of` 过滤，零外发解释助手支持本地模板与外部 API，已通过 SHA-256 校验（TODO：补压测图）。

**After**
> 当前版本已完成收尾，7 项自动检查（CI）全部通过，审计记录已按统一标准对齐。查询按数据公布时间过滤，回放历史日期不会混入后续信息；解释助手默认使用本地模板，也支持按需接入外部 API。

更多示例（README 三版演进、技术选型、申报书简介、ADR）见 [`examples/`](examples/README.md)。

## 安装与使用

### 安装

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

<details>
<summary>后续更新命令</summary>

```bash
# macOS / Linux / WSL
git -C ~/.agents/skills/humanizer pull

# Windows (PowerShell)
git -C "$HOME\.agents\skills\humanizer" pull
```

</details>

### 使用

- **直接改写**：输入 `/humanizer` 并附上原文或文件路径即可。
- **仅作审查**：说明“仅审查，不修改原文件”，则会按位置列出问题与修改建议。
- **网页端或其他模型**：复制 [`references/universal-prompt.md`](references/universal-prompt.md) 中的版本 A（长文重写）或版本 B（日常精简）使用即可。

## 7 条核心规则

| # | 规则 | 解决的问题 |
|---|---|---|
| 1 | **替换 AI 黑话与生造词** | 将生僻空泛的 AI 黑话替换为符合实际机制的工程表达；反例与替换表见 [`references/chinese-lexicon.md`](references/chinese-lexicon.md#常见-ai-黑话与生造词) |
| 2 | **避免刻意口语化与标语腔** | 避开标语腔与装熟口语，使用“避免”“不要”“即可”“则”等自然书面表达；反例见 [`references/chinese-lexicon.md`](references/chinese-lexicon.md#标语腔与刻意口语化表达) |
| 3 | **不预设读者看过代码，清理内部痕迹** | 清理未解释的函数/变量名、内部模型代号、裸文件名、哈希背书和内部待办备注 |
| 4 | **保持逻辑连贯，避免过度压缩或冗余** | 简介/方案/README 先交代场景与定位，PR/变更记录等短文则直接切入主题，保留因果衔接 |
| 5 | **用工程权衡与实测事实说明价值** | 选型从性能、占用、冗余和维护成本出发；不复读评分表或自夸加分项；删除未要求的冗余栏位；如实说明实验局限 |
| 6 | **去除模板句式、长定语与多余装饰** | 去除无必要的转折模板句、套话转场、长定语堆叠、强行排比、机械粗体标签、段尾升华和 emoji；反例见 [`references/chinese-lexicon.md`](references/chinese-lexicon.md#模板句式与多余修饰)，英文则改读 [`references/english-prose-patterns.md`](references/english-prose-patterns.md) |
| 7 | **图表排版清晰，多模型审稿保持文风独立** | 用代码或专业工具绘图，确保字号清晰、单位一致、表格留白充足；汇总多模型审稿意见时仅采纳已核实的事实纠错；细则见 [`references/visual-and-doc-layout.md`](references/visual-and-doc-layout.md) |

## 目录结构

```text
humanizer-skill/
├── SKILL.md                             # 核心规则与按需路由
├── examples/                            # 4 组改写前后示例（README、选型、简介、ADR）
├── references/
│   ├── chinese-lexicon.md               # 中文反例清单与替换参考
│   ├── visual-and-doc-layout.md         # 图表、表格、LaTeX/Word 排版与审稿隔离
│   ├── english-prose-patterns.md        # 上游 blader/humanizer 英文 26 条规则（MIT）
│   └── universal-prompt.md              # 独立可用的通用 Prompt（版本 A / B）
├── scripts/
│   ├── sync_upstream_english.py         # 同步上游英文规则
│   └── validate.py                      # 仓库结构、版本号与链接校验
├── .github/workflows/validate.yml       # GitHub Actions 校验
├── .claude-plugin/                      # Claude Code 插件元数据
├── .cursor-plugin/                      # Cursor 插件元数据
├── agents/openai.yaml                   # Agent 界面展示信息
├── CHANGELOG.md                         # 版本变更记录
├── LICENSE                              # MIT 许可证
└── THIRD_PARTY_NOTICES.md               # 上游 blader/humanizer 声明
```

<details>
<summary>维护命令（同步上游英文规则与仓库校验）</summary>

```bash
# 检查并同步上游 blader/humanizer 英文规则（支持 --ref <sha>）
python scripts/sync_upstream_english.py --check
python scripts/sync_upstream_english.py

# 校验仓库结构、版本号、规则标题与本地链接
python scripts/validate.py
```

</details>

## 致谢与许可

英文规则 [`references/english-prose-patterns.md`](references/english-prose-patterns.md) 及部分事实保护原则改编自 Siqi Chen 维护的 **[`blader/humanizer`](https://github.com/blader/humanizer)**（MIT 协议，同步快照见 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)）。其余内容采用 [MIT License](LICENSE)。

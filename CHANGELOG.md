# Changelog

## 1.4.1

- Decoupled negative-example word lists from `SKILL.md` and `README.md` into `references/chinese-lexicon.md` with direct section anchor links, reducing repeated anti-example exposure in the main skill file.

## 1.4.0

- Removed `scripts/lint_zh.py`, `tests/test_lint_zh.py`, and the `<!-- humanizer-ignore -->` syntax to keep the repository lightweight and focused on the Skill and reference guides.
- Withdrew the premature `v1.3.1` tag and GitHub Release.
- Rewrote `SKILL.md`, `README.md`, `references/`, and `examples/` in calm, standard written Chinese, removing both bureaucratic AI jargon and overly colloquial filler words (`别`, `翻车`, `扫雷`, `大实话`, `注水`, `带偏`, `压成电报`).

## 1.3.3

- Rewrote `README.md` with a simpler developer opening, moved installation instructions above the rule table, shortened the before/after showcase, and collapsed update/maintenance commands.
- Refined the 7 pattern headings in `SKILL.md` (and mirrored them in `README.md`) to read more directly.
- Clarified in `SKILL.md` and `references/chinese-lexicon.md` not to over-correct casual particles into abrupt endings (natural `……即可` is preferred over clipped fragments).

## 1.3.2

- Added explicit guidance against performative casual tutorial tone (`包里有什么`, `怎么选最省事`, `……就行`, `……就能用`) and stacked multi-adjective noun phrases (`零依赖中文静态预检工具`, `轻量渐进披露主轨`) across `SKILL.md`, `references/chinese-lexicon.md`, and `references/universal-prompt.md`.
- Cleaned remaining instances of those phrasings in `README.md` and `examples/README.md`.

## 1.3.1

- Scoped the context-first opening rule in `SKILL.md` so short documents (PR descriptions, changelogs) dive straight into the point instead of forcing a product-positioning intro.
- Added stdin (`-`) support to `scripts/lint_zh.py` with tests so clipboard or piped snippets can be checked directly without temp files.
- Upgraded `README.md` with clear callouts, Claude Code plugin and Release zip install methods, clipboard lint examples, and removed the remaining hardcoded upstream version from the directory tree.

## 1.3.0

- Fixed `SKILL.md` lint command path from relative `scripts/lint_zh.py` to `<本技能目录>/scripts/lint_zh.py` so it works from any user repository.
- Added an explicit review-only output mode (`仅审查不改稿`) in `SKILL.md` so review requests list findings without overwriting source files.
- Added bilingual Chinese trigger wording to `SKILL.md` and plugin manifest descriptions, and removed duplicated upstream snapshot version/SHA from `SKILL.md` and `README.md` (kept in `THIRD_PARTY_NOTICES.md` and `references/english-prose-patterns.md`).
- Added inline opt-out comments (`<!-- humanizer-ignore -->`, `<!-- humanizer-ignore: cat -->`, `% humanizer-ignore`, `# humanizer-ignore`) to `scripts/lint_zh.py` with tests, including a regression test ensuring `README.md` passes strict linting with zero findings.
- Aligned `README.md` `Before`/`After` facts strictly, added copy-pasteable install/update commands for macOS/Linux/WSL and Windows PowerShell, and documented inline ignore usage.
- Relaxed tight `260`-char / `4000`-char checks in `scripts/validate.py` from hard errors to non-blocking `[warn]` reminders (keeping upstream's loose `5500`-word cap).

## 1.2.0

- Slimmed always-loaded `SKILL.md` frontmatter `description` from 573 chars to 193 chars and reduced `SKILL.md` body from 180 lines / 8,316 chars to 62 lines / 2,715 chars via progressive disclosure (cutting default on-trigger context by 67.4%).
- Moved detailed buzzword/fake-casual replacement tables into `references/chinese-lexicon.md` and diagram/table/LaTeX/Word/multi-agent-audit guidelines into `references/visual-and-doc-layout.md` (loaded only when relevant).
- Addressed cross-audit findings across `SKILL.md`, `references/universal-prompt.md`, and `examples/`: removed fact drift and invented benchmarks in examples, kept exact test counts/MCP counts/evaluation windows consistent, aligned `不是…而是…` as conditional (when correcting a genuine misconception), added explicit conclusion-strength preservation and English-track isolation, removed internal model codenames and unrequested form fields, and fixed inline-code leakage wording in file mode.
- Fixed `scripts/lint_zh.py` bugs: allowed Chinese comma inside `不是…而是…` / `不仅…更是…` / `不只是…更是…`, added missing rules (`底座`, `(?:交互)?动线`, `纵向`, `不掺`, `评分表重视`, `评分标准把`, `此处待确认`, full-width `TODO：`/`FIXME：`, 40–64 char lowercase hex hashes), replaced naive fence regex with CommonMark-aware blockquote/fence-length masking, handled unsupported non-text files (e.g. `.docx`) cleanly without crashing or misreporting clean scans, and removed `口径` from the `unit-mix` suggestion string.
- Added context-budget guardrails (`description <= 260 chars`, `SKILL.md <= 4000 chars`) and link checks for the new references in `scripts/validate.py`, and expanded `tests/test_lint_zh.py` with regression tests and a suggestion dogfood test.

## 1.1.0

- Added `examples/` with 4 de-identified before/after showcases (`01-readme-features.md`, `02-tech-proposal-section.md`, `03-application-summary.md`, `04-adr-decision.md`) and `examples/README.md`.
- Added zero-dependency `scripts/lint_zh.py` to scan Chinese `.md`/`.tex`/`.txt` documents across 6 categories (`buzzword`, `fake-casual`, `ai-template`, `code-leak`, `rubric-parrot`, `unit-mix`) while skipping frontmatter, fenced code blocks, and inline code spans.
- Added `tests/test_lint_zh.py` covering all lint categories, exemptions, CLI flags, and ensuring all `After` sections in `examples/01..04*.md` report zero findings.
- Added `.github/workflows/validate.yml` to run `scripts/validate.py` and `unittest` on push and pull requests.
- Extended `scripts/validate.py` to verify `scripts/lint_zh.py` and local links in `examples/README.md`, and wired pointers into `SKILL.md` and `README.md`.

## 1.0.0

- Established `FrozenYears/humanizer-skill` as an independent bilingual writing skill built around Chinese engineering and technical documentation.
- Added 7 core Chinese patterns covering AI buzzwords, fake colloquial slogans, code-perspective and internal-note leaks, over-compressed logic gaps, defensive framing and rubric parroting, structural AI templates, and diagram/table readability plus multi-agent audit style isolation.
- Imported upstream [`blader/humanizer`](https://github.com/blader/humanizer) v5.0.2 (`4440bf2`) English prose patterns (§1–§26) into `references/english-prose-patterns.md` under MIT license, and folded its factual-protection rules into `SKILL.md`.
- Added copy-pasteable full and concise standalone prompts in `references/universal-prompt.md`.
- Added zero-dependency `scripts/sync_upstream_english.py` and `scripts/validate.py`.

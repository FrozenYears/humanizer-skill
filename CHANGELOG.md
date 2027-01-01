# Changelog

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

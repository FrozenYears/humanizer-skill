"""scripts/lint_zh.py 的单元测试（零第三方依赖）。"""

from __future__ import annotations

import io
import json
import re
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import lint_zh  # noqa: E402

AFTER_SECTION_RE = re.compile(r"(?ms)^## After[^\n]*\n(.*?)(?=^## |\Z)")


def extract_after_section(md_path: Path) -> str:
    text = md_path.read_text(encoding="utf-8").replace("\r\n", "\n")
    match = AFTER_SECTION_RE.search(text)
    if match is None:
        raise AssertionError(f"未在 {md_path.name} 中找到 '## After' 章节")
    return match.group(1)


class TestLintZhCategories(unittest.TestCase):
    def test_detects_all_six_categories(self) -> None:
        sample = "\n".join(
            [
                "本轮冻结基线已完成收口，全部门禁通过，零外发助手同步更新台账。",
                "把规则翻成大白话，不编数字，发现异常秒级踢线。",
                "值得注意的是，这并不是堆砌功能，而是为了更清晰。",
                "索引已通过 SHA-256 校验，见 C:\\Users\\alice\\demo.md（TODO: 补图）。",
                "评分表把扩展性列为加分点，这是加分项。",
                "容器限额 224 MiB，缓存约 50 MB。",
            ]
        )
        findings = lint_zh.scan_text(sample, path="sample.md")
        categories = {item.category for item in findings}
        self.assertEqual(
            categories,
            {
                "buzzword",
                "fake-casual",
                "ai-template",
                "code-leak",
                "rubric-parrot",
                "unit-mix",
            },
        )
        # 校验容易漏掉的扩展规则与标点变体
        extra_lines = "\n".join(
            [
                "系统零 OOM，脚本位于 /home/dev/app/，【提交前填写】，此处待确认。",
                "数据底座与交互动线、动线以及纵向对比都已补齐。",
                "历史回放不掺未来数据，不只是提速，更是稳定。",
                "评分表重视文档，评分标准把体验放第一位。TODO：补截图。",
                "哈希摘要：a3f5c8e912b4d67081e2f3a4b5c6d7e8f90123456789abcdef0123456789abcd",
            ]
        )
        extra_hits = lint_zh.scan_text(extra_lines, path="extra.md")
        extra_matches = {item.match for item in extra_hits}
        self.assertIn("零 OOM", extra_matches)
        self.assertIn("/home/dev/", extra_matches)
        self.assertIn("【提交前填写】", extra_matches)
        self.assertIn("此处待确认", extra_matches)
        self.assertIn("底座", extra_matches)
        self.assertIn("交互动线", extra_matches)
        self.assertIn("动线", extra_matches)
        self.assertIn("纵向", extra_matches)
        self.assertIn("不掺", extra_matches)
        self.assertIn("不只是提速，更是", extra_matches)
        self.assertIn("评分表重视", extra_matches)
        self.assertIn("评分标准把", extra_matches)
        self.assertIn("TODO：", extra_matches)
        self.assertIn(
            "a3f5c8e912b4d67081e2f3a4b5c6d7e8f90123456789abcdef0123456789abcd",
            extra_matches,
        )
        # 单独校验带中文逗号的“不是 X，而是 Y”
        comma_hits = lint_zh.scan_text("这不是炫技，而是工程取舍。", path="comma.md")
        self.assertEqual([h.category for h in comma_hits], ["ai-template"])

    def test_preserves_line_numbers_after_frontmatter_and_code(self) -> None:
        doc = "\n".join(
            [
                "---",
                "title: 台账门禁",
                "description: 值得注意的是零外发",
                "---",
                "```markdown",
                "台账 门禁 SHA-256 大白话",
                "````",
                "正文含 `台账` 和 `SHA-256` 行内代码应跳过。",
                "> ```python",
                "> 台账 门禁",
                "> ```",
                "第 12 行真命中：收口。",
            ]
        )
        findings = lint_zh.scan_text(doc, path="doc.md")
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].line, 12)
        self.assertEqual(findings[0].match, "收口")

    def test_skips_ignored_directories(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / "ok.md").write_text("正常说明文档。", encoding="utf-8")
            for ignored in (".git", "node_modules", ".venv", "__pycache__"):
                sub = base / ignored
                sub.mkdir()
                (sub / "bad.md").write_text("台账 门禁 收口", encoding="utf-8")
            findings = lint_zh.scan_paths([base])
            self.assertEqual(findings, [])

    def test_handles_unsupported_files_gracefully(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            docx = base / "form.docx"
            docx.write_bytes(b"PK\x03\x04binary-content")

            out_file = io.StringIO()
            err_file = io.StringIO()
            with redirect_stdout(out_file), redirect_stderr(err_file):
                rc_file = lint_zh.main([str(docx)])
            self.assertEqual(rc_file, 0)
            self.assertIn("已跳过不支持的非纯文本文件", err_file.getvalue())
            self.assertIn("未找到可扫描的文本文件", out_file.getvalue())

            out_dir = io.StringIO()
            with redirect_stdout(out_dir):
                rc_dir = lint_zh.main([str(base)])
            self.assertEqual(rc_dir, 0)
            self.assertIn("未找到可扫描的文本文件", out_dir.getvalue())

    def test_cli_flags_ignore_json_strict(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "note.md"
            target.write_text("本轮收口完成。\n综上所述。", encoding="utf-8")

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = lint_zh.main([str(target), "--json"])
            self.assertEqual(rc, 0)
            payload = json.loads(buf.getvalue())
            self.assertEqual(len(payload), 2)

            buf_strict = io.StringIO()
            with redirect_stdout(buf_strict):
                rc_strict = lint_zh.main([str(target), "--strict", "--ignore", "buzzword"])
            self.assertEqual(rc_strict, 1)
            self.assertIn("ai-template", buf_strict.getvalue())
            self.assertNotIn("buzzword", buf_strict.getvalue())

            buf_clean = io.StringIO()
            with redirect_stdout(buf_clean):
                rc_clean = lint_zh.main(
                    [str(target), "--strict", "--ignore", "buzzword,ai-template"]
                )
            self.assertEqual(rc_clean, 0)

    def test_suggestions_contain_no_buzzwords_or_fake_casual(self) -> None:
        all_suggestions = [rule.suggestion for rule in lint_zh.RULES] + [
            lint_zh.UNIT_MIX_SUGGESTION
        ]
        for text in all_suggestions:
            hits = lint_zh.scan_text(text, path="<suggestion>")
            bad = [
                h
                for h in hits
                if h.category in {"buzzword", "fake-casual"}
            ]
            self.assertEqual(bad, [], f"规则建议本身命中禁用词：{text} -> {bad}")

    def test_inline_ignore_directives(self) -> None:
        md_doc = "\n".join(
            [
                "<!-- humanizer-ignore -->",
                "> 台账 门禁 SHA-256 收口。",
                "大厅门禁刷卡，校验值 SHA-256。 <!-- humanizer-ignore: buzzword -->",
                "容器限额 224 MiB。",
                "磁盘 50 MB。 <!-- humanizer-ignore: unit-mix -->",
            ]
        )
        findings = lint_zh.scan_text(md_doc, path="inline.md")
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].line, 3)
        self.assertEqual(findings[0].category, "code-leak")
        self.assertEqual(findings[0].match, "SHA-256")

        tex_doc = "\n".join(
            [
                "% humanizer-ignore",
                "门禁系统实证分析。",
                "正文含收口。",
            ]
        )
        tex_findings = lint_zh.scan_text(tex_doc, path="paper.tex", is_markdown=False)
        self.assertEqual(len(tex_findings), 1)
        self.assertEqual(tex_findings[0].line, 3)
        self.assertEqual(tex_findings[0].match, "收口")

    def test_stdin_input(self) -> None:
        orig_stdin = sys.stdin
        try:
            sys.stdin = io.StringIO("本轮收口已完成。\n")
            buf_hit = io.StringIO()
            with redirect_stdout(buf_hit):
                rc_hit = lint_zh.main(["-", "--strict"])
            self.assertEqual(rc_hit, 1)
            self.assertIn("<stdin>:1:3", buf_hit.getvalue())
            self.assertIn("收口", buf_hit.getvalue())

            sys.stdin = io.StringIO("本轮修改已完成，全部测试通过。\n")
            buf_ok = io.StringIO()
            with redirect_stdout(buf_ok):
                rc_ok = lint_zh.main(["-", "--strict"])
            self.assertEqual(rc_ok, 0)
            self.assertIn("未发现命中项", buf_ok.getvalue())
        finally:
            sys.stdin = orig_stdin

    def test_readme_passes_strict_lint(self) -> None:
        findings = lint_zh.scan_paths([ROOT / "README.md"])
        self.assertEqual(findings, [], f"README.md 存在未忽略的命中项：{findings}")

    def test_example_after_sections_are_clean(self) -> None:
        examples_dir = ROOT / "examples"
        files = sorted(examples_dir.glob("0[1-4]-*.md"))
        self.assertEqual(len(files), 4)
        for md_path in files:
            after_text = extract_after_section(md_path)
            findings = lint_zh.scan_text(after_text, path=md_path.name)
            self.assertEqual(
                findings,
                [],
                f"{md_path.name} 的 After 段落存在命中项：{findings}",
            )


if __name__ == "__main__":
    unittest.main()

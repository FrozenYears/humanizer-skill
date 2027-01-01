"""scripts/lint_zh.py 的单元测试（零第三方依赖）。"""

from __future__ import annotations

import io
import json
import re
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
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
        # 检查零\s*OOM、/home/.../ 与【提交前填写】等容易漏掉的规则
        extra = "系统零 OOM，脚本位于 /home/dev/app/，【提交前填写】。"
        extra_hits = lint_zh.scan_text(extra, path="extra.md")
        extra_matches = {item.match for item in extra_hits}
        self.assertIn("零 OOM", extra_matches)
        self.assertIn("/home/dev/", extra_matches)
        self.assertIn("【提交前填写】", extra_matches)

    def test_preserves_line_numbers_after_frontmatter_and_code(self) -> None:
        doc = "\n".join(
            [
                "---",
                "title: 台账门禁",
                "description: 值得注意的是零外发",
                "---",
                "```markdown",
                "台账 门禁 SHA-256 大白话",
                "```",
                "正文含 `台账` 和 `SHA-256` 行内代码应跳过。",
                "第 9 行真命中：收口。",
            ]
        )
        findings = lint_zh.scan_text(doc, path="doc.md")
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].line, 9)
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

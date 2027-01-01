#!/usr/bin/env python3
"""校验 humanizer-skill 仓库结构、版本号、元数据、本地链接与上游致谢声明（零第三方依赖）。"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        raise SystemExit(f"Cannot read {path.relative_to(ROOT)}: {exc}")


def require_match(match: re.Match[str] | None, message: str) -> re.Match[str]:
    if match is None:
        raise SystemExit(message)
    return match


def check_local_links(md_path: Path) -> None:
    text = read_text(md_path)
    # 跳过 fenced code block 内的示例链接
    cleaned = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", cleaned):
        target = target.strip()
        if not target or target.startswith(("#", "http://", "https://", "mailto:")):
            continue
        file_part = target.split("#", 1)[0]
        if not file_part:
            continue
        resolved = (md_path.parent / file_part).resolve()
        if not resolved.exists():
            raise SystemExit(f"Broken link in {md_path.relative_to(ROOT)}: {target}")


def main() -> None:
    skill = read_text(ROOT / "SKILL.md")
    readme = read_text(ROOT / "README.md")
    changelog = read_text(ROOT / "CHANGELOG.md")
    notices = read_text(ROOT / "THIRD_PARTY_NOTICES.md")

    plugin = json.loads(read_text(ROOT / ".claude-plugin" / "plugin.json"))
    cursor_plugin = json.loads(read_text(ROOT / ".cursor-plugin" / "plugin.json"))
    marketplace = json.loads(read_text(ROOT / ".claude-plugin" / "marketplace.json"))

    fm = require_match(
        re.match(r"\A---\n(.*?)\n---\n", skill, re.DOTALL),
        "SKILL.md must begin with YAML frontmatter",
    ).group(1)

    skill_ver = require_match(
        re.search(r'(?m)^\s+version:\s*["\']?([0-9]+\.[0-9]+\.[0-9]+)["\']?\s*$', fm),
        "Missing metadata.version in SKILL.md",
    ).group(1)
    changelog_ver = require_match(
        re.search(r"(?m)^## ([0-9]+\.[0-9]+\.[0-9]+)\b", changelog),
        "Missing version heading in CHANGELOG.md",
    ).group(1)

    versions = {
        skill_ver,
        changelog_ver,
        str(plugin.get("version", "")),
        str(cursor_plugin.get("version", "")),
    }
    if len(versions) != 1:
        raise SystemExit(f"Version mismatch across manifests: {sorted(versions)}")

    skill_desc = " ".join(
        require_match(
            re.search(r"(?m)^description: \|\n((?:  .*\n)+)", fm + "\n"),
            "SKILL.md description must be an indented YAML block",
        )
        .group(1)
        .split()
    )
    descs = {
        str(plugin.get("description", "")),
        str(cursor_plugin.get("description", "")),
        *(str(p.get("description", "")) for p in marketplace.get("plugins", [])),
    }
    if len(descs) != 1 or not skill_desc.startswith(next(iter(descs))):
        raise SystemExit(f"Plugin descriptions must match first sentence of SKILL.md: {sorted(descs)}")

    patterns = re.findall(r"(?m)^### ([0-9]+)\. (.+)$", skill)
    nums = [int(n) for n, _ in patterns]
    if not nums or nums != list(range(1, len(nums) + 1)):
        raise SystemExit(f"SKILL.md numbered patterns must run 1..N without gaps: {nums}")

    readme_rows = re.findall(r"(?m)^\| ([0-9]+) \| \*\*(.+?)\*\*", readme)
    if [(int(n), name) for n, name in readme_rows] != [(int(n), name) for n, name in patterns]:
        raise SystemExit("README pattern table must match SKILL.md pattern numbers and titles")

    words = len(skill.split())
    if words > 5500:
        raise SystemExit(f"SKILL.md exceeds word budget (5500): {words}")

    desc_chars = len(skill_desc)
    if desc_chars > 260:
        print(
            f"[warn] SKILL.md description is {desc_chars} chars (soft target <= 260)",
            file=sys.stderr,
        )

    skill_chars = len(skill)
    if skill_chars > 4000:
        print(
            f"[warn] SKILL.md is {skill_chars} chars (soft target <= 4000)",
            file=sys.stderr,
        )

    for required_credit in ("blader/humanizer", "Siqi Chen", "MIT"):
        if required_credit not in notices:
            raise SystemExit(f"THIRD_PARTY_NOTICES.md missing required attribution: {required_credit}")

    for required_file in (
        ROOT / "scripts" / "lint_zh.py",
        ROOT / "references" / "chinese-lexicon.md",
        ROOT / "references" / "visual-and-doc-layout.md",
    ):
        if not required_file.is_file():
            raise SystemExit(f"Missing required file: {required_file.relative_to(ROOT)}")

    check_local_links(ROOT / "SKILL.md")
    check_local_links(ROOT / "README.md")
    check_local_links(ROOT / "references" / "universal-prompt.md")
    check_local_links(ROOT / "references" / "chinese-lexicon.md")
    check_local_links(ROOT / "references" / "visual-and-doc-layout.md")
    check_local_links(ROOT / "examples" / "README.md")

    print(
        f"humanizer-skill v{skill_ver} is valid "
        f"({len(nums)} core patterns, {words} whitespace words, "
        f"{skill_chars} chars, desc {desc_chars} chars)"
    )


if __name__ == "__main__":
    main()

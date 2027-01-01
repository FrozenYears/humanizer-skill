#!/usr/bin/env python3
"""中文技术文档去 AI 味静态预检工具（零第三方依赖）。"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Iterable, Sequence
from dataclasses import asdict, dataclass
from pathlib import Path

TARGET_EXTENSIONS = frozenset({".md", ".tex", ".txt"})
SKIP_DIRS = frozenset({".git", "node_modules", ".venv", "__pycache__"})
ALL_CATEGORIES = (
    "buzzword",
    "fake-casual",
    "ai-template",
    "code-leak",
    "rubric-parrot",
    "unit-mix",
)

UNIT_MIX_SUGGESTION = (
    "同一文档内混用了二进制单位（KiB/MiB/GiB）与十进制单位（KB/MB/GB），"
    "请统一单位或明确说明换算关系（确需并列换算时可用 --ignore unit-mix）"
)

BINARY_UNIT_RE = re.compile(r"(?<![A-Za-z])(?:KiB|MiB|GiB)(?![A-Za-z])")
DECIMAL_UNIT_RE = re.compile(r"(?<![A-Za-z])(?:KB|MB|GB)(?![A-Za-z])")
FRONTMATTER_RE = re.compile(r"\A---\n.*?\n---(?:\n|\Z)", re.DOTALL)
FENCE_OPEN_RE = re.compile(r"^([ \t]*(?:>[ \t]*)*)(`{3,}|~{3,})([^\n]*)$")
INLINE_CODE_RE = re.compile(r"(`+)([^`\n]+?)\1")
INLINE_IGNORE_RE = re.compile(
    r"(?:<!--\s*humanizer-ignore(?:\s*:\s*([a-z0-9_,\s-]+))?\s*-->"
    r"|(?:%|#)\s*humanizer-ignore(?:\s*:\s*([a-z0-9_,\s-]+))?)\s*$",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Rule:
    category: str
    pattern: re.Pattern[str]
    suggestion: str


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    column: int
    category: str
    match: str
    suggestion: str


RULES: tuple[Rule, ...] = (
    # 1. AI 黑话与伪专业词
    Rule("buzzword", re.compile(r"台账"), "改为“记录”“清单”“汇总表”或“审计日志”"),
    Rule("buzzword", re.compile(r"门禁"), "改为“自动检查”“CI 检查”或“提交校验”"),
    Rule(
        "buzzword",
        re.compile(r"冻结基线"),
        "改为符合实际版本状态的表述，如“当前版本”“已定稿版本”或具体版本号",
    ),
    Rule("buzzword", re.compile(r"收口"), "改为“收尾”“完成”“整理完毕”或“合入主干”"),
    Rule("buzzword", re.compile(r"口径"), "按语境写实为“标准”“方式”“规则”“定义”或“时间范围”"),
    Rule("buzzword", re.compile(r"(?:交互)?动线"), "改为“操作流程”“使用顺序”或“浏览路径”"),
    Rule("buzzword", re.compile(r"实证"), "改为“实测”“实验结果”或“验证数据”"),
    Rule("buzzword", re.compile(r"纵向"), "写清具体维度，例如“按时间推进”或“跨阶段对比”"),
    Rule("buzzword", re.compile(r"负向保留"), "改为“对照未见提升（未采用）”或如实交代原因"),
    Rule("buzzword", re.compile(r"底座"), "改为“基础设施”“底层平台”或直接写明具体组件"),
    Rule("buzzword", re.compile(r"赋能"), "删掉或直接写清具体提供了什么功能或帮助"),
    Rule("buzzword", re.compile(r"抓手"), "删掉或直接写清具体的工具、机制或入口"),
    Rule("buzzword", re.compile(r"闭环"), "删掉或直接说明从输入到结果经历了哪些步骤"),
    Rule("buzzword", re.compile(r"范式"), "改为“模式”“做法”或“流程”"),
    Rule("buzzword", re.compile(r"颠覆性"), "删掉空泛夸张词，用实测对比说明变化"),
    Rule(
        "buzzword",
        re.compile(r"零外发"),
        "按实际机制写实描述边界，如“默认仅本地运行”或“不向外部发送数据”（若支持外接模型再如实写清）",
    ),
    Rule("buzzword", re.compile(r"零异常"), "改为“未出现异常”或“运行正常”"),
    Rule("buzzword", re.compile(r"零报错"), "改为“未出现报错”或“无报错”"),
    Rule("buzzword", re.compile(r"零\s*OOM"), "改为“未发生内存溢出”"),
    Rule("buzzword", re.compile(r"零侵入"), "说明具体集成方式，例如“无需修改现有业务代码”"),
    Rule("buzzword", re.compile(r"零感知"), "改为具体的耗时或影响说明"),
    # 2. 刻意装“说人话”的假自然腔与营销标语
    Rule("fake-casual", re.compile(r"大白话"), "改为“中文说明”“直白表述”或直接给出具体解释"),
    Rule("fake-casual", re.compile(r"不掺(?:水分)?"), "改为客观机制描述，如说明具体过滤条件或校验方式"),
    Rule("fake-casual", re.compile(r"一眼懂"), "改为“清晰直观”或说明具体怎么降低理解门槛"),
    Rule("fake-casual", re.compile(r"不编数字"), "改为说明数值核对或来源溯源机制"),
    Rule("fake-casual", re.compile(r"硬性拦截"), "改为“拦截”并说明拦截条件"),
    Rule("fake-casual", re.compile(r"秒级踢线"), "写实描述检测耗时与处理动作"),
    Rule("fake-casual", re.compile(r"极致丝滑"), "删掉营销形容词，用响应时间等具体体验说明"),
    Rule("fake-casual", re.compile(r"降维打击"), "删掉夸张比喻，用具体数据对比说明差异"),
    # 3. 结构型 AI 模板
    Rule(
        "ai-template",
        re.compile(r"不是[^。；！？\n]{1,28}而是"),
        "除非读者确实存在误解需要纠正，否则直接陈述正面事实",
    ),
    Rule(
        "ai-template",
        re.compile(r"不仅[^。；！？\n]{1,28}更是"),
        "拆开平实陈述，减少拔高和排比感",
    ),
    Rule(
        "ai-template",
        re.compile(r"不只是[^。；！？\n]{1,28}更是"),
        "拆开平实陈述，减少拔高和排比感",
    ),
    Rule("ai-template", re.compile(r"值得注意的是"), "删掉转场套话，直接写后面的事实"),
    Rule("ai-template", re.compile(r"综上所述"), "删掉总结套话，直接收束或停在最后一条事实"),
    Rule("ai-template", re.compile(r"总而言之"), "删掉总结套话，直接给出结论"),
    Rule("ai-template", re.compile(r"不言而喻"), "删掉空话，需要论证就把因果写出来"),
    Rule("ai-template", re.compile(r"毫无疑问"), "删掉空话，让事实和数据说话"),
    Rule("ai-template", re.compile(r"希望这对您有帮助"), "删掉聊天式结尾残留"),
    # 4. 代码视角、哈希背书与内部信息泄漏
    Rule("code-leak", re.compile(r"SHA-256"), "成品正文通常无需拿哈希背书严谨性，改写数据核对与一致性验证方式"),
    Rule("code-leak", re.compile(r"sha256"), "成品正文通常无需拿哈希背书严谨性，改写数据核对与一致性验证方式"),
    Rule(
        "code-leak",
        re.compile(r"(?<![A-Za-z0-9])[0-9a-f]{40,64}(?![A-Za-z0-9])"),
        "正文出现疑似哈希串，确认是否有必要展示；若只为背书严谨性建议删除",
    ),
    Rule("code-leak", re.compile(r"[A-Za-z]:\\Users\\"), "移除本机绝对路径或改为相对示意路径"),
    Rule("code-leak", re.compile(r"/home/[a-zA-Z0-9_-]+/"), "移除本机绝对路径或改为相对示意路径"),
    Rule("code-leak", re.compile(r"【提交前填写】"), "移除草稿占位提醒，应在对话里单独提示作者补充"),
    Rule("code-leak", re.compile(r"此处待确认"), "移除正文中的待确认备注，应在对话里单独提示作者核对"),
    Rule("code-leak", re.compile(r"\b(?:TODO|FIXME)\s*[:：]"), "移除正文中的待办标记，应在对话或 Issue 中跟踪"),
    # 5. 复读评分表或自夸亮点
    Rule("rubric-parrot", re.compile(r"评分表把"), "不要复读评分表，直接用工程做法和结果体现水平"),
    Rule("rubric-parrot", re.compile(r"评分表重视"), "不要复读评分表，直接用工程做法和结果体现水平"),
    Rule("rubric-parrot", re.compile(r"评分标准把"), "不要复读评分标准，直接用工程做法和结果体现水平"),
    Rule("rubric-parrot", re.compile(r"列为加分"), "不要直白提及加分项，改为正常陈述方案和实测结果"),
    Rule("rubric-parrot", re.compile(r"是一个加分点"), "删掉自夸表达，用事实和对比自然说明优势"),
    Rule("rubric-parrot", re.compile(r"这是加分项"), "删掉自夸表达，用事实和对比自然说明优势"),
)


def _blank_keep_newlines(text: str) -> str:
    """将匹配片段替换为空格，同时保留换行符以维持原始行号与列号。"""
    return "".join("\n" if ch == "\n" else " " for ch in text)


def _mask_fenced_blocks(text: str) -> str:
    """按行屏蔽 Markdown 代码围栏，兼容引用块前缀与更长闭合围栏。"""
    lines = text.split("\n")
    result: list[str] = []
    open_char = ""
    open_len = 0
    open_quote_depth = 0

    for line in lines:
        if open_char:
            result.append(" " * len(line))
            stripped_quote_depth = line.count(">")
            # 提取闭合围栏前去掉相同层级的引用前缀
            rem = line
            depth = 0
            while depth < open_quote_depth:
                m_q = re.match(r"^[ \t]*>[ \t]*", rem)
                if not m_q:
                    break
                rem = rem[m_q.end() :]
                depth += 1
            if depth == open_quote_depth or (open_quote_depth == 0 and stripped_quote_depth == 0):
                close_re = re.compile(rf"^[ \t]*{re.escape(open_char)}{{{open_len},}}[ \t]*$")
                if close_re.match(rem):
                    open_char = ""
                    open_len = 0
                    open_quote_depth = 0
            continue

        match = FENCE_OPEN_RE.match(line)
        if match:
            prefix, fence, info = match.groups()
            # 反引号围栏的 info string 不能包含反引号（CommonMark 规则）
            if fence[0] == "`" and "`" in info:
                result.append(line)
                continue
            open_char = fence[0]
            open_len = len(fence)
            open_quote_depth = prefix.count(">")
            result.append(" " * len(line))
            continue

        result.append(line)

    return "\n".join(result)


def mask_non_prose(text: str, *, is_markdown: bool = True) -> str:
    """屏蔽 YAML frontmatter、fenced code block 与行内代码，保留行列位置。"""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    if is_markdown:
        normalized = FRONTMATTER_RE.sub(
            lambda m: _blank_keep_newlines(m.group(0)), normalized
        )
        normalized = _mask_fenced_blocks(normalized)
        normalized = INLINE_CODE_RE.sub(
            lambda m: _blank_keep_newlines(m.group(0)), normalized
        )
    return normalized


def _offset_to_line_col(text: str, offset: int) -> tuple[int, int]:
    line = text.count("\n", 0, offset) + 1
    last_nl = text.rfind("\n", 0, offset)
    column = offset + 1 if last_nl == -1 else offset - last_nl
    return line, column


def _parse_inline_suppressions(masked: str) -> dict[int, set[str]]:
    """解析行尾或上一行独占的 humanizer-ignore 注释，返回 1-indexed 行号到忽略类别集合的映射。"""
    suppressions: dict[int, set[str]] = {}
    lines = masked.split("\n")
    total = len(lines)

    for idx, line in enumerate(lines):
        match = INLINE_IGNORE_RE.search(line)
        if not match:
            continue
        raw_cats = match.group(1) or match.group(2)
        if raw_cats and raw_cats.strip():
            cats = {part.strip().lower() for part in raw_cats.split(",") if part.strip()}
        else:
            cats = {"*"}

        prefix = line[: match.start()]
        # 去掉引用块前缀与空白后若无正文，则作用到下一条非空行
        stripped_prefix = re.sub(r"^[ \t]*(?:>[ \t]*)*", "", prefix).strip()
        if not stripped_prefix:
            target_idx = idx + 1
            while target_idx < total:
                next_content = re.sub(r"^[ \t]*(?:>[ \t]*)*", "", lines[target_idx]).strip()
                if next_content:
                    suppressions.setdefault(target_idx + 1, set()).update(cats)
                    break
                target_idx += 1
        else:
            suppressions.setdefault(idx + 1, set()).update(cats)

    return suppressions


def _is_suppressed(suppressions: dict[int, set[str]], line: int, category: str) -> bool:
    cats = suppressions.get(line)
    if not cats:
        return False
    return "*" in cats or category in cats


def scan_text(
    text: str,
    *,
    path: str = "<text>",
    is_markdown: bool = True,
    ignore: frozenset[str] = frozenset(),
) -> list[Finding]:
    """扫描单段文本并返回按出现位置排序的问题列表。"""
    masked = mask_non_prose(text, is_markdown=is_markdown)
    suppressions = _parse_inline_suppressions(masked)
    findings: list[Finding] = []

    for rule in RULES:
        if rule.category in ignore:
            continue
        for match in rule.pattern.finditer(masked):
            line, col = _offset_to_line_col(masked, match.start())
            if _is_suppressed(suppressions, line, rule.category):
                continue
            findings.append(
                Finding(
                    path=path,
                    line=line,
                    column=col,
                    category=rule.category,
                    match=match.group(0),
                    suggestion=rule.suggestion,
                )
            )

    if "unit-mix" not in ignore:
        if suppressions:
            unit_lines = [
                " " * len(line)
                if _is_suppressed(suppressions, idx + 1, "unit-mix")
                else line
                for idx, line in enumerate(masked.split("\n"))
            ]
            unit_masked = "\n".join(unit_lines)
        else:
            unit_masked = masked
        bin_match = BINARY_UNIT_RE.search(unit_masked)
        dec_match = DECIMAL_UNIT_RE.search(unit_masked)
        if bin_match and dec_match:
            first = bin_match if bin_match.start() <= dec_match.start() else dec_match
            line, col = _offset_to_line_col(unit_masked, first.start())
            findings.append(
                Finding(
                    path=path,
                    line=line,
                    column=col,
                    category="unit-mix",
                    match=f"{bin_match.group(0)} / {dec_match.group(0)}",
                    suggestion=UNIT_MIX_SUGGESTION,
                )
            )

    findings.sort(key=lambda item: (item.path, item.line, item.column, item.category))
    return findings


def collect_target_files(paths: Sequence[Path]) -> tuple[list[Path], list[Path]]:
    """收集待扫描的 .md/.tex/.txt 文件，并记录显式传入但不支持的文件。"""
    collected: list[Path] = []
    skipped_unsupported: list[Path] = []
    seen: set[Path] = set()

    for raw in paths:
        target = raw.resolve()
        if not target.exists():
            raise FileNotFoundError(f"路径不存在：{raw}")
        if target.is_file():
            if target.suffix.lower() not in TARGET_EXTENSIONS:
                skipped_unsupported.append(raw)
                continue
            if target not in seen:
                seen.add(target)
                collected.append(target)
            continue
        for candidate in sorted(target.rglob("*")):
            if any(part in SKIP_DIRS for part in candidate.relative_to(target).parts):
                continue
            if candidate.is_file() and candidate.suffix.lower() in TARGET_EXTENSIONS:
                if candidate not in seen:
                    seen.add(candidate)
                    collected.append(candidate)

    return collected, skipped_unsupported


def iter_target_files(paths: Sequence[Path]) -> list[Path]:
    """兼容旧调用方：仅返回待扫描的纯文本文件路径列表。"""
    files, _ = collect_target_files(paths)
    return files


def _display_path(file_path: Path) -> str:
    cwd = Path.cwd().resolve()
    try:
        return file_path.relative_to(cwd).as_posix()
    except ValueError:
        return file_path.as_posix()


def scan_paths_with_stats(
    paths: Iterable[Path],
    *,
    ignore: frozenset[str] = frozenset(),
) -> tuple[list[Finding], int, list[Path]]:
    """扫描一组文件、目录或标准输入（-），返回问题列表、实际扫描数量与跳过的文件。"""
    raw_paths = list(paths)
    use_stdin = any(str(p) == "-" for p in raw_paths)
    fs_paths = [p for p in raw_paths if str(p) != "-"]

    findings: list[Finding] = []
    scanned_count = 0
    skipped_unsupported: list[Path] = []

    if use_stdin:
        if hasattr(sys.stdin, "reconfigure"):
            sys.stdin.reconfigure(encoding="utf-8")
        content = sys.stdin.read()
        findings.extend(
            scan_text(content, path="<stdin>", is_markdown=True, ignore=ignore)
        )
        scanned_count += 1

    if fs_paths:
        files, skipped_unsupported = collect_target_files(fs_paths)
        for file_path in files:
            content = file_path.read_text(encoding="utf-8")
            is_md = file_path.suffix.lower() == ".md"
            findings.extend(
                scan_text(
                    content,
                    path=_display_path(file_path),
                    is_markdown=is_md,
                    ignore=ignore,
                )
            )
        scanned_count += len(files)

    findings.sort(key=lambda item: (item.path, item.line, item.column, item.category))
    return findings, scanned_count, skipped_unsupported


def scan_paths(
    paths: Iterable[Path],
    *,
    ignore: frozenset[str] = frozenset(),
) -> list[Finding]:
    """扫描一组文件或目录并汇总问题。"""
    findings, _, _ = scan_paths_with_stats(paths, ignore=ignore)
    return findings


def _parse_ignore(raw: str | None) -> frozenset[str]:
    if not raw:
        return frozenset()
    items = frozenset(part.strip() for part in raw.split(",") if part.strip())
    unknown = sorted(items - frozenset(ALL_CATEGORIES))
    if unknown:
        valid = ", ".join(ALL_CATEGORIES)
        raise SystemExit(f"未知忽略类别：{', '.join(unknown)}（可选：{valid}）")
    return items


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "扫描中文技术文档（.md/.tex/.txt）中的 AI 黑话、假口语、模板句、内部泄漏、"
            "评分表复读与单位混用；合法词可用 <!-- humanizer-ignore --> 或 % humanizer-ignore 行内跳过。"
        )
    )
    parser.add_argument(
        "paths",
        nargs="*",
        default=["."],
        help="要扫描的文本文件、目录或 -（从标准输入读取；文件仅支持 .md/.tex/.txt）",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="以 JSON 数组格式输出结果",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="存在命中项时返回退出码 1",
    )
    parser.add_argument(
        "--ignore",
        default="",
        help=f"忽略指定类别（逗号分隔），可选：{','.join(ALL_CATEGORIES)}",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    # Windows 控制台偶发 GBK 编码时强制使用 UTF-8 输出
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")

    args = build_parser().parse_args(argv)
    ignore = _parse_ignore(args.ignore)
    paths = [Path(p) for p in args.paths]

    try:
        findings, scanned_count, skipped_unsupported = scan_paths_with_stats(
            paths, ignore=ignore
        )
    except (FileNotFoundError, OSError, UnicodeDecodeError) as exc:
        print(f"扫描失败：{exc}", file=sys.stderr)
        return 2

    if skipped_unsupported:
        skipped_list = "、".join(str(p) for p in skipped_unsupported)
        print(
            f"已跳过不支持的非纯文本文件（仅支持 .md/.tex/.txt）：{skipped_list}",
            file=sys.stderr,
        )

    if args.json:
        print(json.dumps([asdict(item) for item in findings], ensure_ascii=False, indent=2))
    elif scanned_count == 0:
        print("未找到可扫描的文本文件（仅支持 .md/.tex/.txt）。")
    elif not findings:
        print("未发现命中项。")
    else:
        for item in findings:
            print(
                f"{item.path}:{item.line}:{item.column} [{item.category}] "
                f"{item.match} -> {item.suggestion}"
            )
        print(f"\n共发现 {len(findings)} 处待人工核对项。")

    return 1 if (args.strict and findings) else 0


if __name__ == "__main__":
    raise SystemExit(main())

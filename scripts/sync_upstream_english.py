#!/usr/bin/env python3
"""从上游 blader/humanizer 同步英文写作规则到 references/english-prose-patterns.md。"""

from __future__ import annotations

import argparse
import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UPSTREAM_REPO = "blader/humanizer"
TARGET = ROOT / "references" / "english-prose-patterns.md"
NOTICES = ROOT / "THIRD_PARTY_NOTICES.md"


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "humanizer-skill-sync"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_text(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "humanizer-skill-sync"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8").replace("\r\n", "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Sync upstream English rules from blader/humanizer.")
    parser.add_argument("--ref", default=None, help="指定上游 commit SHA 或分支名（默认取 main 最新）")
    parser.add_argument("--check", action="store_true", help="仅检查上游版本与本地记录是否一致，不写入文件")
    args = parser.parse_args()

    if args.ref:
        ref = args.ref
        short_sha = ref[:7]
    else:
        meta = fetch_json(f"https://api.github.com/repos/{UPSTREAM_REPO}/commits/main")
        ref = meta["sha"]
        short_sha = ref[:7]

    up_skill = fetch_text(f"https://raw.githubusercontent.com/{UPSTREAM_REPO}/{ref}/SKILL.md")
    m_ver = re.search(r'(?m)^\s+version:\s*["\']?([0-9]+\.[0-9]+\.[0-9]+)["\']?\s*$', up_skill)
    ver = m_ver.group(1) if m_ver else "unknown"

    cur = TARGET.read_text(encoding="utf-8") if TARGET.exists() else ""
    m_cur = re.search(r"v([0-9]+\.[0-9]+\.[0-9]+) \(`([0-9a-f]+)`\)", cur)
    cur_desc = f"v{m_cur.group(1)} ({m_cur.group(2)})" if m_cur else "unknown"

    if args.check:
        status = "UP_TO_DATE" if (m_cur and m_cur.group(1) == ver and short_sha.startswith(m_cur.group(2))) else "OUTDATED"
        print(f"{status}: local={cur_desc} upstream=v{ver} ({short_sha})")
        raise SystemExit(0 if status == "UP_TO_DATE" else 1)

    m_fm = re.match(r"\A---\n.*?\n---\n", up_skill, re.DOTALL)
    body = up_skill[m_fm.end():].lstrip("\n") if m_fm else up_skill
    header = (
        f"> **Source:** [`{UPSTREAM_REPO}`](https://github.com/{UPSTREAM_REPO}) "
        f"v{ver} (`{short_sha}`), licensed under MIT (see [`../THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md)).\n"
        f"> Use this reference for English essays, articles, and general prose. "
        f"For Chinese technical documents, proposals, READMEs, reports, and diagrams, use the root [`../SKILL.md`](../SKILL.md).\n\n"
    )
    TARGET.write_text(header + body, encoding="utf-8")

    # 同步更新 THIRD_PARTY_NOTICES.md 中的快照版本号与短 SHA
    if NOTICES.exists():
        ntxt = NOTICES.read_text(encoding="utf-8")
        ntxt = re.sub(
            r"- \*\*Imported snapshot:\*\* `v[^`]+` \(`[^`]+`\)",
            f"- **Imported snapshot:** `v{ver}` (`{short_sha}`)",
            ntxt,
        )
        NOTICES.write_text(ntxt, encoding="utf-8")

    print(f"SYNCED {UPSTREAM_REPO}: {cur_desc} -> v{ver} ({short_sha})")


if __name__ == "__main__":
    main()

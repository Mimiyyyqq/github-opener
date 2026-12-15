"""扫描用户级 skills 目录，提取元数据用于重复度分析。"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

DEFAULT_ROOT = Path.home() / ".workbuddy" / "skills"
DEFAULT_OUT = Path(__file__).resolve().parent / "skills_inventory.json"


def read_front(path: Path) -> tuple[dict, str]:
    """读取 SKILL.md 的简单 frontmatter；返回 (字段字典, 原文)。"""
    try:
        head = path.read_text(encoding="utf-8-sig", errors="ignore")[:4000]
    except Exception:
        return {}, ""
    fm = {}
    m = re.match(r"^---\s*\n(.*?)\n---", head, re.S)
    if m:
        for line in m.group(1).splitlines():
            mm = re.match(r"^([\w-]+):\s*(.*)$", line)
            if mm:
                fm[mm.group(1)] = mm.group(2).strip().strip('"\'')
    return fm, head


def detect_source(name: str, fm: dict, skill_dir: Path) -> str:
    """根据目录名与元数据推断 skill 来源。"""
    if name.endswith("__skillhub") or (skill_dir / "_skillhub_meta.json").exists():
        return "skillhub"
    if "author" in fm.get("metadata", "") or "vercel" in fm.get("description", "").lower():
        return "github"
    if name.startswith("ws-"):
        return "ws-suite"
    return "other"


def collect_rows(root: Path) -> list[dict]:
    """扫描 root 下所有 skill 目录并返回元数据行。"""
    rows = []
    for name in sorted(os.listdir(root)):
        p = root / name
        if not p.is_dir():
            continue
        skill_md = p / "SKILL.md"
        fm, _ = read_front(skill_md) if skill_md.exists() else ({}, "")
        files = [f for f in p.rglob("*") if f.is_file()]
        size = sum(f.stat().st_size for f in files)
        rows.append({
            "dir": name,
            "name": fm.get("name", ""),
            "desc": fm.get("description", "")[:400],
            "files": len(files),
            "size": size,
            "src": detect_source(name, fm, p),
            "has_scripts": any("script" in str(f).lower() for f in files),
        })
    return rows


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="扫描 skills 目录并输出 JSON 清单")
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT, help="skills 根目录")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="输出 JSON 路径")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    rows = collect_rows(args.root)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    print("total skills:", len(rows))
    print("by source:", dict(Counter(r["src"] for r in rows)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

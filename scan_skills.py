"""扫描用户级 skills 目录，提取元数据用于重复度分析。"""
import json
import os
import re

ROOT = r"C:\Users\31396\.workbuddy\skills"
OUT = r"D:\2026-12-08-21-49-20\output\github-check\skills_inventory.json"


def read_front(path):
    try:
        with open(path, encoding="utf-8", errors="ignore") as f:
            head = f.read(4000)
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


def main():
    rows = []
    for name in sorted(os.listdir(ROOT)):
        p = os.path.join(ROOT, name)
        if not os.path.isdir(p):
            continue
        skill_md = os.path.join(p, "SKILL.md")
        fm, head = read_front(skill_md) if os.path.exists(skill_md) else ({}, "")
        files = []
        for dp, dn, fn in os.walk(p):
            for f in fn:
                files.append(os.path.join(dp, f))
        size = sum(os.path.getsize(f) for f in files if os.path.exists(f))
        # 来源判定
        src = "other"
        if name.endswith("__skillhub") or os.path.exists(os.path.join(p, "_skillhub_meta.json")):
            src = "skillhub"
        elif fm.get("metadata", "").find("author") >= 0 or "vercel" in fm.get("description", "").lower():
            src = "github"
        elif name.startswith("ws-"):
            src = "ws-suite"
        rows.append({
            "dir": name,
            "name": fm.get("name", ""),
            "desc": fm.get("description", "")[:400],
            "files": len(files),
            "size": size,
            "src": src,
            "has_scripts": any("script" in f.lower() for f in files),
        })
    json.dump(rows, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("total skills:", len(rows))
    from collections import Counter
    print("by source:", Counter(r["src"] for r in rows))


if __name__ == "__main__":
    main()

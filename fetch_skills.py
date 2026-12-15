"""通过 GitHub API（base64 content 字段）递归下载 skill 目录，避开 raw 域名。"""

from __future__ import annotations

import argparse
import base64
import json
import os
import ssl
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

CTX = ssl.create_default_context()
HEADERS = {"User-Agent": "Mozilla/5.0", "Accept": "application/vnd.github+json"}
BASE = "https://api.github.com/repos"
DEFAULT_DEST = Path(__file__).resolve().parent / "_clone"

TARGETS = [
    ("mattpocock", "skills", "skills/productivity/handoff", "handoff"),
    ("mattpocock", "skills", "skills/engineering/tdd", "tdd"),
    ("mattpocock", "skills", "skills/engineering/code-review", "code-review"),
    ("mattpocock", "skills", "skills/engineering/improve-codebase-architecture", "improve-codebase-architecture"),
    ("vercel-labs", "agent-skills", "skills/web-design-guidelines", "web-design-guidelines"),
    ("vercel-labs", "agent-skills", "skills/react-best-practices", "vercel-react-best-practices"),
]


def api_get(url: str, retries: int = 5, timeout: float = 25.0):
    """调用 GitHub Contents API；404/限流等错误抛出明确异常。"""
    req = urllib.request.Request(url, headers=HEADERS)
    last = None
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
                data = json.load(r)
            if isinstance(data, dict) and "message" in data and "sha" not in data:
                raise RuntimeError(f"GitHub API 返回错误: {data.get('message')}")
            return data
        except urllib.error.HTTPError as exc:
            last = exc
            if exc.code in (403, 429):
                time.sleep(2 + attempt * 2)
                continue
            raise RuntimeError(f"GitHub API HTTP {exc.code}: {exc.reason}") from exc
        except Exception as exc:
            last = exc
            time.sleep(2 + attempt * 2)
    raise last


def walk(owner: str, repo: str, path: str, local: Path, api_get_fn=api_get) -> int:
    """递归下载目录；返回写入文件数。"""
    items = api_get_fn(f"{BASE}/{owner}/{repo}/contents/{path}")
    if isinstance(items, dict) and items.get("type") == "file":
        items = [items]
    local.mkdir(parents=True, exist_ok=True)
    count = 0
    for it in items:
        if it["type"] == "dir":
            if it["name"] == "agents":
                continue
            count += walk(owner, repo, it["path"], local / it["name"], api_get_fn)
        elif it["type"] == "file":
            meta = api_get_fn(f"{BASE}/{owner}/{repo}/contents/{it['path']}")
            content = meta.get("content", "")
            data = base64.b64decode(content) if content else b""
            target = local / it["name"]
            target.write_bytes(data)
            count += 1
    return count


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="下载 GitHub 上的 skill 目录")
    parser.add_argument("--dest", type=Path, default=DEFAULT_DEST, help="输出目录")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    failed = 0
    for owner, repo, path, name in TARGETS:
        dest = args.dest / name
        try:
            n = walk(owner, repo, path, dest)
            print(f"OK  {name}: {n} files -> {dest}", flush=True)
        except Exception as exc:
            failed += 1
            print(f"ERR {name}: {type(exc).__name__} {exc}", flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

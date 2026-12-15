"""通过 GitHub API（base64 content 字段）递归下载 skill 目录，避开 raw 域名。"""
import base64
import json
import os
import ssl
import time
import urllib.request

CTX = ssl.create_default_context()
HEADERS = {"User-Agent": "Mozilla/5.0", "Accept": "application/vnd.github+json"}
BASE = "https://api.github.com/repos"
DEST = r"D:\2026-12-08-21-49-20\output\github-check\_clone"

TARGETS = [
    ("mattpocock", "skills", "skills/productivity/handoff", "handoff"),
    ("mattpocock", "skills", "skills/engineering/tdd", "tdd"),
    ("mattpocock", "skills", "skills/engineering/code-review", "code-review"),
    ("mattpocock", "skills", "skills/engineering/improve-codebase-architecture", "improve-codebase-architecture"),
    ("vercel-labs", "agent-skills", "skills/web-design-guidelines", "web-design-guidelines"),
    ("vercel-labs", "agent-skills", "skills/react-best-practices", "vercel-react-best-practices"),
]


def api_get(url):
    req = urllib.request.Request(url, headers=HEADERS)
    last = None
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=25, context=CTX) as r:
                return json.load(r)
        except Exception as e:
            last = e
            time.sleep(2 + attempt * 2)
    raise last


def walk(owner, repo, path, local):
    items = api_get(f"{BASE}/{owner}/{repo}/contents/{path}")
    if isinstance(items, dict) and items.get("type") == "file":
        items = [items]
    os.makedirs(local, exist_ok=True)
    count = 0
    for it in items:
        if it["type"] == "dir":
            if it["name"] == "agents":
                continue
            count += walk(owner, repo, it["path"], os.path.join(local, it["name"]))
        elif it["type"] == "file":
            meta = api_get(f"{BASE}/{owner}/{repo}/contents/{it['path']}")
            content = meta.get("content", "")
            data = base64.b64decode(content) if content else b""
            with open(os.path.join(local, it["name"]), "wb") as f:
                f.write(data)
            count += 1
    return count


def main():
    for owner, repo, path, name in TARGETS:
        dest = os.path.join(DEST, name)
        try:
            n = walk(owner, repo, path, dest)
            print(f"OK  {name}: {n} files -> {dest}", flush=True)
        except Exception as e:
            print(f"ERR {name}: {type(e).__name__} {e}", flush=True)


if __name__ == "__main__":
    main()

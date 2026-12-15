"""双击打开 GitHub 网站的轻量工具（纯标准库，无 GUI 依赖）。

行为：启动后检测 github.com 的 HTTPS 可达性（最多 3 次，间隔 1 秒），
可达则自动调起默认浏览器打开；不可达则给出明确提示。
不修改系统代理、不做任何绕过网络限制的操作。
"""

import ssl
import time
import urllib.request
import webbrowser

URL = "https://github.com"
MAX_RETRY = 3


def probe() -> tuple[bool, str]:
    """检测 GitHub 主页 HTTPS 是否可达，返回 (是否成功, 描述)。"""
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    try:
        ctx = ssl.create_default_context()
        with urllib.request.urlopen(req, timeout=5, context=ctx) as resp:
            return (resp.status == 200, f"HTTP {resp.status}")
    except Exception as exc:
        return (False, str(exc))


def main() -> None:
    print("GitHub 快速打开")
    print("=" * 46)
    opened = False
    for attempt in range(1, MAX_RETRY + 1):
        print(f"[{attempt}/{MAX_RETRY}] 检测 github.com …")
        ok, info = probe()
        if ok:
            print(f"连接正常（{info}），正在调起默认浏览器…")
            webbrowser.open(URL)
            opened = True
            print("已打开 GitHub 网站。")
            break
        print(f"未通过：{info}")
        if attempt < MAX_RETRY:
            time.sleep(1)

    if not opened:
        print("\n多次检测未通过。请检查本机网络或代理设置后重试。")
        print("说明：本工具不绕过网络限制，只在你现有网络环境下尽力打开网站。")

    print("\n本窗口将在 10 秒后自动关闭。")
    time.sleep(10)


if __name__ == "__main__":
    main()

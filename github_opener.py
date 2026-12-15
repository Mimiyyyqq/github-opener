"""双击打开 GitHub 网站的轻量工具（纯标准库，无 GUI 依赖）。

行为：启动后检测 github.com 的 HTTPS 可达性（默认最多 3 次，间隔 1 秒），
可达则调起默认浏览器打开；不可达则给出明确提示并以非零退出码结束。
不修改系统代理、不做任何绕过网络限制的操作。

退出码：0 = 已调起浏览器；1 = 网络检测失败或浏览器调起失败。
"""

from __future__ import annotations

import argparse
import ssl
import sys
import time
import urllib.request
import webbrowser

URL = "https://github.com"
MAX_RETRY = 3
TIMEOUT = 5.0
RETRY_DELAY = 1.0
CLOSE_DELAY = 10.0


def probe(url: str = URL, timeout: float = TIMEOUT) -> tuple[bool, str]:
    """检测 GitHub 主页 HTTPS 是否可达，返回 (是否成功, 描述)。"""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        ctx = ssl.create_default_context()
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            status = getattr(resp, "status", None)
            return (status == 200, f"HTTP {status}")
    except Exception as exc:
        return (False, str(exc))


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """解析命令行参数。"""
    parser = argparse.ArgumentParser(description="检测并打开 GitHub 网站")
    parser.add_argument("--url", default=URL, help="要打开的地址（默认 github.com）")
    parser.add_argument("--retries", type=int, default=MAX_RETRY, help="最大检测次数")
    parser.add_argument("--timeout", type=float, default=TIMEOUT, help="单次检测超时秒数")
    parser.add_argument("--retry-delay", type=float, default=RETRY_DELAY, help="重试间隔秒数")
    parser.add_argument(
        "--close-delay",
        type=float,
        default=CLOSE_DELAY,
        help="结束前等待秒数；0 表示立即退出（便于脚本调用）",
    )
    args = parser.parse_args(argv)
    if args.retries < 1:
        parser.error("--retries 必须 >= 1")
    if args.timeout <= 0 or args.retry_delay < 0 or args.close_delay < 0:
        parser.error("超时与等待时间必须为非负数，且 --timeout > 0")
    return args


def run(args: argparse.Namespace) -> int:
    """执行一次检测与打开流程，返回进程退出码。"""
    print("GitHub 快速打开")
    print("=" * 46)
    for attempt in range(1, args.retries + 1):
        print(f"[{attempt}/{args.retries}] 检测 {args.url} …")
        ok, info = probe(args.url, args.timeout)
        if ok:
            print(f"连接正常（{info}），正在调起默认浏览器…")
            if webbrowser.open(args.url):
                print("已打开 GitHub 网站。")
                return 0
            print("浏览器调起失败：系统未返回成功。")
            return 1
        print(f"未通过：{info}")
        if attempt < args.retries:
            time.sleep(args.retry_delay)

    print("\n多次检测未通过。请检查本机网络或代理设置后重试。")
    print("说明：本工具不绕过网络限制，只在你现有网络环境下尽力打开网站。")
    return 1


def main(argv: list[str] | None = None) -> int:
    """入口：执行流程并按配置等待后返回退出码。"""
    args = parse_args(argv)
    code = run(args)
    if args.close_delay > 0:
        print(f"\n本窗口将在 {args.close_delay:g} 秒后自动关闭。")
        time.sleep(args.close_delay)
    return code


if __name__ == "__main__":
    sys.exit(main())

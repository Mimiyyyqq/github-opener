# github-opener

轻量 GitHub 启动器与配套脚本，全部使用 Python 标准库，无 GUI 依赖。

## 功能

- `github_opener.py`：检测 `https://github.com` 的 HTTPS 可达性，成功后调起默认浏览器；失败时返回非零退出码。
- `fetch_skills.py`：通过 GitHub Contents API 递归下载指定 skill 目录，避开 raw 域名。
- `scan_skills.py`：扫描本地 skills 目录，输出元数据 JSON 用于重复度分析。

## 使用

```bash
python github_opener.py                     # 默认检测 3 次，结束后等待 10 秒
python github_opener.py --retries 1 --close-delay 0
python fetch_skills.py --dest ./_clone
python scan_skills.py --root ~/.workbuddy/skills --out ./skills_inventory.json
```

`github_opener.py` 退出码：`0` = 已调起浏览器，`1` = 网络检测失败或浏览器调起失败。
可选参数：`--url`、`--retries`、`--timeout`、`--retry-delay`、`--close-delay`。

## 构建 exe

```bash
pip install pyinstaller
pyinstaller spec/OpenGitHub.spec --noconfirm
```

生成物位于 `dist/OpenGitHub.exe`。spec 使用 `SPECPATH` 定位源文件，可在任意机器构建。

## 测试

```bash
pip install -r requirements-dev.txt
pytest -q
```

测试覆盖：

- 网络探测的成功 / 非 200 / 异常分支；
- 重试、浏览器调起失败、退出码与等待时间；
- skill 下载目录递归与 API 错误提示；
- skills 清单的路径解析、来源判定与 JSON 输出。

GitHub Actions 会在 push 和 pull request 时自动运行同一组测试。

## 设计边界

本工具不修改系统代理、不绕过网络限制，只在当前网络环境下尽力打开网站。

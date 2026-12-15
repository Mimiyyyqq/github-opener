"""fetch_skills 的路径可移植性与 API 错误处理测试。"""
import base64
import io
import urllib.error
from unittest.mock import patch

import pytest

import fetch_skills as f


def test_walk_skips_agents_dir_and_writes_files(tmp_path):
    root = "skills/engineering/tdd"
    tree = {
        f"{f.BASE}/o/r/contents/{root}": [
            {"type": "file", "name": "SKILL.md", "path": f"{root}/SKILL.md"},
            {"type": "dir", "name": "agents", "path": f"{root}/agents"},
            {"type": "dir", "name": "nested", "path": f"{root}/nested"},
        ],
        f"{f.BASE}/o/r/contents/{root}/nested": [
            {"type": "file", "name": "tests.md", "path": f"{root}/nested/tests.md"}
        ],
    }

    def fake_get(url):
        if url in tree:
            return tree[url]
        return {"type": "file", "content": base64.b64encode(b"content").decode()}

    target = tmp_path / "tdd"
    count = f.walk("o", "r", root, target, fake_get)
    assert count == 2
    assert (target / "SKILL.md").read_bytes() == b"content"
    assert (target / "nested" / "tests.md").read_bytes() == b"content"
    assert not (target / "agents").exists()


def test_api_get_raises_clear_error_for_api_message():
    with patch.object(f.urllib.request, "urlopen") as open_:
        response = io.BytesIO(b'{"message": "Not Found"}')
        response.status = 404
        open_.return_value.__enter__.return_value = response
        with pytest.raises(RuntimeError, match="Not Found"):
            f.api_get(f"{f.BASE}/o/r/contents/missing", retries=1)


def test_api_get_raises_clear_error_for_http_404():
    error = urllib.error.HTTPError("https://example.invalid", 404, "Not Found", {}, None)
    with patch.object(f.urllib.request, "urlopen", side_effect=error):
        with pytest.raises(RuntimeError, match="HTTP 404"):
            f.api_get(f"{f.BASE}/o/r/contents/missing", retries=1)


def test_parse_args_default_dest_is_derived_from_module_location():
    from pathlib import Path

    args = f.parse_args([])
    assert args.dest == f.DEFAULT_DEST
    assert f.DEFAULT_DEST.name == "_clone"
    assert f.DEFAULT_DEST.parent == Path(f.__file__).resolve().parent


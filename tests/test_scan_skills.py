"""scan_skills 的路径解析与来源判定测试。"""
import json

import scan_skills as s


def test_read_front_parses_quoted_values(tmp_path):
    skill = tmp_path / "SKILL.md"
    skill.write_text('---\nname: "demo"\ndescription: hello\n---\nbody', encoding="utf-8")
    fm, head = s.read_front(skill)
    assert fm == {"name": "demo", "description": "hello"}
    assert "body" in head


def test_collect_rows_detects_sources_and_metadata(tmp_path):
    (tmp_path / "alpha__skillhub").mkdir()
    (tmp_path / "alpha__skillhub" / "_skillhub_meta.json").write_text("{}")
    (tmp_path / "tdd").mkdir()
    (tmp_path / "tdd" / "SKILL.md").write_text(
        '---\nname: tdd\ndescription: vercel style\nmetadata: author=me\n---\n',
        encoding="utf-8",
    )
    (tmp_path / "ws-tools").mkdir()
    (tmp_path / "plain").mkdir()
    (tmp_path / "plain" / "scripts").mkdir()
    (tmp_path / "plain" / "scripts" / "run.py").write_text("print(1)")

    rows = {r["dir"]: r for r in s.collect_rows(tmp_path)}
    assert rows["alpha__skillhub"]["src"] == "skillhub"
    assert rows["tdd"]["src"] == "github"
    assert rows["tdd"]["name"] == "tdd"
    assert rows["ws-tools"]["src"] == "ws-suite"
    assert rows["plain"]["src"] == "other"
    assert rows["plain"]["has_scripts"] is True
    assert rows["plain"]["files"] == 1


def test_main_writes_json_to_requested_output(tmp_path):
    root = tmp_path / "skills"
    root.mkdir()
    (root / "only").mkdir()
    out = tmp_path / "nested" / "inventory.json"
    assert s.main(["--root", str(root), "--out", str(out)]) == 0
    data = json.loads(out.read_text(encoding="utf-8"))
    assert [r["dir"] for r in data] == ["only"]

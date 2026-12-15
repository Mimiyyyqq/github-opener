"""github_opener 的行为测试：只在公开函数缝上断言。"""
import argparse
from unittest.mock import patch

import pytest

import github_opener as g


class FakeResponse:
    def __init__(self, status):
        self.status = status

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def make_args(**overrides):
    values = {
        "url": g.URL,
        "retries": 3,
        "timeout": 1.0,
        "retry_delay": 0.0,
        "close_delay": 0.0,
    }
    values.update(overrides)
    return argparse.Namespace(**values)


def test_probe_returns_success_for_http_200():
    with patch.object(g.urllib.request, "urlopen", return_value=FakeResponse(200)) as open_:
        ok, info = g.probe("https://github.com", timeout=2.0)
    assert (ok, info) == (True, "HTTP 200")
    assert open_.call_args.kwargs["timeout"] == 2.0


def test_probe_returns_failure_for_non_200():
    with patch.object(g.urllib.request, "urlopen", return_value=FakeResponse(500)):
        ok, info = g.probe()
    assert ok is False
    assert info == "HTTP 500"


def test_probe_returns_failure_for_network_error():
    with patch.object(g.urllib.request, "urlopen", side_effect=OSError("offline")):
        ok, info = g.probe()
    assert ok is False
    assert "offline" in info


def test_run_opens_browser_and_returns_zero_on_first_success():
    with patch.object(g, "probe", return_value=(True, "HTTP 200")) as probe, \
         patch.object(g.webbrowser, "open", return_value=True) as browser:
        code = g.run(make_args())
    assert code == 0
    probe.assert_called_once_with(g.URL, 1.0)
    browser.assert_called_once_with(g.URL)


def test_run_retries_then_opens_browser():
    results = [(False, "timeout"), (True, "HTTP 200")]
    with patch.object(g, "probe", side_effect=results) as probe, \
         patch.object(g.webbrowser, "open", return_value=True) as browser, \
         patch.object(g.time, "sleep") as sleep:
        code = g.run(make_args(retries=2, retry_delay=2.5))
    assert code == 0
    assert probe.call_count == 2
    browser.assert_called_once_with(g.URL)
    sleep.assert_called_once_with(2.5)


def test_run_does_not_open_browser_when_all_probes_fail():
    with patch.object(g, "probe", return_value=(False, "unreachable")), \
         patch.object(g.webbrowser, "open") as browser:
        code = g.run(make_args(retries=2))
    assert code == 1
    browser.assert_not_called()


def test_run_returns_failure_when_browser_cannot_open():
    with patch.object(g, "probe", return_value=(True, "HTTP 200")), \
         patch.object(g.webbrowser, "open", return_value=False):
        assert g.run(make_args()) == 1


def test_main_returns_exit_code_and_skips_wait_when_close_delay_zero():
    with patch.object(g, "run", return_value=1) as run, patch.object(g.time, "sleep") as sleep:
        code = g.main(["--close-delay", "0"])
    assert code == 1
    run.assert_called_once()
    sleep.assert_not_called()


def test_parse_args_rejects_zero_retries():
    with pytest.raises(SystemExit):
        g.parse_args(["--retries", "0"])

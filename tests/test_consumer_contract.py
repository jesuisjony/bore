from pathlib import Path

from calendar.paths import REPO_ROOT


def test_scriptable_is_a_thin_consumer():
    source = (REPO_ROOT / "scriptable.js").read_text(encoding="utf-8")
    assert "6025" not in source
    assert "sunsetHour" not in source
    assert "yehudim" not in source
    assert "Aviv 14" not in source
    assert "jsonUrl" in source
    assert "localSunset" in source


def test_legacy_hardcoded_calendar_is_gone():
    assert not (REPO_ROOT / "6025.json").exists()
    assert not (REPO_ROOT / "json_maker.py").exists()
    assert not (REPO_ROOT / "bore.sh").exists()

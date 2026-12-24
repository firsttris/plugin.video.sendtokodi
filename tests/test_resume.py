"""The stored resume positions."""

import json

import pytest


@pytest.fixture
def resume(monkeypatch, tmp_path):
    import importlib
    import sys
    from types import SimpleNamespace

    monkeypatch.setitem(sys.modules, "xbmcvfs", SimpleNamespace(translatePath=lambda _path: str(tmp_path / "p.json")))
    monkeypatch.delitem(sys.modules, "core.resume", raising=False)
    module = importlib.import_module("core.resume")
    monkeypatch.setattr(module, "_positions_path", lambda: str(tmp_path / "positions.json"))
    yield module
    sys.modules.pop("core.resume", None)


@pytest.mark.parametrize("content", ["{broken", "[1, 2]", '{"https://a": "x"}'])
def test_a_damaged_file_does_not_break_resuming(resume, tmp_path, content):
    (tmp_path / "positions.json").write_text(content)

    assert resume.get_position("https://a") is None
    resume.store_position("https://a", 120, 600)
    assert resume.get_position("https://a") == 120


def test_only_the_newest_positions_are_kept(resume, tmp_path):
    for number in range(resume.MAX_POSITIONS + 1):
        resume.store_position("https://{}".format(number), 120, 600)

    positions = json.loads((tmp_path / "positions.json").read_text())
    assert len(positions) == resume.MAX_POSITIONS
    assert "https://0" not in positions


def test_a_video_of_unknown_length_is_not_stored(resume, tmp_path):
    resume.store_position("https://a", 120, 0)

    assert not (tmp_path / "positions.json").exists()


@pytest.mark.parametrize("seconds, expected", [(65.9, "1:05"), (3725, "1:02:05")])
def test_format_position(resume, seconds, expected):
    assert resume.format_position(seconds) == expected

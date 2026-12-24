"""Regressions found in the review: installed versions and stream choice."""

import importlib
import sys
from types import SimpleNamespace

import pytest

from core import ytdlp_manager
from core.playback_selection import pick_best_dash_video_format


@pytest.fixture
def actions(monkeypatch):
    settings = {"ytdlp_source": "stable", "ytdlp_autodownload": "true", "js_runtime_mode": "disabled"}
    dialog = SimpleNamespace(select=None, yesno=lambda *_a: True, notification=lambda *_a: None)
    monkeypatch.setitem(sys.modules, "xbmc", SimpleNamespace(LOGINFO=1, LOGWARNING=2, LOGERROR=3, log=lambda *_a: None))
    monkeypatch.setitem(sys.modules, "xbmcgui", SimpleNamespace(NOTIFICATION_WARNING=1, Dialog=lambda: dialog))
    monkeypatch.setitem(
        sys.modules, "xbmcaddon", SimpleNamespace(Addon=lambda: SimpleNamespace(setSetting=lambda *_a: None))
    )
    monkeypatch.setitem(
        sys.modules, "xbmcplugin", SimpleNamespace(getSetting=lambda _handle, key: settings.get(key, ""))
    )
    sys.modules.pop("core.runtime.actions", None)
    module = importlib.import_module("core.runtime.actions")
    module.settings = settings
    module.dialog = dialog
    yield module
    sys.modules.pop("core.runtime.actions", None)


@pytest.fixture
def ytdlp_installs(monkeypatch, tmp_path):
    """Real version files; a download only creates the package directory."""
    def install(version, **_kwargs):
        (tmp_path / "ytdlp" / "versions" / version / "yt_dlp").mkdir(parents=True, exist_ok=True)
        ytdlp_manager._write_installed_version(version)
        return ytdlp_manager._runtime_path_for_version(version)

    monkeypatch.setattr(ytdlp_manager, "_versions_dir", lambda: str(tmp_path / "ytdlp" / "versions"))
    monkeypatch.setattr(ytdlp_manager, "_download_and_install", install)
    return install


def _open_version_dialog(actions):
    actions._open_select_version_dialog(
        "ytdlp", 0, lambda _title, _message, operation: operation(), lambda *_a: None, lambda *_a: None, lambda *_a: None
    )


def test_formats_of_equal_width_above_the_limit_use_the_best_one():
    # yt-dlp lists the best format last.
    formats = [
        {"format_id": "low", "width": 3840, "tbr": 2000},
        {"format_id": "high", "width": 3840, "tbr": 20000},
    ]

    assert pick_best_dash_video_format(formats, 1920)["format_id"] == "high"


def test_failed_install_keeps_the_pin_of_the_active_version(actions, ytdlp_installs, monkeypatch):
    ytdlp_installs("2026.08.01")
    ytdlp_manager.pin_version("2026.08.01")
    monkeypatch.setattr(
        ytdlp_manager, "list_available_versions", lambda **_k: ["2026.10.01", "2026.09.01", "2026.08.01"]
    )

    def broken_download(*_args, **_kwargs):
        raise OSError("connection lost")

    monkeypatch.setattr(ytdlp_manager, "_download_and_install", broken_download)
    actions.dialog.select = lambda _title, entries: entries.index("2026.09.01")

    _open_version_dialog(actions)

    assert ytdlp_manager._read_installed_version() == "2026.08.01"
    assert ytdlp_manager.is_active_version_pinned()


def test_changing_the_release_channel_ends_the_pin(actions, ytdlp_installs, monkeypatch):
    ytdlp_installs("2026.08.01")
    monkeypatch.setattr(ytdlp_manager, "list_available_versions", lambda **_k: ["2026.10.01", "2026.08.01"])
    ytdlp_installs("2026.10.01")
    actions.dialog.select = lambda _title, entries: next(
        i for i, entry in enumerate(entries) if entry.startswith(("2026.08.01", "Activate"))
    )
    _open_version_dialog(actions)
    assert ytdlp_manager.is_active_version_pinned()

    actions.settings["ytdlp_source"] = "nightly"
    monkeypatch.setattr(ytdlp_manager, "_resolve_latest_version", lambda **_k: "2026.10.05.232323")
    actions.update_runtimes_after_playback(0, lambda *_a: None)

    assert ytdlp_manager._read_installed_version() == "2026.10.05.232323"


def test_older_version_chosen_while_github_is_unavailable_stays_active(actions, ytdlp_installs, monkeypatch):
    ytdlp_installs("2026.09.01")
    ytdlp_installs("2026.08.01")
    monkeypatch.setattr(ytdlp_manager, "list_available_versions", lambda **_k: [])
    actions.dialog.select = lambda _title, entries: 0
    _open_version_dialog(actions)
    assert ytdlp_manager._read_installed_version() == "2026.09.01"

    # GitHub is back and has a newer release than any installed one.
    monkeypatch.setattr(ytdlp_manager, "_resolve_latest_version", lambda **_k: "2026.10.01")
    actions.update_runtimes_after_playback(0, lambda *_a: None)

    assert ytdlp_manager._read_installed_version() == "2026.09.01"


def _choose_delete(actions, version):
    actions.dialog.select = lambda _title, entries: next(
        i for i, entry in enumerate(entries) if entry.startswith((version, "Delete"))
    )


def test_deleting_the_active_version_reports_the_one_used_instead(actions, ytdlp_installs, monkeypatch):
    ytdlp_installs("2026.08.01")
    ytdlp_installs("2026.09.01")
    monkeypatch.setattr(ytdlp_manager, "list_available_versions", lambda **_k: ["2026.09.01", "2026.08.01"])
    _choose_delete(actions, "2026.09.01")
    messages = []

    actions._open_select_version_dialog(
        "ytdlp", 0, lambda _title, _message, operation: operation(), messages.append, messages.append, lambda *_a: None
    )

    assert messages == ["yt-dlp 2026.09.01 deleted; 2026.08.01 is now active"]


def test_deleting_needs_a_confirmation(actions, ytdlp_installs, monkeypatch):
    ytdlp_installs("2026.09.01")
    monkeypatch.setattr(ytdlp_manager, "list_available_versions", lambda **_k: ["2026.09.01"])
    _choose_delete(actions, "2026.09.01")
    actions.dialog.yesno = lambda *_a: False

    _open_version_dialog(actions)

    assert ytdlp_manager._read_installed_version() == "2026.09.01"

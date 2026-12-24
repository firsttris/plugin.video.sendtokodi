"""Regressions found in the review: limits, subtitles and downloads."""

import importlib
import sys
from types import SimpleNamespace

import pytest

from core.addon_params import build_download_opts, build_ydl_opts, limit_playlist_opts
from core.playback_selection import filter_subtitle_languages


def test_ffmpeg_location_that_does_not_exist_is_not_available(monkeypatch):
    pytest.importorskip("yt_dlp")
    from yt_dlp import YoutubeDL
    from yt_dlp.postprocessor.ffmpeg import FFmpegMergerPP

    monkeypatch.setitem(sys.modules, "xbmc", SimpleNamespace(LOGWARNING=2))
    monkeypatch.setitem(sys.modules, "xbmcgui", SimpleNamespace())
    monkeypatch.setitem(sys.modules, "xbmcvfs", SimpleNamespace())
    monkeypatch.delitem(sys.modules, "core.runtime.playback", raising=False)
    playback = importlib.import_module("core.runtime.playback")
    monkeypatch.delitem(sys.modules, "core.runtime.playback", raising=False)
    opts = {"ffmpeg_location": "/does/not/exist/ffmpeg", "quiet": True, "no_warnings": True}
    with YoutubeDL(opts) as ydl:
        assert not FFmpegMergerPP(ydl).available

    assert playback.ffmpeg_available(opts) is False


def test_default_limit_keeps_the_start_of_a_reversed_playlist():
    yt_dlp = pytest.importorskip("yt_dlp")
    opts = limit_playlist_opts(
        build_ydl_opts({"ydlOpts": {"playlistreverse": True}}), "https://x.invalid/list", 200
    )
    playlist = {
        "_type": "playlist", "id": "list", "title": "list", "extractor": "test", "extractor_key": "Test",
        "webpage_url": "https://x.invalid/list",
        "entries": [{"_type": "url", "id": str(i), "url": "https://x.invalid/{}".format(i)} for i in range(1, 301)],
    }
    with yt_dlp.YoutubeDL(dict(opts, quiet=True, no_warnings=True)) as ydl:
        result = ydl.process_ie_result(playlist, download=False)

    assert result["entries"][0]["id"] == "300"


def test_subtitle_language_also_matches_codes_with_an_underscore():
    # yt-dlp passes on site codes such as en_US (e.g. imggaming, Weverse).
    subtitles = {"en_US": [{"url": "https://x.invalid/en.vtt"}], "fr_FR": [{"url": "https://x.invalid/fr.vtt"}]}

    assert list(filter_subtitle_languages(subtitles, ("en",))) == ["en_US"]


def test_download_uses_the_narrowest_format_when_all_exceed_the_limit():
    yt_dlp = pytest.importorskip("yt_dlp")
    info = {
        "id": "v", "title": "v", "extractor": "test", "extractor_key": "Test", "webpage_url": "https://x.invalid/v",
        "formats": [
            {"format_id": str(width), "url": "https://x.invalid/{}.mp4".format(width), "ext": "mp4",
             "width": width, "height": width * 9 // 16, "vcodec": "avc1", "acodec": "mp4a"}
            for width in (1920, 3840)
        ],
    }
    opts = dict(build_download_opts(1280, True, (), False), quiet=True, no_warnings=True)
    with yt_dlp.YoutubeDL(opts) as ydl:
        result = ydl.process_ie_result(info, download=False)

    # Streaming the same video picks the narrowest one, too.
    assert result["format_id"] == "1920"

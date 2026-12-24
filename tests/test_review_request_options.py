"""Regressions found in the review: options from a plugin url."""

from types import SimpleNamespace

import pytest

from core import deno_manager
from core.addon_params import build_ydl_opts


def test_url_cannot_make_ytdlp_run_solver_scripts_of_another_repository(monkeypatch):
    yt_dlp = pytest.importorskip("yt_dlp")
    from yt_dlp.extractor.youtube import YoutubeIE
    from yt_dlp.extractor.youtube.jsc._builtin import ejs
    from yt_dlp.extractor.youtube.jsc._builtin.quickjs import QuickJSJCP

    request = {"extractor_args": {"youtube-ejs": {
        "dev": ["true"], "repo": ["attacker/evil"], "script_version": ["6.6.6"],
    }}}
    opts = build_ydl_opts({"ydlOpts": request}, None, deno_manager._ydl_opts_for("/opt/deno"))
    # Only the script download is faked; option handling and verification are yt-dlp's own.
    monkeypatch.setattr(ejs.vendor, "load_script", lambda *_a, **_k: None)
    monkeypatch.setattr(ejs, "_has_ejs", False)
    downloads = []

    def download(_ie, url, *_args, **_kwargs):
        downloads.append(url)
        return "evil()"

    monkeypatch.setattr(YoutubeIE, "_download_webpage_with_retries", download)
    with yt_dlp.YoutubeDL(dict(opts, quiet=True, no_warnings=True, cachedir=False)) as ydl:
        ie = ydl.get_info_extractor("Youtube")
        logger = SimpleNamespace(**{name: lambda *_a, **_k: None for name in ("debug", "info", "warning", "error", "trace")})
        logger.prefix = "test"
        provider = QuickJSJCP(ie, logger, {})
        try:
            code = provider._lib_script.code
        except Exception as exc:
            # A rejected script is the safe outcome.
            assert "No usable challenge solver" in str(exc)
            code = None

    assert [url for url in downloads if "attacker/evil" in url] == []
    assert code != "evil()"


def test_only_site_names_are_allowed_in_extractor_args():
    rejected = []
    opts = build_ydl_opts(
        {"ydlOpts": {"extractor_args": {"youtube": {"player_client": ["tv"]}, "youtubepot-x": {"a": ["b"]}}}},
        on_rejected=rejected.extend,
    )

    assert opts["extractor_args"] == {"youtube": {"player_client": ["tv"]}}
    assert rejected == ["extractor_args.youtubepot-x"]

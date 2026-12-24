import pytest

from core.addon_params import (
    DEFAULT_DASH_HTTPD_IDLE_TIMEOUT_SECONDS,
    DEFAULT_DENO_VERSION,
    DEFAULT_JS_RUNTIME_MODE,
    MAX_DASH_HTTPD_IDLE_TIMEOUT_SECONDS,
    DEFAULT_MEDIA_DOWNLOAD_PATH,
    MIN_DASH_HTTPD_IDLE_TIMEOUT_SECONDS,
    DEFAULT_YTDLP_VERSION,
    parse_cli_paramstring,
    parse_query_params,
    resolve_queue_request,
    resolve_plugin_invocation,
    build_flat_playlist_item_url,
    resolve_playlist_item_title,
    build_ydl_opts,
    load_ytdlp_config_options,
    resolve_deno_settings,
    resolve_deno_opts,
    resolve_js_runtime_opts,
    resolve_quickjs_opts,
    resolve_dash_httpd_idle_timeout,
    resolve_avoided_video_codecs,
    resolve_max_resolution,
    resolve_media_download_settings,
    resolve_local_ytdlp_config_path,
    resolve_ytdlp_config_location,
    resolve_ytdlp_settings,
    resolve_ytdlp_source,
)


def test_parse_cli_paramstring_without_additional_options():
    parsed = parse_cli_paramstring("?https://example.com/video")

    assert parsed == {
        "url": "https://example.com/video",
        "ydlOpts": {},
    }


def test_parse_cli_paramstring_with_additional_options():
    parsed = parse_cli_paramstring('?https://example.com/video {"ydlOpts": {"extract_flat": "in_playlist"}}')

    assert parsed == {
        "url": "https://example.com/video",
        "ydlOpts": {"extract_flat": "in_playlist"},
    }


def test_parse_cli_paramstring_with_query_params_and_yt_dlp_options():
    parsed = parse_cli_paramstring(
        "?url=https%3A%2F%2Fexample.com%2Fvideo&yt-dlp-options=%7B%22format%22%3A%22best%22%7D"
    )

    assert parsed == {
        "url": "https://example.com/video",
        "ydlOpts": {"format": "best"},
    }


def test_parse_cli_paramstring_with_query_params_and_legacy_ydlopts():
    parsed = parse_cli_paramstring(
        "?url=https%3A%2F%2Fexample.com%2Fvideo&ydlOpts=%7B%22format%22%3A%22best%22%7D"
    )

    assert parsed == {
        "url": "https://example.com/video",
        "ydlOpts": {"format": "best"},
    }


def test_parse_query_params_extracts_query_before_ydl_opts_json():
    parsed = parse_query_params('?action=queue&url=https%3A%2F%2Fexample.com%2Fv%3Fa%3D1%26b%3D2 {"ydlOpts": {"format": "best"}}')

    assert parsed == {
        "action": ["queue"],
        "url": ["https://example.com/v?a=1&b=2"],
    }


def test_parse_query_params_ignores_query_of_legacy_raw_url():
    assert parse_query_params("?https://example.com/redirect?id=1&url=https://other.example/x") == {}
    assert parse_query_params("?https://example.com/v?action=queue&url=x") == {}


def test_resolve_plugin_invocation_uses_safe_defaults_for_missing_args():
    invocation = resolve_plugin_invocation([])

    assert invocation == {
        "url": "",
        "handle": 0,
        "paramstring": "",
    }


def test_resolve_plugin_invocation_parses_handle_and_paramstring():
    invocation = resolve_plugin_invocation(["plugin://plugin.video.sendtokodi", "7", "?url=test"])

    assert invocation == {
        "url": "plugin://plugin.video.sendtokodi",
        "handle": 7,
        "paramstring": "?url=test",
    }


def test_resolve_plugin_invocation_falls_back_when_handle_is_invalid():
    invocation = resolve_plugin_invocation(["plugin://plugin.video.sendtokodi", "oops"])

    assert invocation == {
        "url": "plugin://plugin.video.sendtokodi",
        "handle": 0,
        "paramstring": "",
    }


def test_parse_cli_paramstring_keeps_legacy_url_with_url_query_param():
    params = parse_cli_paramstring("?https://example.com/redirect?id=1&url=https://other.example/x")

    assert params == {
        "url": "https://example.com/redirect?id=1&url=https://other.example/x",
        "ydlOpts": {},
    }


def test_resolve_queue_request_reads_title():
    request = resolve_queue_request("?action=queue&url=https%3A%2F%2Fexample.com%2Fvideo&title=My%20Video")

    assert request == {
        "url": "https://example.com/video",
        "title": "My Video",
    }


def test_resolve_queue_request_supports_optional_title():
    request = resolve_queue_request("?action=queue&url=https%3A%2F%2Fexample.com%2Fvideo")

    assert request == {
        "url": "https://example.com/video",
        "title": None,
    }


def test_resolve_queue_request_returns_none_for_non_queue_actions():
    assert resolve_queue_request("?action=play&url=https%3A%2F%2Fexample.com%2Fvideo") is None


def test_resolve_queue_request_supports_short_action_alias_and_title_alias():
    request = resolve_queue_request("?action=q&url=https%3A%2F%2Fexample.com%2Fvideo&name=Alias%20Title")

    assert request == {
        "url": "https://example.com/video",
        "title": "Alias Title",
    }


def test_build_flat_playlist_item_url_without_additional_params():
    item_url = build_flat_playlist_item_url(
        "plugin://plugin.video.sendtokodi",
        "https://example.com/video",
        "?https://example.com/input",
    )

    assert item_url == "plugin://plugin.video.sendtokodi?https://example.com/video"


def test_build_flat_playlist_item_url_with_additional_params():
    item_url = build_flat_playlist_item_url(
        "plugin://plugin.video.sendtokodi",
        "https://example.com/video",
        '?https://example.com/input {"ydlOpts": {"extract_flat": "in_playlist"}}',
    )

    assert item_url == (
        'plugin://plugin.video.sendtokodi?https://example.com/video  '
        '{"ydlOpts": {"extract_flat": "in_playlist"}}'
    )


def test_build_flat_playlist_item_url_with_query_yt_dlp_options():
    item_url = build_flat_playlist_item_url(
        "plugin://plugin.video.sendtokodi",
        "https://example.com/video",
        "?url=https%3A%2F%2Fexample.com%2Finput&yt-dlp-options=%7B%22format%22%3A%22best%22%7D",
    )

    assert item_url == (
        "plugin://plugin.video.sendtokodi"
        "?url=https%3A%2F%2Fexample.com%2Fvideo&yt-dlp-options=%7B%22format%22%3A%22best%22%7D"
    )


def test_build_flat_playlist_item_url_with_query_legacy_ydlopts():
    item_url = build_flat_playlist_item_url(
        "plugin://plugin.video.sendtokodi",
        "https://example.com/video",
        "?url=https%3A%2F%2Fexample.com%2Finput&ydlOpts=%7B%22format%22%3A%22best%22%7D",
    )

    assert item_url == (
        "plugin://plugin.video.sendtokodi"
        "?url=https%3A%2F%2Fexample.com%2Fvideo&ydlOpts=%7B%22format%22%3A%22best%22%7D"
    )


def test_resolve_playlist_item_title_prefers_title_when_present():
    assert resolve_playlist_item_title({"title": "My Video", "url": "https://example.com"}) == "My Video"


def test_resolve_playlist_item_title_falls_back_to_url():
    assert resolve_playlist_item_title({"url": "https://example.com"}) == "https://example.com"


def test_build_ydl_opts_includes_extract_flat_and_params_opts():
    opts = build_ydl_opts({"ydlOpts": {"format": "best"}})

    assert opts == {
        "extract_flat": "in_playlist",
        "format": "best",
    }


def test_build_ydl_opts_merges_deno_opts_when_present():
    opts = build_ydl_opts(
        {"ydlOpts": {"format": "best"}},
        deno_opts={"js_runtimes": {"deno": {"path": "/usr/bin/deno"}}},
    )

    assert opts == {
        "extract_flat": "in_playlist",
        "format": "best",
        "js_runtimes": {"deno": {"path": "/usr/bin/deno"}},
    }


def test_build_ydl_opts_merges_global_options_before_request_options():
    opts = build_ydl_opts(
        {"ydlOpts": {"format": "best", "socket_timeout": 10}},
        additional_opts={"cookiefile": "/tmp/cookies.txt", "socket_timeout": 30},
    )

    assert opts == {
        "extract_flat": "in_playlist",
        "cookiefile": "/tmp/cookies.txt",
        "format": "best",
        "socket_timeout": 10,
    }
def test_resolve_ytdlp_config_location_strips_setting_value():
    def get_setting(_handle, name):
        if name == "ytdlp_config_location":
            return " /tmp/yt-dlp.conf "
        return ""

    assert resolve_ytdlp_config_location(1, get_setting) == "/tmp/yt-dlp.conf"


def test_resolve_ytdlp_config_location_returns_empty_when_unset():
    assert resolve_ytdlp_config_location(1, lambda _handle, _name: None) == ""


def test_resolve_local_ytdlp_config_path_keeps_local_paths():
    copied = []

    path = resolve_local_ytdlp_config_path(
        "special://profile/yt-dlp.conf",
        lambda value: value.replace("special://profile", "/home/kodi/.kodi/userdata"),
        lambda source, destination: copied.append((source, destination)) or True,
        "special://profile/copy.conf",
    )

    assert path == "/home/kodi/.kodi/userdata/yt-dlp.conf"
    assert copied == []


def test_resolve_local_ytdlp_config_path_copies_network_paths():
    copied = []

    path = resolve_local_ytdlp_config_path(
        "smb://nas/share/yt-dlp.conf",
        lambda value: value.replace("special://profile", "/home/kodi/.kodi/userdata"),
        lambda source, destination: copied.append((source, destination)) or True,
        "special://profile/copy.conf",
    )

    assert path == "/home/kodi/.kodi/userdata/copy.conf"
    assert copied == [("smb://nas/share/yt-dlp.conf", "special://profile/copy.conf")]


def test_resolve_local_ytdlp_config_path_rejects_failed_copy():
    try:
        resolve_local_ytdlp_config_path(
            "smb://nas/share/yt-dlp.conf",
            lambda value: value,
            lambda _source, _destination: False,
            "special://profile/copy.conf",
        )
        raise AssertionError("Expected ValueError")
    except ValueError as exc:
        assert "smb://nas/share/yt-dlp.conf" in str(exc)


class _ParsedOptions(object):
    def __init__(self, ydl_opts):
        self.ydl_opts = ydl_opts


def test_load_ytdlp_config_options_returns_empty_without_location():
    def parse_options(_args):
        raise AssertionError("parse_options must not be called")

    assert load_ytdlp_config_options("", parse_options) == {}


def test_load_ytdlp_config_options_keeps_only_options_changed_by_config():
    seen = []
    defaults = {"extract_flat": "discard_in_playlist", "socket_timeout": None, "retries": 10}

    def parse_options(args):
        seen.append(args)
        if "--config-locations" in args:
            return _ParsedOptions(dict(defaults, socket_timeout=10.0, cookiefile="/tmp/cookies.txt"))
        return _ParsedOptions(dict(defaults))

    opts = load_ytdlp_config_options("/tmp/yt-dlp.conf", parse_options)

    assert seen == [
        ["--ignore-config"],
        ["--ignore-config", "--config-locations", "/tmp/yt-dlp.conf"],
    ]
    assert opts == {"socket_timeout": 10.0, "cookiefile": "/tmp/cookies.txt"}


def test_load_ytdlp_config_options_does_not_override_plugin_extract_flat(tmp_path):
    yt_dlp = pytest.importorskip("yt_dlp")
    config_path = tmp_path / "yt-dlp.conf"
    config_path.write_text("--socket-timeout 10\n")

    opts = load_ytdlp_config_options(str(config_path), yt_dlp.parse_options)

    assert opts == {"socket_timeout": 10.0}
    assert build_ydl_opts({"ydlOpts": {}}, opts)["extract_flat"] == "in_playlist"


def test_load_ytdlp_config_options_rejects_missing_parser():
    try:
        load_ytdlp_config_options("/tmp/yt-dlp.conf", None)
        raise AssertionError("Expected ValueError")
    except ValueError as exc:
        assert "unavailable" in str(exc)


def test_resolve_deno_opts_always_uses_default_version():
    def get_setting(_handle, name):
        if name == "deno_autodownload":
            return "false"
        if name == "deno_version":
            return "v2.7.5"
        return ""

    opts = resolve_deno_opts(
        1,
        get_setting,
        lambda auto_download, requested_version: {
            "auto_update": auto_download,
            "requested_version": requested_version,
        },
    )

    assert opts == {
        "auto_update": False,
        "requested_version": DEFAULT_DENO_VERSION,
    }


def test_resolve_deno_opts_uses_autodownload_setting_when_enabled():
    def get_setting(_handle, name):
        if name == "deno_autodownload":
            return "false"
        return ""

    opts = resolve_deno_opts(
        1,
        get_setting,
        lambda auto_download, requested_version: {
            "auto_update": auto_download,
            "requested_version": requested_version,
        },
    )

    assert opts == {
        "auto_update": False,
        "requested_version": DEFAULT_DENO_VERSION,
    }


def test_resolve_deno_settings_reads_all_values():
    def get_setting(_handle, name):
        if name == "deno_autodownload":
            return "false"
        if name == "deno_version":
            return "v2.7.4"
        return ""

    settings = resolve_deno_settings(1, get_setting)

    assert settings == {
        "auto_update": False,
        "version": DEFAULT_DENO_VERSION,
    }


def test_resolve_deno_opts_forces_latest_when_auto_update_enabled():
    def get_setting(_handle, name):
        if name == "deno_autodownload":
            return "true"
        if name == "deno_version":
            return "v2.7.5"
        return ""

    opts = resolve_deno_opts(
        1,
        get_setting,
        lambda auto_download, requested_version: {
            "auto_update": auto_download,
            "requested_version": requested_version,
        },
    )

    assert opts == {
        "auto_update": True,
        "requested_version": DEFAULT_DENO_VERSION,
    }


def test_resolve_quickjs_opts_returns_empty_when_path_missing():
    def get_setting(_handle, name):
        if name == "quickjs_path":
            return ""
        return ""

    opts = resolve_quickjs_opts(1, get_setting)

    assert opts == {}


def test_resolve_quickjs_opts_returns_expected_opts_when_enabled_and_valid_path():
    def get_setting(_handle, name):
        if name == "quickjs_path":
            return "/storage/downloads/qjs"
        return ""

    opts = resolve_quickjs_opts(
        1,
        get_setting,
        path_exists=lambda _path: True,
        is_executable=lambda _path, _flag: True,
    )

    assert opts == {
        "js_runtimes": {"quickjs": {"path": "/storage/downloads/qjs"}},
        "remote_components": {"ejs:github"},
    }


def test_resolve_js_runtime_opts_mode_deno_prefers_deno():
    def get_setting(_handle, name):
        if name == "js_runtime_mode":
            return "deno"
        if name == "deno_autodownload":
            return "false"
        if name == "deno_version":
            return ""
        if name == "quickjs_path":
            return "/storage/downloads/qjs"
        return ""

    opts = resolve_js_runtime_opts(
        1,
        get_setting,
        lambda auto_download, requested_version: {
            "js_runtimes": {"deno": {"path": "/usr/bin/deno"}},
            "requested_version": requested_version,
            "auto_download": auto_download,
        },
        get_machine=lambda: "armv7l",
        path_exists=lambda _path: True,
        is_executable=lambda _path, _flag: True,
    )

    assert opts["js_runtimes"] == {"deno": {"path": "/usr/bin/deno"}}


def test_resolve_js_runtime_opts_mode_quickjs_prefers_quickjs():
    def get_setting(_handle, name):
        if name == "js_runtime_mode":
            return "quickjs"
        if name == "deno_autodownload":
            return "true"
        if name == "deno_version":
            return ""
        if name == "quickjs_path":
            return "/storage/downloads/qjs"
        return ""

    opts = resolve_js_runtime_opts(
        1,
        get_setting,
        lambda **_kwargs: {"js_runtimes": {"deno": {"path": "/usr/bin/deno"}}},
        get_machine=lambda: "x86_64",
        path_exists=lambda _path: True,
        is_executable=lambda _path, _flag: True,
    )

    assert opts == {
        "js_runtimes": {"quickjs": {"path": "/storage/downloads/qjs"}},
        "remote_components": {"ejs:github"},
    }


def test_resolve_js_runtime_opts_mode_quickjs_does_not_call_deno():
    def get_setting(_handle, name):
        if name == "js_runtime_mode":
            return "quickjs"
        if name == "quickjs_path":
            return "/storage/downloads/qjs"
        return ""

    def fail_if_called(**_kwargs):
        raise AssertionError("deno resolver should not run in quickjs mode")

    opts = resolve_js_runtime_opts(
        1,
        get_setting,
        fail_if_called,
        get_machine=lambda: "x86_64",
        path_exists=lambda _path: True,
        is_executable=lambda _path, _flag: True,
    )

    assert opts == {
        "js_runtimes": {"quickjs": {"path": "/storage/downloads/qjs"}},
        "remote_components": {"ejs:github"},
    }


def test_resolve_js_runtime_opts_auto_prefers_quickjs_on_armv7():
    def get_setting(_handle, name):
        if name == "js_runtime_mode":
            return "auto"
        if name == "deno_autodownload":
            return "true"
        if name == "deno_version":
            return ""
        if name == "quickjs_path":
            return "/storage/downloads/qjs"
        return ""

    opts = resolve_js_runtime_opts(
        1,
        get_setting,
        lambda **_kwargs: {"js_runtimes": {"deno": {"path": "/usr/bin/deno"}}},
        get_machine=lambda: "armv7l",
        path_exists=lambda _path: True,
        is_executable=lambda _path, _flag: True,
    )

    assert opts == {
        "js_runtimes": {"quickjs": {"path": "/storage/downloads/qjs"}},
        "remote_components": {"ejs:github"},
    }


def test_resolve_js_runtime_opts_auto_falls_back_to_deno_when_quickjs_missing():
    def get_setting(_handle, name):
        if name == "js_runtime_mode":
            return "auto"
        if name == "deno_autodownload":
            return "false"
        if name == "deno_version":
            return "v2.7.5"
        if name == "quickjs_path":
            return ""
        return ""

    opts = resolve_js_runtime_opts(
        1,
        get_setting,
        lambda auto_download, requested_version: {
            "js_runtimes": {"deno": {"path": "/usr/bin/deno"}},
            "requested_version": requested_version,
            "auto_download": auto_download,
        },
        get_machine=lambda: "armv7l",
    )

    assert opts["js_runtimes"] == {"deno": {"path": "/usr/bin/deno"}}


def test_resolve_js_runtime_opts_invalid_mode_defaults_to_auto():
    def get_setting(_handle, name):
        if name == "js_runtime_mode":
            return "invalid"
        if name == "deno_autodownload":
            return "false"
        if name == "deno_version":
            return ""
        if name == "quickjs_path":
            return ""
        return ""

    opts = resolve_js_runtime_opts(
        1,
        get_setting,
        lambda **_kwargs: {},
        get_machine=lambda: "x86_64",
    )

    assert DEFAULT_JS_RUNTIME_MODE == "auto"
    assert opts == {}


def test_resolve_js_runtime_opts_disabled_returns_empty_even_when_runtimes_exist():
    def get_setting(_handle, name):
        if name == "js_runtime_mode":
            return "disabled"
        if name == "deno_autodownload":
            return "true"
        if name == "deno_version":
            return ""
        if name == "quickjs_path":
            return "/storage/downloads/qjs"
        return ""

    opts = resolve_js_runtime_opts(
        1,
        get_setting,
        lambda **_kwargs: {"js_runtimes": {"deno": {"path": "/usr/bin/deno"}}},
        get_machine=lambda: "armv7l",
        path_exists=lambda _path: True,
        is_executable=lambda _path, _flag: True,
    )

    assert opts == {}


def test_resolve_media_download_settings_defaults_to_disabled_and_default_path():
    def get_setting(_handle, name):
        if name == "media_autodownload":
            return "false"
        if name == "media_download_path":
            return ""
        return ""

    settings = resolve_media_download_settings(1, get_setting)

    assert settings == {
        "enabled": False,
        "path": DEFAULT_MEDIA_DOWNLOAD_PATH,
    }


def test_resolve_media_download_settings_uses_custom_path_when_set():
    def get_setting(_handle, name):
        if name == "media_autodownload":
            return "true"
        if name == "media_download_path":
            return "/tmp/sendtokodi-downloads"
        return ""

    settings = resolve_media_download_settings(1, get_setting)

    assert settings == {
        "enabled": True,
        "path": "/tmp/sendtokodi-downloads",
    }


def test_resolve_ytdlp_settings_uses_defaults_when_version_empty():
    def get_setting(_handle, name):
        if name == "ytdlp_autodownload":
            return "true"
        if name == "ytdlp_version":
            return ""
        return ""

    settings = resolve_ytdlp_settings(1, get_setting)

    assert settings == {
        "auto_update": True,
        "version": DEFAULT_YTDLP_VERSION,
        "source": "stable",
    }


def test_resolve_ytdlp_settings_reads_all_values():
    def get_setting(_handle, name):
        if name == "ytdlp_autodownload":
            return "false"
        if name == "ytdlp_version":
            return "2026.03.26"
        if name == "ytdlp_source":
            return "nightly"
        return ""

    settings = resolve_ytdlp_settings(1, get_setting)

    assert settings == {
        "auto_update": False,
        "version": DEFAULT_YTDLP_VERSION,
        "source": "nightly",
    }


def test_resolve_ytdlp_source_falls_back_to_stable_for_unknown_values():
    def get_setting(_handle, name):
        return "banana" if name == "ytdlp_source" else ""

    assert resolve_ytdlp_source(1, get_setting) == "stable"


def test_resolve_ytdlp_source_accepts_nightly():
    def get_setting(_handle, name):
        return "nightly" if name == "ytdlp_source" else ""

    assert resolve_ytdlp_source(1, get_setting) == "nightly"


def test_resolve_dash_httpd_idle_timeout_uses_default_when_missing():
    value = resolve_dash_httpd_idle_timeout(1, lambda _handle, _name: "")

    assert value == DEFAULT_DASH_HTTPD_IDLE_TIMEOUT_SECONDS


def test_resolve_dash_httpd_idle_timeout_uses_default_when_invalid():
    value = resolve_dash_httpd_idle_timeout(1, lambda _handle, _name: "abc")

    assert value == DEFAULT_DASH_HTTPD_IDLE_TIMEOUT_SECONDS


def test_resolve_dash_httpd_idle_timeout_clamps_to_minimum():
    value = resolve_dash_httpd_idle_timeout(1, lambda _handle, _name: "1")

    assert value == MIN_DASH_HTTPD_IDLE_TIMEOUT_SECONDS


def test_resolve_dash_httpd_idle_timeout_clamps_to_maximum():
    value = resolve_dash_httpd_idle_timeout(1, lambda _handle, _name: "9999")

    assert value == MAX_DASH_HTTPD_IDLE_TIMEOUT_SECONDS


def test_resolve_dash_httpd_idle_timeout_accepts_valid_integer():
    value = resolve_dash_httpd_idle_timeout(1, lambda _handle, _name: "180")

    assert value == 180


def test_resolve_max_resolution_uses_strict_limit():
    assert resolve_max_resolution(1, lambda _handle, _name: "1280") == (1280, True)


def test_resolve_max_resolution_unlimited():
    assert resolve_max_resolution(1, lambda _handle, _name: "-1") == (7680, False)


def test_resolve_max_resolution_falls_back_to_default_when_invalid():
    assert resolve_max_resolution(1, lambda _handle, _name: "") == (1920, True)
    assert resolve_max_resolution(1, lambda _handle, _name: "abc") == (1920, True)
    assert resolve_max_resolution(1, lambda _handle, _name: None) == (1920, True)


def test_resolve_avoided_video_codecs_parses_the_setting():
    values = {'avoid_video_codecs': ' av01 , HEVC '}

    assert resolve_avoided_video_codecs('handle', lambda _handle, key: values.get(key, '')) == ('av01', 'hevc')


def test_resolve_avoided_video_codecs_is_empty_by_default():
    assert resolve_avoided_video_codecs('handle', lambda _handle, _key: '') == ()


def test_resolve_avoided_video_codecs_treats_none_as_no_filtering():
    assert resolve_avoided_video_codecs('handle', lambda _handle, _key: 'none') == ()


@pytest.mark.parametrize("name", [
    "postprocessors", "netrc_cmd", "cookiefile", "cookiesfrombrowser", "paths", "outtmpl", "external_downloader",
    "print_to_file", "download_archive", "cachedir", "enable_file_urls", "js_runtimes", "remote_components",
    "ffmpeg_location", "plugin_dirs",
])
def test_build_ydl_opts_drops_url_options_that_reach_the_device(name):
    rejected = []

    opts = build_ydl_opts({"ydlOpts": {name: "x", "username": "u"}}, on_rejected=rejected.extend)

    assert opts == {"extract_flat": "in_playlist", "username": "u"}
    assert rejected == [name]


def test_build_ydl_opts_keeps_all_options_of_the_config_file():
    config = {"postprocessors": [{"key": "Exec"}], "cookiefile": "/c.txt"}

    assert build_ydl_opts({"ydlOpts": {"cookiefile": "/evil"}}, config) == dict(config, extract_flat="in_playlist")


def test_queue_item_url_keeps_the_yt_dlp_options():
    from core.addon_params import build_queue_item_url

    paramstring = "?action=queue&url=https%3A%2F%2Fx.invalid%2Fa%3Fb%3D1&yt-dlp-options=%7B%22username%22%3A%22u%22%7D"

    item_url = build_queue_item_url("plugin://p/", "https://x.invalid/a?b=1", paramstring)

    parsed = parse_cli_paramstring(item_url[len("plugin://p/"):])
    assert parsed == {"url": "https://x.invalid/a?b=1", "ydlOpts": {"username": "u"}}


def test_queue_item_url_without_options_keeps_the_plain_form():
    from core.addon_params import build_queue_item_url

    assert build_queue_item_url("plugin://p/", "https://x.invalid/a", "?action=queue&url=x") == (
        "plugin://p/?https://x.invalid/a"
    )


def test_quickjs_path_is_translated_and_must_be_a_file(tmp_path):
    binary = tmp_path / "qjs"
    binary.write_text("")
    binary.chmod(0o755)

    def resolve(path):
        return resolve_quickjs_opts(
            1, lambda _handle, _name: path, translate_path=lambda p: p.replace("special://home", str(tmp_path))
        )

    assert resolve("special://home/qjs")["js_runtimes"] == {"quickjs": {"path": str(binary)}}
    assert resolve("special://home") == {}


@pytest.mark.parametrize("url, opts, expected", [
    ("https://x.invalid/list", {}, {"playlistend": 200}),
    ("https://x.invalid/watch?v=a&list=b", {}, {}),
    ("https://x.invalid/list", {"playlist_items": "5-"}, {"playlist_items": "5-"}),
])
def test_limit_playlist_opts(url, opts, expected):
    from core.addon_params import limit_playlist_opts

    assert limit_playlist_opts(opts, url, 200) == expected
    assert limit_playlist_opts(opts, url, 0) == opts


@pytest.mark.parametrize("strict, avoided, can_merge, expected", [
    (True, ("av01",), True, (
        "bv*[width<=?1920][vcodec!^=?av01]+ba/b[width<=?1920][vcodec!^=?av01]"
        "/bv*[width<=?1920]+ba/b[width<=?1920]/bv*+ba/b"
    )),
    (True, (), False, "b[width<=?1920]/b/bv*+ba"),
    (False, ("not a codec]",), True, "bv*+ba/b"),
])
def test_build_download_format(strict, avoided, can_merge, expected):
    from core.addon_params import build_download_format

    assert build_download_format(1920, strict, avoided, can_merge) == expected

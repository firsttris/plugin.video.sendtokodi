import json
import os
import platform
import re
import urllib.parse

from core.ytdlp_manager import normalize_source


DEFAULT_MEDIA_DOWNLOAD_PATH = 'special://profile/addon_data/plugin.video.sendtokodi/downloads'
DEFAULT_YTDLP_VERSION = 'latest'
DEFAULT_DENO_VERSION = 'latest'
DEFAULT_JS_RUNTIME_MODE = 'auto'
DEFAULT_DASH_HTTPD_IDLE_TIMEOUT_SECONDS = 120
DEFAULT_MAX_RESOLUTION = 1920
DEFAULT_PLAYLIST_LIMIT = 200
# -1 lifts the strict limit; the width is then only a preference.
UNLIMITED_MAX_RESOLUTION = -1
UNLIMITED_MAX_WIDTH = 7680
MIN_DASH_HTTPD_IDLE_TIMEOUT_SECONDS = 10
MAX_DASH_HTTPD_IDLE_TIMEOUT_SECONDS = 600
YT_DLP_OPTIONS_QUERY_PARAM = 'yt-dlp-options'
LEGACY_YDL_OPTS_QUERY_PARAM = 'ydlOpts'

# yt-dlp options a plugin url may set. The url can come from anywhere (a playlist or
# STRM file, another add-on, the network), so it only gets options that shape the
# request or the stream choice. Options that run programs, read or write local files
# or load code (postprocessors, netrc_cmd, cookiefile, outtmpl, ...) stay reserved for
# the yt-dlp config file, which the user picks in the settings.
REQUEST_YDL_OPTS = frozenset((
    # Login
    'username', 'password', 'videopassword', 'ap_mso', 'ap_username', 'ap_password',
    # Network
    'http_headers', 'proxy', 'geo_verification_proxy', 'geo_bypass', 'geo_bypass_country',
    'geo_bypass_ip_block', 'socket_timeout', 'source_address', 'nocheckcertificate',
    'legacyserverconnect', 'prefer_insecure', 'retries', 'extractor_retries',
    'fragment_retries', 'sleep_interval_requests',
    # Extraction
    'extractor_args', 'extract_flat', 'default_search', 'age_limit', 'noplaylist',
    'playlist_items', 'playliststart', 'playlistend', 'playlistreverse', 'playlistrandom',
    'lazy_playlist', 'ignore_no_formats_error', 'allow_unplayable_formats',
    # Stream choice
    'format', 'format_sort', 'format_sort_force', 'prefer_free_formats', 'check_formats',
    'writesubtitles', 'writeautomaticsub', 'subtitleslangs', 'subtitlesformat',
    'youtube_include_dash_manifest', 'youtube_include_hls_manifest',
))

_EXTRACTOR_NAME = re.compile(r'[A-Za-z0-9_]+')


def _parse_ydl_opts_json(raw_value):
    if not raw_value:
        return {}

    parsed = json.loads(raw_value)
    if not isinstance(parsed, dict):
        raise ValueError('yt-dlp options must be a JSON object')
    return parsed


def _resolve_ydl_opts_from_query_params(parsed_query):
    ydl_options_raw = parsed_query.get(YT_DLP_OPTIONS_QUERY_PARAM, [None])[0]
    if ydl_options_raw is None:
        ydl_options_raw = parsed_query.get(LEGACY_YDL_OPTS_QUERY_PARAM, [None])[0]
    return _parse_ydl_opts_json(ydl_options_raw)


def parse_cli_paramstring(paramstring):
    parsed_query = parse_query_params(paramstring)
    query_url = parsed_query.get('url', [None])[0]
    if query_url:
        return {
            'url': query_url,
            'ydlOpts': _resolve_ydl_opts_from_query_params(parsed_query),
        }

    additional_params_index = paramstring.find(' ')
    if additional_params_index == -1:
        return {'url': paramstring[1:], 'ydlOpts': {}}

    additional_params = json.loads(paramstring[additional_params_index:])
    return {
        'url': paramstring[1:additional_params_index],
        'ydlOpts': additional_params['ydlOpts'],
    }


def parse_query_params(paramstring):
    if not paramstring or not paramstring.startswith("?"):
        return {}

    query_part = paramstring[1:]
    if " " in query_part:
        query_part = query_part.split(" ", 1)[0]
    # Legacy format "?<raw url>": the target url's own query (e.g. "&url=...")
    # must not be mistaken for plugin parameters.
    first_key = query_part.split("&", 1)[0].split("=", 1)[0]
    if "/" in first_key or ":" in first_key:
        return {}
    return urllib.parse.parse_qs(query_part)


def resolve_plugin_invocation(argv):
    values = list(argv or [])
    plugin_url = values[0] if len(values) > 0 else ''

    try:
        handle = int(values[1]) if len(values) > 1 else 0
    except (TypeError, ValueError):
        handle = 0

    paramstring = values[2] if len(values) > 2 and values[2] is not None else ''

    return {
        'url': plugin_url,
        'handle': handle,
        'paramstring': paramstring,
    }


def resolve_queue_request(paramstring):
    parsed = parse_query_params(paramstring)
    action = parsed.get("action", [None])[0]
    if action not in ("queue", "q"):
        return None

    target_url = parsed.get("url", [None])[0]
    if not target_url:
        return None

    return {
        "url": target_url,
        "title": parsed.get("title", parsed.get("name", [None]))[0],
    }


def build_queue_item_url(plugin_url, target_url, paramstring):
    """Return the plugin url of a queued item; yt-dlp options of the request stay attached."""
    parsed_query = parse_query_params(paramstring)
    if parsed_query.get(YT_DLP_OPTIONS_QUERY_PARAM) or parsed_query.get(LEGACY_YDL_OPTS_QUERY_PARAM):
        return build_flat_playlist_item_url(plugin_url, target_url, paramstring)
    return plugin_url + "?" + target_url


def build_flat_playlist_item_url(plugin_url, video_url, paramstring):
    parsed_query = parse_query_params(paramstring)
    if parsed_query.get('url', [None])[0]:
        query_items = [('url', video_url)]

        ydl_options_raw = parsed_query.get(YT_DLP_OPTIONS_QUERY_PARAM, [None])[0]
        ydl_options_param = YT_DLP_OPTIONS_QUERY_PARAM
        if ydl_options_raw is None:
            ydl_options_raw = parsed_query.get(LEGACY_YDL_OPTS_QUERY_PARAM, [None])[0]
            ydl_options_param = LEGACY_YDL_OPTS_QUERY_PARAM
        if ydl_options_raw is not None:
            query_items.append((ydl_options_param, ydl_options_raw))

        return plugin_url + '?' + urllib.parse.urlencode(query_items)

    list_item_url = plugin_url + "?" + video_url
    additional_params_index = paramstring.find(' ')
    if additional_params_index != -1:
        list_item_url = list_item_url + " " + paramstring[additional_params_index:]
    return list_item_url


def resolve_playlist_item_title(video):
    if 'title' in video:
        return video['title']
    return video['url']


def filter_request_ydl_opts(request_opts):
    """Split options from a plugin url into (allowed options, sorted rejected names)."""
    allowed = {key: value for key, value in request_opts.items() if key in REQUEST_YDL_OPTS}
    rejected = [str(key) for key in request_opts if key not in REQUEST_YDL_OPTS]
    extractor_args = allowed.get('extractor_args')
    if extractor_args is not None:
        extractor_args = extractor_args if isinstance(extractor_args, dict) else {}
        # Names with other characters address helpers instead of sites. "youtube-ejs", for
        # example, can load the JavaScript that yt-dlp runs from any repository.
        allowed['extractor_args'] = {
            name: value for name, value in extractor_args.items() if _EXTRACTOR_NAME.fullmatch(str(name))
        }
        rejected += [
            'extractor_args.{}'.format(name) for name in extractor_args if name not in allowed['extractor_args']
        ]
    return allowed, sorted(rejected)


def build_ydl_opts(parsed_params, additional_opts=None, deno_opts=None, on_rejected=None):
    """Merge defaults, config file options, url options and JavaScript runtime options.

    Url options outside REQUEST_YDL_OPTS are dropped; on_rejected gets their names.
    """
    ydl_opts = {'extract_flat': 'in_playlist'}
    if additional_opts:
        ydl_opts.update(additional_opts)
    request_opts, rejected = filter_request_ydl_opts(parsed_params.get('ydlOpts') or {})
    if rejected and on_rejected is not None:
        on_rejected(rejected)
    ydl_opts.update(request_opts)
    if deno_opts:
        ydl_opts.update(deno_opts)
    return ydl_opts


def limit_playlist_opts(ydl_opts, url, playlist_limit):
    """Let yt-dlp list only the first playlist_limit entries of a playlist.

    A url that names a video inside its playlist (v=...) is listed completely, since the
    video can be anywhere in it. Playlist options set by the user are kept.
    """
    user_options = ('playlist_items', 'playliststart', 'playlistend')
    if playlist_limit <= 0 or any(ydl_opts.get(name) is not None for name in user_options):
        return ydl_opts
    if ydl_opts.get('playlistreverse') or ydl_opts.get('playlistrandom'):
        # yt-dlp reorders after cutting, so the wanted start could be cut off.
        return ydl_opts
    if 'v' in urllib.parse.parse_qs(urllib.parse.urlparse(url).query):
        return ydl_opts
    return dict(ydl_opts, playlistend=playlist_limit)


def build_download_format(maxwidth, strict_max_resolution, avoided_video_codecs, can_merge):
    """Return the yt-dlp format for a download that follows the stream settings.

    Without ffmpeg yt-dlp cannot join separate video and audio, so files that contain
    both are preferred. Each preference falls back to whatever the site offers; the
    caller checks whether that result can be downloaded.
    """
    limits = '[width<=?{}]'.format(maxwidth) if strict_max_resolution else ''
    codecs = ''.join('[vcodec!^=?{}]'.format(codec) for codec in avoided_video_codecs if re.fullmatch(r'[\w.-]+', codec))
    best = ['bv*{0}+ba/b{0}', 'b{0}'][0 if can_merge else 1]
    choices = []
    for filters in (limits + codecs, limits, ''):
        choice = best.format(filters)
        if choice not in choices:
            choices.append(choice)
    if not can_merge:
        choices.append('bv*+ba')
    return '/'.join(choices)


def build_download_opts(maxwidth, strict_max_resolution, avoided_video_codecs, can_merge):
    """Return the yt-dlp options that make a download follow the stream settings."""
    opts = {'format': build_download_format(maxwidth, strict_max_resolution, avoided_video_codecs, can_merge)}
    if strict_max_resolution:
        # The widest format within the limit, or the narrowest one when all exceed it.
        opts['format_sort'] = ['width:{}'.format(maxwidth)]
    return opts


def resolve_ytdlp_config_location(handle, get_setting):
    return (get_setting(handle, 'ytdlp_config_location') or '').strip()


def resolve_local_ytdlp_config_path(location, translate_path, copy_file, local_copy_path):
    translated_location = translate_path(location)
    if '://' not in translated_location:
        return translated_location

    # yt-dlp can only open local files, so network sources (smb://, nfs://, ...) are copied first.
    if not copy_file(translated_location, local_copy_path):
        raise ValueError('could not copy yt-dlp config from {}'.format(location))
    return translate_path(local_copy_path)


def load_ytdlp_config_options(location, parse_options):
    if not location:
        return {}

    if not callable(parse_options):
        raise ValueError('yt-dlp config parsing is unavailable')

    # parse_options returns yt-dlp's complete CLI defaults, so only keep what the config file changes.
    # Otherwise CLI defaults (e.g. extract_flat) would override the plugin's own options.
    default_opts = parse_options(['--ignore-config']).ydl_opts
    config_opts = parse_options(['--ignore-config', '--config-locations', location]).ydl_opts
    return {
        key: value
        for key, value in config_opts.items()
        if key not in default_opts or default_opts[key] != value
    }


def resolve_deno_opts(handle, get_setting, get_deno_ydl_opts):
    auto_update = get_setting(handle, "deno_autodownload") == 'true'
    requested_version = DEFAULT_DENO_VERSION
    return get_deno_ydl_opts(auto_download=auto_update, requested_version=requested_version)


def _normalize_js_runtime_mode(mode):
    value = (mode or '').strip().lower()
    if value in ('auto', 'deno', 'quickjs', 'disabled'):
        return value
    return DEFAULT_JS_RUNTIME_MODE


def _is_armv7_machine(get_machine):
    try:
        machine = (get_machine() or '').strip().lower()
    except Exception:
        machine = ''

    # Common names include armv7l and armv7hl.
    return machine.startswith('armv7')


def resolve_js_runtime_mode(handle, get_setting):
    return _normalize_js_runtime_mode(get_setting(handle, 'js_runtime_mode'))


def resolve_quickjs_opts(
    handle,
    get_setting,
    path_exists=os.path.isfile,
    is_executable=os.access,
    access_flag=os.X_OK,
    translate_path=lambda path: path,
):
    quickjs_path = (get_setting(handle, 'quickjs_path') or '').strip()
    if quickjs_path:
        quickjs_path = translate_path(quickjs_path)
    if not quickjs_path:
        return {}
    if not path_exists(quickjs_path):
        return {}
    if not is_executable(quickjs_path, access_flag):
        return {}

    return {
        'js_runtimes': {'quickjs': {'path': quickjs_path}},
        'remote_components': {'ejs:github'},
    }


def resolve_js_runtime_opts(
    handle,
    get_setting,
    get_deno_ydl_opts,
    get_machine=platform.machine,
    path_exists=os.path.isfile,
    is_executable=os.access,
    access_flag=os.X_OK,
    translate_path=lambda path: path,
):
    runtime_mode = resolve_js_runtime_mode(handle, get_setting)

    if runtime_mode == 'disabled':
        return {}

    if runtime_mode == 'deno':
        return resolve_deno_opts(handle, get_setting, get_deno_ydl_opts)

    quickjs_opts = resolve_quickjs_opts(
        handle,
        get_setting,
        path_exists=path_exists,
        is_executable=is_executable,
        access_flag=access_flag,
        translate_path=translate_path,
    )

    if runtime_mode == 'quickjs':
        return quickjs_opts

    if _is_armv7_machine(get_machine) and quickjs_opts:
        return quickjs_opts

    deno_opts = resolve_deno_opts(handle, get_setting, get_deno_ydl_opts)
    if deno_opts:
        return deno_opts
    return quickjs_opts


def resolve_deno_settings(handle, get_setting):
    auto_update = get_setting(handle, "deno_autodownload") == 'true'
    return {
        'auto_update': auto_update,
        'version': DEFAULT_DENO_VERSION,
    }


def resolve_media_download_settings(handle, get_setting):
    enabled = get_setting(handle, "media_autodownload") == 'true'
    custom_path = get_setting(handle, "media_download_path")
    return {
        'enabled': enabled,
        'path': custom_path or DEFAULT_MEDIA_DOWNLOAD_PATH,
    }


def resolve_ytdlp_source(handle, get_setting):
    return normalize_source(get_setting(handle, "ytdlp_source"))


def resolve_ytdlp_settings(handle, get_setting):
    auto_update = get_setting(handle, "ytdlp_autodownload") == 'true'
    return {
        'auto_update': auto_update,
        'version': DEFAULT_YTDLP_VERSION,
        'source': resolve_ytdlp_source(handle, get_setting),
    }


def resolve_dash_httpd_idle_timeout(handle, get_setting):
    """Return the DASH manifest refresh delay in seconds, clamped to 10..600.

    The setting keeps its historic id (dash_httpd_idle_timeout) so existing user
    values survive. It no longer stops the local manifest server: after this many
    seconds without a request, the next request for a cached manifest
    regenerates it with fresh stream urls.
    """
    raw_value = (get_setting(handle, "dash_httpd_idle_timeout") or '').strip()
    if not raw_value:
        return DEFAULT_DASH_HTTPD_IDLE_TIMEOUT_SECONDS

    try:
        timeout_seconds = int(raw_value)
    except (TypeError, ValueError):
        return DEFAULT_DASH_HTTPD_IDLE_TIMEOUT_SECONDS

    if timeout_seconds < MIN_DASH_HTTPD_IDLE_TIMEOUT_SECONDS:
        return MIN_DASH_HTTPD_IDLE_TIMEOUT_SECONDS
    if timeout_seconds > MAX_DASH_HTTPD_IDLE_TIMEOUT_SECONDS:
        return MAX_DASH_HTTPD_IDLE_TIMEOUT_SECONDS
    return timeout_seconds


def resolve_avoided_video_codecs(handle, get_setting):
    """Return the DASH video codec prefixes to skip, from avoid_video_codecs.

    "none" (the default) means no filtering. The setting exists because what a player can
    decode depends on the device (a box whose VPU has no AV1 shows a black
    picture), and Kodi exposes no API to query it.
    """
    raw_value = (get_setting(handle, "avoid_video_codecs") or '').strip()
    if raw_value.lower() in ('', 'none'):
        return ()
    return tuple(entry.strip().lower() for entry in raw_value.split(',') if entry.strip())


def _resolve_language_list(raw_value):
    return tuple(entry.strip().lower() for entry in (raw_value or '').split(',') if entry.strip())


def resolve_subtitle_languages(handle, get_setting):
    """Return the subtitle languages to load; empty means all of them."""
    return _resolve_language_list(get_setting(handle, "subtitle_languages"))


def resolve_playlist_limit(handle, get_setting):
    """Return the most playlist entries to queue; 0 means no limit."""
    try:
        return max(0, int(get_setting(handle, "playlist_limit")))
    except (TypeError, ValueError):
        return DEFAULT_PLAYLIST_LIMIT


def resolve_max_resolution(handle, get_setting):
    """Return (maxwidth, strict_max_resolution) from the maxresolution setting."""
    raw_value = (get_setting(handle, "maxresolution") or '').strip()
    try:
        value = int(raw_value)
    except (TypeError, ValueError):
        value = DEFAULT_MAX_RESOLUTION

    if value < 0:
        return UNLIMITED_MAX_WIDTH, False
    return value, True

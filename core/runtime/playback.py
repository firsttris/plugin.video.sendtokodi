# -*- coding: utf-8 -*-
import importlib
import os
from concurrent.futures import ThreadPoolExecutor

import requests
import xbmc
import xbmcgui
import xbmcvfs

from core import dash_builder, resume, sponsorblock
from core.addon_params import build_flat_playlist_item_url, resolve_playlist_item_title
from core.localization import tr
from core.playback_selection import (
    append_headers_to_url,
    collect_subtitle_entries,
    collect_subtitle_urls,
    encode_inputstream_headers,
    filter_subtitle_languages,
    find_playlist_start_index,
    flatten_playlist_entries,
    limit_playlist_entries,
    resolve_effective_headers,
    resolve_start_index,
    resolve_starting_entry,
    select_playback_source,
    selection_log_messages,
    split_playlist_entries,
    queueable_playlist_entries,
    resolve_playlist_insert_position,
)
from core.subtitle_support import build_subtitle_file_name


_SUBTITLE_DOWNLOAD_TIMEOUT_SECONDS = 20
_SUBTITLE_DOWNLOAD_MAX_WORKERS = 6
# A playlist entry can be a playlist itself; follow that many levels to a video.
_MAX_PLAYLIST_NESTING = 3

_INPUTSTREAM_MIME_TYPES = {
    'hls': 'application/vnd.apple.mpegurl',
    'mpd': 'application/dash+xml',
    'ism': 'application/vnd.ms-sstr+xml',
}


def resolve_downloaded_file_path(result):
    requested_downloads = result.get("requested_downloads", [])
    for downloaded_item in requested_downloads:
        file_path = downloaded_item.get("filepath") or downloaded_item.get("filename")
        if file_path:
            return file_path

    if "_filename" in result:
        return result["_filename"]
    return None


def _subtitle_download_dir():
    return xbmcvfs.translatePath("special://profile/addon_data/plugin.video.sendtokodi/subtitles")


def _download_subtitle_file(subtitle_url, destination_path, http_headers):
    response = requests.get(subtitle_url, headers=http_headers or None, timeout=_SUBTITLE_DOWNLOAD_TIMEOUT_SECONDS)
    try:
        response.raise_for_status()
        with open(destination_path, 'wb') as subtitle_file:
            subtitle_file.write(response.content)
    finally:
        response.close()


def _resolve_subtitle_paths(subtitles, http_headers, log):
    subtitle_entries = collect_subtitle_entries(subtitles)
    if not subtitle_entries:
        return []

    subtitle_directory = _subtitle_download_dir()
    try:
        os.makedirs(subtitle_directory, exist_ok=True)
    except Exception as exc:
        log('Failed to create subtitle directory {}: {}'.format(subtitle_directory, exc), xbmc.LOGWARNING)
        return collect_subtitle_urls(subtitles)

    # Files left by the previous playback: when a download fails, a name built
    # from the language alone (e.g. 'English - en.srt') is reused as-is, so Kodi
    # displays the subtitles of another video. Start from an empty directory.
    try:
        for stale_name in os.listdir(subtitle_directory):
            try:
                os.remove(os.path.join(subtitle_directory, stale_name))
            except OSError:
                pass
    except OSError as exc:
        log('Failed to clear subtitle directory {}: {}'.format(subtitle_directory, exc), xbmc.LOGWARNING)

    # (url, local path or None); file names are assigned up front so they stay unique and stable.
    planned = []
    used_file_names = set()
    for subtitle_entry in subtitle_entries:
        subtitle_url = subtitle_entry.get('url')
        if not subtitle_url:
            continue

        if not subtitle_url.startswith(('http://', 'https://')):
            planned.append((subtitle_url, None))
            continue

        destination_path = os.path.join(
            subtitle_directory,
            build_subtitle_file_name(subtitle_entry, used_file_names=used_file_names),
        )
        planned.append((subtitle_url, destination_path))

    def resolve(item):
        subtitle_url, destination_path = item
        if destination_path is None:
            return subtitle_url
        try:
            _download_subtitle_file(subtitle_url, destination_path, http_headers)
            return destination_path
        except Exception as exc:
            log('Failed to download subtitle {}: {}'.format(subtitle_url, exc), xbmc.LOGWARNING)
            return subtitle_url

    downloads = sum(1 for _url, destination_path in planned if destination_path is not None)
    if downloads <= 1:
        return [resolve(item) for item in planned]

    # Playback waits for the subtitles; with many languages one-by-one adds up.
    with ThreadPoolExecutor(max_workers=min(downloads, _SUBTITLE_DOWNLOAD_MAX_WORKERS)) as executor:
        return list(executor.map(resolve, planned))


def _format_stream_option(format_info):
    format_label = format_info.get("format") or format_info.get("format_id") or "unknown"
    protocol = format_info.get("protocol") or "?"
    vcodec = format_info.get("vcodec") or "?"
    acodec = format_info.get("acodec") or "?"
    width = format_info.get("width")
    height = format_info.get("height")
    resolution = "{}x{}".format(width, height) if width and height else "?"
    return "{} | {} | {} / {} | {}".format(format_label, protocol, vcodec, acodec, resolution)


def _normalize_codec(codec):
    value = (codec or "").strip().lower()
    if value in ("", "none", "unknown", "null"):
        return "none"
    return value


def _infer_selected_stream_kind(result, selected_url):
    for format_info in reversed(result.get("formats", [])):
        if format_info.get("url") != selected_url:
            continue

        vcodec = _normalize_codec(format_info.get("vcodec"))
        acodec = _normalize_codec(format_info.get("acodec"))
        if vcodec == "none" and acodec != "none":
            return "audio"
        return "video"

    return "video"


def _prompt_preferred_stream(result):
    formats = result.get("formats", [])
    entries = []
    for format_info in reversed(formats):
        stream_url = format_info.get("url")
        if not stream_url:
            continue
        entries.append({
            "url": stream_url,
            "format_id": format_info.get("format_id"),
            "label": _format_stream_option(format_info),
        })

    if not entries:
        return None

    labels = [tr("Automatic selection")] + [entry["label"] for entry in entries]
    selected_index = xbmcgui.Dialog().select(tr("Select stream"), labels)
    if selected_index <= 0:
        return None
    return entries[selected_index - 1]


def create_list_item_from_video(
    result,
    settings,
    environment,
    playback_meta_sink=None,
):
    log = environment.log

    def resolve_fresh_result():
        refresh_url = result.get("webpage_url") or result.get("original_url") or result.get("url")
        if refresh_url is None:
            return None
        try:
            # Re-resolve source metadata so DASH manifests can be rebuilt with fresh stream URLs.
            refresh_ydl = environment.youtube_dl_cls(environment.ydl_opts)
            refresh_ydl.add_default_info_extractors()
            with refresh_ydl:
                return refresh_ydl.extract_info(refresh_url, download=False)
        except Exception as exc:
            log("DASH refresh re-resolve failed: {}".format(exc), xbmc.LOGWARNING)
            return None

    selection_result = dict(result)
    selection_result["resolve_fresh_result"] = resolve_fresh_result
    preferred_stream = _prompt_preferred_stream(selection_result) if settings.askstream else None

    def select_source(**preferences):
        return select_playback_source(
            selection_result,
            settings.usemanifest,
            settings.usedashbuilder,
            settings.maxwidth,
            environment.isa_supports,
            dash_builder,
            disable_opus_for_audio_only_hls_native=settings.disable_opus_for_audio_only_hls_native,
            strict_max_resolution=settings.strict_max_resolution,
            avoided_video_codecs=settings.avoided_video_codecs,
            **preferences,
        )

    if preferred_stream is None:
        selected_source = select_source()
    else:
        selected_source = select_source(
            preferred_format_url=preferred_stream.get("url"),
            preferred_format_id=preferred_stream.get("format_id"),
        )

    if selected_source is None and preferred_stream is not None:
        log("Selected stream is not playable, falling back to automatic selection", xbmc.LOGWARNING)
        selected_source = select_source()

    if selected_source is not None:
        for message in selection_log_messages(selected_source):
            log(message)
        url = selected_source["url"]
        isa = selected_source["isa"]
        headers = selected_source["headers"]
        manifest_type = selected_source.get("manifest_type")
    else:
        url = None
        isa = None
        headers = None
        manifest_type = None

    if url is None:
        msg = "No supported streams found"
        # The entry point reports it to the user.
        raise Exception("Error: " + msg)

    downloaded_file_path = resolve_downloaded_file_path(result)
    if downloaded_file_path is not None and xbmcvfs.exists(downloaded_file_path):
        log("using downloaded file {}".format(downloaded_file_path))
        url = downloaded_file_path
        isa = False
        headers = None
    elif downloaded_file_path is not None:
        log(
            "downloaded file does not exist, falling back to stream {}".format(downloaded_file_path),
            xbmc.LOGWARNING,
        )

    log("creating list item for url {}".format(url))
    list_item = xbmcgui.ListItem(result["title"], path=url)
    stream_kind = _infer_selected_stream_kind(result, url)
    if stream_kind == "audio":
        music_info = list_item.getMusicInfoTag()
        music_info.setTitle(result["title"])
    else:
        video_info = list_item.getVideoInfoTag()
        video_info.setTitle(result["title"])
        video_info.setPlot(result.get("description", None))
    if result.get("thumbnail", None) is not None:
        list_item.setArt({"thumb": result["thumbnail"]})

    subtitles = filter_subtitle_languages(result.get("subtitles", {}), settings.subtitle_languages)
    if subtitles:
        list_item.setSubtitles(_resolve_subtitle_paths(subtitles, result.get("http_headers"), log))

    # Many sites will throw a 403 unless the http headers (e.g. user agent and referer)
    # sent when downloading a manifest and streaming match those originally sent by yt-dlp.
    effective_headers = resolve_effective_headers(headers, result.get("http_headers"))

    if isa:
        list_item.setProperty("inputstream", "inputstream.adaptive")
        # Use the type detected during stream selection (protocol aware); guessing from the url alone
        # misdetects urls like ".ism/manifest(format=m3u8-aapl)". ISA only knows the types listed here.
        mime_type = _INPUTSTREAM_MIME_TYPES.get(manifest_type)
        if mime_type is not None:
            list_item.setProperty("inputstream.adaptive.manifest_type", manifest_type)
            list_item.setMimeType(mime_type)
            # The URL handed to Kodi is resolved at playback time, so its
            # extension says nothing about the content. Left to itself, Kodi
            # probes it (CFileItem::SetMimeTypeForInternetFile -> HEAD request),
            # which blocks behind our local manifest server: measured 7.8 s
            # before "Creating InputStream" on a H618 box, versus 10-13 ms when
            # the probe is skipped.
            list_item.setContentLookup(False)
        encoded_headers = encode_inputstream_headers(effective_headers)
        if encoded_headers is not None:
            list_item.setProperty("inputstream.adaptive.manifest_headers", encoded_headers)
            list_item.setProperty("inputstream.adaptive.stream_headers", encoded_headers)
    elif effective_headers and url and url.startswith(("http://", "https://")):
        url = append_headers_to_url(url, effective_headers)
        list_item.setPath(url)

    if playback_meta_sink is not None:
        playback_meta_sink(_collect_playback_metadata(result, stream_kind))

    _publish_sponsorblock_video(result, list_item, log)
    if not result.get('is_live'):
        publish_page_url(_page_url(result), list_item, log)
    return list_item


def _page_url(result):
    return result.get('webpage_url') or result.get('original_url') or result.get('url')


def _collect_playback_metadata(result, stream_kind):
    """Display fields and the page url of a resolved item, for the playback history.

    Never includes HTTP headers, cookies or stream urls: a history replay
    re-resolves the page url with yt-dlp.
    """
    return {
        'webpage_url': _page_url(result),
        'title': result.get('title'),
        'thumbnail': result.get('thumbnail'),
        'extractor': result.get('extractor'),
        'duration': result.get('duration'),
        'kind': stream_kind,
    }


def _publish_sponsorblock_video(result, list_item, log):
    """Tell sponsorblock_service.py which YouTube video the item plays."""
    publish_sponsorblock_video_id(sponsorblock.resolve_youtube_video_id(result), list_item, log)


def publish_sponsorblock_video_id(video_id, list_item, log):
    if video_id is None:
        return
    _publish_to_service(
        list_item, sponsorblock.VIDEO_ID_PROPERTY, sponsorblock.PLAYBACK_PROPERTY, video_id, log
    )


def publish_page_url(page_url, list_item, log):
    """Tell the service which page the item plays, so it can resume it."""
    if page_url:
        _publish_to_service(list_item, resume.PAGE_URL_PROPERTY, resume.PLAYBACK_PROPERTY, page_url, log)


def _publish_to_service(list_item, item_property, window_property, value, log):
    list_item.setProperty(item_property, value)
    # Not every Kodi version hands ListItem properties to the playing item, so the path is published too.
    try:
        xbmcgui.Window(10000).setProperty(
            window_property,
            sponsorblock.encode_playback(list_item.getPath(), value),
        )
    except Exception as exc:
        log("Could not publish {}: {}".format(window_property, exc), xbmc.LOGWARNING)


def _create_list_item_from_flat_playlist_item(video, plugin_url, paramstring):
    list_item_url = build_flat_playlist_item_url(plugin_url, video["url"], paramstring)
    title = resolve_playlist_item_title(video)

    list_item = xbmcgui.ListItem(path=list_item_url, label=title)
    list_item.getVideoInfoTag().setTitle(title)
    list_item.setProperty("IsPlayable", "true")
    return list_item


def extract_result_with_progress(ydl, target_url):
    progress = xbmcgui.DialogProgressBG()
    progress.create(tr("Resolving {}", target_url))
    try:
        return ydl.extract_info(target_url, download=False)
    finally:
        progress.close()


def _download_percent(status):
    """Percent of a yt-dlp 'downloading' status, or None when the total is unknown."""
    downloaded = status.get("downloaded_bytes")
    total = status.get("total_bytes") or status.get("total_bytes_estimate")
    if not isinstance(downloaded, (int, float)) or not isinstance(total, (int, float)) or total <= 0:
        return None
    return max(0, min(100, int(downloaded * 100 / total)))


def _make_download_progress_hook(progress):
    """yt-dlp progress hook that moves the background progress bar."""
    def hook(status):
        try:
            state = status.get("status")
            if state == "downloading":
                percent = _download_percent(status)
                if percent is not None:
                    progress.update(percent)
            elif state == "finished":
                progress.update(100)
        except Exception:
            # A UI error must never abort the download.
            pass
    return hook


class FfmpegMissingError(RuntimeError):
    """Only separate video and audio files are offered, and ffmpeg is not there to join them."""


def ffmpeg_available(ydl_opts):
    try:
        merger_class = importlib.import_module("yt_dlp.postprocessor.ffmpeg").FFmpegMergerPP
        # yt-dlp's own way to pass the location without a downloader.
        location = merger_class._ffmpeg_location
        token = location.set(ydl_opts.get('ffmpeg_location'))
        try:
            return bool(merger_class().available)
        finally:
            location.reset(token)
    except Exception:
        return False


def download_or_stream_result(ydl, result, log):
    """Download result; when only the missing ffmpeg prevents that, return it for streaming."""
    try:
        return download_result_with_progress(ydl, result)
    except FfmpegMissingError as exc:
        log("{}; streaming instead".format(exc), xbmc.LOGWARNING)
        return result


def download_result_with_progress(ydl, result):
    if len(result.get("requested_formats") or []) > 1 and not ffmpeg_available(getattr(ydl, "params", None) or {}):
        raise FfmpegMissingError("ffmpeg is needed to download separate video and audio streams")
    progress = xbmcgui.DialogProgressBG()
    progress.create(tr("Downloading {}", result.get("title") or result.get("webpage_url") or ""))
    hook = _make_download_progress_hook(progress)
    add_progress_hook = getattr(ydl, "add_progress_hook", None)
    if add_progress_hook is not None:
        add_progress_hook(hook)
    try:
        # Reuse the extracted info instead of resolving the url a second time.
        return ydl.process_ie_result(result, download=True)
    finally:
        # The YoutubeDL instance can outlive this download (playlists), so the
        # hook must not keep updating a closed dialog.
        hooks = getattr(ydl, "_progress_hooks", None)
        if isinstance(hooks, list) and hook in hooks:
            hooks.remove(hook)
        progress.close()


def _playing_queue_position(playlist, plugin_item_url):
    """Return the position of plugin_item_url when Kodi reached it as part of a longer playlist, else None."""
    try:
        position = playlist.getposition()
        if playlist.size() > 1 and position >= 0 and playlist[position].getPath() == plugin_item_url:
            return position
    except Exception:
        # Without a usable position the playlist is replaced, as for a playlist sent on its own.
        pass
    return None


def play_playlist_result(
    result,
    target_url,
    ydl,
    plugin_url,
    paramstring,
    media_download_enabled,
    settings,
    environment,
    playback_meta_sink=None,
    resolve_current_item=None,
):
    """Put the entries of a playlist result into Kodi's playlist and start playing.

    A playlist url that waited in Kodi's playlist next to other items is expanded in
    place: resolve_current_item(list_item) plays the starting entry as the current
    item, and the entries after it are inserted behind it.
    """
    log = environment.log
    playlist = xbmc.PlayList(1)

    entries = flatten_playlist_entries(result.get("entries"))
    if not entries:
        environment.show_error_notification(tr("Playlist contains no playable entries"))
        log("Playlist contains no playable entries", xbmc.LOGWARNING)
        if resolve_current_item is not None:
            resolve_current_item(None)
        return

    index_to_start_at = resolve_start_index(find_playlist_start_index(target_url, entries))
    entries, index_to_start_at = limit_playlist_entries(entries, index_to_start_at, settings.playlist_limit)
    starting_entry, unresolved_entries = split_playlist_entries(entries, index_to_start_at)

    def extract_starting_entry(url):
        # Same as a single video: progress while resolving, then the optional download.
        entry = extract_result_with_progress(ydl, url)
        for _level in range(_MAX_PLAYLIST_NESTING):
            nested_entries = flatten_playlist_entries(entry.get("entries"))
            if not nested_entries:
                break
            # The entry is a playlist itself (a channel's list of playlists): play its first video.
            entry = resolve_starting_entry(
                nested_entries[0], lambda nested_url: extract_result_with_progress(ydl, nested_url)
            )
        if media_download_enabled:
            entry = download_or_stream_result(ydl, entry, log)
        return entry

    def create_starting_item():
        return create_list_item_from_video(
            resolve_starting_entry(starting_entry, extract_starting_entry),
            settings,
            environment,
            playback_meta_sink=playback_meta_sink,
        )

    queue_position = None
    if resolve_current_item is not None:
        queue_position = _playing_queue_position(playlist, plugin_url + paramstring)
    if queue_position is not None:
        following_entries = queueable_playlist_entries(unresolved_entries[index_to_start_at:])
        starting_item = create_starting_item()
        for offset, video in enumerate(following_entries, start=1):
            list_item = _create_list_item_from_flat_playlist_item(video, plugin_url, paramstring)
            playlist.add(list_item.getPath(), list_item, queue_position + offset)
        resolve_current_item(starting_item)
        return

    playlist.clear()
    for video in queueable_playlist_entries(unresolved_entries):
        list_item = _create_list_item_from_flat_playlist_item(video, plugin_url, paramstring)
        playlist.add(list_item.getPath(), list_item)

    index_to_start_at = resolve_playlist_insert_position(unresolved_entries, index_to_start_at)
    starting_item = create_starting_item()
    playlist.add(starting_item.getPath(), starting_item, index_to_start_at)
    xbmc.executebuiltin("Playlist.PlayOffset(%s,%d)" % ("video", index_to_start_at))

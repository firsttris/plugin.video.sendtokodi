"""The settings and collaborators a playback needs, bundled so they travel together.

Passing them one by one made it easy to forget one: the skipped video codecs were
missing on the playlist path.
"""
from dataclasses import dataclass
from typing import Any, Callable, Dict, Tuple

from core.addon_params import (
    resolve_avoided_video_codecs,
    resolve_max_resolution,
    resolve_playlist_limit,
    resolve_subtitle_languages,
)


@dataclass(frozen=True)
class PlaybackSettings:
    usemanifest: bool = False
    usedashbuilder: bool = False
    maxwidth: int = 1920
    strict_max_resolution: bool = True
    askstream: bool = False
    disable_opus_for_audio_only_hls_native: bool = False
    avoided_video_codecs: Tuple[str, ...] = ()
    # Empty loads every subtitle language.
    subtitle_languages: Tuple[str, ...] = ()
    # Most playlist entries to queue; 0 means all.
    playlist_limit: int = 0


@dataclass(frozen=True)
class PlaybackEnvironment:
    """What stream selection and list items need from the entry point."""

    ydl_opts: Dict[str, Any]
    isa_supports: Callable
    youtube_dl_cls: Any
    log: Callable
    show_error_notification: Callable


def resolve_playback_settings(handle, get_setting):
    def enabled(setting_id):
        return get_setting(handle, setting_id) == 'true'

    maxwidth, strict_max_resolution = resolve_max_resolution(handle, get_setting)
    return PlaybackSettings(
        usemanifest=enabled('usemanifest'),
        usedashbuilder=enabled('usedashbuilder'),
        maxwidth=maxwidth,
        strict_max_resolution=strict_max_resolution,
        askstream=enabled('askstream'),
        disable_opus_for_audio_only_hls_native=enabled('audio_only_hls_disable_opus_native'),
        avoided_video_codecs=resolve_avoided_video_codecs(handle, get_setting),
        subtitle_languages=resolve_subtitle_languages(handle, get_setting),
        playlist_limit=resolve_playlist_limit(handle, get_setting),
    )

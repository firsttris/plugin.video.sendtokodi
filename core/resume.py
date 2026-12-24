"""Remembers where a video was stopped, so that playing it again continues there.

Kodi does not offer to resume a video that is sent to it, so sponsorblock_service.py
records the position when a playback ends and seeks when the same page plays again.
Only the service writes positions.json, except for the history's remove and clear.
"""
import json
import os

import xbmcvfs

POSITIONS_FILE = 'special://profile/addon_data/plugin.video.sendtokodi/positions.json'
# ListItem and window property with the page url of the resolved item.
PAGE_URL_PROPERTY = 'sendtokodi.page_url'
PLAYBACK_PROPERTY = 'plugin.video.sendtokodi.resume'

MAX_POSITIONS = 100
# Neither the first moments nor the credits are worth coming back to.
MIN_POSITION_SECONDS = 60
MAX_POSITION_SHARE = 0.95


def _positions_path():
    return xbmcvfs.translatePath(POSITIONS_FILE)


def _load():
    try:
        with open(_positions_path(), 'r', encoding='utf-8') as positions_file:
            positions = json.load(positions_file)
    except (OSError, ValueError):
        return {}
    return positions if isinstance(positions, dict) else {}


def _save(positions):
    path = _positions_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + '.tmp', 'w', encoding='utf-8') as positions_file:
        json.dump(positions, positions_file)
    os.replace(path + '.tmp', path)


def is_worth_resuming(position, total):
    return total > 0 and MIN_POSITION_SECONDS <= position <= total * MAX_POSITION_SHARE


def get_position(page_url):
    """Return the stored position of page_url in seconds, or None."""
    position = _load().get(page_url)
    return float(position) if isinstance(position, (int, float)) and position > 0 else None


def store_position(page_url, position, total):
    """Remember where page_url stopped, or forget it when it was barely started or finished."""
    positions = _load()
    known = positions.pop(page_url, None) is not None
    if is_worth_resuming(position, total):
        # The newest position comes last; the oldest ones fall off.
        positions[page_url] = round(position, 1)
        for oldest in list(positions)[:-MAX_POSITIONS]:
            del positions[oldest]
    elif not known:
        return
    _save(positions)


def forget(page_url):
    positions = _load()
    if positions.pop(page_url, None) is not None:
        _save(positions)


def clear():
    if _load():
        _save({})


def format_position(seconds):
    minutes, seconds = divmod(int(seconds), 60)
    hours, minutes = divmod(minutes, 60)
    if hours:
        return '{}:{:02d}:{:02d}'.format(hours, minutes, seconds)
    return '{}:{:02d}'.format(minutes, seconds)

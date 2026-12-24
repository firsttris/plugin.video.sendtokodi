"""Regressions found in the review of the resume, history and error message changes."""

import json
import sys

import pytest

from core import sponsorblock
from core.error_messages import describe_error
from tests.test_service_entry import _history_entry, _write_history, kodi  # noqa: F401
from tests.test_sponsorblock import PAGE, _play_until, _start, service  # noqa: F401


def test_position_survives_the_opening_phase_of_the_next_item(service):  # noqa: F811
    """The next item is open, but still buffering: Kodi has not reported onAVStarted yet."""
    from core import resume

    player = service.module.SponsorBlockPlayer()
    _play_until(service, player, 300.0)
    player.page_property = 'https://x.invalid/next'
    player.playing_file = 'https://stream/next'
    player.time = 0.0
    service.module.tick(player)
    player.onAVStarted()

    assert resume.get_position(PAGE) == 300.0


def test_item_change_while_tracking_starts_does_not_track_the_next_item(service):  # noqa: F811
    """Counterpart of test_service_drops_segments_when_the_next_item_starts_during_the_fetch."""
    from core import resume

    player = service.module.SponsorBlockPlayer()
    player.page_property = PAGE
    player.onAVStarted()
    original_total = player.getTotalTime

    def next_item_starts():
        player.getTotalTime = original_total
        player.page_property = ''
        player.playing_file = 'https://other/videoB'
        player.onAVStarted()
        return original_total()

    player.getTotalTime = next_item_starts
    service.module.tick(player)
    service.module.tick(player)
    player.time = 300.0
    service.module.tick(player)
    player.onPlayBackStopped()

    assert resume.get_position(PAGE) is None


def test_a_segment_at_the_start_does_not_undo_resuming(service):  # noqa: F811
    """Kodi seeks asynchronously: getTime() still returns the old time right after seekTime()."""
    service.state['segments'] = [(0.0, 20.0)]
    player = service.module.SponsorBlockPlayer()
    player.item_video_id = 'abc'
    _play_until(service, player, 300.0)
    player.onPlayBackStopped()
    player.seeks.clear()

    _start(service, player)

    assert player.seeks == [300.0]


def test_position_is_stored_when_kodi_quits_during_playback(service, monkeypatch):  # noqa: F811
    from core import resume

    original_player = service.module.SponsorBlockPlayer

    def make_player():
        player = original_player()
        player.page_property = PAGE
        player.time = 300.0
        player.onAVStarted()
        return player

    monkeypatch.setattr(service.module, 'SponsorBlockPlayer', make_player)
    service.state['aborts'] = [False, False]

    service.module.run()

    assert resume.get_position(PAGE) == 300.0


def test_a_downloaded_youtube_video_still_gets_sponsorblock(kodi, monkeypatch, tmp_path):  # noqa: F811
    published = {}
    window = type('Window', (), {'setProperty': lambda _self, key, value: published.update({key: value})})
    monkeypatch.setattr(sys.modules['xbmcgui'], 'Window', lambda _id: window(), raising=False)
    monkeypatch.setattr(sys.modules['xbmcvfs'], 'exists', lambda _path: True)
    _write_history(tmp_path, [_history_entry(
        'abc', url='https://www.youtube.com/watch?v=dQw4w9WgXcQ', extractor='youtube',
        downloaded_at=5, downloaded_path='/downloads/video.mp4',
    )])

    kodi.run('?action=replay&id=abc')

    assert ('resolved', True, '/downloads/video.mp4') in kodi.calls
    playback = json.loads(published.get(sponsorblock.PLAYBACK_PROPERTY, '{}'))
    assert playback == {'path': '/downloads/video.mp4', 'video_id': 'dQw4w9WgXcQ'}


@pytest.mark.parametrize('error, expected', [
    # yt_dlp/extractor/youtube/_video.py
    ("ERROR: [youtube] abc: Video unavailable. This content isn't available, try again later. The current session "
     "has been rate-limited by YouTube for up to an hour. It is recommended to use `-t sleep` to add a delay between "
     "video requests to avoid exceeding the rate limit.", 'Too many requests: the site blocks for a while'),
    ("ERROR: [youtube] abc: Video unavailable. YouTube is requiring a captcha challenge before playback",
     'The site asks for a bot check: update yt-dlp or add cookies'),
])
def test_youtube_blocks_are_not_reported_as_an_unavailable_video(error, expected):
    assert describe_error(Exception(error), 'https://www.youtube.com/watch?v=abc') == expected


def test_a_captcha_is_not_reported_as_a_missing_js_runtime():
    error = Exception("ERROR: [youtube] abc: Video unavailable. YouTube is requiring a captcha challenge before playback")

    assert describe_error(error, 'https://www.youtube.com/watch?v=abc', has_js_runtime=False) == (
        'The site asks for a bot check: update yt-dlp or add cookies'
    )

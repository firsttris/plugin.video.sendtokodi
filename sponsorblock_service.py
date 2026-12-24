# -*- coding: utf-8 -*-
"""Background service that watches the videos SendToKodi plays.

It skips SponsorBlock segments of YouTube videos and continues a video where it was stopped.
"""
import xbmc
import xbmcaddon
import xbmcgui

from core import resume, sponsorblock
from core.localization import tr

ADDON_ID = 'plugin.video.sendtokodi'
# While segments are due, the position is checked often; otherwise the service only waits for a new playback.
POLL_INTERVAL_SECONDS = 0.25
IDLE_INTERVAL_SECONDS = 1.0

# Checks to wait for the seek of a resumed video.
RESUME_SEEK_CHECKS = 20
RESUME_SEEK_TOLERANCE_SECONDS = 10


def log(msg, level=xbmc.LOGINFO):
    xbmc.log('%s: service: %s' % (ADDON_ID, msg), level)


class SponsorBlockPlayer(xbmc.Player):
    def __init__(self):
        super().__init__()
        self.started = False
        self.skipper = None
        self.notify = True
        # Page url of the running video while its position is tracked, with the last known times.
        self.page_url = None
        self.position = 0.0
        self.total = 0.0
        self.tracked_file = None
        # Kodi seeks asynchronously: until the target is reached, times are still the old ones.
        self.resume_target = None
        self.resume_checks_left = 0

    def onAVStarted(self):
        # Every new item, also the next one of a playlist, is looked at again in the service loop.
        self.finish_tracking()
        self.started = True
        self.skipper = None

    def onPlayBackStopped(self):
        self.finish_tracking()
        self.started = False
        self.skipper = None

    onPlayBackError = onPlayBackStopped

    def onPlayBackEnded(self):
        # Played to the end: nothing to resume.
        self.position = self.total
        self.onPlayBackStopped()

    def finish_tracking(self):
        page_url, self.page_url = self.page_url, None
        self.resume_target = None
        if page_url is None:
            return
        try:
            resume.store_position(page_url, self.position, self.total)
        except Exception as exc:
            log("Could not store the position: {}".format(exc), xbmc.LOGWARNING)


def _playing_item_property(player, name):
    try:
        return player.getPlayingItem().getProperty(name)
    except Exception:
        # getPlayingItem() needs Kodi 20.
        return ''


def load_skipper(player):
    """Return a SegmentSkipper for the current playback, or None if there is nothing to skip."""
    settings = sponsorblock.resolve_sponsorblock_settings(xbmcaddon.Addon(ADDON_ID).getSetting)
    if not settings['enabled'] or not player.isPlayingVideo():
        return None
    video_id = sponsorblock.resolve_playing_video_id(
        _playing_item_property(player, sponsorblock.VIDEO_ID_PROPERTY),
        player.getPlayingFile(),
        xbmcgui.Window(10000).getProperty(sponsorblock.PLAYBACK_PROPERTY),
    )
    if video_id is None:
        return None
    try:
        segments = sponsorblock.fetch_skip_segments(video_id, settings['categories'], settings['api_url'])
    except Exception as exc:
        log("Could not fetch segments for {}: {}".format(video_id, exc), xbmc.LOGWARNING)
        return None
    log("{} segments to skip in {}".format(len(segments), video_id))
    player.notify = settings['notify']
    return sponsorblock.SegmentSkipper(segments) if segments else None


def start_tracking(player):
    """Track the position of the new playback and continue where it was stopped last time."""
    addon = xbmcaddon.Addon(ADDON_ID)
    if 'false' in (addon.getSetting('resume_enabled'), addon.getSetting('history_enabled')):
        return
    if not player.isPlayingVideo():
        return
    page_url = sponsorblock.resolve_playing_video_id(
        _playing_item_property(player, resume.PAGE_URL_PROPERTY),
        player.getPlayingFile(),
        xbmcgui.Window(10000).getProperty(resume.PLAYBACK_PROPERTY),
    )
    if page_url is None:
        return
    position, total, playing_file = player.getTime(), player.getTotalTime(), player.getPlayingFile()
    if player.started:
        # The next item started meanwhile; it is looked at in the next round.
        return
    player.position, player.total, player.tracked_file = position, total, playing_file
    player.page_url = page_url
    position = resume.get_position(page_url)
    # Kodi may have resumed on its own already.
    if position is None or player.position > resume.MIN_POSITION_SECONDS:
        return
    if not resume.is_worth_resuming(position, player.total):
        return
    log("Resuming at {:.0f}s".format(position))
    player.seekTime(position)
    player.position = position
    player.resume_target = position
    player.resume_checks_left = RESUME_SEEK_CHECKS
    xbmcgui.Dialog().notification(
        "SendToKodi",
        tr("Resuming at {}", resume.format_position(position)),
        xbmcgui.NOTIFICATION_INFO,
        3000,
    )


def is_resume_seek_pending(player):
    if player.resume_target is None:
        return False
    player.resume_checks_left -= 1
    # Some streams cannot seek, so do not wait forever.
    if player.resume_checks_left > 0 and player.getTime() < player.resume_target - RESUME_SEEK_TOLERANCE_SECONDS:
        return True
    player.resume_target = None
    return False


def track_position(player):
    try:
        if player.getPlayingFile() != player.tracked_file:
            # The next item is opening already, before onAVStarted.
            return
        position, total = player.getTime(), player.getTotalTime()
    except RuntimeError:
        # Playback ended; the last known position counts.
        return
    if player.page_url is not None:
        player.position, player.total = position, total


def skip_if_needed(player):
    try:
        current_time = player.getTime()
    except RuntimeError:
        # Playback ended between the callback and this check.
        return
    target = player.skipper.seek_target(current_time)
    if target is None:
        return
    log("Skipping from {:.1f}s to {:.1f}s".format(current_time, target))
    player.seekTime(target)
    if player.notify:
        xbmcgui.Dialog().notification(
            "SendToKodi",
            tr("Skipped SponsorBlock segment"),
            xbmcgui.NOTIFICATION_INFO,
            2000,
        )


def run():
    monitor = xbmc.Monitor()
    player = SponsorBlockPlayer()
    while not monitor.waitForAbort(IDLE_INTERVAL_SECONDS if player.skipper is None else POLL_INTERVAL_SECONDS):
        try:
            tick(player)
        except Exception as exc:
            # Kodi's player calls fail when playback stops in between; keep the service alive.
            log("Check failed: {}".format(exc), xbmc.LOGWARNING)
    # Kodi quits, possibly while a video is playing.
    player.finish_tracking()


def tick(player):
    if player.started:
        player.started = False
        try:
            start_tracking(player)
        except Exception as exc:
            # Resuming must not cost the segments.
            log("Could not resume: {}".format(exc), xbmc.LOGWARNING)
        skipper = load_skipper(player)
        # Another item may have started while the segments were fetched; it is loaded next time.
        if player.started:
            return
        player.skipper = skipper
    if is_resume_seek_pending(player):
        return
    if player.skipper is not None and player.isPlayingVideo():
        skip_if_needed(player)
    if player.page_url is not None:
        track_position(player)


if __name__ == '__main__':
    run()

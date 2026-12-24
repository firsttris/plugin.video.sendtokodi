"""Texts shown to the user, in Kodi's language.

The code uses the English text; its string id is looked up here. A new text needs an
entry in MESSAGES and in every strings.po, which tests/test_localization.py checks.
"""

MESSAGES = {
    "Could not resolve the url, check the log for more info": 35000,
    "YouTube needs a JavaScript runtime, see the add-on settings": 35001,
    "No supported streams found": 35002,
    "This site or link is not supported by yt-dlp": 35003,
    "The site asks for a bot check: update yt-dlp or add cookies": 35004,
    "This video is private": 35005,
    "This video is for members only": 35006,
    "Age-restricted: the site needs a login": 35007,
    "Not available in your country": 35008,
    "The site needs a login": 35009,
    "This stream is not live right now": 35010,
    "This video is not available": 35011,
    "Too many requests: the site blocks for a while": 35012,
    "No connection to the site, check the network": 35013,
    "yt-dlp cannot read this site right now, an update may help": 35014,
    "Added to queue: {}": 35020,
    "Could not load yt-dlp config": 35021,
    "yt-dlp is unavailable": 35022,
    "Playlists cannot be downloaded yet": 35023,
    "This video can only be downloaded with ffmpeg installed": 35024,
    "Could not download the video, check the log for more info": 35025,
    "Downloaded to {}": 35026,
    "Unknown history entry": 35027,
    "Missing history entry id": 35028,
    "Playlist contains no playable entries": 35029,
    "Enter URL...": 35030,
    "No recent playback": 35031,
    "Settings": 35032,
    "{} [downloaded]": 35033,
    "Download": 35034,
    "Remove from history": 35035,
    "Clear history": 35036,
    "Clear the whole playback history?": 35037,
    "Resuming at {}": 35038,
    "Select stream": 35039,
    "Automatic selection": 35040,
    "Resolving {}": 35041,
    "Downloading {}": 35042,
    "Downloading {} {}...": 35050,
    "Downloading {} {} ({}/{} MB)...": 35051,
    "Installing {} {}...": 35052,
    "{} {} is installed": 35053,
    "{} install failed": 35054,
    "{} install failed: {}": 35055,
    "{} {} is not installed locally": 35056,
    "{} {} is active": 35057,
    "Delete local {} version {}?": 35058,
    "Could not delete {} {}": 35059,
    "{} {} deleted; {} is now active": 35060,
    "{} {} deleted": 35061,
    "{} stays at {} until you update it": 35062,
    "Loading {} versions...": 35063,
    "Could not load {} release list from GitHub": 35064,
    "GitHub unavailable: showing installed {} versions": 35065,
    "SendToKodi - manage {} version": 35066,
    "SendToKodi - {} action ({})": 35067,
    "yt-dlp {} is provided by the system": 35068,
    "System yt-dlp not found": 35069,
    "Managed yt-dlp ({}) is not available. Download latest version now?": 35070,
    "Managed yt-dlp ({}) {} is not installed. Download it now?": 35071,
    "active": 35072,
    "installed": 35073,
    "Activate local version": 35074,
    "Install version": 35075,
    "Delete local version": 35076,
    "Skipped SponsorBlock segment": 34020,
}


def tr(message, *args):
    """Return message in Kodi's language with args filled into its {} placeholders."""
    translated = ""
    try:
        import xbmcaddon

        translated = xbmcaddon.Addon("plugin.video.sendtokodi").getLocalizedString(MESSAGES[message])
    except Exception:
        # Outside Kodi, or an unlisted message: the English text is always right.
        pass
    return (translated or message).format(*args) if args else (translated or message)

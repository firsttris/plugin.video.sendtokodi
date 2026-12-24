"""Turn a failed resolve into a message that helps without reading Kodi's log.

The keys are looked up by core.localization, so they must be in its MESSAGES.
"""
import re

GENERIC = "Could not resolve the url, check the log for more info"
NO_JS_RUNTIME = "YouTube needs a JavaScript runtime, see the add-on settings"

# First match wins; the patterns are matched against yt-dlp's lower-case error text.
_PATTERNS = (
    (r"no supported streams found", "No supported streams found"),
    (r"unsupported url|is not a valid url", "This site or link is not supported by yt-dlp"),
    (r"not a bot", "The site asks for a bot check: update yt-dlp or add cookies"),
    (r"private video|video is private", "This video is private"),
    (r"members[- ]only|join this channel|available to members", "This video is for members only"),
    (r"confirm your age|age[- ]restricted|inappropriate for some users", "Age-restricted: the site needs a login"),
    (r"in your country|geo[- ]?restrict|from your location|in your region", "Not available in your country"),
    (r"sign in|log ?in |login|--cookies", "The site needs a login"),
    (r"live event will begin|premieres in|has not started|is not currently live|is offline",
     "This stream is not live right now"),
    (r"no video formats|requested format|http error 403|unable to extract",
     "yt-dlp cannot read this site right now, an update may help"),
    (r"video unavailable|not available|no longer available|been removed|http error 404|http error 410",
     "This video is not available"),
    (r"http error 429|too many requests|rate[- ]limit", "Too many requests: the site blocks for a while"),
    (r"timed out|name resolution|getaddrinfo|connection refused|network is unreachable|no route to host"
     r"|failed to resolve|connection reset",
     "No connection to the site, check the network"),
)
_MISSING_FORMATS = re.compile(r"no video formats|requested format is not available|challenge")
_YOUTUBE_URL = re.compile(r"^(https?://)?([\w-]+\.)*(youtube\.com|youtu\.be|youtube-nocookie\.com)(/|$)", re.IGNORECASE)


def describe_error(error, url="", has_js_runtime=True):
    """Return the message (English, translatable) for an exception raised while resolving url."""
    text = str(error).lower()
    if not has_js_runtime and _YOUTUBE_URL.match(url or "") and _MISSING_FORMATS.search(text):
        return NO_JS_RUNTIME
    # The url itself must not decide, e.g. ".../login/video".
    if url:
        text = text.replace(url.lower(), "")
    for pattern, message in _PATTERNS:
        if re.search(pattern, text):
            return message
    return GENERIC

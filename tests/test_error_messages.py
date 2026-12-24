import pytest

from core.error_messages import GENERIC, NO_JS_RUNTIME, describe_error

YOUTUBE = "https://www.youtube.com/watch?v=abc"


@pytest.mark.parametrize("error, expected", [
    ("ERROR: Unsupported URL: https://x.invalid/login", "This site or link is not supported by yt-dlp"),
    ("[youtube] abc: Sign in to confirm you\u2019re not a bot. Use --cookies-from-browser",
     "The site asks for a bot check: update yt-dlp or add cookies"),
    ("[youtube] abc: Private video. Sign in if you've been granted access", "This video is private"),
    ("Sign in to confirm your age. This video may be inappropriate for some users.",
     "Age-restricted: the site needs a login"),
    ("Video unavailable. The uploader has not made this video available in your country",
     "Not available in your country"),
    ("[youtube] abc: Video unavailable", "This video is not available"),
    ("Requested format is not available. Use --list-formats",
     "yt-dlp cannot read this site right now, an update may help"),
    ("Unable to download webpage: <urlopen error [Errno -3] Temporary failure in name resolution>",
     "No connection to the site, check the network"),
    ("Error: No supported streams found", "No supported streams found"),
    ("something else", GENERIC),
])
def test_describe_error(error, expected):
    assert describe_error(Exception(error), YOUTUBE) == expected


def test_a_missing_js_runtime_is_named_for_youtube_only():
    error = Exception("Requested format is not available")

    assert describe_error(error, YOUTUBE, has_js_runtime=False) == NO_JS_RUNTIME
    assert describe_error(error, "https://vimeo.com/1", has_js_runtime=False) != NO_JS_RUNTIME


def test_words_in_the_url_do_not_decide():
    url = "https://x.invalid/login/video"

    assert describe_error(Exception("boom at " + url), url) == GENERIC

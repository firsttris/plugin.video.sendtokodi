import itertools
import sys
import threading
import types

import pytest
import requests

from core import dash_builder


class DummyResponse:
    def __init__(self, content):
        self.content = content


def test_webm_decode_int_prefix_lengths():
    assert dash_builder._webm_decode_int(0b10000000) == (1, 0)
    assert dash_builder._webm_decode_int(0b01000001) == (2, 1)
    assert dash_builder._webm_decode_int(0b00100010) == (3, 2)
    assert dash_builder._webm_decode_int(0b00010011) == (4, 3)
    assert dash_builder._webm_decode_int(0b00000000) == (8, 0)


def test_webm_find_ranges_returns_default_for_non_ebml_payload():
    response = DummyResponse(b"not-ebml-content")
    init_range, index_range = dash_builder._webm_find_init_and_index_ranges(response)
    assert init_range == (0, 0)
    assert index_range == (0, 0)


def test_mp4_find_ranges_finds_sidx_box():
    ftyp_box = b"\x00\x00\x00\x10" + b"ftyp" + b"isom0000"
    free_box = b"\x00\x00\x00\x08" + b"free"
    sidx_box = b"\x00\x00\x00\x18" + b"sidx" + (b"\x00" * 16)
    response = DummyResponse(ftyp_box + free_box + sidx_box)

    init_range, index_range = dash_builder._mp4_find_init_and_index_ranges(response)

    assert init_range == (0, 23)
    assert index_range == (24, 47)


def test_mp4_find_ranges_returns_default_when_missing_sidx():
    payload = b"\x00\x00\x00\x10" + b"ftyp" + b"isom0000"
    response = DummyResponse(payload)

    init_range, index_range = dash_builder._mp4_find_init_and_index_ranges(response)

    assert init_range == (0, 0)
    assert index_range == (0, 0)


def test_iso8601_duration_formatting():
    assert dash_builder._iso8601_duration(1.5) == "P0DT0H0M1.5S"
    assert dash_builder._iso8601_duration(3661) == "P0DT1H1M1S"


def test_iso8601_duration_tolerates_missing_duration():
    assert dash_builder._iso8601_duration(None) == "P0DT0H0M0S"
    assert dash_builder._iso8601_duration("0") == "P0DT0H0M0.0S"
    dash_builder.Manifest(None).emit()


def test_transform_url_keeps_original_url():
    url = "https://example.com/v?id=123&quality=high"
    assert dash_builder.transform_url(url) == url


def test_webm_decode_int_covers_longer_prefix_lengths():
    assert dash_builder._webm_decode_int(0b00001000) == (5, 0)
    assert dash_builder._webm_decode_int(0b00000100) == (6, 0)
    assert dash_builder._webm_decode_int(0b00000010) == (7, 0)


def test_webm_find_ranges_finds_cues_element():
    ebml = bytes.fromhex("1A45DFA3")
    filler = b"\x00"
    segment = bytes.fromhex("1853806780")
    cues = bytes.fromhex("1C53BB6B80")
    payload = ebml + filler + segment + cues + (b"\x00" * 20)

    init_range, index_range = dash_builder._webm_find_init_and_index_ranges(DummyResponse(payload))

    assert init_range == (0, 9)
    assert index_range == (10, 14)


class FakeStreamResponse:
    def __init__(self, payload):
        self.payload = payload
        self.closed = False

    def raise_for_status(self):
        return None

    def iter_content(self, chunk_size):
        for offset in range(0, len(self.payload), chunk_size):
            yield self.payload[offset:offset + chunk_size]

    def close(self):
        self.closed = True


def test_find_init_and_index_ranges_dispatches_by_container(monkeypatch):
    called = []

    def fake_get(url, headers, timeout, stream):
        called.append((url, headers, timeout, stream))
        return FakeStreamResponse(b"dummy")

    monkeypatch.setattr(dash_builder.requests, "get", fake_get)
    monkeypatch.setattr(dash_builder, "_webm_find_init_and_index_ranges", lambda _r: ((1, 2), (3, 4)))
    monkeypatch.setattr(dash_builder, "_mp4_find_init_and_index_ranges", lambda _r: ((5, 6), (7, 8)))

    assert dash_builder.find_init_and_index_ranges("https://x", "webm_dash") == ((1, 2), (3, 4))
    assert dash_builder.find_init_and_index_ranges("https://x", "mp4_dash") == ((5, 6), (7, 8))
    assert called[0][1]["Range"] == "bytes=0-4095"
    assert called[0][3] is True


def test_find_init_and_index_ranges_grows_probe_until_sidx_found(monkeypatch):
    moov_box = (8000).to_bytes(4, "big") + b"moov" + (b"\x00" * 7992)
    sidx_box = b"\x00\x00\x00\x18" + b"sidx" + (b"\x00" * 16)
    media = moov_box + sidx_box + (b"\x00" * 100000)
    ranges = []

    def fake_get(_url, headers, timeout, stream):
        end = int(headers["Range"].split("-")[1])
        ranges.append(end + 1)
        return FakeStreamResponse(media[:end + 1])

    monkeypatch.setattr(dash_builder.requests, "get", fake_get)

    init_range, index_range = dash_builder.find_init_and_index_ranges("https://x", "mp4_dash")

    assert ranges == [4096, 16384]
    assert init_range == (0, 7999)
    assert index_range == (8000, 8023)


def test_find_init_and_index_ranges_raises_when_no_index(monkeypatch):
    payload = b"\x00\x00\x00\x10" + b"ftyp" + b"isom0000"
    monkeypatch.setattr(dash_builder.requests, "get", lambda *_a, **_k: FakeStreamResponse(payload))

    with pytest.raises(RuntimeError):
        dash_builder.find_init_and_index_ranges("https://x", "mp4_dash")


def test_fetch_prefix_stops_reading_when_range_is_ignored(monkeypatch):
    response = FakeStreamResponse(b"x" * 1000000)
    monkeypatch.setattr(dash_builder.requests, "get", lambda *_a, **_k: response)

    data = dash_builder._fetch_prefix("https://x", 4096)

    assert data == b"x" * 4096
    assert response.closed is True


class _Http403Response:
    """Response whose raise_for_status raises HTTPError(403)."""
    def __init__(self, payload):
        self.payload = payload
        self.status_code = 403
        self.closed = False
        self._exc = requests.exceptions.HTTPError(response=self)

    def raise_for_status(self):
        raise self._exc

    def iter_content(self, chunk_size):
        for offset in range(0, len(self.payload), chunk_size):
            yield self.payload[offset:offset + chunk_size]

    def close(self):
        self.closed = True


def test_fetch_range_retries_on_403(monkeypatch):
    media = bytes(range(256)) * 4
    calls = {"n": 0}

    def fake_get(url, headers, timeout, stream):
        calls["n"] += 1
        if calls["n"] == 1:
            return _Http403Response(media)
        response = FakeStreamResponse(media)
        response.status_code = 206
        return response

    monkeypatch.setattr(dash_builder.requests, "get", fake_get)
    # Avoid real sleeping in tests.
    monkeypatch.setattr(dash_builder.time, "sleep", lambda _s: None)

    data, offset = dash_builder._fetch_range("https://x", 0, 1023)

    assert calls["n"] == 2
    assert data == media[:1024]
    assert offset == 0


def test_fetch_range_propagates_non_403_errors(monkeypatch):
    class _Http404Response:
        def __init__(self):
            self.status_code = 404
            self.closed = False
            self._exc = requests.exceptions.HTTPError(response=self)

        def raise_for_status(self):
            raise self._exc

        def close(self):
            self.closed = True

    calls = {"n": 0}

    def fake_get(url, headers, timeout, stream):
        calls["n"] += 1
        return _Http404Response()

    monkeypatch.setattr(dash_builder.requests, "get", fake_get)
    monkeypatch.setattr(dash_builder.time, "sleep", lambda _s: None)

    with pytest.raises(requests.exceptions.HTTPError):
        dash_builder._fetch_range("https://x", 0, 1023)

    assert calls["n"] == 1


def test_fetch_range_gives_up_after_persistent_403(monkeypatch):
    calls = {"n": 0}
    sleeps = []

    def fake_get(url, headers, timeout, stream):
        calls["n"] += 1
        return _Http403Response(b"")

    monkeypatch.setattr(dash_builder.requests, "get", fake_get)
    monkeypatch.setattr(dash_builder.time, "sleep", sleeps.append)

    with pytest.raises(requests.exceptions.HTTPError):
        dash_builder._fetch_range("https://x", 0, 1023)

    assert calls["n"] == len(dash_builder._RANGE_FETCH_RETRY_DELAYS) + 1
    assert sleeps == list(dash_builder._RANGE_FETCH_RETRY_DELAYS)


def test_mp4_find_ranges_handles_64bit_box_size():
    ftyp_box = b"\x00\x00\x00\x10" + b"ftyp" + b"isom0000"
    large_box = b"\x00\x00\x00\x01" + b"mdat" + (24).to_bytes(8, "big") + (b"\x00" * 8)
    sidx_box = b"\x00\x00\x00\x18" + b"sidx" + (b"\x00" * 16)

    init_range, index_range = dash_builder._mp4_find_init_and_index_ranges(
        DummyResponse(ftyp_box + large_box + sidx_box)
    )

    assert init_range == (0, 39)
    assert index_range == (40, 63)


def test_manifest_add_video_format_leaves_no_partial_representation_on_failure(monkeypatch):
    def failing_ranges(_url, _container):
        raise RuntimeError("no index")

    monkeypatch.setattr(dash_builder, "find_init_and_index_ranges", failing_ranges)
    manifest = dash_builder.Manifest(10)

    with pytest.raises(RuntimeError):
        manifest.add_video_format({"url": "https://x", "container": "mp4_dash", "resolution": "1x1"})

    assert manifest.video_set.findall("Representation") == []


def test_manifest_add_formats_and_emit(monkeypatch):
    monkeypatch.setattr(dash_builder, "find_init_and_index_ranges", lambda *_args, **_kwargs: ((0, 9), (10, 19)))

    manifest = dash_builder.Manifest(duration=12.5)
    manifest.add_audio_format(
        {
            "format_id": "140-dash",
            "acodec": "mp4a.40.2",
            "asr": 44100,
            "ext": "mp4",
            "tbr": 128,
            "audio_channels": 2,
            "url": "https://example.com/a?id=1&x=2",
            "container": "mp4_dash",
        }
    )
    manifest.add_video_format(
        {
            "format_id": "137-dash",
            "vcodec": "avc1.640028",
            "fps": 30,
            "resolution": "1920x1080",
            "ext": "mp4",
            "vbr": 2500,
            "url": "https://example.com/v?id=1&x=2",
            "container": "mp4_dash",
        }
    )

    xml_bytes = manifest.emit()
    xml_text = xml_bytes.decode("utf-8")

    assert "<MPD" in xml_text
    assert "audio/mp4" in xml_text
    assert "video/mp4" in xml_text
    assert "indexRange=\"10-19\"" in xml_text
    assert "range=\"0-9\"" in xml_text


def test_manifest_maps_m4a_audio_to_valid_dash_mime_type(monkeypatch):
    # yt-dlp reports AAC-in-MP4 (itag 140, 140-0, 140-1, ...) as ext "m4a";
    # "audio/m4a" is rejected by InputStream Adaptive and the track stays silent.
    monkeypatch.setattr(dash_builder, "find_init_and_index_ranges", lambda *_args, **_kwargs: ((0, 1), (2, 3)))
    manifest = dash_builder.Manifest(duration=1)

    manifest.add_audio_format(
        {
            "format_id": "140-1",
            "acodec": "mp4a.40.2",
            "asr": 44100,
            "ext": "m4a",
            "audio_channels": 2,
            "url": "https://example.com/a",
            "container": "m4a_dash",
        }
    )

    rep = manifest.audio_set.find("Representation")
    assert rep.get("mimeType") == "audio/mp4"
    assert "audio/m4a" not in manifest.emit().decode("utf-8")


def test_manifest_add_formats_without_bandwidth(monkeypatch):
    monkeypatch.setattr(dash_builder, "find_init_and_index_ranges", lambda *_args, **_kwargs: ((0, 1), (2, 3)))
    manifest = dash_builder.Manifest(duration=1)

    manifest.add_audio_format(
        {
            "format_id": "251",
            "acodec": "opus",
            "asr": 48000,
            "ext": "webm",
            "audio_channels": 2,
            "url": "https://example.com/a",
            "container": "webm_dash",
        }
    )
    manifest.add_video_format(
        {
            "format_id": "248",
            "vcodec": "vp9",
            "fps": 24,
            "resolution": "1280x720",
            "ext": "webm",
            "url": "https://example.com/v",
            "container": "webm_dash",
        }
    )

    xml_text = manifest.emit().decode("utf-8")
    assert "bandwidth=" not in xml_text
    assert manifest.audio_set.get("lang") is None


def test_manifest_add_audio_format_sets_language_on_adaptation_set(monkeypatch):
    monkeypatch.setattr(dash_builder, "find_init_and_index_ranges", lambda *_args, **_kwargs: ((0, 1), (2, 3)))
    manifest = dash_builder.Manifest(duration=1)

    manifest.add_audio_format(
        {
            "format_id": "251-1",
            "acodec": "opus",
            "asr": 48000,
            "ext": "webm",
            "audio_channels": 2,
            "url": "https://example.com/a",
            "container": "webm_dash",
            "language": "de-DE",
        }
    )

    assert manifest.audio_set.get("lang") == "de"
    assert "lang=\"de\"" in manifest.emit().decode("utf-8")


def _audio_format(format_id, language, language_preference):
    return {
        "format_id": format_id,
        "acodec": "opus",
        "asr": 48000,
        "ext": "webm",
        "audio_channels": 2,
        "url": "https://example.com/" + format_id,
        "container": "webm_dash",
        "language": language,
        "language_preference": language_preference,
    }


def test_manifest_adds_one_adaptation_set_per_audio_language(monkeypatch):
    monkeypatch.setattr(dash_builder, "find_init_and_index_ranges", lambda *_args, **_kwargs: ((0, 1), (2, 3)))
    manifest = dash_builder.Manifest(duration=1)

    manifest.add_audio_format(_audio_format("251-1", "de-DE", 10))
    manifest.add_audio_format(_audio_format("251-0", "en-US", -1))
    manifest.add_audio_format(_audio_format("251-2", "en-desc", -10))
    manifest.add_video_format(
        {
            "format_id": "248",
            "vcodec": "vp9",
            "fps": 24,
            "resolution": "1280x720",
            "ext": "webm",
            "url": "https://example.com/v",
            "container": "webm_dash",
        }
    )

    adaptation_sets = manifest.period.findall("AdaptationSet")
    assert [s.get("contentType") for s in adaptation_sets] == ["audio", "audio", "audio", "video"]
    assert [s.get("id") for s in adaptation_sets] == ["0", "2", "3", "1"]
    assert [s.get("lang") for s in adaptation_sets[:3]] == ["de", "en", "en"]
    assert [s.find("Role").get("value") for s in adaptation_sets] == ["main", "dub", "description", "main"]

    german, english, descriptive = adaptation_sets[:3]
    assert german.get("default") == "true"
    assert german.get("original") == "true"
    assert english.get("default") is None
    assert english.get("original") is None
    assert descriptive.get("impaired") == "true"
    assert all(len(s.findall("Representation")) == 1 for s in adaptation_sets)
    representation_ids = [s.find("Representation").get("id") for s in adaptation_sets]
    assert representation_ids == ["251-1", "251-0", "251-2", "248"]


def test_manifest_prefetch_ranges_probes_once_and_reraises_failures(monkeypatch):
    probed = []

    def fake_find(url, _container):
        probed.append(url)
        if url.endswith("251-0"):
            raise RuntimeError("probe failed")
        return (0, 1), (2, 3)

    monkeypatch.setattr(dash_builder, "find_init_and_index_ranges", fake_find)
    manifest = dash_builder.Manifest(duration=1)
    german = _audio_format("251-1", "de-DE", 10)
    english = _audio_format("251-0", "en-US", -1)

    manifest.prefetch_ranges([german, english])
    manifest.add_audio_format(german)
    with pytest.raises(RuntimeError, match="probe failed"):
        manifest.add_audio_format(english)

    assert sorted(probed) == ["https://example.com/251-0", "https://example.com/251-1"]
    assert len(manifest.period.findall("AdaptationSet")) == 2


def test_http_handler_head_and_get_methods_write_headers_and_body():
    class DummyWFile:
        def __init__(self):
            self.written = b""

        def write(self, data):
            self.written += data

    class DummyHandler:
        def __init__(self):
            self.mpd = b"manifest"
            self.calls = []
            self.wfile = DummyWFile()

        def send_response(self, code, msg):
            self.calls.append(("response", code, msg))

        def send_header(self, key, value):
            self.calls.append(("header", key, value))

        def end_headers(self):
            self.calls.append(("end",))

        def do_HEAD(self):
            dash_builder.HttpHandler.do_HEAD(self)

    handler = DummyHandler()
    dash_builder.HttpHandler.do_HEAD(handler)
    dash_builder.HttpHandler.do_GET(handler)

    assert ("response", 200, "OK") in handler.calls
    assert ("header", "Content-type", "application/dash+xml") in handler.calls
    assert ("header", "Content-Length", str(len(b"manifest"))) in handler.calls
    assert handler.wfile.written == b"manifest"


@pytest.fixture
def fake_clock(monkeypatch):
    """Deterministic dash_builder.monotonic: starts far from 0, +1 per call.

    The real monotonic clock counts from boot, so on a freshly booted machine it
    can be smaller than the refresh delay; tests must not depend on it.
    """
    state = {"now": 10_000.0}

    def monotonic():
        state["now"] += 1
        return state["now"]

    monkeypatch.setattr(dash_builder, "monotonic", monotonic)
    return state


def _manifest_id(url):
    return url.rsplit("/", 1)[-1][:-len(".mpd")]


class _ManifestRequest:
    def __init__(self, url):
        self.path = "/" + url.split("/", 3)[3]


class _LoopHttpd:
    """Fake server: counts handle_request calls and records server_close."""

    def __init__(self, on_request=None):
        self.calls = 0
        self.closed = False
        self._on_request = on_request

    def handle_request(self):
        self.calls += 1
        if self._on_request is not None:
            self._on_request(self.calls)

    def server_close(self):
        self.closed = True


def _install_fake_monitor(monkeypatch, abort_after):
    import sys
    import types

    state = {"checks": 0}

    class FakeMonitor:
        def abortRequested(self):
            state["checks"] += 1
            return state["checks"] > abort_after

    monkeypatch.setitem(sys.modules, "xbmc", types.SimpleNamespace(Monitor=FakeMonitor))


def test_handle_request_stops_and_resets_state_when_kodi_aborts(monkeypatch):
    dash_builder._reset_httpd_state_for_tests()
    _install_fake_monitor(monkeypatch, abort_after=3)
    httpd = _LoopHttpd()
    with dash_builder._HTTPD_STATE_LOCK:
        dash_builder._HTTPD = httpd
        dash_builder._HTTPD_THREAD = object()
        dash_builder._register_manifest_locked(b"manifest")

    dash_builder._handle_request(httpd)

    assert httpd.calls == 3
    assert httpd.closed is True
    assert dash_builder._HTTPD is None
    assert dash_builder._HTTPD_THREAD is None
    assert dash_builder._LATEST_MANIFEST_ID is None
    assert dash_builder._MANIFESTS == {}


def test_handle_request_keeps_serving_without_xbmc(monkeypatch):
    import sys

    class StopServing(Exception):
        pass

    def stop_after_five(calls):
        if calls == 5:
            raise StopServing()

    # A None entry makes "import xbmc" raise ImportError.
    monkeypatch.setitem(sys.modules, "xbmc", None)
    dash_builder._reset_httpd_state_for_tests()
    httpd = _LoopHttpd(on_request=stop_after_five)

    with pytest.raises(StopServing):
        dash_builder._handle_request(httpd)
    # No abort signal and no idle timeout: only the forced error ended the loop.
    assert httpd.calls == 5
    assert httpd.closed is True


def test_abort_requested_factory_without_monitor_never_aborts(monkeypatch):
    import sys
    import types

    monkeypatch.setitem(sys.modules, "xbmc", types.SimpleNamespace())
    assert dash_builder._abort_requested_factory()() is False


def test_stopping_an_old_server_keeps_the_state_of_a_newer_one(monkeypatch):
    dash_builder._reset_httpd_state_for_tests()
    _install_fake_monitor(monkeypatch, abort_after=0)
    old_httpd = _LoopHttpd()
    new_httpd = _LoopHttpd()
    new_thread = object()
    with dash_builder._HTTPD_STATE_LOCK:
        dash_builder._HTTPD = new_httpd
        dash_builder._HTTPD_THREAD = new_thread
        manifest_id = dash_builder._register_manifest_locked(b"manifest")

    dash_builder._handle_request(old_httpd)

    assert old_httpd.closed is True
    assert new_httpd.closed is False
    assert dash_builder._HTTPD is new_httpd
    assert dash_builder._HTTPD_THREAD is new_thread
    assert dash_builder._LATEST_MANIFEST_ID == manifest_id
    assert manifest_id in dash_builder._MANIFESTS


class _UsageHttpd(_LoopHttpd):
    """_LoopHttpd with a port; every request advances the fake clock by 1 s."""

    server_port = 8123

    def __init__(self, clock, on_request=None):
        def advance(calls):
            clock["now"] += 1
            if calls > 100_000:
                raise AssertionError("the serving loop did not stop")
            if on_request is not None:
                on_request(calls)

        super().__init__(on_request=advance)


class _FakePlaylist:
    def __init__(self, paths):
        self.paths = paths

    def size(self):
        return len(self.paths)

    def __getitem__(self, index):
        path = self.paths[index]
        return types.SimpleNamespace(getPath=lambda: path)


def _install_fake_kodi(monkeypatch, playing=None, video_playlist=(), abort_after=None):
    """Fake xbmc with a Player that plays `playing` and a video playlist."""
    state = {"checks": 0, "playing": playing}

    class FakeMonitor:
        def abortRequested(self):
            state["checks"] += 1
            return abort_after is not None and state["checks"] > abort_after

    class FakePlayer:
        def isPlaying(self):
            return state["playing"] is not None

        def getPlayingFile(self):
            return state["playing"]

    playlists = {1: _FakePlaylist(list(video_playlist)), 0: _FakePlaylist([])}
    monkeypatch.setitem(sys.modules, "xbmc", types.SimpleNamespace(
        Monitor=FakeMonitor,
        Player=FakePlayer,
        PlayList=lambda kind: playlists[kind],
        PLAYLIST_VIDEO=1,
        PLAYLIST_MUSIC=0,
    ))
    return state


@pytest.fixture
def settable_clock(monkeypatch):
    state = {"now": 10_000.0}
    monkeypatch.setattr(dash_builder, "monotonic", lambda: state["now"])
    return state


def _serve(httpd):
    with dash_builder._HTTPD_STATE_LOCK:
        dash_builder._HTTPD = httpd
        dash_builder._HTTPD_THREAD = object()
        dash_builder._register_manifest_locked(b"manifest")
    dash_builder._handle_request(httpd)


def test_handle_request_stops_an_unused_server_after_the_grace(monkeypatch, settable_clock):
    dash_builder._reset_httpd_state_for_tests()
    _install_fake_kodi(monkeypatch)
    httpd = _UsageHttpd(settable_clock)

    _serve(httpd)

    # First check after 5 s finds it unused; it stops 60 s after the registration.
    assert httpd.calls == dash_builder.DASH_HTTPD_UNUSED_GRACE_SECONDS + 5
    assert httpd.closed is True
    assert dash_builder._HTTPD is None
    assert dash_builder._HTTPD_THREAD is None
    assert dash_builder._MANIFESTS == {}


def test_unused_grace_counts_from_the_last_manifest_registration(monkeypatch, settable_clock):
    dash_builder._reset_httpd_state_for_tests()
    _install_fake_kodi(monkeypatch)

    def register_late(calls):
        # A manifest registered long after the server was found unused, e.g.
        # after a slow subtitle download.
        if calls == 50:
            with dash_builder._HTTPD_STATE_LOCK:
                dash_builder._register_manifest_locked(b"late")

    httpd = _UsageHttpd(settable_clock, on_request=register_late)

    _serve(httpd)

    assert httpd.calls == 50 + dash_builder.DASH_HTTPD_UNUSED_GRACE_SECONDS
    assert httpd.closed is True


def test_unused_grace_counts_from_the_last_manifest_request(monkeypatch, settable_clock):
    dash_builder._reset_httpd_state_for_tests()
    _install_fake_kodi(monkeypatch)

    def request_late(calls):
        if calls == 40:
            dash_builder.HttpHandler._resolve_manifest_payload(
                _ManifestRequest("http://127.0.0.1:8123/manifest/{}.mpd".format(
                    dash_builder._LATEST_MANIFEST_ID)))

    httpd = _UsageHttpd(settable_clock, on_request=request_late)

    _serve(httpd)

    assert httpd.calls == 40 + dash_builder.DASH_HTTPD_UNUSED_GRACE_SECONDS
    assert httpd.closed is True


def test_handle_request_keeps_a_server_whose_manifest_plays(monkeypatch, settable_clock):
    dash_builder._reset_httpd_state_for_tests()
    _install_fake_kodi(
        monkeypatch, playing="http://127.0.0.1:8123/manifest/x.mpd|User-Agent=ua", abort_after=500)
    httpd = _UsageHttpd(settable_clock)

    _serve(httpd)

    # Only the abort ended the loop.
    assert httpd.calls == 500
    assert httpd.closed is True


def test_handle_request_stops_once_the_manifest_has_stopped_playing(monkeypatch, settable_clock):
    dash_builder._reset_httpd_state_for_tests()
    kodi = _install_fake_kodi(monkeypatch, playing="http://127.0.0.1:8123/manifest/x.mpd")

    def stop_playing(calls):
        if calls == 300:
            kodi["playing"] = None

    httpd = _UsageHttpd(settable_clock, on_request=stop_playing)

    _serve(httpd)

    # The check at 300 s is the first one that finds it unused.
    assert httpd.calls == 300 + dash_builder.DASH_HTTPD_UNUSED_GRACE_SECONDS
    assert httpd.closed is True


def test_queued_manifest_keeps_the_server_for_at_most_the_queued_limit(monkeypatch, settable_clock):
    dash_builder._reset_httpd_state_for_tests()
    monkeypatch.setattr(dash_builder, "DASH_HTTPD_MAX_QUEUED_SECONDS", 200)
    _install_fake_kodi(monkeypatch, video_playlist=["http://127.0.0.1:8123/manifest/x.mpd"])
    httpd = _UsageHttpd(settable_clock)

    _serve(httpd)

    # Queued until 200 s after the last request, then the 60 s grace from there.
    assert httpd.calls == 200 + dash_builder.DASH_HTTPD_UNUSED_GRACE_SECONDS
    assert httpd.closed is True


def test_another_servers_url_in_the_playlist_does_not_keep_the_server(monkeypatch, settable_clock):
    dash_builder._reset_httpd_state_for_tests()
    _install_fake_kodi(monkeypatch, video_playlist=["http://127.0.0.1:9999/manifest/x.mpd"])
    httpd = _UsageHttpd(settable_clock)

    _serve(httpd)

    assert httpd.calls == dash_builder.DASH_HTTPD_UNUSED_GRACE_SECONDS + 5


def test_usage_probe_counts_a_playlist_that_changes_while_walked_as_queued(monkeypatch):
    class ShrinkingPlaylist:
        def size(self):
            return 2

        def __getitem__(self, _index):
            raise RuntimeError("the playlist has fewer entries now")

    class IdlePlayer:
        def isPlaying(self):
            return False

    monkeypatch.setitem(sys.modules, "xbmc", types.SimpleNamespace(
        Player=IdlePlayer,
        PlayList=lambda _kind: ShrinkingPlaylist(),
        PLAYLIST_VIDEO=1,
        PLAYLIST_MUSIC=0,
    ))

    probe = dash_builder._usage_probe_factory(_UsageHttpd({"now": 0.0}))

    assert probe() == dash_builder._QUEUED


def test_retiring_an_old_server_keeps_the_state_of_a_newer_one(settable_clock):
    dash_builder._reset_httpd_state_for_tests()
    old_httpd = _LoopHttpd()
    new_httpd = _LoopHttpd()
    with dash_builder._HTTPD_STATE_LOCK:
        dash_builder._HTTPD = new_httpd
        manifest_id = dash_builder._register_manifest_locked(b"manifest")
    settable_clock["now"] += dash_builder.DASH_HTTPD_UNUSED_GRACE_SECONDS

    assert dash_builder._retire_if_unused(old_httpd, 0) is True
    assert dash_builder._HTTPD is new_httpd
    assert manifest_id in dash_builder._MANIFESTS


def test_started_server_returns_from_handle_request_periodically(monkeypatch):
    dash_builder._reset_httpd_state_for_tests()

    class FakeHTTPServer:
        def __init__(self, _server_address, _handler):
            self.server_port = 8123
            self.timeout = None
            self.handle_timeout = None

    class FakeThread:
        def __init__(self, target, args):
            self.daemon = False

        def start(self):
            return None

    monkeypatch.setattr(dash_builder, "ThreadingHTTPServer", FakeHTTPServer)
    monkeypatch.setattr(dash_builder, "Thread", FakeThread)

    dash_builder.start_httpd(b"manifest")

    assert dash_builder._HTTPD.timeout == 1
    assert dash_builder._HTTPD.handle_timeout() is None


def test_start_httpd_uses_server_and_thread(monkeypatch):
    started = {"called": False}

    dash_builder._reset_httpd_state_for_tests()

    class FakeHTTPServer:
        def __init__(self, server_address, handler):
            self.server_address = server_address
            self.handler = handler
            self.server_port = 8123
            self.timeout = None
            self.handle_timeout = None

        def handle_request(self):
            raise TimeoutError()

    class FakeThread:
        def __init__(self, target, args):
            self.target = target
            self.args = args

        def start(self):
            started["called"] = True

    monkeypatch.setattr(dash_builder, "ThreadingHTTPServer", FakeHTTPServer)
    monkeypatch.setattr(dash_builder, "Thread", FakeThread)

    url = dash_builder.start_httpd(b"manifest")

    assert started["called"] is True
    assert url.startswith("http://127.0.0.1:8123/manifest/")
    assert url.endswith(".mpd")


def test_start_httpd_refreshes_manifest_after_timeout(monkeypatch, fake_clock):
    dash_builder._reset_httpd_state_for_tests()

    class FakeHTTPServer:
        def __init__(self, _server_address, _handler):
            self.server_port = 8123
            self.timeout = None
            self.handle_timeout = None

        def handle_request(self):
            raise TimeoutError()

    class FakeThread:
        def __init__(self, target, args):
            self.target = target
            self.args = args
            self.daemon = False

        def start(self):
            return None

    monkeypatch.setattr(dash_builder, "ThreadingHTTPServer", FakeHTTPServer)
    monkeypatch.setattr(dash_builder, "Thread", FakeThread)
    monkeypatch.setattr(dash_builder, "DASH_HTTPD_IDLE_TIMEOUT_SECONDS", 1)

    state = {"version": 1}

    def refresh_manifest():
        state["version"] += 1
        return "manifest-v{}".format(state["version"]).encode("utf-8")

    url = dash_builder.start_httpd(b"manifest-v1", refresh_manifest=refresh_manifest)
    manifest_id = url.rsplit("/", 1)[-1].replace(".mpd", "")

    entry = dash_builder._MANIFESTS[manifest_id]
    entry["refreshed_at"] = 0

    class DummyHandler:
        def __init__(self, path):
            self.path = path

    payload = dash_builder.HttpHandler._resolve_manifest_payload(DummyHandler(url.replace("http://127.0.0.1:8123", "")))

    assert payload == b"manifest-v2"


def test_start_httpd_reuses_the_same_server_between_plays(monkeypatch):
    dash_builder._reset_httpd_state_for_tests()

    class FakeHTTPServer:
        def __init__(self, _server_address, _handler):
            self.server_port = 8123
            self.timeout = None
            self.handle_timeout = None

        def handle_request(self):
            raise TimeoutError()

    class FakeThread:
        def __init__(self, target, args):
            self.target = target
            self.args = args

        def start(self):
            return None

    monkeypatch.setattr(dash_builder, "ThreadingHTTPServer", FakeHTTPServer)
    monkeypatch.setattr(dash_builder, "Thread", FakeThread)

    first = dash_builder.start_httpd(b"manifest-one")
    second = dash_builder.start_httpd(b"manifest-two")

    # The server is not shut down between plays: same port, two distinct manifests.
    assert dash_builder._HTTPD is not None
    assert first.split("/", 3)[2] == second.split("/", 3)[2]
    first_id = _manifest_id(first)
    second_id = _manifest_id(second)
    assert first_id is not None and second_id is not None
    assert first_id != second_id


def test_old_manifest_is_still_served_after_a_new_one_is_registered():
    dash_builder._reset_httpd_state_for_tests()

    first = dash_builder.start_httpd(b"manifest-one")
    second = dash_builder.start_httpd(b"manifest-two")

    class DummyHandler:
        def __init__(self, path):
            self.path = path

    first_path = "/manifest/{}.mpd".format(_manifest_id(first))
    second_path = "/manifest/{}.mpd".format(_manifest_id(second))

    assert dash_builder.HttpHandler._resolve_manifest_payload(DummyHandler(first_path)) == b"manifest-one"
    assert dash_builder.HttpHandler._resolve_manifest_payload(DummyHandler(second_path)) == b"manifest-two"


def test_manifest_cache_is_bounded_by_lru_eviction(fake_clock):
    dash_builder._reset_httpd_state_for_tests()

    first_id = _manifest_id(dash_builder.start_httpd(b"first"))
    for _index in range(dash_builder._MANIFEST_CACHE_SIZE - 1):
        dash_builder.start_httpd(b"filler")
    # Touch the first manifest so it becomes the most recently used entry.
    dash_builder._MANIFESTS[first_id]["last_access_at"] = dash_builder.monotonic()
    extra_id = _manifest_id(dash_builder.start_httpd(b"extra"))

    # The touched entry survived; the server is still up (eviction never closes it).
    assert first_id in dash_builder._MANIFESTS
    assert extra_id in dash_builder._MANIFESTS
    assert len(dash_builder._MANIFESTS) == dash_builder._MANIFEST_CACHE_SIZE
    assert dash_builder._HTTPD is not None


def test_manifest_cache_without_touch_evicts_the_oldest_entry(fake_clock):
    dash_builder._reset_httpd_state_for_tests()

    ids = [
        _manifest_id(dash_builder.start_httpd(b"m"))
        for _index in range(dash_builder._MANIFEST_CACHE_SIZE)
    ]
    dash_builder.start_httpd(b"new")

    assert ids[0] not in dash_builder._MANIFESTS
    assert len(dash_builder._MANIFESTS) == dash_builder._MANIFEST_CACHE_SIZE


def test_manifest_is_not_refreshed_before_the_refresh_delay(monkeypatch, fake_clock):
    dash_builder._reset_httpd_state_for_tests()
    monkeypatch.setattr(dash_builder, "DASH_HTTPD_IDLE_TIMEOUT_SECONDS", 30)
    calls = []

    def refresh_manifest():
        calls.append(1)
        return b"manifest-v2"

    url = dash_builder.start_httpd(b"manifest-v1", refresh_manifest=refresh_manifest)

    assert dash_builder.HttpHandler._resolve_manifest_payload(_ManifestRequest(url)) == b"manifest-v1"
    assert calls == []


def test_stale_manifest_refresh_updates_the_cache_and_resets_the_delay(monkeypatch, fake_clock):
    dash_builder._reset_httpd_state_for_tests()
    monkeypatch.setattr(dash_builder, "DASH_HTTPD_IDLE_TIMEOUT_SECONDS", 30)
    calls = []

    def refresh_manifest():
        calls.append(1)
        return "manifest-v{}".format(len(calls) + 1).encode("utf-8")

    url = dash_builder.start_httpd(b"manifest-v1", refresh_manifest=refresh_manifest)
    dash_builder._MANIFESTS[_manifest_id(url)]["refreshed_at"] = 0

    assert dash_builder.HttpHandler._resolve_manifest_payload(_ManifestRequest(url)) == b"manifest-v2"
    # Fresh again: the next request is served from the cache without re-resolving.
    assert dash_builder.HttpHandler._resolve_manifest_payload(_ManifestRequest(url)) == b"manifest-v2"
    assert len(calls) == 1


def test_failed_refresh_keeps_serving_the_cached_manifest(monkeypatch, fake_clock):
    dash_builder._reset_httpd_state_for_tests()
    monkeypatch.setattr(dash_builder, "DASH_HTTPD_IDLE_TIMEOUT_SECONDS", 30)

    def refresh_manifest():
        raise RuntimeError("resolve failed")

    url = dash_builder.start_httpd(b"manifest-v1", refresh_manifest=refresh_manifest)
    dash_builder._MANIFESTS[_manifest_id(url)]["refreshed_at"] = 0

    assert dash_builder.HttpHandler._resolve_manifest_payload(_ManifestRequest(url)) == b"manifest-v1"


def test_concurrent_requests_refresh_a_stale_manifest_once(monkeypatch):
    dash_builder._reset_httpd_state_for_tests()
    monkeypatch.setattr(dash_builder, "DASH_HTTPD_IDLE_TIMEOUT_SECONDS", 30)
    # Thread-safe fake clock: a fresh CI runner's real monotonic can be lower
    # than the refresh delay.
    clock = itertools.count(10_000)
    monkeypatch.setattr(dash_builder, "monotonic", lambda: next(clock))

    calls = []
    calls_lock = threading.Lock()
    four_calls_seen = threading.Event()

    def refresh_manifest():
        with calls_lock:
            calls.append(1)
            if len(calls) == 4:
                four_calls_seen.set()
        # On the fixed code only one caller enters; on the old code all four
        # do, which is exactly what this test must catch.
        four_calls_seen.wait(timeout=0.3)
        return b"manifest-v2"

    with dash_builder._HTTPD_STATE_LOCK:
        manifest_id = dash_builder._register_manifest_locked(
            b"manifest-v1", refresh_manifest=refresh_manifest
        )
    dash_builder._MANIFESTS[manifest_id]["refreshed_at"] = 0
    url = "http://127.0.0.1:8123/manifest/{}.mpd".format(manifest_id)

    barrier = threading.Barrier(4)
    payloads = []

    def fetch():
        barrier.wait(timeout=5)
        payloads.append(
            dash_builder.HttpHandler._resolve_manifest_payload(_ManifestRequest(url))
        )

    threads = [threading.Thread(target=fetch) for _index in range(4)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=5)
        assert not thread.is_alive()

    assert len(calls) == 1
    assert payloads == [b"manifest-v2"] * 4


def test_serving_a_manifest_marks_it_recently_used_for_eviction(fake_clock):
    dash_builder._reset_httpd_state_for_tests()

    urls = [dash_builder.start_httpd(b"m") for _index in range(dash_builder._MANIFEST_CACHE_SIZE)]
    # Make the access order deterministic, then request the oldest entry.
    for index, url in enumerate(urls):
        dash_builder._MANIFESTS[_manifest_id(url)]["last_access_at"] = index
    dash_builder.HttpHandler._resolve_manifest_payload(_ManifestRequest(urls[0]))

    dash_builder.start_httpd(b"new")

    assert _manifest_id(urls[0]) in dash_builder._MANIFESTS
    assert _manifest_id(urls[1]) not in dash_builder._MANIFESTS
    assert dash_builder.HttpHandler._resolve_manifest_payload(_ManifestRequest(urls[1])) is None


class FakeRangeResponse(FakeStreamResponse):
    status_code = 206


def test_find_init_and_index_ranges_fetches_only_missing_bytes(monkeypatch):
    moov_box = (20000).to_bytes(4, "big") + b"moov" + (b"\x00" * 19992)
    sidx_box = b"\x00\x00\x00\x18" + b"sidx" + (b"\x00" * 16)
    media = moov_box + sidx_box + (b"\x00" * 100000)
    requested = []

    def fake_get(_url, headers, timeout, stream):
        requested.append(headers["Range"])
        start, end = (int(value) for value in headers["Range"][len("bytes="):].split("-"))
        return FakeRangeResponse(media[start:end + 1])

    monkeypatch.setattr(dash_builder.requests, "get", fake_get)

    init_range, index_range = dash_builder.find_init_and_index_ranges("https://x", "mp4_dash")

    assert requested == ["bytes=0-4095", "bytes=4096-16383", "bytes=16384-65535"]
    assert init_range == (0, 19999)
    assert index_range == (20000, 20023)


def test_fetch_range_handles_server_ignoring_range(monkeypatch):
    media = bytes(range(256)) * 100
    response = FakeStreamResponse(media)
    response.status_code = 200
    monkeypatch.setattr(dash_builder.requests, "get", lambda *_a, **_k: response)

    data, offset = dash_builder._fetch_range("https://x", 4096, 16383)

    assert offset == 0
    assert data == media[:16384]

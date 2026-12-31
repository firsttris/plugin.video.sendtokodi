---
description: >-
  How SendToKodi turns a link into a stream: yt-dlp, managed Deno, DASH manifest builder, stream selection,
  SponsorBlock and files on disk.
---

# How it works

SendToKodi gets a URL into [yt-dlp](https://github.com/yt-dlp/yt-dlp), keeps yt-dlp and its JavaScript runtime
current, and turns the result into something Kodi plays well.

## Overview

```mermaid
flowchart LR
    subgraph Clients
        B[Browser extension]
        K[Kore on Android]
        S[iOS/macOS Shortcut]
        J[Scripts, Home Assistant,<br>playlists, other add-ons]
    end
    B & K & S & J -- "JSON-RPC Player.Open<br>plugin://plugin.video.sendtokodi/?url=…" --> Kodi
    subgraph Kodi
        P[SendToKodi<br>service.py]
        Y[yt-dlp<br>managed copy]
        D[Deno / QuickJS<br>JavaScript runtime]
        M[DASH manifest builder<br>local HTTP server]
        I[InputStream Adaptive]
        V[Video player]
        P --> Y
        Y -. "JS challenges" .-> D
        P --> M
        M --> I
        P --> I
        I --> V
        P -- direct URL --> V
    end
    Y -- "page, stream info" <--> W[(Website)]
```

Every playback runs through `service.py`; the logic is in `core/`, tested without Kodi (see
[Development](development.md#project-structure)).

## The resolve-and-play flow

1. **Parse the request** (`core.addon_params`). A queue request is appended to Kodi's playlist and the call ends.
2. **Find yt-dlp** (`configure_managed_ytdlp`): the installed copy, without network access. It is downloaded only when
   none is installed.
3. **Build the options:** defaults, then the [config file](settings.md#using-a-yt-dlp-config-file), then the request's
   options, then the JavaScript runtime.
4. **Resolve** with `YoutubeDL.extract_info`. With auto-download on, the file is downloaded now.
5. **Playlist or single item:** each playlist entry becomes a SendToKodi plugin URL, resolved when played. Nested
   playlists (the tabs of a channel) are flattened.
6. **[Select the stream](#stream-selection)** and hand the `ListItem` to Kodi (`setResolvedUrl`).
7. **Check for runtime updates** while Kodi plays.

## Managed runtimes

Kodi's repositories are too slow for yt-dlp's weekly changes, so the add-on keeps its own yt-dlp and Deno in its data
folder. `core.managed_runtime` is the shared logic, `core.ytdlp_manager` and `core.deno_manager` the two runtimes.

- **Where:** `ytdlp/versions/<version>/` and `deno/versions/<version>/`; `ytdlp_version.txt` and `deno_version.txt`
  name the active one. Up to three yt-dlp and two Deno versions are kept. An older one chosen by hand is recorded in
  `…_pinned_version.txt`, and automatic updates pause.
- **Sources:** stable yt-dlp is the `yt-dlp.tar.gz` asset of [yt-dlp/yt-dlp](https://github.com/yt-dlp/yt-dlp/releases)
  (very old releases: the tag archive), nightly comes from
  [yt-dlp/yt-dlp-nightly-builds](https://github.com/yt-dlp/yt-dlp-nightly-builds/releases), Deno from
  [denoland/deno](https://github.com/denoland/deno/releases) (Linux and macOS on x86_64 and ARM64, Windows on x86_64).
- **Integrity:** every download is checked against the SHA-256 of the same release (`SHA2-256SUMS`,
  `<asset>.sha256sum`); a mismatch aborts. Only a release without checksum (very old, or the tag archive) installs
  unverified, with a warning. Extraction checks paths, so an archive can't write outside its folder.
- **Updates** run after the stream is with Kodi (also after a failed resolve), for the next playback: at most every
  six hours, four times as long when GitHub says *not modified*, with backoff from five minutes to a day on failures.
- **Without auto-update**, a missing yt-dlp triggers a yes/no dialog at most once a day.
- **System channel:** no downloads; `import yt_dlp` from Kodi's Python.

### The JavaScript runtime

YouTube requires solving JavaScript challenges since 2025. yt-dlp does that with an external runtime plus a script
from GitHub (the `ejs` remote component): the add-on passes `js_runtimes` and `remote_components: {'ejs:github'}`.

`core.addon_params.resolve_js_runtime_opts` follows the *JavaScript runtime mode* setting:

| Mode | Runtime |
|---|---|
| `auto` | QuickJS on ARMv7 if a path is set, else Deno (downloaded if needed), else QuickJS if a path is set |
| `deno` | Deno |
| `quickjs` | The *QuickJS binary path*, if executable |
| `disabled` | None; sites with challenges fail |

Deno has no ARMv7 and no Android build ([ARMv7](troubleshooting.md#armv7-devices-raspberry-pi-2-and-3-32-bit),
[Android](troubleshooting.md#android-android-tv-fire-tv)).

## Stream selection

`core.playback_selection.select_playback_source` takes the first that applies:

1. The stream chosen with *Ask which stream to play* (if unplayable, automatic selection).
2. The downloaded file, with auto-download.
3. The site's own manifest (DASH `.mpd`, HLS `.m3u8`), if *Use original manifest* is on, ISA supports it and it
   respects the maximum resolution.
4. A DASH manifest built from separate video and audio, if the builder is on. This is how YouTube plays above 720p.
5. The best progressive format (one file) within the maximum resolution, in Kodi's own player.

The maximum resolution caps the video width; *Adaptive (auto quality)* lifts the cap. Audio-only results become a
music item, so Kodi shows its visualisation.

## The DASH manifest builder

Kodi can't join separate video and audio, InputStream Adaptive can, with a DASH manifest. `core.dash_builder` writes it:

- It reads the first bytes of each format to find the initialisation and index ranges (`sidx` in MP4, Cues in WebM).
- The manifest has one adaptation set for video and one per audio language; descriptive audio is not the default.
- A small localhost server serves the manifest. The media URLs in it point at the site, so no media passes through the
  add-on. It stays up while a manifest plays or waits in a playlist, stops 60 seconds later, and keeps the 20 most
  recent manifests.
- Stream URLs expire: if ISA asks again after the *DASH manifest refresh delay* (120 s) without a request, the page is
  resolved anew.

## Headers, subtitles and metadata

- **Headers:** many sites answer 403 without the `User-Agent`, `Referer` and cookies yt-dlp used. They go to ISA as
  `inputstream.adaptive.manifest_headers` and `stream_headers`, or after `|` on the URL for Kodi's player.
- **Subtitles** are downloaded to `subtitles/` (20-second timeout per file) and attached to the item.
- **Title, description and thumbnail** come from yt-dlp.

## SponsorBlock

The plugin call ends once Kodi has the stream, so `sponsorblock_service.py`, a service of the add-on, does the
skipping. It gets the video ID from the plugin, asks the
[SponsorBlock API](https://wiki.sponsor.ajay.app/w/API_Docs) by hash prefix (the server doesn't learn the video) and
seeks over each segment once. A failing API only costs the skipping.

## Resuming

The same service follows the playback time and stores it per page URL in `positions.json` (the 100 newest). Next time
it seeks there, unless Kodi already resumed.

## Files on disk

Everything is under `special://profile/addon_data/plugin.video.sendtokodi/`, survives add-on updates and goes away with
*Uninstall → also delete settings and data*:

| Path | Contents |
|---|---|
| `settings.xml` | The settings |
| `history.json`, `positions.json` | Playback history, resume positions |
| `ytdlp/versions/<version>/` | Installed yt-dlp versions |
| `ytdlp/ytdlp_version.txt`, `ytdlp/*.json` | Active version, update state per channel |
| `deno/versions/<version>/` | Installed Deno versions |
| `deno/deno_version.txt`, `deno/*.json` | Active version, update state |
| `downloads/` | Auto-downloaded media (configurable) |
| `subtitles/` | Subtitle files |
| `yt-dlp-config-copy.conf` | Copy of a config file from a network share |

`special://profile` is Kodi's user data folder: `~/.kodi/userdata` on Linux, `%APPDATA%\Kodi\userdata` on Windows,
`/storage/.kodi/userdata` on LibreELEC and CoreELEC.

## Why it is built this way

- **yt-dlp inside Kodi, not a server next to it:** nothing else to install or keep running, and clients only send a URL.
- **Managed, not bundled, runtimes:** a bundled yt-dlp would be outdated within weeks.
- **A manifest builder, not a proxy:** media flows straight from the website to InputStream Adaptive.
- **A testable core:** `core` takes Kodi's functions as parameters or imports `xbmc` lazily.

---
description: >-
  Every SendToKodi setting in Kodi: auto-download, JavaScript runtime, yt-dlp updates and config file, adaptive
  streaming, resolution and SponsorBlock.
---

# Settings

Open them via *Add-ons → My add-ons → Video add-ons → SendToKodi → Configure*, or from *Add-ons → Video add-ons*.
Settings marked *Advanced* or *Expert* show only at that Kodi settings level (button at the bottom left of the dialog).

## General

| Setting | Default | What it does |
|---|---|---|
| **Keep a playback history** | on | Lists what you played when you open the add-on. Off: nothing new is recorded and videos don't resume; old entries stay until you clear them. See [Playback history](usage.md#playback-history). |
| **Continue videos where they were stopped** | on | A video you stopped halfway continues there. Needs the playback history. |
| **Auto-download resolved media before playback** | off | Downloads first, then plays the local file. See [Downloading instead of streaming](usage.md#downloading-instead-of-streaming). |
| **Media download path** (Advanced) | add-on data folder | Default: `special://profile/addon_data/plugin.video.sendtokodi/downloads`. Must be on this device or a share mounted by the operating system; Kodi paths such as `smb://` don't work. |
| **Maximum number of playlist entries** (Advanced) | 200 | Most entries of a playlist or channel put into Kodi's playlist; fewer start faster. *All* removes the limit. A link to a video inside a playlist always starts at that video. |
| **Load only these subtitle languages** (Advanced) | empty (all) | Codes separated by commas, such as `en,de`; `de` includes `de-DE`. Playback waits for subtitles, so naming languages starts videos faster. |
| **Enable legacy Python embed workarounds** (Expert) | off | Patch for a `stderr` quirk of Kodi's Python on some old builds. Only if a traceback in the log mentions `isatty`. |

## JavaScript Runtime

YouTube and a few other sites need a JavaScript runtime. The add-on manages [Deno](https://deno.com); the lighter
[QuickJS](https://bellard.org/quickjs/) is the alternative.

| Setting | Default | What it does |
|---|---|---|
| **JavaScript runtime mode** | `Auto` | `auto`: Deno; QuickJS if a path is set and the device is ARMv7 or Deno is unavailable. `deno`: always Deno. `quickjs`: the binary below. `disabled`: none, YouTube won't play. |
| **QuickJS binary path** (Advanced) | empty | Path to a `qjs` executable, for `quickjs` and `auto`. Needed on [ARMv7 devices](troubleshooting.md#armv7-devices-raspberry-pi-2-and-3-32-bit). |
| **Auto-update Deno JavaScript runtime** | on | Downloads Deno when missing and checks for new releases. |
| **Installed Deno version** | | Read only. |
| **Manage Deno version** | | Install, activate or delete one of the latest 20 releases or an installed version. Keeps up to two (over 100 MB each). |
| **Update Deno now** | | Installs the latest release. |

## yt-dlp

[yt-dlp](https://github.com/yt-dlp/yt-dlp) turns a website into a stream. Websites change often, so the add-on keeps
its own copy and updates it between add-on releases.

| Setting | Default | What it does |
|---|---|---|
| **yt-dlp release channel** | `Stable` | `Stable`: official releases. `Nightly`: [nightly builds](https://github.com/yt-dlp/yt-dlp-nightly-builds), often with site fixes weeks earlier. `System`: the yt-dlp Kodi's Python can already import, nothing is downloaded. A switch applies with the next download. |
| **Auto-update yt-dlp** | on | Downloads yt-dlp when missing and checks for new releases. Off: a missing yt-dlp is offered for download, at most once a day. |
| **Installed yt-dlp version** | | Read only: the version in use. |
| **Manage yt-dlp version** | | Install, activate or delete one of the latest 20 releases or an installed version. Keeps up to three, to go back when a release breaks a site. An older version you choose stays: automatic updates pause until you choose the newest, press *Update yt-dlp now* or switch channel. The same applies to Deno. |
| **Update yt-dlp now** | | Installs the latest release of the channel. |
| **yt-dlp config file** | empty | Path to a [yt-dlp configuration file](https://github.com/yt-dlp/yt-dlp#configuration). See [below](#using-a-yt-dlp-config-file). |

With auto-update on, new releases are checked after a playback, at most every six hours.

> [!TIP]
> `System` is for platforms that package yt-dlp themselves: the package **and its dependencies** must be importable by
> Kodi's Python. On a normal Kodi, stay on `Stable` or `Nightly`.

### Using a yt-dlp config file

One yt-dlp command line option per line:

```text
# Log in to sites that require it, with cookies exported from your browser
--cookies /storage/.kodi/userdata/addon_data/plugin.video.sendtokodi/cookies.txt

# Prefer a different YouTube client
--extractor-args "youtube:player_client=tv"

# Tolerate slow sites
--socket-timeout 30

# Use a proxy
--proxy socks5://127.0.0.1:1080
```

- Cookies are the usual fix for *Sign in to confirm you're not a bot*, age-restricted and members-only videos
  ([how to export them](https://github.com/yt-dlp/yt-dlp/wiki/FAQ#how-do-i-pass-cookies-to-yt-dlp)).
- Only the options in this file apply; yt-dlp's default config locations are not read.
- Files on `smb://` or `nfs://` work. Changes apply on the next playback.
- Download options (output templates, post-processors) matter only with auto-download.
- A wrong option shows *Could not load yt-dlp config*; the log names it.

## Adaptive

Adaptive streaming (DASH and HLS, with quality switching) through
[InputStream Adaptive](https://kodi.wiki/view/Add-on:InputStream_Adaptive) (ISA).

| Setting | Default | What it does |
|---|---|---|
| **Check if my Kodi supports adaptive streaming** | | InputStream Helper checks ISA and installs it if possible. |
| **Use original manifest (experimental)** | on | Gives ISA the site's own DASH or HLS manifest. Off: direct stream URLs or the add-on's own DASH manifest. |
| **Use DASH manifest builder (experimental)** | on | Joins separate video and audio streams, which YouTube needs above 720p. See [The DASH manifest builder](how-it-works.md#the-dash-manifest-builder). |
| **DASH manifest refresh delay (seconds)** | 120 | After this long without a request, the next one rebuilds the manifest with fresh URLs. 10 to 600. |
| **Ask which stream to play** | off | Lists all formats before every playback. See [Stream selection](usage.md#stream-selection). |
| **Audio-only HLS: disable Opus for native m3u streams** | on | Kodi can't play Opus in audio-only HLS without ISA. Turn off only if a stream has no other codec. |
| **Skip DASH video codecs** (Expert) | `none` | Codec prefixes to avoid, separated by commas, such as `av01`, for devices that can't decode them. Ignored if nothing else is offered. |
| **Maximum resolution** | 1920x1080 (FHD) | Caps the video width: 8K, 4K, 2K, Full HD, HD or SD. *Adaptive (auto quality)* removes the cap and lets ISA follow the bandwidth. |

## SponsorBlock

Skips sponsor segments and the like in YouTube videos, using the community database of
[SponsorBlock](https://sponsor.ajay.app). Each segment is skipped once; seek back to watch it.

| Setting | Default | What it does |
|---|---|---|
| **Skip SponsorBlock segments in YouTube videos** | off | Turns SponsorBlock on. Starting takes no longer; if the server can't be reached, nothing is skipped. |
| **Skip sponsors**, **unpaid/self promotion**, **interaction reminders** | on | [Segment categories](https://wiki.sponsor.ajay.app/w/Types) to skip. |
| **Skip intermissions/intro animations**, **endcards/credits**, **previews/recaps**, **hooks/greetings**, **filler tangents**, **non-music sections** | off | More categories. |
| **Show a notification when a segment is skipped** | on | On every skip. |
| **SponsorBlock server** (Expert) | `https://sponsor.ajay.app` | For a mirror or your own instance. |

<div align="center">

<h1>The whole web. On your Kodi.</h1>

<img src="docs/banner.png" alt="SendToKodi: a tablet sends the video from the browser to Kodi on the TV" width="900">

**The Kodi add-on that plays YouTube, Twitch, Vimeo, SoundCloud and 1000+ other websites.**

Send a link from your browser, phone or script, and Kodi plays it in the best quality the site offers, with its own
player, subtitles and remote. [yt-dlp](https://github.com/yt-dlp/yt-dlp) resolves the link on the Kodi device and
keeps itself up to date.

[![Build](https://github.com/firsttris/plugin.video.sendtokodi/actions/workflows/build-master.yml/badge.svg)](https://github.com/firsttris/plugin.video.sendtokodi/actions/workflows/build-master.yml)
[![Coverage](https://codecov.io/gh/firsttris/plugin.video.sendtokodi/graph/badge.svg)](https://app.codecov.io/gh/firsttris/plugin.video.sendtokodi)
[![Release](https://img.shields.io/github/v/release/firsttris/plugin.video.sendtokodi?label=Release&color=17b2e7)](https://github.com/firsttris/plugin.video.sendtokodi/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow)](LICENSE.md)
[![Docs](https://img.shields.io/badge/Docs-firsttris.github.io-17b2e7?logo=astro&logoColor=white)](https://firsttris.github.io/plugin.video.sendtokodi/)
[![Kodi 20+](https://img.shields.io/badge/Kodi-20%20%7C%2021-17B2E7?logo=kodi&logoColor=white)](https://kodi.tv)
[![Powered by yt-dlp](https://img.shields.io/badge/Powered%20by-yt--dlp-ff0000)](https://github.com/yt-dlp/yt-dlp)

[Why?](#why-sendtokodi) •
[Features](#features) •
[Quick start](#quick-start) •
[FAQ](#faq) •
[Documentation](https://firsttris.github.io/plugin.video.sendtokodi/) •
[Development](#development)

🖼️ **[Tour in pictures](https://firsttris.github.io/plugin.video.sendtokodi/)**: what SendToKodi does, from the link to the big screen

🤖 **Let an agent set it up**: give Claude Code or another coding agent SSH access to your Kodi device, see [Quick start](#quick-start)

<sub>Deutsch: SendToKodi ist ein Kodi-Add-on, das Links von YouTube, Twitch, Vimeo, SoundCloud und über 1000 weiteren Websites auf Kodi abspielt, gesendet vom Browser, Handy oder Skript. Das Add-on spricht auch Deutsch; die [Dokumentation](https://firsttris.github.io/plugin.video.sendtokodi/de/) hat Startseite und Übersicht auf Deutsch, alles Weitere auf Englisch.</sub>

</div>

## Why SendToKodi?

**A "cast to Kodi" button for the whole web.** 📺

You find a video on your laptop or phone and want to watch it on the TV. With SendToKodi you share the link to
[Kodi](https://kodi.tv) and it plays there. No casting app, no screen mirroring, no server in between: Kodi fetches
the video itself, so your phone can go to sleep.

**For whom?** Anyone with Kodi 20 or newer on a TV, streaming box or PC (Android TV, Fire TV, LibreELEC, CoreELEC,
Raspberry Pi, Windows, Linux, macOS) who finds videos on the laptop or phone and wants to watch them on the big
screen; and anyone who wants Kodi to play web videos from scripts, playlists or Home Assistant.

- **1000+ websites**: YouTube videos, playlists and channels, Twitch streams and VODs, Vimeo, SoundCloud, Bandcamp,
  Reddit, TikTok, public broadcasters' media libraries, direct links, and every other site
  [yt-dlp supports](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md)
- **Keeps working**: sites change all the time; the add-on updates yt-dlp on its own, with a nightly channel for
  fixes weeks before the next release
- **Kodi does the playing**: adaptive streaming up to 4K and 8K, Kodi's player, subtitles and remote
- **Free and open**: MIT licence, no tracking, nothing between you and the website

## Features

In short; the details are on the linked page of the [documentation](https://firsttris.github.io/plugin.video.sendtokodi/).

| Area | What SendToKodi does |
|---|---|
| 🌐 [Send links](https://firsttris.github.io/plugin.video.sendtokodi/usage.html) | From the browser extension for Chrome, Firefox and Edge, Kore on Android, an Apple Shortcut on iPhone and Mac, or Kodi itself |
| 📺 [Best quality](https://firsttris.github.io/plugin.video.sendtokodi/settings.html#adaptive) | DASH and HLS through InputStream Adaptive, up to 4K and 8K, a DASH manifest builder for sites that serve video and audio separately, like YouTube; stream selection and maximum resolution |
| 🔄 [Self-updating](https://firsttris.github.io/plugin.video.sendtokodi/settings.html#yt-dlp) | yt-dlp and the Deno JavaScript runtime are downloaded and updated automatically; *Stable*, *Nightly* or *System*, with a version switcher to roll back |
| 📋 [Playlists and queue](https://firsttris.github.io/plugin.video.sendtokodi/usage.html#playlists-and-the-queue) | Send a whole playlist or channel, or queue videos one by one without interrupting playback; playback history |
| 💬 [Subtitles and artwork](https://firsttris.github.io/plugin.video.sendtokodi/usage.html#subtitles) | Title, thumbnail and subtitles from the website appear in Kodi's player |
| ⏭️ [SponsorBlock](https://firsttris.github.io/plugin.video.sendtokodi/settings.html#sponsorblock) | Optionally skips sponsor segments, self promotion and other parts of YouTube videos you choose |
| 🔐 [Logins and options](https://firsttris.github.io/plugin.video.sendtokodi/settings.html#using-a-yt-dlp-config-file) | A yt-dlp config file for cookies, proxies and extractor arguments, or options per request |
| 💾 [Download](https://firsttris.github.io/plugin.video.sendtokodi/usage.html#downloading-instead-of-streaming) | Optionally downloads the media before playback, for unstable connections or to keep a copy |
| 🔌 [Integration](https://firsttris.github.io/plugin.video.sendtokodi/integration.html) | JSON-RPC, `plugin://` URLs, M3U playlists, STRM files, other add-ons, Home Assistant |

### Send links to Kodi

The add-on receives links; one of these sends them:

| From | With | Get it |
|---|---|---|
| **Chrome, Edge, Brave, Vivaldi, Opera** | SendToKodi browser extension: one click, keyboard shortcut or right-click *Play on Kodi* | [Chrome Web Store](https://chrome.google.com/webstore/detail/sendtokodi/gbcpfpcacakaadapjcdchbdmdnfbnbaf) · [Edge Add-ons](https://microsoftedge.microsoft.com/addons/detail/sendtokodi/cfaaejdnkempodfadjkjfblimmakeaij) |
| **Firefox** | SendToKodi browser extension | [Mozilla Add-ons](https://addons.mozilla.org/firefox/addon/sendtokodi/) |
| **Android** | Kore, the official Kodi remote, via the share menu | [Google Play](https://play.google.com/store/apps/details?id=org.xbmc.kore) |
| **iPhone, iPad, Mac** | Apple Shortcut via the share sheet | [SendToKodi-OSX.shortcut](https://raw.githubusercontent.com/firsttris/plugin.video.sendtokodi/refs/heads/master/SendToKodi-OSX.shortcut) |
| **Scripts, Home Assistant, playlists** | Kodi's JSON-RPC API or a `plugin://` URL | [Integration](https://firsttris.github.io/plugin.video.sendtokodi/integration.html) |

The browser extension has its own repository and documentation:
[firsttris/chrome.sendtokodi](https://github.com/firsttris/chrome.sendtokodi) ·
[firsttris.github.io/chrome.sendtokodi](https://firsttris.github.io/chrome.sendtokodi/).

## SendToKodi and the alternatives

| | How it works | Difference |
|---|---|---|
| Screen mirroring (Miracast, AirPlay, tab casting) | The phone or laptop renders the video and streams its screen | Lower quality, the device has to stay on; with SendToKodi Kodi fetches the video itself |
| Chromecast | The site's own cast button sends the video to a Chromecast | Only sites with a cast button; SendToKodi works on every site yt-dlp supports, on the Kodi you already have |
| A Kodi add-on per site (e.g. a YouTube add-on) | Browse the site on the TV with the remote | One add-on per site, searching with a remote; with SendToKodi you find the video on your phone or laptop and send it |
| yt-dlp on a computer | Download the video, then copy it to Kodi | Works, but by hand; SendToKodi runs yt-dlp on the Kodi device and streams right away |

## Quick start

Requires **Kodi 20 or newer** on any platform: Windows, Linux, macOS, Android, Android TV, Fire TV, LibreELEC,
CoreELEC. The add-on is not in the official Kodi repository, so install the SendToKodi repository first; it keeps the
add-on updated automatically.

1. Download [repository.sendtokodi-1.0.0.zip](https://github.com/firsttris/repository.sendtokodi/raw/refs/heads/master/repository.sendtokodi-1.0.0.zip)
   to a place your Kodi can reach. On a TV without a USB stick or network share, add
   `https://firsttris.github.io/plugin.video.sendtokodi/repo/` as a source in Kodi's **File manager** instead and
   pick the ZIP from there in step 2.
2. In Kodi, go to **Add-ons → Install from zip file** and install the ZIP (allow *Unknown sources* once if Kodi asks).
3. Go to **Add-ons → Install from repository → SendToKodi Repository → Video add-ons** and install **SendToKodi**.
4. To send links from other devices, turn on **Allow remote control via HTTP** in Kodi's
   *Settings → Services → Control*, then set up one of the [senders](#send-links-to-kodi).

**From an agent:** for Kodi on LibreELEC, CoreELEC or a Linux box, give Claude Code or another coding agent SSH access
to the device and say: "Install the SendToKodi add-on from its repository on my Kodi and turn on remote control via
HTTP, following the [installation guide](https://firsttris.github.io/plugin.video.sendtokodi/installation.html)."

On the first playback, the add-on downloads yt-dlp and, for YouTube, the Deno JavaScript runtime. Manual
installation, updating and the first start: [Installation guide](https://firsttris.github.io/plugin.video.sendtokodi/installation.html).
Every setting: [Settings](https://firsttris.github.io/plugin.video.sendtokodi/settings.html), opened in Kodi via
**Add-ons → My add-ons → Video add-ons → SendToKodi → Configure**.

## FAQ

<details>
<summary><b>Which sites work?</b></summary>

Everything on [yt-dlp's list](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md), plus direct links to
media files. DRM-protected services (Netflix, Disney+, Prime Video) do not work.
</details>

<details>
<summary><b>A video doesn't play. What now?</b></summary>

Update yt-dlp (*Settings → yt-dlp → Update yt-dlp now*), try the *Nightly* channel, and check the URL with
`yt-dlp --simulate "<url>"` outside Kodi. If yt-dlp fails there too, the fix has to come from yt-dlp; the add-on
picks it up automatically. More in the
[troubleshooting guide](https://firsttris.github.io/plugin.video.sendtokodi/troubleshooting.html), with the log
location and the common yt-dlp error messages.
</details>

<details>
<summary><b>YouTube doesn't play, or only in 720p.</b></summary>

Make sure *Installed Deno version* shows a version and the runtime mode is not *disabled*; on a 32-bit Raspberry Pi 2
or 3, use QuickJS. For more than 720p, turn on the DASH manifest builder and raise *Maximum resolution*.
</details>

<details>
<summary><b>Is this like Chromecast?</b></summary>

Similar in effect: the link goes to Kodi and Kodi fetches the video itself. Your phone or laptop is not involved in
the playback.
</details>

<details>
<summary><b>Why isn't it in the official Kodi repository?</b></summary>

The official repository doesn't allow add-ons that download code at runtime, and SendToKodi has to update yt-dlp on
its own to keep up with the websites.
</details>

<details>
<summary><b>Does it work on Android TV, Fire TV, Raspberry Pi?</b></summary>

Yes, on every platform Kodi 20+ runs on. Only the YouTube JavaScript runtime needs a 64-bit system or QuickJS.
</details>

<details>
<summary><b>Can I call it from scripts or Home Assistant?</b></summary>

Yes. Anything that can make Kodi play a `plugin://` URL can use SendToKodi:

```json
{
  "jsonrpc": "2.0",
  "method": "Player.Open",
  "params": {
    "item": {
      "file": "plugin://plugin.video.sendtokodi/?url=https%3A%2F%2Fwww.youtube.com%2Fwatch%3Fv%3DTLNdBIRTNM4"
    }
  },
  "id": 1
}
```

Send it as a `POST` to `http://<kodi-ip>:8080/jsonrpc` with Kodi's web server credentials. Add `action=queue` to
queue instead of play, and `yt-dlp-options` with a JSON object for per-request yt-dlp options such as a login. The
full URL format, `curl` and Python examples, playlists, STRM files and Home Assistant are in the
[integration guide](https://firsttris.github.io/plugin.video.sendtokodi/integration.html).
</details>

More answers in the [FAQ](https://firsttris.github.io/plugin.video.sendtokodi/faq.html).

## Documentation

Everything in detail, with search: **https://firsttris.github.io/plugin.video.sendtokodi/**. To get started
[Installation](https://firsttris.github.io/plugin.video.sendtokodi/installation.html) and
[Usage](https://firsttris.github.io/plugin.video.sendtokodi/usage.html), to configure it
[Settings](https://firsttris.github.io/plugin.video.sendtokodi/settings.html), for automation
[API & integration](https://firsttris.github.io/plugin.video.sendtokodi/integration.html), for the background
[How it works](https://firsttris.github.io/plugin.video.sendtokodi/how-it-works.html). The source is in [docs/](docs/).

## Development

[![Python](https://img.shields.io/badge/Python-3776ab?logo=python&logoColor=white)](https://www.python.org)
[![pytest](https://img.shields.io/badge/pytest-0a9edc?logo=pytest&logoColor=white)](https://pytest.org)
[![yt-dlp](https://img.shields.io/badge/yt--dlp-ff0000)](https://github.com/yt-dlp/yt-dlp)
[![Deno](https://img.shields.io/badge/Deno-000000?logo=deno&logoColor=white)](https://deno.com)

```bash
git clone https://github.com/firsttris/plugin.video.sendtokodi.git
cd plugin.video.sendtokodi
python3 -m venv .venv && source .venv/bin/activate
python -m pip install -r requirements-dev.txt
pytest
```

The logic lives in `core/` and is unit-tested without Kodi; `service.py` is the entry point Kodi runs. Symlink the
checkout into Kodi's `addons` folder to run it. Setup, project structure, CI and the release process:
[Development](https://firsttris.github.io/plugin.video.sendtokodi/development.html).

## Contributing

Bug reports, ideas and pull requests are welcome. Before reporting a site that doesn't play, check it with yt-dlp
outside Kodi; if it fails there, [yt-dlp's issues](https://github.com/yt-dlp/yt-dlp/issues) are the right place. Please run
`pytest` before opening a pull request; setup and project structure are under
[Development](https://firsttris.github.io/plugin.video.sendtokodi/development.html).

---

<div align="center">

⭐ **Like SendToKodi?** A [star on GitHub](https://github.com/firsttris/plugin.video.sendtokodi) helps others find it.

[Report a bug](https://github.com/firsttris/plugin.video.sendtokodi/issues/new?template=bug_report.md) &nbsp;·&nbsp; [Request a feature](https://github.com/firsttris/plugin.video.sendtokodi/issues/new) &nbsp;·&nbsp; [Documentation](https://firsttris.github.io/plugin.video.sendtokodi/) &nbsp;·&nbsp; [Browser extension](https://github.com/firsttris/chrome.sendtokodi)

<sub>License: <a href="LICENSE.md">MIT</a> · © Tristan Teufel and contributors<br>
Kodi is a trademark of the XBMC Foundation. This project is not affiliated with the XBMC Foundation or yt-dlp.</sub>

</div>

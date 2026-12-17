---
title: Play YouTube, Twitch and 1000+ websites on Kodi
description: >-
  SendToKodi, the Kodi add-on: send a link from your browser, phone or script, and Kodi plays it in the best
  quality, with yt-dlp kept up to date on its own. YouTube, Twitch, Vimeo, SoundCloud and 1000+ other websites.
hide:
  - navigation
  - toc
---

<!-- The page to pass on: what SendToKodi does, in short. The details are on the linked pages. -->

<div class="showcase-hero" markdown>

<p class="showcase-kicker">Kodi add-on for Kodi 19, 20 and 21</p>

# The whole web. <span class="showcase-accent">On your Kodi.</span>

<p class="showcase-claim">Send a link from your browser, phone or script, and Kodi plays it: YouTube,
Twitch, Vimeo, SoundCloud and 1000+ other websites, in the best quality, with Kodi's own player,
subtitles and remote.</p>

[Install in Kodi](installation.md){ .md-button .md-button--primary } [Send links](usage.md){ .md-button }

<p class="showcase-note" markdown>Free and open source, no tracking. Powered by [yt-dlp](https://github.com/yt-dlp/yt-dlp).</p>

</div>

<div class="showcase-shot showcase-shot--hero" markdown>
![A tablet sends a video from the browser to Kodi on the TV](banner.png){ width="1280" height="800" }
</div>

<div class="showcase-feature" markdown>
<div markdown>
<span class="showcase-kicker">From anywhere</span>

## Share the link, Kodi plays it

One click in the browser extension for Chrome, Firefox and Edge, the share menu on Android with Kore,
the share sheet on iPhone and Mac with an Apple Shortcut. Kodi fetches the video itself, so your
phone can go to sleep.

[Usage](usage.md) · [Browser extension](https://firsttris.github.io/chrome.sendtokodi/)
</div>
<div class="showcase-phone" markdown>
![The SendToKodi browser extension with the current tab's URL and the Play button](browser-extension.png){ width="340" height="470" loading="lazy" }
</div>
</div>

<div class="showcase-center" markdown>

<span class="showcase-kicker">Inside Kodi</span>

## Everything a site offers, the way Kodi plays it

</div>

<div class="showcase-cards" markdown>
<div markdown>
**📺 Best quality**

Adaptive streaming (DASH and HLS) through InputStream Adaptive, up to 4K and 8K, with a DASH manifest
builder for sites like YouTube. [Adaptive](settings.md#adaptive)
</div>
<div markdown>
**🔄 Keeps itself current**

yt-dlp and the Deno runtime are downloaded and updated on their own, with a nightly channel and a
version switcher. [yt-dlp](settings.md#yt-dlp)
</div>
<div markdown>
**📋 Playlists and queue**

Send a whole playlist or channel, or queue videos one by one without interrupting playback.
[Playlists and the queue](usage.md#playlists-and-the-queue)
</div>
<div markdown>
**⏭️ SponsorBlock**

Skips sponsor segments and other parts of YouTube videos you choose, if you turn it on.
[SponsorBlock](settings.md#sponsorblock)
</div>
</div>

<div class="showcase-feature showcase-feature--flip" markdown>
<div markdown>
<span class="showcase-kicker">Integration</span>

## One URL, every automation

Anything that can make Kodi play a `plugin://` URL can use SendToKodi: JSON-RPC from scripts, Home
Assistant, M3U playlists, STRM files and other add-ons. Queue instead of play, or pass yt-dlp options
such as a login per request.

[API & integration](integration.md)
</div>
<div markdown>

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

</div>
</div>

<div class="showcase-center" markdown>

## Why SendToKodi?

<p class="showcase-claim">A "cast to Kodi" button for the whole web.</p>

</div>

<div class="showcase-cards showcase-cards--six" markdown>
<div markdown>
**🎬 1000+ websites**

Everything on [yt-dlp's list](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md), plus direct links
to media files.
</div>
<div markdown>
**📡 No casting, no mirroring**

Kodi resolves and plays the video itself. Nothing runs on your phone or laptop during playback.
</div>
<div markdown>
**🧰 Every Kodi device**

Windows, Linux, macOS, Android TV, Fire TV, LibreELEC, CoreELEC, Raspberry Pi.
[Installation](installation.md)
</div>
<div markdown>
**💬 Subtitles and artwork**

Title, thumbnail and subtitles from the website show up in Kodi's player.
[Subtitles](usage.md#subtitles)
</div>
<div markdown>
**🔐 Logins and options**

Cookies, proxies and extractor arguments in a yt-dlp config file, or per request.
[yt-dlp config file](settings.md#using-a-yt-dlp-config-file)
</div>
<div markdown>
**🆓 Free and open source**

MIT licence, no tracking, nothing between you and the website. The code is on
[GitHub](https://github.com/firsttris/plugin.video.sendtokodi).
</div>
</div>

<div class="showcase-center" markdown>

## Installed in three steps

<p class="showcase-claim">Not in the official Kodi repository, because it updates yt-dlp on its own. The
SendToKodi repository keeps it up to date instead.</p>

</div>

<div class="showcase-cards" markdown>
<div markdown>
**📥 1. Repository ZIP**

Download [repository.sendtokodi-1.0.0.zip](https://github.com/firsttris/repository.sendtokodi/raw/refs/heads/master/repository.sendtokodi-1.0.0.zip),
or add `https://firsttris.github.io/plugin.video.sendtokodi/repo/` as a source in Kodi.
</div>
<div markdown>
**📦 2. Install from zip file**

In Kodi: **Add-ons → Install from zip file**, then pick the ZIP.
</div>
<div markdown>
**▶️ 3. Install SendToKodi**

**Install from repository → SendToKodi Repository → Video add-ons → SendToKodi**.
[Installation guide](installation.md)
</div>
</div>

<div class="showcase-hero" markdown>

## Any link. <span class="showcase-accent">The big screen.</span>

[Install in Kodi](installation.md){ .md-button .md-button--primary } [All features](overview.md){ .md-button } [Source on GitHub](https://github.com/firsttris/plugin.video.sendtokodi){ .md-button }

<p class="showcase-note" markdown>Kodi on LibreELEC, CoreELEC or a Linux box? Give Claude Code or another coding agent SSH access
and let it install the add-on following the [installation guide](installation.md).</p>

</div>

---
description: >-
  Which sites work with SendToKodi, is it like Chromecast, is it free, does it run on Android TV, Fire TV, Raspberry
  Pi and LibreELEC?
---

# FAQ

## Which websites work?

Over a thousand, everything [yt-dlp supports](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md):
YouTube, Twitch (VODs and live), Vimeo, Dailymotion, SoundCloud, Bandcamp, Reddit, Twitter/X, TikTok, Instagram,
Facebook videos, many public broadcasters (ARD, ZDF, arte, BBC iPlayer with cookies, …) and direct media links.

DRM services (Netflix, Disney+, Amazon Prime Video, Spotify) don't work and never will.

## Is this like casting with Chromecast?

Similar effect. But SendToKodi only sends the link: Kodi fetches the video from the website itself, so your phone can
go to sleep, and Kodi's player handles subtitles, audio and quality.

## Does it play YouTube without ads?

Yes, the streams yt-dlp picks have no ad breaks. Sponsor segments inside the video can be skipped with
[SponsorBlock](settings.md#sponsorblock) (off by default).

## Is it free? Is there tracking?

Free, open source (MIT), no tracking. The add-on talks only to the website you send, to GitHub for yt-dlp and Deno,
and, if you turn it on, to SponsorBlock (which gets the first four characters of a hash of the video ID). The browser
extension has its own [privacy policy](https://github.com/firsttris/chrome.sendtokodi/blob/master/PRIVACY.md).

## Which Kodi versions and platforms are supported?

Kodi 20 and newer on Windows, Linux, macOS, Android (also Android TV, Fire TV), LibreELEC and CoreELEC. Only YouTube
has a catch: Deno needs a 64-bit system, so a 32-bit Raspberry Pi 2 or 3 needs
[QuickJS](troubleshooting.md#armv7-devices-raspberry-pi-2-and-3-32-bit).

## Why isn't it in the official Kodi repository?

The official repository forbids add-ons that download code at runtime, and yt-dlp needs updates every few weeks.
The [SendToKodi repository](installation.md#install-from-the-sendtokodi-repository-recommended) updates automatically
instead.

## Can I use my distribution's yt-dlp and QuickJS instead of the downloads?

Yes, on Linux:

1. Install a recent yt-dlp and `quickjs`, for example on Debian 13 (trixie) `yt-dlp` from trixie-backports (stable is
   usually too old for YouTube).
2. Set **yt-dlp release channel** to *System*.
3. Set **JavaScript runtime mode** to `quickjs` and **QuickJS binary path** to the binary, usually `/usr/bin/qjs`.

If videos stop playing, update the system yt-dlp first. Downloads the add-on makes itself are checked against the
published SHA-256, see [Managed runtimes](how-it-works.md#managed-runtimes).

## Do I need the browser extension?

No. Kore on Android, the Shortcut on iPhone and Mac or any JSON-RPC call work too, see [Usage](usage.md).

## Can I queue several videos?

Yes: *Add to Queue* or *Add to Kodi queue* in the extension, or [`action=queue`](integration.md#queue-instead-of-play).
Playlist and channel links become Kodi's playlist.

## Can I download videos instead of streaming them?

Yes: turn on *Auto-download resolved media before playback*. See
[Downloading instead of streaming](usage.md#downloading-instead-of-streaming).

## How do I log in to a website?

Export your browser's cookies for the site and pass the file with `--cookies` in a
[yt-dlp config file](settings.md#using-a-yt-dlp-config-file). For a single request, use
[yt-dlp options](integration.md#yt-dlp-options-per-request).

## Something stopped working that worked yesterday

*Settings → yt-dlp → Update yt-dlp now*, or the *Nightly* channel if that doesn't help yet. More:
[Troubleshooting](troubleshooting.md).

## How do I contribute?

Bug reports and pull requests are welcome on [GitHub](https://github.com/firsttris/plugin.video.sendtokodi); setup and
tests are under [Development](development.md).

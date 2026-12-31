---
description: >-
  Send video links to Kodi from your browser, Android (Kore) or iPhone (Shortcut). Play, queue, pick a stream,
  subtitles and downloads with SendToKodi.
---

# Usage

Send a link, and Kodi plays it. Pick the device you're on.

## From the browser

The [SendToKodi browser extension](https://github.com/firsttris/chrome.sendtokodi) works in Chrome, Firefox, Edge and
other Chromium browsers. Enter your Kodi's address once, then:

- Click the toolbar icon on a video page and press **Play**.
- Press `Alt+Shift+K` to play the current tab, or `Alt+Shift+Q` to queue it.
- Right-click a link, video or page: **Play on Kodi** or **Add to Kodi queue**.
- Switch between several Kodi devices in the popup.

Setup and troubleshooting: [the extension's documentation](https://firsttris.github.io/chrome.sendtokodi/).

## From Android

[Kore](https://play.google.com/store/apps/details?id=org.xbmc.kore), the official Kodi remote, sends shared links:

1. Install Kore and connect it to your Kodi (it finds Kodi on the local network when *Allow remote control via HTTP*
   is on).
2. Open the share menu of a video (YouTube app, browser, chat) and choose **Kore**.
3. If Kore asks which add-on should open the link, choose **SendToKodi**.

A YouTube link opens another add-on? Make SendToKodi the preferred add-on in Kore's settings.

## From iPhone, iPad and Mac

The [SendToKodi Shortcut](https://raw.githubusercontent.com/firsttris/plugin.video.sendtokodi/refs/heads/master/SendToKodi-OSX.shortcut)
replaces the retired iOS app:

1. Open the link on the device; the Shortcuts app offers to add the shortcut.
2. Enter the address of your Kodi web server (`http://<ip>:8080`), username and password from
   *Settings → Services → Control* in Kodi. You can change them later in the Shortcuts app.
3. Share a video from any app and pick **SendToKodi**.

## From Kodi itself

Open *Add-ons → Video add-ons → SendToKodi*:

- **Enter URL...** plays a link you type in.
- Below it is your playback history, and **Settings** at the bottom.

Links also work in [playlists and STRM files](#playlists-and-strm-files).

## What happens on playback

1. *Resolving …* shows while yt-dlp reads the page. YouTube takes a little longer the first time.
2. Kodi plays the stream, with title, description, thumbnail and the site's subtitles.

Failed? A notification names the likely reason; see [Troubleshooting](troubleshooting.md).

## Playback history

The add-on lists your last 30 videos, newest first. Select one to play it again; it is resolved anew, so the stream is
fresh. It stores page URL, title, thumbnail and duration, no HTTP headers, cookies or stream URLs.

The context menu of an entry has:

- **Download**: saves the video to the *Media download path* without playing it and marks the entry. Selecting it then
  plays the local file, as long as it exists. Playlists can't be downloaded this way.
- **Remove from history** and **Clear history**: downloaded files stay on disk.

To record nothing, turn off **Keep a playback history** in *Settings → General*.

**Resuming.** A video you stop halfway continues there next time. Stops within the first minute or the last 5 % don't
count, and live streams never resume. Turn off **Continue videos where they were stopped** to start at the beginning.

## Playlists and the queue

- **Playlists and channels** (YouTube playlist, SoundCloud set, channel URL) are sent like a single video. Kodi gets
  all entries and starts the first; each is resolved only when its turn comes.
- **Queue** a link instead of interrupting what plays: *Add to Queue* (`Alt+Shift+Q`) or *Add to Kodi queue* in the
  extension. Other clients use [`action=queue`](integration.md#queue-instead-of-play).
- **M3U playlists** can mix website links with local files, see [below](#playlists-and-strm-files).

## Stream selection

The add-on picks the stream for you: adaptive streams (DASH, HLS) if InputStream Adaptive is there, with separate
video and audio (YouTube) joined by the [DASH manifest builder](how-it-works.md#the-dash-manifest-builder).

- **Maximum resolution** caps the video width. Default: 1920 pixels (Full HD). Choose *Adaptive* to let InputStream
  Adaptive decide by bandwidth, or 4K or 8K if your Kodi can play it.
- **Ask which stream to play** (*Settings → Adaptive*) shows every format with resolution, codecs and container, for
  audio only or to avoid a format Kodi can't decode.

## Subtitles

Subtitles the site offers (such as YouTube's manual captions) appear in Kodi's subtitle menu. Automatic captions are
not fetched.

## Downloading instead of streaming

Turn on **Auto-download resolved media before playback** (*Settings → General*) for slow connections, streams that
expire quickly, or to keep a copy. The file is downloaded first, then played.

- **Folder:** **Media download path**, default `special://profile/addon_data/plugin.video.sendtokodi/downloads`. It
  must be on this device or a share mounted by the operating system.
- **Quality** follows **Maximum resolution** and **Skip DASH video codecs**.
- **High YouTube qualities need `ffmpeg`**, because video and audio come as separate files. Most Kodi devices have
  none: then the best ready-made file is taken (on YouTube usually 360p), and a video without one is streamed.
- A playlist is downloaded video by video as it plays.

## Playlists and STRM files

Kodi plays any `plugin://` URL from an M3U playlist or a `.strm` file, next to your own media:

```m3u
#EXTM3U
#EXTINF:1,[Youtube] Booka Shade - Body Language
plugin://plugin.video.sendtokodi/?url=https%3A%2F%2Fwww.youtube.com%2Fwatch%3Fv%3DTLNdBIRTNM4

#EXTINF:2,[Soundcloud] Sam Feldt - Show Me Love
plugin://plugin.video.sendtokodi/?url=https%3A%2F%2Fsoundcloud.com%2Fspinnin-deep%2Fsam-feldt-show-me-love-edxs-indian-summer-remix-available-june-1
```

A `.strm` file holds one such line. In a folder Kodi scans, the video shows up in the library. The exact URL format is
under [Integration](integration.md#the-plugin-url).

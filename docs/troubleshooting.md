---
description: >-
  Video doesn't play in SendToKodi? Fix "Could not resolve the url", YouTube bot checks, missing yt-dlp, Raspberry Pi
  and Android, and find the Kodi log.
---

# Troubleshooting

Usually the website changed, the JavaScript runtime is missing, or your device can't reach Kodi. Start at the top.

## First steps for any problem

1. **Update yt-dlp:** *Settings → yt-dlp → Update yt-dlp now*. Still broken? Switch **yt-dlp release channel** to
   *Nightly*, which gets site fixes weeks earlier, and update again.
2. **Try the URL with yt-dlp on any computer:**

    ```bash
    yt-dlp --simulate "<url>"   # can yt-dlp resolve it at all?
    yt-dlp -g "<url>"           # the direct media URLs yt-dlp would pick
    ```

    Fails there too? It's yt-dlp or the website. Search [yt-dlp's issues](https://github.com/yt-dlp/yt-dlp/issues);
    once fixed there, the add-on picks it up with its next update.

3. **Read Kodi's log**, `kodi.log`, and search for `plugin.video.sendtokodi`:

    | System | Folder |
    |---|---|
    | Linux | `~/.kodi/temp/` |
    | Windows | `%APPDATA%\Kodi\` |
    | macOS | `~/Library/Logs/` |
    | LibreELEC, CoreELEC | `/storage/.kodi/temp/` |
    | Android | through Kore or Kodi's web interface |

    For more detail, [enable debug logging](https://kodi.wiki/view/Log_file).

## "Could not resolve the url, check the log for more info"

yt-dlp got no stream for the link. Often the notification names the reason, such as *This video is private*. The log
has yt-dlp's error right above:

| Message in the log | Cause and fix |
|---|---|
| `Unsupported URL` | Not a [supported site](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md). Direct media links (`.mp4`, `.m3u8`) still play. |
| `Sign in to confirm you're not a bot` | YouTube's bot check. Update yt-dlp (try *Nightly*); else pass cookies with `--cookies` in a [yt-dlp config file](settings.md#using-a-yt-dlp-config-file). |
| `Requested format is not available`, `No video formats found` | On YouTube often a missing JavaScript runtime ([below](#youtube-doesnt-play)). Else update yt-dlp. |
| `Video unavailable`, `Private video`, `This video is available to members only` | The site refuses. Cookies of a logged-in account may help. |
| `HTTP Error 403` | The site blocks the request. Update yt-dlp; sometimes cookies or another `--extractor-args` client help. |
| `Could not load yt-dlp config` | An invalid option in your config file; the log names it. |
| `yt-dlp import failed`, `yt-dlp is unavailable` | See [below](#yt-dlp-is-unavailable). |

## YouTube doesn't play

YouTube needs a JavaScript runtime. Check *Settings → JavaScript Runtime*:

- **JavaScript runtime mode** must not be *disabled*.
- **Installed Deno version** shows *not installed*? Press **Update Deno now** and check the log (no internet, no GitHub
  access, no Deno build for your platform).
- 32-bit Raspberry Pi 2 or 3, or another ARMv7 device? [Use QuickJS](#armv7-devices-raspberry-pi-2-and-3-32-bit).
- Update yt-dlp too; *Nightly* usually has the fix first.

**Only up to 720p or low quality?** Turn on *Use DASH manifest builder* in *Settings → Adaptive*, run *Check if my
Kodi supports adaptive streaming* and raise **Maximum resolution**.

## yt-dlp is unavailable

- **Stable** or **Nightly**: the download failed; the log says why (no internet, GitHub unreachable, disk full). Press
  **Update yt-dlp now**. If you declined the download, the add-on asks again after a day.
- **System**: Kodi's Python can't import `yt_dlp` or a dependency. Install it for that Python, or switch to *Stable*.

## Playback starts but stops, stutters or has no sound

| Symptom | Fix |
|---|---|
| No sound or no picture on YouTube | Kodi can't decode a stream, such as AV1. Lower **Maximum resolution** (more H.264), or turn on **Ask which stream to play** and pick `avc1`/`mp4a`. |
| Audio-only HLS is silent | Keep **Audio-only HLS: disable Opus for native m3u streams** on. |
| Stops after pause or seek | Stream URLs expired. Lower **DASH manifest refresh delay**. |
| Stutter at high resolutions | Cap **Maximum resolution**, or choose *Adaptive* to follow your bandwidth. |
| Fails after seconds with a 403 in the log | Update yt-dlp, and keep **Use original manifest** on. |

## Adaptive streaming checks fail

If *Check if my Kodi supports adaptive streaming* reports InputStream Adaptive as missing or disabled, enable it under
*Add-ons → My add-ons → VideoPlayer InputStream*. On some Linux distributions it is a separate package
(`kodi-inputstream-adaptive`). Without it, most sites play in lower quality.

## ARMv7 devices (Raspberry Pi 2 and 3, 32-bit)

Deno has no 32-bit ARM build, so YouTube doesn't play with the default runtime (Raspberry Pi 2 or 3 with a 32-bit OS
such as LibreELEC for RPi2/3 or Raspberry Pi OS 32-bit, and other ARMv7 boxes). Either:

- **Use a 64-bit OS** if the hardware allows (Raspberry Pi 3); then Deno works.
- **Use QuickJS:** install a `qjs` binary (from your distribution or built from
  [QuickJS](https://bellard.org/quickjs/)), set **JavaScript runtime mode** to `quickjs` and enter its path under
  **QuickJS binary path**. In `auto` mode, a set path is enough.

## Android (Android TV, Fire TV)

Deno has no Android build, so **YouTube plays only with a QuickJS binary that Kodi may execute**: set **JavaScript
runtime mode** to `quickjs` and enter the path under **QuickJS binary path**. Newer Android versions may block
binaries in app storage. Sites without JavaScript challenges are not affected.

## The client cannot reach Kodi

The problem is Kodi's web server, not the add-on:

- *Settings → Services → Control → Allow remote control via HTTP* is on, with username and password.
- Port 8080 by default; a firewall on the Kodi device may block it.
- Same network, current IP address (give Kodi a fixed IP in your router).
- Kodi speaks only HTTP. HTTPS needs a reverse proxy with a certificate in front of it.

The browser extension's [troubleshooting page](https://firsttris.github.io/chrome.sendtokodi/troubleshooting.html)
explains its error messages.

## Kore sends YouTube links to another add-on

In Kore's settings, set SendToKodi as the add-on for shared YouTube (and other) links.

## Reporting a bug

Works with yt-dlp on a computer but not in Kodi? [Open an issue](https://github.com/firsttris/plugin.video.sendtokodi/issues/new/choose)
with:

- the URL (or a similar public one)
- Kodi version and platform, such as *Kodi 21 on LibreELEC 12, Raspberry Pi 4*
- add-on, yt-dlp and Deno versions from the settings
- the relevant part of the log, with debug logging on

If it fails with yt-dlp too, report it to [yt-dlp](https://github.com/yt-dlp/yt-dlp/issues) instead.

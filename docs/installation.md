---
description: >-
  Install SendToKodi on Kodi 20 or newer: add the SendToKodi repository for automatic updates, then the apps that
  send links to Kodi.
---

# Installation

Add the SendToKodi repository once, install the add-on from it, and Kodi keeps it up to date.

## Requirements

- **Kodi 20 (Nexus) or newer**; 20 and 21 (Omega) are supported, Kodi 19 is too old.
- Windows, Linux, macOS, Android (also Android TV, Fire TV), LibreELEC or CoreELEC.
- Internet access for the Kodi device, see [First start](#first-start).

Kodi installs the dependencies `script.module.inputstreamhelper` and `script.module.requests` itself.

> [!NOTE]
> Most large sites play through [InputStream Adaptive](https://kodi.wiki/view/Add-on:InputStream_Adaptive). Some Linux
> distributions package it separately (`kodi-inputstream-adaptive`). *Settings → Adaptive → Check if my Kodi supports
> adaptive streaming* checks and enables it.

The add-on is not in the official Kodi repository: it downloads yt-dlp and Deno at runtime, which the official
repository does not allow.

## Install from the SendToKodi repository (recommended)

1. Download [repository.sendtokodi-1.0.0.zip](https://github.com/firsttris/repository.sendtokodi/raw/refs/heads/master/repository.sendtokodi-1.0.0.zip)
   to a place your Kodi device can reach (a USB stick, a network share or the device itself).
2. In Kodi, allow installation from unknown sources once: *Settings → System → Add-ons → Unknown sources*.
3. Go to *Add-ons → Install from zip file*, pick the downloaded ZIP and confirm. Kodi reports *SendToKodi
   Repository add-on installed*.
4. Go to *Add-ons → Install from repository → SendToKodi Repository → Video add-ons → SendToKodi* and choose
   *Install*. Kodi installs the dependencies with it.

> [!TIP]
> **No USB stick or network share?** On TVs and streaming boxes, Kodi can fetch the ZIP itself, instead of steps 1
> and 3:
>
> 1. *Settings → File manager → Add source*, select *&lt;None&gt;*, enter
>    `https://firsttris.github.io/plugin.video.sendtokodi/repo/`, name the source *SendToKodi* and confirm.
> 2. *Add-ons → Install from zip file → SendToKodi*, pick `repository.sendtokodi-1.0.0.zip`.
>
> Then continue with step 4.

If you turned off automatic add-on updates, new versions appear under *Add-ons → My add-ons → Video add-ons →
SendToKodi → Update*.

Reference: [Add-on manager in the Kodi wiki](https://kodi.wiki/view/Add-on_manager).

## Install a release ZIP by hand

Every [GitHub release](https://github.com/firsttris/plugin.video.sendtokodi/releases/latest) also carries
`plugin.video.sendtokodi-<version>.zip`. Install it with *Add-ons → Install from zip file*; Kodi fetches the
dependencies from its own repository. You then have to install future versions the same way.

## First start

On the first playback the add-on downloads into its data folder:

- **yt-dlp**, the latest [yt-dlp release](https://github.com/yt-dlp/yt-dlp/releases). If *Auto-update yt-dlp* is off,
  it asks first.
- **Deno**, from the [Deno releases](https://github.com/denoland/deno/releases), when the JavaScript runtime mode is
  *auto* or *deno*. YouTube needs a JavaScript runtime since 2025, so keep this on, unless your device cannot run Deno
  ([ARMv7 devices](troubleshooting.md#armv7-devices-raspberry-pi-2-and-3-32-bit)).

Later it looks for updates after a playback, at most every six hours. Versions and update buttons are in the
[settings](settings.md).

## The companion apps

Something has to send the links. Install at least one of these (how to use them: [Usage](usage.md)):

| Device | App | Install |
|---|---|---|
| Chrome, Edge, Brave, Vivaldi, Opera | SendToKodi browser extension | [Chrome Web Store](https://chrome.google.com/webstore/detail/sendtokodi/gbcpfpcacakaadapjcdchbdmdnfbnbaf), [Edge Add-ons](https://microsoftedge.microsoft.com/addons/detail/sendtokodi/cfaaejdnkempodfadjkjfblimmakeaij) |
| Firefox | SendToKodi browser extension | [Mozilla Add-ons](https://addons.mozilla.org/firefox/addon/sendtokodi/) |
| Android | Kore, the official Kodi remote | [Google Play](https://play.google.com/store/apps/details?id=org.xbmc.kore) |
| iPhone, iPad, Mac | Apple Shortcut | [SendToKodi-OSX.shortcut](https://raw.githubusercontent.com/firsttris/plugin.video.sendtokodi/refs/heads/master/SendToKodi-OSX.shortcut) |

All of them need *Settings → Services → Control → Allow remote control via HTTP* in Kodi, with a username and
password.

## Updating

With the SendToKodi repository, Kodi updates the add-on on its own. **yt-dlp** and **Deno** are updated by the add-on
itself ([Settings](settings.md#yt-dlp)). A website that stopped playing is usually fixed by a new yt-dlp, so press
*Settings → yt-dlp → Update yt-dlp now* first.

## Uninstalling

*Add-ons → My add-ons → Video add-ons → SendToKodi → Uninstall*. Answering *Yes* to Kodi's question about settings and
data also removes the downloaded yt-dlp and Deno versions, the downloaded media and the subtitle cache. To remove
them by hand, see [Files on disk](how-it-works.md#files-on-disk).

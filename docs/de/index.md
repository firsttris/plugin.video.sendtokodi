---
title: YouTube, Twitch und über 1000 Websites auf Kodi
description: >-
  SendToKodi, das Kodi-Add-on: Schick einen Link vom Browser, Handy oder Skript, und Kodi spielt ihn in bester
  Qualität ab. yt-dlp hält es selbst aktuell. YouTube, Twitch, Vimeo, SoundCloud und über 1000 weitere Websites.
hide:
  - navigation
  - toc
---

<!-- The German start page: the same content as ../index.md, change both together. -->

<div class="showcase-hero" markdown>

<p class="showcase-kicker">Kodi-Add-on für Kodi 20 und 21</p>

# Das ganze Web. <span class="showcase-accent">Auf deinem Kodi.</span> { #the-whole-web-on-your-kodi }

<p class="showcase-claim">Schick einen Link vom Browser, Handy oder Skript, und Kodi spielt ihn ab: YouTube,
Twitch, Vimeo, SoundCloud und über 1000 weitere Websites, in bester Qualität, mit Kodis eigenem Player,
Untertiteln und deiner Fernbedienung.</p>

[In Kodi installieren](../installation.md){ .md-button .md-button--primary } [Links senden](../usage.md){ .md-button }

<p class="showcase-note" markdown>Kostenlos und Open Source, ohne Tracking. Läuft mit [yt-dlp](https://github.com/yt-dlp/yt-dlp).</p>

</div>

<div class="showcase-shot showcase-shot--hero" markdown>
![Ein Tablet schickt ein Video aus dem Browser an Kodi auf dem Fernseher](../banner.png){ width="1280" height="800" }
</div>

<div class="showcase-feature" markdown>
<div markdown>
<span class="showcase-kicker">Von überall</span>

## Link teilen, Kodi spielt ihn ab { #share-the-link-kodi-plays-it }

Ein Klick in der Browser-Erweiterung für Chrome, Firefox und Edge, das Teilen-Menü auf Android mit Kore,
das Teilen-Menü auf iPhone und Mac mit einem Apple-Kurzbefehl. Kodi holt das Video selbst, dein
Handy kann also schlafen gehen.

[Bedienung](../usage.md) · [Browser-Erweiterung](https://firsttris.github.io/chrome.sendtokodi/)
</div>
<div class="showcase-phone" markdown>
![Die Browser-Erweiterung SendToKodi mit der URL des aktuellen Tabs und dem Knopf „Play“](../browser-extension.png){ width="340" height="470" loading="lazy" }
</div>
</div>

<div class="showcase-center" markdown>

<span class="showcase-kicker">In Kodi</span>

## Alles, was die Website bietet, so wie Kodi es abspielt { #everything-a-site-offers-the-way-kodi-plays-it }

</div>

<div class="showcase-cards" markdown>
<div markdown>
**📺 Beste Qualität**

Adaptives Streaming (DASH und HLS) über InputStream Adaptive, bis 4K und 8K. Für Seiten wie YouTube
baut das Add-on das DASH-Manifest selbst. [Adaptiv](../settings.md#adaptive)
</div>
<div markdown>
**🔄 Bleibt von selbst aktuell**

yt-dlp und die Deno-Laufzeit werden selbstständig geladen und aktualisiert, mit Nightly-Kanal und
Versionswechsel. [yt-dlp](../settings.md#yt-dlp)
</div>
<div markdown>
**📋 Playlisten und Warteschlange**

Schick eine ganze Playlist oder einen Kanal, oder reih Videos nacheinander ein, ohne die Wiedergabe zu
unterbrechen. [Playlisten und Warteschlange](../usage.md#playlists-and-the-queue)
</div>
<div markdown>
**⏭️ SponsorBlock**

Überspringt Werbung und andere Abschnitte deiner Wahl in YouTube-Videos, wenn du es einschaltest.
[SponsorBlock](../settings.md#sponsorblock)
</div>
</div>

<div class="showcase-feature showcase-feature--flip" markdown>
<div markdown>
<span class="showcase-kicker">Anbindung</span>

## Eine URL für jede Automation { #one-url-every-automation }

Alles, was Kodi eine `plugin://`-URL abspielen lassen kann, kann SendToKodi nutzen: JSON-RPC aus Skripten,
Home Assistant, M3U-Playlisten, STRM-Dateien und andere Add-ons. Einreihen statt abspielen, oder
yt-dlp-Optionen wie eine Anmeldung pro Anfrage mitgeben.

[API und Anbindung](../integration.md)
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

## Warum SendToKodi? { #why-sendtokodi }

<p class="showcase-claim">Ein „Auf Kodi abspielen“-Knopf für das ganze Web.</p>

</div>

<div class="showcase-cards showcase-cards--six" markdown>
<div markdown>
**🎬 Über 1000 Websites**

Alles auf der [Liste von yt-dlp](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md), dazu direkte Links
auf Mediendateien.
</div>
<div markdown>
**📡 Kein Casting, kein Spiegeln**

Kodi löst das Video selbst auf und spielt es ab. Auf Handy oder Laptop läuft während der Wiedergabe nichts.
</div>
<div markdown>
**🧰 Jedes Kodi-Gerät**

Windows, Linux, macOS, Android TV, Fire TV, LibreELEC, CoreELEC, Raspberry Pi.
[Installation](../installation.md)
</div>
<div markdown>
**💬 Untertitel und Vorschaubild**

Titel, Vorschaubild und Untertitel der Website erscheinen in Kodis Player.
[Untertitel](../usage.md#subtitles)
</div>
<div markdown>
**🔐 Anmeldungen und Optionen**

Cookies, Proxys und Extractor-Argumente in einer yt-dlp-Konfigurationsdatei oder pro Anfrage.
[yt-dlp-Konfigurationsdatei](../settings.md#using-a-yt-dlp-config-file)
</div>
<div markdown>
**🆓 Kostenlos und Open Source**

MIT-Lizenz, kein Tracking, nichts zwischen dir und der Website. Der Code liegt auf
[GitHub](https://github.com/firsttris/plugin.video.sendtokodi).
</div>
</div>

<div class="showcase-center" markdown>

## In drei Schritten installiert { #installed-in-three-steps }

<p class="showcase-claim">Nicht im offiziellen Kodi-Repository, weil es yt-dlp selbst aktualisiert. Stattdessen hält
das SendToKodi-Repository das Add-on aktuell.</p>

</div>

<div class="showcase-cards" markdown>
<div markdown>
**📥 1. Repository ZIP**

Lade [repository.sendtokodi-1.0.0.zip](https://github.com/firsttris/repository.sendtokodi/raw/refs/heads/master/repository.sendtokodi-1.0.0.zip)
herunter oder füge in Kodi `https://firsttris.github.io/plugin.video.sendtokodi/repo/` als Quelle hinzu.
</div>
<div markdown>
**📦 2. Aus ZIP-Datei installieren**

In Kodi: **Add-ons → Aus ZIP-Datei installieren**, dann die ZIP-Datei wählen.
</div>
<div markdown>
**▶️ 3. SendToKodi installieren**

**Aus Repository installieren → SendToKodi Repository → Video-Add-ons → SendToKodi**.
[Installationsanleitung](../installation.md)
</div>
</div>

<div class="showcase-hero" markdown>

## Jeder Link. <span class="showcase-accent">Der große Bildschirm.</span> { #any-link-the-big-screen }

[In Kodi installieren](../installation.md){ .md-button .md-button--primary } [Alle Funktionen](overview.md){ .md-button } [Quellcode auf GitHub](https://github.com/firsttris/plugin.video.sendtokodi){ .md-button }

<p class="showcase-note" markdown>Kodi auf LibreELEC, CoreELEC oder einem Linux-Rechner? Gib Claude Code oder einem anderen Coding-Agenten
SSH-Zugriff und lass ihn das Add-on nach der [Installationsanleitung](../installation.md) installieren.</p>

</div>

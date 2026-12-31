---
description: >-
  Play links in SendToKodi from JSON-RPC, curl, Home Assistant, playlists, STRM files and other add-ons: the
  plugin:// URL, queue and yt-dlp options.
---

# API & integration

Anything that can make Kodi play a `plugin://` URL can use SendToKodi: JSON-RPC, `curl`, Home Assistant, playlists,
STRM files, other add-ons.

## The plugin URL

```text
plugin://plugin.video.sendtokodi/?url=<url-encoded media URL>
```

| Parameter | Required | Meaning |
|---|---|---|
| `url` | yes | Web page or media URL, URL-encoded (`https://` becomes `https%3A%2F%2F`): any [supported site](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md) or direct media link. Playlists and channels fill Kodi's playlist. |
| `yt-dlp-options` | no | URL-encoded JSON with [yt-dlp options](#yt-dlp-options-per-request) for this request. The legacy key `ydlOpts` still works. |
| `action` | no | `queue`: [add to the playlist](#queue-instead-of-play) instead of playing. |
| `title` | no | With `action=queue`: label of the item (default: the URL). `name` is an alias. |

Encode the target URL completely (`urllib.parse.quote(url, safe="")` in Python, `encodeURIComponent` in JavaScript),
or an unencoded `&` is read as a plugin parameter.

### Legacy form

Older integrations put the URL right after `?`, unencoded:

```text
plugin://plugin.video.sendtokodi/?https://www.youtube.com/watch?v=TLNdBIRTNM4
```

It still works, and the browser extension uses it for *Play*. It takes no other parameters except the old yt-dlp
options form: a space, then `{"ydlOpts": {...}}`. Use `url=` in new integrations.

## JSON-RPC

Turn on *Settings → Services → Control → Allow remote control via HTTP*. Then send
[JSON-RPC](https://kodi.wiki/view/JSON-RPC_API) to `http://<kodi-ip>:8080/jsonrpc`, with the username and password
from that page as HTTP basic auth:

```json
{
  "jsonrpc": "2.0",
  "method": "Player.Open",
  "params": {
    "item": {
      "file": "plugin://plugin.video.sendtokodi/?url=https%3A%2F%2Fsoundcloud.com%2Fspinnin-deep%2Fsam-feldt-show-me-love-edxs-indian-summer-remix-available-june-1"
    }
  },
  "id": 1
}
```

With `curl`:

```bash
curl -u kodi:kodi -H 'Content-Type: application/json' http://192.168.0.138:8080/jsonrpc -d '{
  "jsonrpc": "2.0", "id": 1, "method": "Player.Open",
  "params": {"item": {"file": "plugin://plugin.video.sendtokodi/?url=https%3A%2F%2Fwww.youtube.com%2Fwatch%3Fv%3DTLNdBIRTNM4"}}
}'
```

Kodi answers `{"id":1,"jsonrpc":"2.0","result":"OK"}` as soon as it accepts the item, before the URL is resolved.

### Testing with Postman or similar tools

`POST` one of the examples as raw `application/json` to `http://<user>:<password>@<kodi-ip>:8080/jsonrpc`.

## yt-dlp options per request

`yt-dlp-options` is merged into yt-dlp's options for this request only. The names are those of
[`YoutubeDL`'s options](https://github.com/yt-dlp/yt-dlp/blob/master/yt_dlp/YoutubeDL.py#L200), not command line
flags. A site login, for example:

```json
{
  "jsonrpc": "2.0",
  "method": "Player.Open",
  "params": {
    "item": {
      "file": "plugin://plugin.video.sendtokodi/?url=https%3A%2F%2Fvk.com%2Fvideo-124136901_456239025&yt-dlp-options=%7B%22username%22%3A%22user%40email.com%22%2C%22password%22%3A%22password%20with%20spaces%22%7D"
    }
  },
  "id": 1
}
```

Decoded: `{"username": "user@email.com", "password": "password with spaces"}`. Options for every request belong in the
[yt-dlp config file](settings.md#using-a-yt-dlp-config-file); request options win over it, and both win over the
add-on's defaults.

A plugin URL can come from anywhere, such as a playlist file, so only these are accepted:

| Purpose | Options |
|---|---|
| Login | `username`, `password`, `videopassword`, `ap_*` |
| Network | `http_headers`, `proxy`, `geo_*`, `socket_timeout`, `source_address`, `nocheckcertificate`, retries |
| Extraction | `extractor_args`, `age_limit`, `noplaylist`, `playlist_items` and similar |
| Streams | `format`, `format_sort`, subtitle options |

Anything else (such as `postprocessors`, `cookiefile`, `outtmpl`) is ignored with a warning in Kodi's log; set it in
the config file. Full list: `REQUEST_YDL_OPTS` in `core/addon_params.py`.

## Queue instead of play

`action=queue` adds the item to Kodi's video playlist without interrupting playback. If nothing plays, it waits there.

```text
plugin://plugin.video.sendtokodi/?action=queue&url=<url-encoded URL>&title=<url-encoded title>
```

Send it with `Player.Open` over JSON-RPC, or from Kodi or another add-on:

```python
xbmc.executebuiltin("RunPlugin(plugin://plugin.video.sendtokodi/?action=queue&url=<urlencoded_stream_url>&title=<urlencoded_title>)")
```

`yt-dlp-options` work here too. A queued entry is resolved when its turn comes, so one broken link affects only itself.

## Playlists and STRM files

M3U playlists and the library accept plugin URLs
([playlist-example.m3u](https://github.com/firsttris/plugin.video.sendtokodi/blob/master/playlist-example.m3u)):

```m3u
#EXTM3U
#EXTINF:1,[Youtube] Booka Shade - Body Language
plugin://plugin.video.sendtokodi/?url=https%3A%2F%2Fwww.youtube.com%2Fwatch%3Fv%3DTLNdBIRTNM4

#EXTINF:2,[Soundcloud] Sam Feldt - Show Me Love
plugin://plugin.video.sendtokodi/?url=https%3A%2F%2Fsoundcloud.com%2Fspinnin-deep%2Fsam-feldt-show-me-love-edxs-indian-summer-remix-available-june-1
```

A `.strm` file contains one plugin URL and behaves like a video file in the library; with an NFO file for metadata,
website videos can be part of a library section.

## From another Kodi add-on

```python
import urllib.parse
import xbmc

url = urllib.parse.quote("https://www.youtube.com/watch?v=TLNdBIRTNM4", safe="")
xbmc.executebuiltin("PlayMedia(plugin://plugin.video.sendtokodi/?url={})".format(url))
```

- The older `ActivateWindow(10025, 'plugin://plugin.video.sendtokodi/?url=...', return)` keeps working.
- In your own directory, add a `ListItem` with the plugin URL as path and `IsPlayable` set to `true`.

## Home Assistant and other automation

Home Assistant's [Kodi integration](https://www.home-assistant.io/integrations/kodi/) calls JSON-RPC with
`kodi.call_method`:

```yaml
action: kodi.call_method
target:
  entity_id: media_player.kodi_living_room
data:
  method: Player.Open
  item:
    file: "plugin://plugin.video.sendtokodi/?url=https%3A%2F%2Fwww.youtube.com%2Fwatch%3Fv%3DTLNdBIRTNM4"
```

Node-RED, openHAB, ioBroker and any HTTP client work the same way.

## Behaviour to rely on

- **Resolving is asynchronous.** JSON-RPC returns first. Watch `Player.GetActivePlayers` or Kodi's notifications to
  know whether playback started.
- **Playlists expand lazily.** All entries are added at once, each resolved when played.
- **Errors show on screen.** *Could not resolve the url* (or a more specific message) in Kodi, the yt-dlp traceback in
  the log. Nothing is sent back to the sender.

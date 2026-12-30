---
description: >-
  Develop SendToKodi: local setup, pytest and coverage, project structure, running from a checkout, CI, releases and
  documentation.
---

# Development

Plain Python 3 on Kodi's `xbmc*` modules. The logic is in `core/`, unit-tested without Kodi; `service.py` is the entry
point Kodi runs.

## Setup

You need Python 3.8 or newer (the oldest a Kodi 20 build ships) and `pip`; on Debian and Ubuntu also
`sudo apt install python3-venv`.

```bash
git clone https://github.com/firsttris/plugin.video.sendtokodi.git
cd plugin.video.sendtokodi
python3 -m venv .venv
source .venv/bin/activate          # fish: source .venv/bin/activate.fish
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

## Tests

```bash
pytest
```

- Every run measures coverage (`pytest.ini`): missing lines on the console, `coverage.xml` for CI, `htmlcov/index.html` to browse.
- `tests/conftest.py` stands in for `xbmc`, `xbmcaddon`, `xbmcgui`, `xbmcplugin` and `xbmcvfs`.
- CI also runs `ruff check` and Kodi's [add-on checker](https://github.com/xbmc/addon-check) on the built ZIP.
- Add a test for every change in `core`. Coverage goes to
  [Codecov](https://app.codecov.io/gh/firsttris/plugin.video.sendtokodi).

## Project structure

| Path | Contents |
|---|---|
| `service.py` | Entry point: parse, resolve, hand over to Kodi. Kodi-specific, hard-to-test code. |
| `sponsorblock_service.py` | Background service: SponsorBlock skipping and resuming. |
| `addon.xml` | Manifest; the release build writes the version in. |
| `resources/settings.xml` | Settings dialog. Labels are string IDs in `resources/language/` (`en_gb`, `de_de`); code uses `tr()` from `core/localization.py`. |
| `core/addon_params.py` | Plugin URL, yt-dlp option merge, JavaScript runtime choice, settings. |
| `core/playback_settings.py` | Settings and collaborators of every playback path. |
| `core/playback_selection.py` | Picks the stream: manifest, DASH builder or progressive, resolution cap, headers. |
| `core/dash_builder.py` | Builds and serves DASH manifests. |
| `core/history.py`, `core/resume.py`, `core/sponsorblock.py` | Playback history, resume positions, segments. |
| `core/runtime/playback.py` | yt-dlp result to Kodi `ListItem`s, playlists, subtitles. |
| `core/runtime/actions.py` | Settings actions, preparing yt-dlp, update check after playback. |
| `core/managed_runtime.py`, `core/ytdlp_manager.py`, `core/deno_manager.py` | Download, install, activate and list yt-dlp and Deno versions. |
| `core/update_policy.py`, `core/runtime_update_state.py` | Check intervals, backoff, update state. |
| `core/subtitle_support.py` | Safe subtitle file names. |
| `core/service_runtime.py` | Workarounds for Kodi's Python (`strptime`, `stderr`). |
| `tests/` | pytest suite, one file per module. |
| `docs/`, `website/` | This documentation and its website. |
| `.github/` | Workflows, build and publish scripts. |

Each add-on call runs in a new Python interpreter: nothing in `core/` survives it. Kodi frees the interpreter only
after all its threads ended, so a thread must end on its own (like the DASH manifest server).

## Running the add-on from a checkout

Symlink the checkout into Kodi's `addons` folder:

```bash
# Standard Kodi installation
rm -rf ~/.kodi/addons/plugin.video.sendtokodi
ln -s ~/Projects/plugin.video.sendtokodi ~/.kodi/addons/plugin.video.sendtokodi

# Flatpak Kodi
rm -rf ~/.var/app/tv.kodi.Kodi/data/addons/plugin.video.sendtokodi
ln -s ~/Projects/plugin.video.sendtokodi ~/.var/app/tv.kodi.Kodi/data/addons/plugin.video.sendtokodi
```

- Enable it once under *Add-ons → My add-ons → Video add-ons → SendToKodi*. To get the dependencies, install a release
  first, then replace its folder with the symlink.
- After a code change, restart Kodi or disable and re-enable the add-on.

Or build a ZIP and use *Install from zip file*. Kodi needs the add-on folder inside the ZIP, so zip it from its parent
folder:

```bash
cd ..
zip -r plugin.video.sendtokodi-local.zip plugin.video.sendtokodi -x "*.git*" "*__pycache__/*" "*/.pytest_cache/*" "*/.venv/*" "*/website/*" "*/.agents/*" "*/.claude/*"
```

`log()` calls end up in Kodi's log (`kodi.log`); raise the level with `kodi -d` on Linux or *Settings → System →
Logging → Enable debug logging*.

## Continuous integration

- **build-pr:** tests and add-on ZIP (attached to the run) for every pull request against `master`; drafts only once
  *Ready for review*.
- **build-master:** tests on every push to `master`, coverage to Codecov.
- **Docs:** builds and checks the website for pull requests touching `docs/` or `website/`, publishes it on `master`.

Documentation-only changes (`*.md`, `docs/`) don't trigger the test builds.

## Releases

A release is a tag `vX.Y.Z`, as in [firsttris/workflows](https://github.com/firsttris/workflows):

1. *Actions → Bump version → Run workflow* with `patch`, `minor` or `major`: it tags `master` with the next version and
   starts the release.
2. **Release** runs the tests, builds the ZIP with that version in `addon.xml` (`.github/scripts/build-addon.sh`),
   publishes it to [firsttris/repository.sendtokodi](https://github.com/firsttris/repository.sendtokodi)
   (`.github/scripts/publish-addon.sh`: ZIP, `addon.xml`, MD5) and creates a GitHub release.
3. Kodi installations with that repository pick it up at their next update check.

The version in `addon.xml` is a placeholder; never edit it for a release.

## Writing documentation

The documentation is Markdown in `docs/`, built into
[firsttris.github.io/plugin.video.sendtokodi](https://firsttris.github.io/plugin.video.sendtokodi/) with
[Astro Starlight](https://starlight.astro.build/) and
[@speicherstadt/docs](https://github.com/Speicherstadt/bausteine/tree/main/packages/docs). With [Bun](https://bun.sh):

```bash
cd website
bun install
bun run dev                          # live preview
bun run build && bun run check:dist  # fails on broken links and anchors
```

- A new page needs a `description` in its front matter and an entry in `website/src/nav.ts`.
- `index.md` is the start page, `overview.md` leads to every page. Both exist in German too (`docs/de/`):
  change them together.
- Link pages relatively (`settings.md#yt-dlp`), which works on GitHub and on the site alike.

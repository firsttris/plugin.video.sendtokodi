# -*- coding: utf-8 -*-
import importlib

import xbmc
import xbmcaddon
import xbmcgui

from core.kodi_settings import get_setting
from core.addon_params import (
    resolve_deno_settings,
    resolve_js_runtime_mode,
    resolve_ytdlp_settings,
)
from core.runtime_management import (
    build_action_options,
    build_version_entries,
    merge_remote_and_installed_versions,
    normalize_installed_versions,
)


def _runtime_settings(runtime_name, handle):
    if runtime_name == "deno":
        return resolve_deno_settings(handle, get_setting)
    if runtime_name == "ytdlp":
        return resolve_ytdlp_settings(handle, get_setting)
    raise ValueError("Unknown runtime {}".format(runtime_name))


def _runtime_module(runtime_name):
    if runtime_name == "deno":
        return importlib.import_module("core.deno_manager")
    if runtime_name == "ytdlp":
        return importlib.import_module("core.ytdlp_manager")
    raise ValueError("Unknown runtime {}".format(runtime_name))


def _set_installed_version_display(runtime_name, version):
    setting_key = (
        "deno_installed_version_display"
        if runtime_name == "deno"
        else "ytdlp_installed_version_display"
    )
    display_value = (version or "").strip() or "not installed"
    xbmcaddon.Addon().setSetting(setting_key, display_value)


def _runtime_label(runtime_name):
    return "Deno" if runtime_name == "deno" else "yt-dlp"


def _get_runtime_status(runtime_name, manager_module, version, source=None):
    if runtime_name == "deno":
        return manager_module.get_runtime_status(version, include_latest=False)
    return manager_module.get_runtime_status(version, source=source)


def _list_available_versions(runtime_name, manager_module, source=None):
    if runtime_name == "deno":
        return manager_module.list_available_versions(limit=20)
    return manager_module.list_available_versions(limit=20, source=source)


def _install_runtime_version(
    runtime_name,
    selected_version,
    manager_module,
    run_with_progress,
    show_info_notification,
    show_error_notification,
    source=None,
):
    runtime_label = _runtime_label(runtime_name)

    if runtime_name == "deno":
        opts = run_with_progress(
            "SendToKodi",
            "Installing {} {}...".format(runtime_label, selected_version),
            lambda: manager_module.get_ydl_opts(
                auto_download=True,
                requested_version=selected_version,
                force_refresh_latest=True,
            ),
        )
        deno_path = opts.get("js_runtimes", {}).get("deno", {}).get("path")
        if deno_path:
            status = _get_runtime_status(runtime_name, manager_module, selected_version)
            installed_version = status.get("installed_version") or selected_version
            _set_installed_version_display(runtime_name, installed_version)
            show_info_notification("{} {} is installed".format(runtime_label, installed_version))
            return True

        show_error_notification("{} install failed".format(runtime_label))
        return False

    result = run_with_progress(
        "SendToKodi",
        "Installing {} {}...".format(runtime_label, selected_version),
        lambda: manager_module.ensure_ytdlp_ready(
            allow_install=True,
            requested_version=selected_version,
            force_refresh_latest=True,
            source=source,
        ),
    )
    # After a failed download the installed version stays in use, and error says why.
    if result["ready"] and not result.get("error"):
        _set_installed_version_display(
            runtime_name,
            result.get("installed_version") or result.get("version"),
        )
        show_info_notification("{} {} is installed".format(runtime_label, result["version"]))
        return True

    error_message = result.get("error") or result.get("reason") or "unknown error"
    show_error_notification("{} install failed: {}".format(runtime_label, error_message))
    return False


def _activate_runtime_version(runtime_name, selected_version, manager_module, show_info_notification, show_error_notification, source=None):
    runtime_label = _runtime_label(runtime_name)
    runtime_path = manager_module.activate_installed_version(selected_version)
    if runtime_path is None:
        show_error_notification("{} {} is not installed locally".format(runtime_label, selected_version))
        return False

    status = _get_runtime_status(runtime_name, manager_module, selected_version, source=source)
    installed_version = status.get("installed_version") or selected_version
    _set_installed_version_display(runtime_name, installed_version)
    show_info_notification("{} {} is active".format(runtime_label, installed_version))
    return True


def _delete_runtime_version(runtime_name, selected_version, manager_module, show_info_notification, show_error_notification, source=None):
    runtime_label = _runtime_label(runtime_name)
    should_delete = xbmcgui.Dialog().yesno(
        "SendToKodi",
        "Delete local {} version {}?".format(runtime_label, selected_version),
    )
    if not should_delete:
        return False

    deleted = manager_module.delete_installed_version(selected_version)
    if not deleted:
        show_error_notification("Could not delete {} {}".format(runtime_label, selected_version))
        return False

    status = _get_runtime_status(runtime_name, manager_module, None, source=source)
    remaining_version = status.get("installed_version")
    if remaining_version:
        _set_installed_version_display(runtime_name, remaining_version)
        show_info_notification(
            "{} {} deleted; {} is now active".format(
                runtime_label,
                selected_version,
                remaining_version,
            )
        )
    else:
        _set_installed_version_display(runtime_name, None)
        show_info_notification("{} {} deleted".format(runtime_label, selected_version))
    return True


def _apply_version_pin(runtime_name, version, is_newest, manager_module, show_info_notification, source=None):
    """Keep an older version chosen by hand; choosing the newest one resumes updates."""
    if is_newest:
        manager_module.unpin_version()
        return
    manager_module.pin_version(version, source=source)
    show_info_notification(
        "{} stays at {} until you update it".format(_runtime_label(runtime_name), version)
    )


def _choose_runtime_version(runtime_name, status, list_available_versions, run_with_progress, show_info_notification, show_error_notification, log):
    runtime_label = _runtime_label(runtime_name)
    # Show the yt-dlp release channel, so a channel switch is visible before its first download.
    title_label = runtime_label
    if status.get("source"):
        title_label = "{} ({})".format(runtime_label, status["source"])
    remote_versions = run_with_progress(
        "SendToKodi",
        "Loading {} versions...".format(runtime_label),
        list_available_versions,
    )

    installed_version = status.get("installed_version")
    installed_versions = normalize_installed_versions(
        installed_version,
        status.get("installed_versions"),
    )

    if not remote_versions:
        if not installed_versions:
            show_error_notification(
                "Could not load {} release list from GitHub".format(runtime_label)
            )
            return None
        show_info_notification(
            "GitHub unavailable: showing installed {} versions".format(runtime_label)
        )
        log(
            "{} release list unavailable; showing locally installed versions".format(runtime_label),
            xbmc.LOGWARNING,
        )
    else:
        log("Loaded remote {} release list".format(runtime_label))

    versions = merge_remote_and_installed_versions(remote_versions, installed_versions)
    active_version = status.get("installed_version")
    entries = build_version_entries(versions, installed_versions, active_version)
    selected = xbmcgui.Dialog().select(
        "SendToKodi - manage {} version".format(title_label),
        entries,
    )
    if selected < 0:
        return None

    selected_version = versions[selected]
    # Without the release list the first entry is only the newest installed version.
    is_newest = bool(remote_versions) and selected == 0
    action_options = build_action_options(selected_version, installed_versions, active_version)
    action_labels = [label for label, _action in action_options]
    action_values = [_action for _label, _action in action_options]
    if len(action_values) == 1:
        return selected_version, action_values[0], is_newest

    action_index = xbmcgui.Dialog().select(
        "SendToKodi - {} action ({})".format(title_label, selected_version),
        action_labels,
    )
    if action_index < 0:
        return None

    return selected_version, action_values[action_index], is_newest


def _show_system_ytdlp_status(manager_module, show_info_notification, show_error_notification):
    status = manager_module.get_runtime_status(source="system")
    _set_installed_version_display("ytdlp", status.get("installed_version"))
    if status.get("installed_version"):
        show_info_notification(
            "yt-dlp {} is provided by the system".format(status["installed_version"])
        )
    else:
        show_error_notification("System yt-dlp not found")


def _is_system_source(runtime_name, manager_module, settings):
    return runtime_name == "ytdlp" and not manager_module.is_managed_source(settings.get("source"))


def _report_unsupported_platform(runtime_name, manager_module, show_error_notification):
    reason_getter = getattr(manager_module, "unsupported_platform_reason", None)
    reason = reason_getter() if reason_getter is not None else None
    if reason is None:
        return False
    _set_installed_version_display(runtime_name, None)
    show_error_notification(reason)
    return True


def _open_select_version_dialog(runtime_name, handle, run_with_progress, show_info_notification, show_error_notification, log):
    settings = _runtime_settings(runtime_name, handle)
    manager_module = _runtime_module(runtime_name)
    if _report_unsupported_platform(runtime_name, manager_module, show_error_notification):
        return
    source = settings.get("source")
    if _is_system_source(runtime_name, manager_module, settings):
        _show_system_ytdlp_status(manager_module, show_info_notification, show_error_notification)
        return

    status = _get_runtime_status(runtime_name, manager_module, settings["version"], source=source)
    _set_installed_version_display(runtime_name, status.get("installed_version"))

    selection = _choose_runtime_version(
        runtime_name,
        status,
        lambda: _list_available_versions(runtime_name, manager_module, source),
        run_with_progress,
        show_info_notification,
        show_error_notification,
        log,
    )
    if selection is None:
        return

    selected_version, action, is_newest = selection
    changed = False
    if action == "install":
        changed = _install_runtime_version(
            runtime_name,
            selected_version,
            manager_module,
            run_with_progress,
            show_info_notification,
            show_error_notification,
            source=source,
        )
    elif action == "activate":
        changed = _activate_runtime_version(
            runtime_name,
            selected_version,
            manager_module,
            show_info_notification,
            show_error_notification,
            source=source,
        )
    elif action == "delete":
        _delete_runtime_version(
            runtime_name,
            selected_version,
            manager_module,
            show_info_notification,
            show_error_notification,
            source=source,
        )
    if changed:
        status = _get_runtime_status(runtime_name, manager_module, selected_version, source=source)
        if status.get("installed_version") != selected_version:
            # The manager fell back to another installed version; the choice was not applied.
            return
        _apply_version_pin(
            runtime_name, selected_version, is_newest, manager_module, show_info_notification, source=source
        )


def _update_runtime_now(runtime_name, handle, run_with_progress, show_info_notification, show_error_notification):
    settings = _runtime_settings(runtime_name, handle)
    manager_module = _runtime_module(runtime_name)
    if _report_unsupported_platform(runtime_name, manager_module, show_error_notification):
        return
    if _is_system_source(runtime_name, manager_module, settings):
        _show_system_ytdlp_status(manager_module, show_info_notification, show_error_notification)
        return
    updated = _install_runtime_version(
        runtime_name,
        settings["version"],
        manager_module,
        run_with_progress,
        show_info_notification,
        show_error_notification,
        source=settings.get("source"),
    )
    if updated:
        manager_module.unpin_version()


def refresh_runtime_displays(handle, log):
    for runtime_name in ("deno", "ytdlp"):
        try:
            settings = _runtime_settings(runtime_name, handle)
            manager_module = _runtime_module(runtime_name)
            status = _get_runtime_status(
                runtime_name,
                manager_module,
                settings["version"],
                source=settings.get("source"),
            )
            _set_installed_version_display(runtime_name, status.get("installed_version"))
        except Exception as exc:
            log(
                "Could not refresh {} installed version display: {}".format(
                    _runtime_label(runtime_name),
                    exc,
                ),
                xbmc.LOGWARNING,
            )


def handle_runtime_action(action, handle, run_with_progress, show_info_notification, show_error_notification, log):
    action_map = {
        "deno_select_version": ("deno", "select"),
        "deno_update_now": ("deno", "update"),
        "ytdlp_select_version": ("ytdlp", "select"),
        "ytdlp_update_now": ("ytdlp", "update"),
    }

    mapped = action_map.get(action)
    if mapped is None:
        return False

    runtime_name, operation = mapped
    if operation == "select":
        _open_select_version_dialog(
            runtime_name,
            handle,
            run_with_progress,
            show_info_notification,
            show_error_notification,
            log,
        )
    else:
        _update_runtime_now(
            runtime_name,
            handle,
            run_with_progress,
            show_info_notification,
            show_error_notification,
        )
    return True


def configure_managed_ytdlp(handle, log):
    settings = resolve_ytdlp_settings(handle, get_setting)
    manager_module = _runtime_module("ytdlp")
    source = settings["source"]

    if manager_module.is_managed_source(source):
        # Use the installed version right away; checking GitHub for a newer
        # release would delay playback. update_runtimes_after_playback() does
        # that once the stream is handed to Kodi.
        installed = manager_module.ensure_ytdlp_ready(
            allow_install=False,
            requested_version=settings["version"],
            source=source,
        )
        if installed["ready"] and installed["runtime_path"] is not None:
            _set_installed_version_display("ytdlp", installed.get("installed_version"))
            manager_module.activate_runtime(installed["runtime_path"])
            log(
                "Using managed yt-dlp version {} (source={})".format(installed["version"], source),
                xbmc.LOGINFO,
            )
            return

    status = manager_module.ensure_ytdlp_ready(
        allow_install=settings["auto_update"],
        requested_version=settings["version"],
        source=source,
    )
    _set_installed_version_display("ytdlp", status.get("installed_version"))

    if not manager_module.is_managed_source(source):
        # The system source never downloads; a missing library is a packaging
        # problem, so only report it and leave the setting alone.
        if status["ready"]:
            log("Using system yt-dlp {}".format(status["version"]), xbmc.LOGINFO)
            return
        log(
            "yt-dlp source is 'system' but no yt_dlp package is importable by Kodi's Python",
            xbmc.LOGWARNING,
        )
        xbmcgui.Dialog().notification(
            "SendToKodi",
            "System yt-dlp not found (yt-dlp source: system)",
            xbmcgui.NOTIFICATION_WARNING,
        )
        return

    if (
        not status["ready"]
        and status["reason"] in ("missing", "version_mismatch")
        and not manager_module.is_install_prompt_snoozed()
    ):
        wanted = settings["version"]
        if wanted == "latest":
            prompt_msg = "Managed yt-dlp ({}) is not available. Download latest version now?".format(
                source
            )
        else:
            prompt_msg = "Managed yt-dlp ({}) {} is not installed. Download it now?".format(
                source, wanted
            )

        should_download = xbmcgui.Dialog().yesno("SendToKodi", prompt_msg)
        if should_download:
            status = manager_module.ensure_ytdlp_ready(
                allow_install=True,
                requested_version=settings["version"],
                source=source,
            )
            _set_installed_version_display("ytdlp", status.get("installed_version"))
        else:
            manager_module.snooze_install_prompt()

    if status["ready"] and status["runtime_path"] is not None:
        manager_module.activate_runtime(status["runtime_path"])
        log("Using managed yt-dlp version {} (source={})".format(status["version"], source), xbmc.LOGINFO)
        return

    error_message = status.get("error")
    if error_message:
        log(
            "Managed yt-dlp unavailable, falling back to bundled/system yt-dlp: {}".format(
                error_message
            ),
            xbmc.LOGWARNING,
        )
    else:
        log(
            "Managed yt-dlp unavailable, falling back to bundled/system yt-dlp",
            xbmc.LOGWARNING,
        )


def _update_ytdlp_after_playback(handle, log):
    settings = resolve_ytdlp_settings(handle, get_setting)
    manager_module = _runtime_module("ytdlp")
    source = settings["source"]
    if not settings["auto_update"] or not manager_module.is_managed_source(source):
        return
    if manager_module.is_active_version_pinned(source=source):
        return

    before = manager_module.get_runtime_status(settings["version"], source=source).get("installed_version")
    status = manager_module.ensure_ytdlp_ready(
        allow_install=True,
        requested_version=settings["version"],
        source=source,
        show_progress=False,
    )
    if status["ready"] and status["version"] != before:
        _set_installed_version_display("ytdlp", status["version"])
        log("Installed yt-dlp {} (source={}); it is used from the next playback".format(status["version"], source))


def _update_deno_after_playback(handle, log):
    if resolve_js_runtime_mode(handle, get_setting) in ("quickjs", "disabled"):
        return
    if not resolve_deno_settings(handle, get_setting)["auto_update"]:
        return

    manager_module = _runtime_module("deno")
    if manager_module.is_active_version_pinned():
        return
    new_version = manager_module.update_installed_runtime(show_progress=False)
    if new_version:
        _set_installed_version_display("deno", new_version)
        log("Installed Deno {}; it is used from the next playback".format(new_version))


def update_runtimes_after_playback(handle, log):
    """Check for yt-dlp and Deno updates once playback no longer waits on us.

    The check honours the cached update interval (six hours), so most calls do
    not touch the network. It also runs after a failed resolve, because an
    outdated yt-dlp is the most common reason for one.
    """
    for runtime_name, update in (("ytdlp", _update_ytdlp_after_playback), ("deno", _update_deno_after_playback)):
        try:
            update(handle, log)
        except Exception as exc:
            log(
                "Could not update {}: {}".format(_runtime_label(runtime_name), exc),
                xbmc.LOGWARNING,
            )

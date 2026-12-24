"""Every text and setting label exists in every language file."""

import re
from pathlib import Path

import pytest

from core import error_messages
from core.localization import MESSAGES, tr

ROOT = Path(__file__).resolve().parents[1]
ENTRY = re.compile(r'msgctxt "#(\d+)"\nmsgid "(.*)"\nmsgstr "(.*)"')


def _strings(language):
    path = ROOT / "resources/language/resource.language.{}/strings.po".format(language)
    entries = ENTRY.findall(path.read_text(encoding="utf-8"))
    assert len({entry[0] for entry in entries}) == len(entries)
    return {int(string_id): (english, translation) for string_id, english, translation in entries}


@pytest.mark.parametrize("language", ["en_gb", "de_de"])
def test_messages_match_the_language_file(language):
    strings = _strings(language)

    assert {message: strings[string_id][0] for message, string_id in MESSAGES.items()} == {m: m for m in MESSAGES}


def test_german_is_complete_and_keeps_the_placeholders():
    english, german = _strings("en_gb"), _strings("de_de")

    assert set(english) == set(german)
    for text, translation in german.values():
        assert translation, text
        assert translation.count("{}") == text.count("{}"), text


def test_settings_only_use_existing_strings():
    settings = (ROOT / "resources/settings.xml").read_text(encoding="utf-8")

    assert {int(number) for number in re.findall(r'(?:label|help)="(\d+)"', settings)} <= set(_strings("en_gb"))


def test_every_text_in_the_code_is_listed():
    sources = [ROOT / "service.py", ROOT / "sponsorblock_service.py"] + list((ROOT / "core").rglob("*.py"))
    used = {text for path in sources for text in re.findall(r'\btr\(\s*"([^"]+)"', path.read_text(encoding="utf-8"))}
    used |= {message for _pattern, message in error_messages._PATTERNS}
    used |= {error_messages.GENERIC, error_messages.NO_JS_RUNTIME}

    assert used <= set(MESSAGES)


def test_tr_falls_back_to_english():
    assert tr("Resolving {}", "x{}") == "Resolving x{}"

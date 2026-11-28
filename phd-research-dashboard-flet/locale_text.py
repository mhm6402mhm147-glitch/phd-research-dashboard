"""Localized interface labels. Stored record keys and CSV values stay canonical."""

import json
from pathlib import Path

_catalog = json.loads(Path(__file__).with_name("locale_catalog.json").read_text(encoding="utf-8"))
LANGUAGES = _catalog["languages"]


def translate(language: str, phrase: str) -> str:
    return _catalog["strings"].get(language, {}).get(phrase, phrase)

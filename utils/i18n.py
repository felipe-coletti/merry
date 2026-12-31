'''
The game's languages. Every text is written in English in the code, with
its blanks as {names}; each other language has a catalog in locales/,
from the English text to its translation. A text a catalog lacks stays
in English, so a missing translation never breaks the game.

Taken from Humanity Simulator's, without what only that game needs.
'''

import contextlib
import json
import locale
from pathlib import Path

import pygame


LOCALES = Path(__file__).resolve().parent.parent / "locales"

# The languages offered, by code, each in its own name.
LANGUAGES = {"en": "English", "pt": "Português", "es": "Español"}

DEFAULT_LANGUAGE = "en"

_catalogs = {}
_language = DEFAULT_LANGUAGE


def _catalog(language):
    if language not in _catalogs:
        path = LOCALES / f"{language}.json"

        try:
            _catalogs[language] = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            _catalogs[language] = {}

    return _catalogs[language]


def set_language(language):
    '''
    Shows the texts in that language from now on, or in English if it has none.
    '''
    global _language

    _language = language if language in LANGUAGES else DEFAULT_LANGUAGE


def language():
    '''
    The code of the language the texts are shown in.
    '''
    return _language


def tr(text, **params):
    '''The text in the current language, with its blanks filled.'''
    if _language != DEFAULT_LANGUAGE:
        text = _catalog(_language).get(text, text)

    return text.format(**params) if params else text


def system_language():
    '''
    The language of the player's computer, if the game has it, so the
    first launch already speaks it. English otherwise.
    '''
    codes = []

    with contextlib.suppress(AttributeError, pygame.error):
        codes += [entry["language"] for entry in pygame.system.get_pref_locales()]

    system_locale = locale.getlocale()[0]

    if system_locale:
        codes.append(system_locale)

    for code in codes:
        code = code.lower()[:2]

        if code in LANGUAGES:
            return code

    return DEFAULT_LANGUAGE

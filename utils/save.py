'''
A single save file: the level Merry is on and her ammo at its start.

The file is JSON in the user's data folder, outside the game folder, so
it is never committed and survives game updates.
'''
import json
import os
import sys
from pathlib import Path


SAVE_VERSION = 1
SAVE_FILE_NAME = "save.json"


def save_dir():
    if sys.platform == "win32":
        base = os.environ.get("APPDATA")
        return Path(base or Path.home()) / "Merry"

    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "Merry"

    base = os.environ.get("XDG_DATA_HOME")
    return Path(base or Path.home() / ".local" / "share") / "merry"


def save_path():
    return save_dir() / SAVE_FILE_NAME


def _is_count(value):
    # bool is a subclass of int; true/false in the file is not a count.
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def load_save():
    '''
    Returns (level, (magazine, reserve)), or None when there is no usable
    save: missing, unreadable, from another version or malformed. A bad
    file is treated as no save instead of crashing the game.
    '''
    try:
        data = json.loads(save_path().read_text(encoding="utf-8"))

        if data.get("version") != SAVE_VERSION:
            return None

        level = data["level"]
        magazine = data["ammo"]["magazine"]
        reserve = data["ammo"]["reserve"]
    except (OSError, ValueError, AttributeError, KeyError, TypeError):
        return None

    if not all(_is_count(value) for value in (level, magazine, reserve)):
        return None

    return level, (magazine, reserve)


def write_save(level, ammo):
    '''
    Writes to a temporary file and then replaces the save with it, so the
    old save stays whole if the game closes midway.
    '''
    magazine, reserve = ammo

    data = {
        "version": SAVE_VERSION,
        "level": level,
        "ammo": {"magazine": magazine, "reserve": reserve},
    }

    path = save_path()
    path.parent.mkdir(parents=True, exist_ok=True)

    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, indent=2), encoding="utf-8")
    os.replace(temporary, path)


def delete_save():
    save_path().unlink(missing_ok=True)

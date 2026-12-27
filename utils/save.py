'''
Files kept in the user's data folder, outside the game folder, so they
are never committed and survive game updates. Both are JSON.

- save.json: the progress of one playthrough: the level Merry is on, her
  ammo at its start and which of her lines were already said (each is
  said once per playthrough). Replaced on New game, deleted when the game
  is finished.
- unlocks.json: what finishing the game unlocks. Kept when the game ends
  and on New game.
'''
import json
import os
import sys
from pathlib import Path


SAVE_VERSION = 1
SAVE_FILE_NAME = "save.json"

UNLOCKS_VERSION = 1
UNLOCKS_FILE_NAME = "unlocks.json"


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


def unlocks_path():
    return save_dir() / UNLOCKS_FILE_NAME


def _write_json(path, data):
    '''
    Writes to a temporary file and then replaces the target with it, so the
    old file stays whole if the game closes midway.
    '''
    path.parent.mkdir(parents=True, exist_ok=True)

    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, indent=2), encoding="utf-8")
    os.replace(temporary, path)


def _is_count(value):
    # bool is a subclass of int; true/false in the file is not a count.
    return (
        isinstance(value, int)
        and not isinstance(value, bool)
        and value >= 0
    )


def load_save():
    '''
    Returns (level, (magazine, reserve), lines said), or None when there
    is no usable save: missing, unreadable, from another version or
    malformed. A bad file is treated as no save instead of crashing the
    game.
    '''
    try:
        data = json.loads(save_path().read_text(encoding="utf-8"))

        if data.get("version") != SAVE_VERSION:
            return None

        level = data["level"]
        magazine = data["ammo"]["magazine"]
        reserve = data["ammo"]["reserve"]

        # Saves from before lines were tracked have none said.
        said = data.get("lines_said", [])
    except (OSError, ValueError, AttributeError, KeyError, TypeError):
        return None

    if not all(_is_count(value) for value in (level, magazine, reserve)):
        return None

    if not isinstance(said, list):
        said = []

    lines = {line for line in said if isinstance(line, str)}

    return level, (magazine, reserve), lines


def write_save(level, ammo, lines_said):
    magazine, reserve = ammo

    _write_json(save_path(), {
        "version": SAVE_VERSION,
        "level": level,
        "ammo": {"magazine": magazine, "reserve": reserve},
        "lines_said": sorted(lines_said),
    })


def delete_save():
    save_path().unlink(missing_ok=True)


def _load_unlocks():
    # A missing or broken file counts as nothing unlocked.
    try:
        data = json.loads(unlocks_path().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}

    if not isinstance(data, dict) or data.get("version") != UNLOCKS_VERSION:
        return {}

    return data


def _write_unlocks(data):
    _write_json(unlocks_path(), {**data, "version": UNLOCKS_VERSION})


def observer_unlocked():
    '''True once the game has been finished.'''
    return _load_unlocks().get("observer") is True


def unlock_observer():
    data = _load_unlocks()
    data["observer"] = True

    _write_unlocks(data)


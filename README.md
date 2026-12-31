# Merry

What if there was no correct cosmology?

What if paradise was a place where all our ideas about the divine were true at the same time? Angels, gods, cosmic entities, things that no one can explain...

What if a woman went there to kill someone?

## Running

Merry needs Python 3 and [pygame-ce](https://pyga.me/) 2.5, not plain
pygame: both install as `pygame`, and plain pygame lacks parts the game
uses. A virtual environment keeps it apart from the system's packages:

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python main.py
```

The tests, and the checks CI runs along with them:

```bash
.venv/bin/pip install -r requirements.txt -r requirements-dev.txt
.venv/bin/python -m unittest
.venv/bin/ruff check
.venv/bin/ruff format --check
```

## Releases

Publishing a release on GitHub builds the game for Windows, macOS and Linux and attaches a zip for each to it (`.github/workflows/release.yml`). Each zip holds the whole game in a single executable, made by PyInstaller, which builds only for the system it runs on; zipped, it keeps its permission to run on Linux and the links inside the app on macOS. The executables are not signed: Windows and macOS warn the first time one is opened. Only the Linux build has been run so far; the Windows and macOS builds and uploading the zips to itch.io or Steam have not been tried. To build one for the system you are on:

```bash
pip install -r requirements.txt -r requirements-build.txt
python scripts/build.py <version>
```

## License

The **source code** is released under the [MIT License](LICENSE).

The **art and story** are not: everything in `assets/` (images, sprites
and any future audio or other media), the music, as well as the
characters, names, world, lore and story of Merry, including as
described in `design/`, are all rights reserved. They may not be used,
copied, modified or distributed without written permission.

The music counts as art even though it is written as code:
`src/audio/music.py`, which holds its melody, chords and arrangement, is all
rights reserved as a whole. The synthesizer it plays on
(`src/audio/synth.py`) and the rest of `src/audio/` are code, under the MIT
License.

The one exception is the font in `assets/fonts/`, DejaVu Sans, which keeps
its own free license ([assets/fonts/LICENSE](assets/fonts/LICENSE)).

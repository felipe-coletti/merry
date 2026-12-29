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

## License

The **source code** is released under the [MIT License](LICENSE).

The **art and story** are not: everything in `assets/` (images, sprites
and any future audio or other media), the music, as well as the
characters, names, world, lore and story of Merry, including as
described in `design/`, are all rights reserved. They may not be used,
copied, modified or distributed without written permission.

The music counts as art even though it is written as code:
`audio/music.py`, which holds its melody, chords and arrangement, is all
rights reserved as a whole. The synthesizer it plays on
(`audio/synth.py`) and the rest of `audio/` are code, under the MIT
License.

The one exception is the font in `assets/fonts/`, DejaVu Sans, which keeps
its own free license ([assets/fonts/LICENSE](assets/fonts/LICENSE)).

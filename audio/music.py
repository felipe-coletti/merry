# Copyright (c) 2026 Felipe Coletti. All rights reserved.
#
# This file is the game's music, written as code: its melody, chords and
# arrangement are art, not covered by the MIT License in the repository
# root. It may not be used, copied, modified or distributed without
# written permission. See the License section of ../README.md.

'''
The game's music, made in code like every other sound: a circus tune
gone wrong. A calliope plays a chromatic melody over an oom-pah bass,
while a frantic break beat stumbles under it, with snare rolls, stutters
and sweeps that come where they please.

It plays in full in the menu. In a level it is as loud as Merry's
adrenaline (see Game.update_music), so a calm Merry hears only the shots.

The tune is made once, as one loop of TAKES takes of LOOP_BARS bars each,
which share the melody but not the drums, so the chaos never repeats
exactly. The loop ends leading back into its start: the last bar turns
to the dominant and the melody climbs into the first note, and every
sound still ringing at the end goes on at the start.
'''

import math
import random

from audio.synth import RATE, lowpass, mix, noise, saturate, tone


TEMPO = 172

# Sixteenth notes in a bar of 4/4, and bars in a loop.
STEPS = 16
LOOP_BARS = 8
TAKES = 2

STEP = 60 / TEMPO / 4

# One chord per bar, as MIDI notes, root first: D minor, its dominant
# and its subdominant, the old circus changes.
CHORDS = (
    (50, 53, 57),  # Dm
    (50, 53, 57),  # Dm
    (45, 49, 52, 55),  # A7
    (45, 49, 52, 55),  # A7
    (50, 53, 57),  # Dm
    (43, 46, 50),  # Gm
    (45, 49, 52, 55),  # A7
    # Half Dm, half A7: the turn that leads back to the first bar.
    ((50, 53, 57), (45, 49, 52, 55)),
)

# The calliope's melody, by bar, as (step, length in steps, MIDI note).
# Chromatic neighbours around the chord tones, like a carousel organ.
MELODY = (
    ((0, 1, 69), (1, 1, 68), (2, 2, 69), (4, 2, 74), (6, 2, 77), (8, 3, 81), (11, 1, 80), (12, 2, 81), (14, 2, 77)),
    (
        (0, 1, 76),
        (1, 1, 75),
        (2, 2, 76),
        (4, 1, 74),
        (5, 1, 73),
        (6, 2, 74),
        (8, 1, 72),
        (9, 1, 71),
        (10, 1, 70),
        (11, 1, 69),
        (12, 2, 67),
        (14, 2, 69),
    ),
    ((0, 2, 76), (2, 2, 79), (4, 2, 85), (6, 2, 81), (8, 1, 79), (9, 1, 78), (10, 2, 79), (12, 2, 76), (14, 2, 73)),
    (
        (0, 1, 74),
        (1, 1, 73),
        (2, 1, 74),
        (3, 1, 73),
        (4, 2, 76),
        (6, 2, 69),
        (8, 1, 73),
        (9, 1, 74),
        (10, 1, 76),
        (11, 1, 77),
        (12, 2, 79),
        (14, 2, 81),
    ),
    ((0, 1, 69), (1, 1, 68), (2, 2, 69), (4, 2, 74), (6, 2, 77), (8, 3, 81), (11, 1, 80), (12, 2, 81), (14, 2, 77)),
    ((0, 2, 82), (2, 1, 81), (3, 1, 80), (4, 2, 79), (6, 2, 74), (8, 2, 70), (10, 2, 74), (12, 3, 79), (15, 1, 78)),
    (
        (0, 1, 79),
        (1, 1, 77),
        (2, 1, 76),
        (3, 1, 74),
        (4, 2, 73),
        (6, 2, 76),
        (8, 1, 81),
        (9, 1, 80),
        (10, 1, 81),
        (11, 1, 82),
        (12, 2, 81),
        (14, 1, 79),
        (15, 1, 76),
    ),
    # The last bar lands, then climbs the chromatic scale into the A
    # that opens the first bar.
    ((0, 2, 74), (2, 2, 69), (4, 2, 74), (6, 2, 61)) + tuple((8 + i, 1, 62 + i) for i in range(6)) + ((14, 2, 68),),
)

# How loud each part plays, before the Volume setting.
LEVELS = {
    "lead": 0.22,
    "bass": 0.30,
    "chord": 0.09,
    "kick": 0.55,
    "snare": 0.30,
    "hat": 0.07,
    "sweep": 0.10,
}


def frequency(midi):
    '''
    The frequency of a MIDI note, in hertz.
    '''
    return 440.0 * 2 ** ((midi - 69) / 12)


def _add(out, start, samples, gain=1.0):
    # What rings past the end of the loop goes on at its start, so the
    # loop has no seam.
    offset = round(start * RATE)
    n = len(out)

    for i, value in enumerate(samples, offset):
        out[i % n] += value * gain


def _chord(bar, beat):
    chord = CHORDS[bar]

    # A bar with two chords changes halfway.
    if isinstance(chord[0], tuple):
        return chord[beat // 2]

    return chord


def _calliope(midi, seconds):
    '''
    A steam organ pipe: a hollow pulse with its octave, a fast, slightly
    unsteady vibrato and a quick, breathy start.
    '''
    f = frequency(midi)

    def pipe(multiple):
        return lambda t: f * multiple * (1 + 0.006 * math.sin(2 * math.pi * 6.5 * t))

    envelope = {"attack": 0.008, "release": 0.03}

    return lowpass(
        mix(
            tone(pipe(1), seconds, "square", 0.6, duty=0.3, **envelope),
            tone(pipe(2), seconds, "sine", 0.4, **envelope),
        ),
        3200,
    )


def _tuba(midi, seconds):
    # The oom: a round, low blow that swells and dies.
    f = frequency(midi)
    envelope = {"attack": 0.01, "release": 0, "decay": 6}

    return lowpass(
        mix(
            tone(f, seconds, "sine", 1.0, **envelope),
            tone(f, seconds, "square", 0.35, **envelope),
        ),
        700,
    )


def _stab(chord, seconds):
    # The pah: the chord, short and bright, above the bass.
    return lowpass(
        mix(*(tone(frequency(midi + 12), seconds, "square", 1.0, attack=0, release=0, decay=28) for midi in chord[1:])),
        2600,
    )


def _kick(seed):
    # The pitch drops fast from a thump to a low boom.
    boom = tone(lambda t: 50 + 120 * math.exp(-40 * t), 0.16, "sine", 1.0, attack=0, release=0, decay=18)
    click = noise(0.004, volume=0.6, release=0.003, seed=seed)

    return saturate(mix(boom, click), 2.0)


def _snare(seed, length=0.12):
    body = noise(length, volume=1.0, decay=28, release=0.02, seed=seed)
    ring = tone(190, length, "sine", 0.5, attack=0, release=0, decay=30)

    return mix(body, ring)


def _hat(seed, open_hat=False):
    seconds = 0.12 if open_hat else 0.03
    hiss = noise(seconds, volume=1.0, decay=25 if open_hat else 120, release=0.01, seed=seed)

    # Takes away the low end, leaving only the hiss: the noise minus a
    # muffled copy of itself.
    low = lowpass(hiss, 4000)

    return [high - muffled for high, muffled in zip(hiss, low, strict=True)]


def _sweep(seconds, seed):
    # A falling, filtered whoosh: the tent spinning. It darkens as it
    # fades out over its whole length.
    return noise(
        seconds, volume=1.0, attack=0, release=seconds, smooth=lambda progress: 0.6 + 0.38 * progress, seed=seed
    )


def _drums(out, bar_start, bar, rng):
    '''
    One bar of the frantic beat. A break beat at its core, then chaos:
    extra kicks, ghost snares, rolls into the next bar and stutters that
    repeat one hit in thirty-seconds.
    '''
    s = STEP

    kicks = [0, 3, 6, 10]
    snares = [4, 12]

    if rng.random() < 0.6:
        kicks.append(rng.choice((7, 9, 11, 14)))

    if rng.random() < 0.5:
        snares.append(rng.choice((7, 9, 15)))

    for step in kicks:
        _add(out, bar_start + step * s, _kick(rng.randrange(1000)), LEVELS["kick"])

    for step in snares:
        _add(out, bar_start + step * s, _snare(rng.randrange(1000)), LEVELS["snare"])

    # Hats on every sixteenth, never quite even in loudness.
    for step in range(STEPS):
        open_hat = step % 4 == 2 and rng.random() < 0.3
        _add(out, bar_start + step * s, _hat(rng.randrange(1000), open_hat), LEVELS["hat"] * rng.uniform(0.5, 1.2))

    # A roll into the next bar, getting louder.
    if bar % 2 == 1 or rng.random() < 0.3:
        hits = rng.choice((8, 12, 16))
        start = bar_start + (STEPS - 4) * s

        for i in range(hits):
            _add(
                out,
                start + i * (4 * s / hits),
                _snare(rng.randrange(1000), 0.05),
                LEVELS["snare"] * (0.3 + 0.7 * i / hits),
            )

    # A stutter: one kick and snare repeated, faster and faster.
    if rng.random() < 0.35:
        start = bar_start + rng.choice((8, 10)) * s
        gap = s / 2

        for _ in range(6):
            _add(out, start, _kick(rng.randrange(1000)), LEVELS["kick"] * 0.7)
            start += gap
            gap *= 0.8

    # Sometimes the whole tent seems to spin.
    if rng.random() < 0.25:
        _add(out, bar_start + rng.choice((0, 8)) * s, _sweep(8 * s, rng.randrange(1000)), LEVELS["sweep"])


def music_loop():
    '''
    The game's music, as samples: TAKES takes in a row, each with the
    same tune and its own drums, ready to loop.
    '''
    bar_seconds = STEPS * STEP
    out = [0.0] * round(bar_seconds * LOOP_BARS * TAKES * RATE)

    for take in range(TAKES):
        rng = random.Random(f"menu {take}")

        for bar in range(LOOP_BARS):
            _bar(out, (take * LOOP_BARS + bar) * bar_seconds, bar, rng)

    return saturate(out, 1.4)


def _bar(out, bar_start, bar, rng):
    # Oom-pah: the bass on the beats, alternating root and fifth, the
    # chord on the off-beats.
    for beat in range(4):
        chord = _chord(bar, beat)
        root, fifth = chord[0], chord[0] + 7
        start = bar_start + beat * 4 * STEP
        bass = root if beat % 2 == 0 else fifth

        _add(out, start, _tuba(bass - 12, 3 * STEP), LEVELS["bass"])
        _add(out, start + 2 * STEP, _stab(chord, 1.5 * STEP), LEVELS["chord"])

    for step, length, midi in MELODY[bar]:
        # Staccato, like the organ's pipes cutting off.
        seconds = max(STEP * 0.7, length * STEP - 0.02)
        _add(out, bar_start + step * STEP, _calliope(midi, seconds), LEVELS["lead"])

    _drums(out, bar_start, bar, rng)

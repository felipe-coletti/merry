'''
The game's sounds, all made in code (see synth). There is no music: the
silence around them is what makes the magnum heavy. Without a sound
device the game runs silent.
'''
import pygame

import random

from audio.synth import (
    RATE,
    lowpass,
    mix,
    noise,
    saturate,
    to_bytes,
    tone,
    voice,
)


CHANNELS = 16


def _shot():
    '''
    The magnum, built like a real shot sounds:

    - the hammer's click, just before;
    - the crack, a sudden jump of air, almost no length at all;
    - the muzzle blast, a burst of noise that is loud across every
      frequency and dies in a few hundredths of a second;
    - the body, the same blast muffled, low and heavy, with only a
      little of a tone under it (a tone that slides sounds like a laser);
    - the room answering: a few echoes off the walls and a long, dark
      tail.

    Saturated, so it hits as hard as it can without cracking.
    '''
    blast = noise(0.09, volume=1.0, decay=45, release=0.02, seed=1)
    body = lowpass(
        noise(0.3, volume=1.0, decay=14, release=0.05, seed=2),
        350
    )

    # Each echo is the blast again, later, quieter and darker.
    echoes = [
        (delay, lowpass(blast, cutoff)[:int(0.08 * RATE)])
        for delay, cutoff in ((0.035, 2500), (0.07, 1500), (0.11, 900))
    ]
    echoes = [
        (delay, [value * gain for value in samples])
        for (delay, samples), gain in zip(echoes, (0.35, 0.22, 0.14))
    ]

    tail = lowpass(
        noise(0.9, volume=0.5, attack=0.02, decay=4.5, release=0.3, seed=3),
        500
    )

    return saturate(mix(
        _click(2200, seed=4, volume=0.25),
        (0.012, [1.0, 1.0, -1.0, -0.8, -0.5]),
        (0.012, blast),
        (0.012, [value * 2.2 for value in body]),
        (0.012, tone(60, 0.18, wave="sine", volume=0.5, slide=0.85, decay=16)),
        *[(0.012 + delay, samples) for delay, samples in echoes],
        (0.03, tail),
    ), drive=4.5)


def _click(frequency, seed, volume=0.35):
    # A small metallic click: a tick of noise and a short high tone.
    return mix(
        noise(0.012, volume=volume, decay=200, release=0.005, seed=seed),
        tone(frequency, 0.02, volume=volume * 0.5, decay=150, release=0.01),
    )


def _impact(volume, seed):
    # A blow into flesh: a dull, low thud and a short wet slap, muffled.
    return mix(
        tone(70, 0.12, wave="sine", volume=volume, slide=0.6, decay=25),
        lowpass(
            noise(0.07, volume=volume, decay=45, release=0.02, seed=seed),
            1400
        ),
    )


def _splatter(seconds, drops, volume, seed):
    # Blood: short muffled bursts at random moments, each a drop hitting
    # the floor.
    rng = random.Random(seed)
    parts = []

    for i in range(drops):
        start = rng.uniform(0, seconds)
        drop = noise(
            rng.uniform(0.02, 0.06),
            volume=volume * rng.uniform(0.4, 1.0),
            decay=rng.uniform(50, 90),
            release=0.01,
            seed=seed * 100 + i
        )
        parts.append((start, lowpass(drop, rng.uniform(700, 1600))))

    return mix(*parts)


def _hurt():
    '''
    Merry is hit: the impact, then a short choked grunt through her
    teeth, falling in pitch.
    '''
    return saturate(mix(
        _impact(0.8, seed=50),
        (0.02, voice(
            290,
            0.22,
            volume=0.55,
            slide=0.7,
            rasp=0.45,
            cutoff=1100,
            decay=6,
            seed=51
        )),
        (0.03, _splatter(0.1, 3, 0.35, seed=52)),
    ), drive=1.8)


def _death():
    '''
    Merry dies: a heavier impact, a cry cut short, blood spattering, a
    wet, failing breath, and her body hitting the floor.
    '''
    return saturate(mix(
        _impact(1.0, seed=60),
        (0.02, voice(
            320,
            0.35,
            volume=0.6,
            slide=0.55,
            rasp=0.5,
            cutoff=1200,
            release=0.03,
            seed=61
        )),
        (0.04, _splatter(0.45, 9, 0.45, seed=62)),

        # The last breath: weak, low and gurgling, fading out.
        (0.4, voice(
            140,
            0.7,
            volume=0.35,
            slide=0.8,
            rasp=0.8,
            cutoff=600,
            attack=0.05,
            release=0.3,
            decay=2.5,
            seed=63
        )),

        # The body falls.
        (0.55, tone(55, 0.3, wave="sine", volume=0.9, slide=0.5, decay=12)),
        (0.55, lowpass(noise(0.15, volume=0.6, decay=25, seed=64), 500)),
    ), drive=1.8)


def _effects():
    '''Every effect, as samples.'''
    return {
        "shot": _shot(),

        # The hammer falls on an empty chamber.
        "empty": _click(1800, seed=10, volume=0.4),

        # The cylinder swings open, then snaps shut when the reload ends.
        "reload": mix(_click(900, seed=11), (0.06, _click(700, seed=12))),
        "reload_done": mix(
            _click(1200, seed=13, volume=0.45),
            (0.05, noise(0.06, volume=0.3, smooth=0.5, decay=60, seed=14)),
        ),

        # Rounds rattling into a pocket.
        "pickup": mix(*[
            (i * 0.04, _click(2000 - i * 250, seed=20 + i, volume=0.25))
            for i in range(3)
        ]),

        # A bullet hits a creature, or a sword blocks it.
        "hit": mix(
            noise(0.08, volume=0.5, smooth=0.7, decay=40, seed=30),
            tone(90, 0.08, wave="sine", volume=0.4, decay=30),
        ),
        "block": mix(
            tone(2400, 0.18, wave="triangle", volume=0.3, decay=25),
            tone(3600, 0.12, wave="triangle", volume=0.15, decay=35),
            noise(0.01, volume=0.3, decay=300, seed=31),
        ),

        # A creature dies.
        "kill": mix(
            noise(0.25, volume=0.5, smooth=0.5, decay=14, seed=40),
            tone(300, 0.25, wave="sine", volume=0.3, slide=0.4, decay=10),
        ),

        # Merry is hurt, and Merry dies.
        "hurt": _hurt(),
        "death": _death(),
    }


class Audio:
    def __init__(self):
        # Volume of every effect, from 0 to 1: the Volume setting.
        self.volume = 1.0

        try:
            # pygame.init may have opened the mixer in a format of its
            # own; the sounds are made in this one.
            if pygame.mixer.get_init() not in (None, (RATE, -16, 1)):
                pygame.mixer.quit()

            pygame.mixer.init(RATE, -16, 1, 512)
            self.enabled = pygame.mixer.get_init() == (RATE, -16, 1)
        except pygame.error:
            self.enabled = False

        if not self.enabled:
            return

        pygame.mixer.set_num_channels(CHANNELS)

        self.effects = {
            name: pygame.mixer.Sound(buffer=to_bytes(samples))
            for name, samples in _effects().items()
        }


    def play(self, name):
        if not self.enabled or self.volume <= 0:
            return

        channel = self.effects[name].play()

        if channel is not None:
            channel.set_volume(self.volume)

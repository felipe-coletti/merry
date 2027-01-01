'''
The game's sounds, all made in code (see synth). The music (see music)
plays in full in the menu; in a level its loudness is Merry's
adrenaline, so a calm Merry hears only the shots, and a killing spree
brings the circus up. Without a sound device the game runs silent.
'''

import random
import threading

import pygame

from audio.music import music_loop
from audio.synth import (
    RATE,
    lowpass,
    mix,
    noise,
    pitch,
    saturate,
    to_bytes,
    tone,
    voice,
)


CHANNELS = 16

# The channel kept for the menu's music, so effects never take it.
MUSIC_CHANNEL = 0

# How loud the music is next to the effects, before the Volume setting.
MUSIC_LEVEL = 0.45

# How fast the music's loudness follows its target, in full ranges per
# second: a kill swells it at once, without a click.
MUSIC_RAMP = 2.0

# Versions of each sound, so a sound heard many times in a row does not
# repeat exactly: each has its own noise and a slightly different pitch.
VARIATIONS = 4

# How far each version's pitch goes from the first, as a fraction. Small
# for the shot, so it stays the same gun; larger for voices.
PITCH_SPREAD = {"shot": 0.04, "hurt": 0.08, "death": 0.06}
DEFAULT_PITCH_SPREAD = 0.06

# Pitch of each version, in units of its sound's spread.
PITCH_STEPS = (0, -1, 1, -0.5)

# Each play is a little quieter or not, at random, down to this.
MIN_PLAY_VOLUME = 0.9


def _shot(offset):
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
    blast = noise(0.09, volume=1.0, decay=45, release=0.02, seed=1 + offset)
    body = lowpass(noise(0.3, volume=1.0, decay=14, release=0.05, seed=2 + offset), 350)

    # Each echo is the blast again, later, quieter and darker.
    echoes = [
        (delay, lowpass(blast, cutoff)[: int(0.08 * RATE)])
        for delay, cutoff in ((0.035, 2500), (0.07, 1500), (0.11, 900))
    ]
    echoes = [
        (delay, [value * gain for value in samples])
        for (delay, samples), gain in zip(echoes, (0.35, 0.22, 0.14), strict=True)
    ]

    tail = lowpass(noise(0.9, volume=0.5, attack=0.02, decay=4.5, release=0.3, seed=3 + offset), 500)

    return saturate(
        mix(
            _click(2200, seed=4 + offset, volume=0.25),
            (0.012, [1.0, 1.0, -1.0, -0.8, -0.5]),
            (0.012, blast),
            (0.012, [value * 2.2 for value in body]),
            (0.012, tone(60, 0.18, wave="sine", volume=0.5, slide=0.85, decay=16)),
            *[(0.012 + delay, samples) for delay, samples in echoes],
            (0.03, tail),
        ),
        drive=4.5,
    )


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
        lowpass(noise(0.07, volume=volume, decay=45, release=0.02, seed=seed), 1400),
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
            seed=seed * 100 + i,
        )
        parts.append((start, lowpass(drop, rng.uniform(700, 1600))))

    return mix(*parts)


def _hurt(offset):
    '''
    Merry is hit: the impact, then a short choked grunt through her
    teeth, falling in pitch.
    '''
    return saturate(
        mix(
            _impact(0.8, seed=50 + offset),
            (0.02, voice(290, 0.22, volume=0.55, slide=0.7, rasp=0.45, cutoff=1100, decay=6, seed=51 + offset)),
            (0.03, _splatter(0.1, 3, 0.35, seed=52 + offset)),
        ),
        drive=1.8,
    )


def _death(offset):
    '''
    Merry dies: a heavier impact, a cry cut short, blood spattering, a
    wet, failing breath, and her body hitting the floor.
    '''
    return saturate(
        mix(
            _impact(1.0, seed=60 + offset),
            (0.02, voice(320, 0.35, volume=0.6, slide=0.55, rasp=0.5, cutoff=1200, release=0.03, seed=61 + offset)),
            (0.04, _splatter(0.45, 9, 0.45, seed=62 + offset)),
            # The last breath: weak, low and gurgling, fading out.
            (
                0.4,
                voice(
                    140,
                    0.7,
                    volume=0.35,
                    slide=0.8,
                    rasp=0.8,
                    cutoff=600,
                    attack=0.05,
                    release=0.3,
                    decay=2.5,
                    seed=63 + offset,
                ),
            ),
            # The body falls.
            (0.55, tone(55, 0.3, wave="sine", volume=0.9, slide=0.5, decay=12)),
            (0.55, lowpass(noise(0.15, volume=0.6, decay=25, seed=64 + offset), 500)),
        ),
        drive=1.8,
    )


def _effects(offset=0):
    '''
    Every effect, as samples. offset moves every seed, so each variation
    has its own noise.
    '''
    return {
        "shot": _shot(offset),
        # The hammer falls on an empty chamber.
        "empty": _click(1800, seed=10 + offset, volume=0.4),
        # The cylinder swings open, then snaps shut when the reload ends.
        "reload": mix(
            _click(900, seed=11 + offset),
            (0.06, _click(700, seed=12 + offset)),
        ),
        "reload_done": mix(
            _click(1200, seed=13 + offset, volume=0.45),
            (0.05, noise(0.06, volume=0.3, smooth=0.5, decay=60, seed=14 + offset)),
        ),
        # Rounds rattling into a pocket.
        "pickup": mix(*[(i * 0.04, _click(2000 - i * 250, seed=20 + offset + i, volume=0.25)) for i in range(3)]),
        # A bullet hits a creature, or a sword blocks it.
        "hit": mix(
            noise(0.08, volume=0.5, smooth=0.7, decay=40, seed=30 + offset),
            tone(90, 0.08, wave="sine", volume=0.4, decay=30),
        ),
        "block": mix(
            tone(2400, 0.18, wave="triangle", volume=0.3, decay=25),
            tone(3600, 0.12, wave="triangle", volume=0.15, decay=35),
            noise(0.01, volume=0.3, decay=300, seed=31 + offset),
        ),
        # A creature dies.
        "kill": mix(
            noise(0.25, volume=0.5, smooth=0.5, decay=14, seed=40 + offset),
            tone(300, 0.25, wave="sine", volume=0.3, slide=0.4, decay=10),
        ),
        # Merry is hurt, and Merry dies.
        "hurt": _hurt(offset),
        "death": _death(offset),
    }


class Audio:
    '''
    The game's sound: effects and music, made at start, at one volume.
    '''

    def __init__(self):
        # Volume of every sound, from 0 to 1: the Volume setting.
        self._volume = 1.0

        self.music = None
        self.music_wanted = False

        # The music's loudness from 0 to 1, before the Volume setting, and
        # the loudness it is heading to.
        self.music_loudness = 0.0
        self.music_target = 0.0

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
        pygame.mixer.set_reserved(1)
        self.music_channel = pygame.mixer.Channel(MUSIC_CHANNEL)

        # The music takes a moment to make: it is made aside, and starts
        # when ready if the menu is still open.
        threading.Thread(target=self._make_music, daemon=True).start()

        self.effects = {}

        for variation, step in zip(range(VARIATIONS), PITCH_STEPS, strict=True):
            for name, samples in _effects(offset=variation * 1000).items():
                spread = PITCH_SPREAD.get(name, DEFAULT_PITCH_SPREAD)
                samples = pitch(samples, 1 + step * spread)

                self.effects.setdefault(name, []).append(pygame.mixer.Sound(buffer=to_bytes(samples)))

        # The version each sound played last, so the next one differs.
        self.last = {}
        self.rng = random.Random()

    def _make_music(self):
        samples = music_loop()

        # The game may close while the music is being made, taking the
        # mixer with it: then there is nothing left to play it on.
        try:
            self.music = pygame.mixer.Sound(buffer=to_bytes(samples))
        except pygame.error:
            return

        if self.music_wanted:
            self.play_music()

    @property
    def volume(self):
        '''
        Volume of every sound, from 0 to 1.
        '''
        return self._volume

    @volume.setter
    def volume(self, volume):
        self._volume = volume

        self._apply_music_volume()

    def _apply_music_volume(self):
        if self.enabled:
            self.music_channel.set_volume(self.volume * MUSIC_LEVEL * self.music_loudness)

    def play_music(self):
        '''The music, looping, unless it is already playing.'''
        self.music_wanted = True

        if not self.enabled or self.music is None:
            return

        if self.music_channel.get_busy():
            return

        self.music_channel.play(self.music, loops=-1)
        self._apply_music_volume()

    def set_music_loudness(self, loudness):
        '''Where the music's loudness should go, from 0 to 1.'''
        self.music_target = max(0.0, min(1.0, loudness))

    def update(self, dt):
        '''
        The loudness moves toward its target, never jumping.
        '''
        step = MUSIC_RAMP * dt
        gap = self.music_target - self.music_loudness
        self.music_loudness += max(-step, min(step, gap))
        self._apply_music_volume()

    def play(self, name):
        '''
        Plays one of the effect's versions, never the one played last.
        '''
        if not self.enabled or self.volume <= 0:
            return

        versions = self.effects[name]
        choices = [index for index in range(len(versions)) if index != self.last.get(name)]
        index = self.rng.choice(choices)
        self.last[name] = index

        channel = versions[index].play()

        if channel is not None:
            level = self.rng.uniform(MIN_PLAY_VOLUME, 1.0)
            channel.set_volume(self.volume * level)

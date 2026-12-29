'''
Sounds made in code, like old games: square, triangle and sine waves and
noise, with a short attack and release, as lists of samples from -1 to 1
at RATE samples per second, mono.

Taken from Humanity Simulator's synth, with saturate added for sounds
that need weight, like the magnum.
'''
import math
import random
from array import array


RATE = 22050


def _envelope(n, i, attack, release):
    a = max(1, int(attack * RATE))
    r = max(1, int(release * RATE))

    if i < a:
        return i / a

    if i > n - r:
        return max(0.0, (n - i) / r)

    return 1.0


def tone(
    frequency,
    seconds,
    wave="square",
    volume=0.5,
    attack=0.005,
    release=0.05,
    duty=0.5,
    slide=0.0,
    decay=0.0
):
    '''
    A tone. frequency is in Hz, or a function of the time in seconds that
    gives Hz, for a vibrato or a drop in pitch. slide changes a fixed
    frequency by that many times over the tone (2 ends an octave up, 0.5
    an octave down); decay fades it out exponentially, by that much per
    second.
    '''
    n = max(1, int(seconds * RATE))
    samples = []
    phase = 0.0

    for i in range(n):
        if callable(frequency):
            f = frequency(i / RATE)
        else:
            f = frequency * (slide ** (i / n) if slide else 1.0)

        phase = (phase + f / RATE) % 1.0

        if wave == "square":
            value = 1.0 if phase < duty else -1.0
        elif wave == "triangle":
            value = 4 * abs(phase - 0.5) - 1
        else:
            value = math.sin(2 * math.pi * phase)

        level = volume * _envelope(n, i, attack, release)

        if decay:
            level *= math.exp(-decay * i / RATE)

        samples.append(value * level)

    return samples


def noise(
    seconds,
    volume=0.5,
    attack=0.002,
    release=0.05,
    smooth=0.0,
    decay=0.0,
    seed=0
):
    '''
    White noise; smooth, from 0 to below 1, softens it toward a rumble.
    smooth may also be a function of the progress through the sound,
    from 0 to 1, for a noise that darkens or brightens as it plays. The
    seed makes the same sound every time.
    '''
    rng = random.Random(seed)
    n = max(1, int(seconds * RATE))
    samples = []
    last = 0.0

    for i in range(n):
        amount = smooth(i / n) if callable(smooth) else smooth
        last = last * amount + rng.uniform(-1, 1) * (1 - amount)
        level = volume * _envelope(n, i, attack, release)

        if decay:
            level *= math.exp(-decay * i / RATE)

        # Smoothing makes it quieter: bring it back up.
        gain = 1 / max(0.05, (1 - amount) ** 0.5)

        samples.append(last * level * gain)

    return samples


def mix(*parts):
    '''
    Plays the parts together, each a (start in seconds, samples) pair or
    just samples starting at 0.
    '''
    placed = [
        (0.0, part) if isinstance(part, list) else part
        for part in parts
    ]
    length = max(int(start * RATE) + len(samples) for start, samples in placed)
    out = [0.0] * length

    for start, samples in placed:
        offset = int(start * RATE)

        for i, value in enumerate(samples):
            out[offset + i] += value

    return out


def lowpass(samples, cutoff):
    '''
    Keeps what is below the cutoff, in Hz, and softens what is above it:
    the difference between a hiss and a muffled, wet sound.
    '''
    alpha = 1 - math.exp(-2 * math.pi * cutoff / RATE)
    out = []
    last = 0.0

    for value in samples:
        last += alpha * (value - last)
        out.append(last)

    return out


def voice(
    frequency,
    seconds,
    volume=0.5,
    slide=1.0,
    rasp=0.3,
    cutoff=900,
    attack=0.01,
    release=0.08,
    decay=0.0,
    seed=0
):
    '''
    A rough human sound, a grunt or a groan: a buzz at the pitch of a
    voice, with a pitch that wavers and some breath mixed in (rasp, 0 to
    1), muffled by a lowpass so it sounds like a throat and not a synth.
    '''
    rng = random.Random(seed)
    n = max(1, int(seconds * RATE))
    samples = []
    phase = 0.0
    wobble = 0.0

    for i in range(n):
        progress = i / n

        # A voice never holds its pitch still.
        wobble = wobble * 0.999 + rng.uniform(-1, 1) * 0.001
        f = frequency * (slide ** progress) * (1 + wobble * 8)
        phase = (phase + f / RATE) % 1.0

        # A sawtooth: the buzz of vocal cords, rich in harmonics.
        buzz = 2 * phase - 1
        breath = rng.uniform(-1, 1)
        level = volume * _envelope(n, i, attack, release)

        if decay:
            level *= math.exp(-decay * i / RATE)

        samples.append((buzz * (1 - rasp) + breath * rasp) * level)

    return lowpass(samples, cutoff)


def pitch(samples, factor):
    '''
    The same sound played faster (factor above 1: higher and shorter) or
    slower (below 1: lower and longer), like a tape.
    '''
    length = max(1, int(len(samples) / factor))
    last = len(samples) - 1
    out = []

    for i in range(length):
        position = i * factor
        index = int(position)

        if index >= last:
            out.append(samples[last])
            continue

        weight = position - index
        out.append(
            samples[index] * (1 - weight) + samples[index + 1] * weight
        )

    return out


def saturate(samples, drive):
    '''
    Soft clipping: pushes the sound into a curve that flattens near the
    top, so it gets denser and louder without cracking. The loudest point
    stays at 1.
    '''
    top = math.tanh(drive)

    return [math.tanh(s * drive) / top for s in samples]


def to_bytes(samples):
    '''16-bit signed samples, clipped.'''
    return array(
        "h",
        (int(max(-1.0, min(1.0, s)) * 32767) for s in samples)
    ).tobytes()

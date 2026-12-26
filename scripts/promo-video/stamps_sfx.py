"""Sound effects for the stamps feed cut, synthesised and laid on its beats.

The video stays silent-first (feeds autoplay muted); this adds a track for anyone who turns it
up: a pop as each cup lands, a chime as each camera locks on, a tap for each press, a thud as the
stamp lands, a quicker pop for each stamp of the fast-forwarded week, rising as the card fills, a
ding as the reward is given. No music: that is the owner's pick, mixed in later.

    python stamps_sfx.py            # out/stamps-feed-9x16.mp4 -> out/stamps-feed-9x16-sound.mp4

Times are seconds on the feed cut's clock (cut('feed') in stamps.html); keep them in step.
"""

import math
import random
import struct
import subprocess
import wave
from pathlib import Path

RATE = 44100
DUR = 24.0
OUT = Path(__file__).parent / "out"


def env(t, attack, decay):
    return min(1.0, t / attack) * math.exp(-t / decay) if t >= 0 else 0.0


def pop(t, up=1.0):  # a soft, rounded pop: a falling sine blip; up raises its pitch
    f = up * (520 * math.exp(-t * 18) + 260)
    return 0.55 * env(t, 0.002, 0.05) * math.sin(2 * math.pi * f * t)


def chime(
    t,
):  # two bright partials, the second a beat later, like a camera finding a code
    a = env(t, 0.003, 0.18) * math.sin(2 * math.pi * 1568 * t)
    b = env(t - 0.07, 0.003, 0.22) * math.sin(2 * math.pi * 2093 * (t - 0.07))
    return 0.22 * (a + b)


def tap(t):  # a short glassy click
    return (
        0.35
        * env(t, 0.0005, 0.012)
        * (math.sin(2 * math.pi * 2400 * t) + 0.6 * random.uniform(-1, 1))
    )


def thud(t):  # the stamp pressing home: low body plus a little paper
    body = math.sin(2 * math.pi * (140 * math.exp(-t * 9) + 70) * t)
    return 0.6 * env(t, 0.002, 0.09) * body + 0.12 * env(
        t, 0.001, 0.02
    ) * random.uniform(-1, 1)


def ding(t):  # a warm bell for the free coffee
    return (
        0.2
        * env(t, 0.004, 0.5)
        * sum(
            math.sin(2 * math.pi * f * t) / (i + 1)
            for i, f in enumerate((880, 1320, 1760, 2640))
        )
    )


L = 4.0  # the demo's loop starts here
SKIP = L + 6.4 + 4.4  # the first stamp is home; the week starts
HOLD = 1.0  # the full card rests this long before the till comes back
EVENTS = [
    (1.42, pop),
    (2.38, pop),
    (2.92, pop),  # the cups land as stamps
    (L + 0.70, chime),  # the counter sign: corners lock on
    (L + 2.10, tap),  # the pill is tapped
    (L + 6.4 + 0.60, chime),  # the staff camera locks onto the card
    (L + 6.4 + 1.35, tap),  # +1
    (L + 6.4 + 2.2 + 0.2, thud),  # the stamp lands on the customer's phone
    # the week: stamps 2 to 8, 0.2 s apart from 0.2 s after the skip, each home 0.15 s in
    *[
        (SKIP + 0.2 + 0.2 * i + 0.15, lambda t, i=i: 0.7 * pop(t, 1 + 0.06 * i))
        for i in range(7)
    ],
    (SKIP + 2.2 + HOLD + 1.0, tap),  # Give free item
    (SKIP + 2.2 + HOLD + 1.25, ding),  # free coffee given
]


def main():
    random.seed(7)
    n = int(DUR * RATE)
    buf = [0.0] * n
    for at, fx in EVENTS:
        start = int(at * RATE)
        for i in range(min(int(1.2 * RATE), n - start)):
            buf[start + i] += fx(i / RATE)
    peak = max(abs(x) for x in buf) or 1.0
    wav = OUT / "stamps-feed-sfx.wav"
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(
            b"".join(struct.pack("<h", int(32767 * 0.8 * x / peak)) for x in buf)
        )
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(OUT / "stamps-feed-9x16.mp4"),
            "-i",
            str(wav),
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            "-shortest",
            str(OUT / "stamps-feed-9x16-sound.mp4"),
        ],
        check=True,
    )
    print("->", OUT / "stamps-feed-9x16-sound.mp4")


if __name__ == "__main__":
    main()

"""The year montage, "What we made this year": five games, each playing in a rounded panel on the
dark studio frame with its name above it in the game's colour, then the ball drops into the
wordmark. Kitchen Panic's own Diner tune underneath. 33.8 s at 1080x1920, 30 fps.

Frames drawn with Pillow, piped to ffmpeg (which must be on the PATH: it reads the clips too).

    py montage.py            -> out/year-montage-9x16.mp4 (a few minutes)
    py montage.py --stills   -> a few frames to out/montage-check-*.png only

Needs: pip install pillow
"""

import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from montage_look import (  # noqa: E402
    AMBER,
    FRAME,
    GAMES,
    H,
    PANEL,
    PANEL_XY,
    WHITE,
    W,
    ball,
    font,
    rounded_mask,
    wordmark,
)

OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
# Untracked footage in the primary checkout: Reactor's one-take cut, and the Submarine Panic
# take recorded for this montage. Every other source lives in its own game's repo.
PROTOTYPES = Path(r"C:/dev/repos/ai.doo/internal/prototypes")
MUSIC = Path(r"C:/dev/repos/kitchen-panic/assets/sfx")
FPS = 30
BEAT = 60 / 112  # the Diner tune
SRC = {
    "kitchen": (
        r"C:/dev/repos/kitchen-panic/screenshots/trailer/kitchen-panic-preview-marketing.mp4",
        0.0,
    ),
    "thunee": (r"C:/dev/repos/thunee/build/promo/thunee-promo-FINAL.mp4", 10.3),
    "reactor": (PROTOTYPES / "reactor-video/reactor-cut5-one-take-9x16.mp4", 9.6),
    # Real play, recorded by submarine-panic/tools/promo_film.ps1 (ping at 1.0 s, sunk at 4.4 s)
    "submarine": (
        PROTOTYPES / "year-montage/submarine-footage/submarine-gameplay-9x16.mp4",
        0.6,
    ),
    "pomo": (r"C:/dev/repos/pomodorable-android/mockups/promo/cut-a-v1.mp4", 12.6),
}
INTRO = 5 * BEAT
SLOT = 10 * BEAT
PUSH = 0.45
END = 8 * BEAT
TOTAL = INTRO + 5 * SLOT + END
PW, PH = PANEL
STEP = PW + 60


def ease(t):
    t = max(0.0, min(1.0, t))
    return 4 * t * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


class Clip:
    """Streams one source, already fitted to the panel, frame by frame."""

    def __init__(self, key, dur):
        path, start = SRC[key]
        fit = (
            f"[0:v]fps={FPS},split[a][b];[a]scale={PW}:-2,crop={PW}:{PH},boxblur=30:2,eq=brightness=-0.12[bg];"
            f"[b]scale=-2:{PH}[fg];[bg][fg]overlay=(W-w)/2:0,format=rgb24"
        )
        cmd = [
            "ffmpeg",
            "-v",
            "error",
            "-ss",
            str(start),
            "-t",
            str(dur),
            "-i",
            str(path),
            "-filter_complex",
            fit,
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-",
        ]
        self.p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
        self.last = None

    def next(self):
        b = self.p.stdout.read(PW * PH * 3)
        if len(b) == PW * PH * 3:
            self.last = Image.frombytes("RGB", (PW, PH), b)
        return self.last


MASK = rounded_mask(PANEL, 40)


def header(im, a=255):
    wordmark(im, 108, 96, 46, alpha=a)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text(
        (W - 108, 104),
        "2026",
        font=font(40, "SemiBold"),
        fill=(150, 146, 140, a),
        anchor="ra",
    )
    im.paste(layer, (0, 0), layer)


def text(im, xy, s, f, col, a, anchor="la"):
    if a <= 0:
        return
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text(
        xy, s, font=f, fill=col + (int(255 * min(1, a)),), anchor=anchor
    )
    im.paste(layer, (0, 0), layer)


def intro_text(im, t, dx=0):
    f = font(150)
    for i, line in enumerate(["What we", "made this", "year."]):
        k = ease((t - 0.08 - i * 0.12) / 0.45)
        text(im, (108 + dx, 640 + i * 150 + int(40 * (1 - k))), line, f, AMBER, k)
    k = ease((t - 0.7) / 0.45)
    sub = font(48, "Medium")
    text(
        im,
        (108 + dx, 1150 + int(20 * (1 - k))),
        "Four games and an app, from a small",
        sub,
        WHITE,
        k,
    )
    text(
        im,
        (108 + dx, 1212 + int(20 * (1 - k))),
        "studio on the Isle of Man.",
        sub,
        WHITE,
        k,
    )


def end_card(im, t):
    size = 170
    fnt = font(size)
    d = ImageDraw.Draw(im)
    total = d.textlength("ai", font=fnt) + d.textlength("doo", font=fnt) + size * 0.44
    x0, y0 = (W - total) / 2, 760
    _, (cx, cy, r) = wordmark(Image.new("RGB", (W, H)), x0, y0, size)
    k = ease((t - 0.1) / 0.4)
    text(im, (x0, y0 + int(30 * (1 - k))), "ai", fnt, WHITE, k)
    text(im, (cx + r + size * 0.07, y0 + int(30 * (1 - k))), "doo", fnt, WHITE, k)
    # the ball falls into the gap, bounces once and settles
    tb = t - 0.45
    if tb > 0:
        g = 9000.0
        fall = 0.30
        h0 = 0.5 * g * fall * fall
        if tb < fall:
            y = h0 - 0.5 * g * tb * tb
        else:
            u = tb - fall
            v = g * fall * 0.28
            y = max(0.0, v * u - 0.5 * g * u * u)
        ball(im, cx, cy - y, r)
    k = ease((t - 1.25) / 0.5)
    text(im, (W / 2, 1110 + int(24 * (1 - k))), "aidoo.im", font(84), AMBER, k, "ma")
    k = ease((t - 1.5) / 0.5)
    text(
        im,
        (W / 2, 1230 + int(16 * (1 - k))),
        "Thanks for playing.",
        font(46, "Medium"),
        WHITE,
        k,
        "ma",
    )


def frames(only=None):
    clips = {}
    done = set()  # clips already pushed off: never started again
    n = int(round(TOTAL * FPS))
    for fi in range(n):
        t = fi / FPS
        if only is not None and fi not in only and fi > max(only):
            return
        im = Image.new("RGB", (W, H), FRAME)
        # which slot, and how far through it
        if t < INTRO:
            header(im)
            intro_text(im, t)
        elif t < INTRO + 5 * SLOT + PUSH:
            i = min(4, int((t - INTRO) // SLOT))
            ts = t - INTRO - i * SLOT
            g = GAMES[i]
            for j in (i - 1, i, i + 1):
                if (
                    0 <= j < 5
                    and GAMES[j]["key"] not in clips
                    and GAMES[j]["key"] not in done
                    and (t >= INTRO + j * SLOT - 1 / FPS)
                ):
                    clips[GAMES[j]["key"]] = Clip(GAMES[j]["key"], SLOT + PUSH + 0.2)
            p = ease(ts / PUSH)
            if i == 0:
                if p < 1:
                    intro_text(im, 99, dx=-int(p * STEP))
            else:
                prev = clips[GAMES[i - 1]["key"]].next() if p < 1 else None
                if prev is not None:
                    im.paste(prev, (PANEL_XY[0] - int(p * STEP), PANEL_XY[1]), MASK)
                elif GAMES[i - 1]["key"] in clips and p >= 1:
                    clips.pop(GAMES[i - 1]["key"]).p.kill()
                    done.add(GAMES[i - 1]["key"])
            cur = clips[g["key"]].next()
            im.paste(cur, (PANEL_XY[0] + STEP - int(p * STEP), PANEL_XY[1]), MASK)
            if i > 0:
                text(
                    im,
                    (108, 172),
                    GAMES[i - 1]["name"],
                    font(88),
                    GAMES[i - 1]["on_dark"],
                    1 - p * 2,
                )
            text(
                im,
                (108, 172),
                g["name"],
                font(88),
                g["on_dark"],
                (p - 0.5) * 2 if i > 0 else p,
            )
            header(im)
        else:
            te = t - (INTRO + 5 * SLOT)
            # the last panel fades off, then the end card
            a = 1 - ease((te - PUSH + 0.05) / 0.35) if te < PUSH + 0.4 else 0
            if a > 0:
                cur = clips["pomo"].next()
                layer = Image.new("RGB", (W, H), FRAME)
                header(layer)
                layer.paste(cur, PANEL_XY, MASK)
                text(
                    layer,
                    (108, 172),
                    GAMES[4]["name"],
                    font(88),
                    GAMES[4]["on_dark"],
                    1,
                )
                im = Image.blend(im, layer, a)
            end_card(im, te - PUSH - 0.25)
        if only is None or fi in only:
            yield fi, im


def main():
    if "--stills" in sys.argv:
        pick = {
            int(x * FPS)
            for x in (
                1.5,
                INTRO + 0.2,
                INTRO + 2,
                INTRO + SLOT + 0.22,
                INTRO + 3 * SLOT + 3,
                INTRO + 5 * SLOT + 0.5,
                TOTAL - 2.6,
                TOTAL - 0.1,
            )
        }
        for fi, im in frames(pick):
            im.save(OUT / f"montage-check-{fi:04d}.png")
            print("still", fi)
        return
    mp4 = OUT / "year-montage-9x16.mp4"
    dur = f"{TOTAL:.3f}"
    af = (
        f"[1:a]atrim=0:{dur}[m];[2:a]atrim=0:{dur},"
        f"afade=t=in:st={INTRO + 2 * SLOT:.2f}:d={2 * SLOT:.2f}[b];"
        f"[m][b]amix=inputs=2:normalize=0,afade=t=out:st={TOTAL - 1.6:.2f}:d=1.6,loudnorm=I=-15:TP=-1.5:LRA=11[a]"
    )
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{W}x{H}",
        "-r",
        str(FPS),
        "-i",
        "-",
        "-i",
        str(MUSIC / "music_diner.ogg"),
        "-i",
        str(MUSIC / "music_diner_build.ogg"),
        "-filter_complex",
        af,
        "-map",
        "0:v",
        "-map",
        "[a]",
        "-c:v",
        "libx264",
        "-preset",
        "slow",
        "-crf",
        "18",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-ar",
        "48000",
        "-movflags",
        "+faststart",
        "-t",
        dur,
        str(mp4),
    ]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi, im in frames():
        enc.stdin.write(im.tobytes())
        if fi % 150 == 0:
            print("frame", fi, flush=True)
    enc.stdin.close()
    enc.wait()
    print("wrote", mp4, f"{TOTAL:.2f}s")


if __name__ == "__main__":
    main()

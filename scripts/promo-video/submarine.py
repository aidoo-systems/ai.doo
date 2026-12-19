"""The Submarine Panic video: cut from footage recorded by the game itself, with its own sound.

Cuts what submarine-panic's tools/promo_film.ps1 records (1080x1920 PNG frames at 30 a second,
f.wav and marks.json): one patrol, from a quiet scope through three ships sunk and a look through
the periscope that gets her seen, depth-charged and lost, to the patrol report and the title
screen. Same approach as ai.doo's scripts/promo-video/reactor.py ("It starts at the end"), whose
wordmark and ball this borrows. The captions are in the game's own type: Open Sans SemiBold
(Godot's built-in font, which the game draws everything with), capitals, letter-spaced and
double-struck the way scripts/DisplayType.gd draws the title, in the title's amber.

    py submarine.py <film folder> <out.mp4> [--cut A]      the video
    py submarine.py <film folder> <board.jpg> --board A    a storyboard of stills for cut A
    py submarine.py <film folder> <strip.jpg> --strip A    stills only, three a second

Needs: pip install av pillow numpy fonttools brotli
"""

import json
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reactor  # noqa: E402  the ai.doo wordmark, the ball and the easing

W, H, FPS, RATE = 1080, 1920, 30, 48000
AMBER = (255, 184, 66)  # Palette.AMBER, the title's colour
STEEL = (148, 173, 199)  # Palette.STEEL, the tagline's
TYPE = (
    HERE / "OpenSans-SemiBold-godot.ttf"
)  # extracted from Godot 4.6's ThemeDB.fallback_font

# Each cut: where it starts (seconds from the mark "take"; negative is the staged sea before the
# take), how long it runs, the caption, and how it hands over to the next cut:
#   freeze   the picture holds on its last frame, in silence, then cuts
#   runs on  the same take carries on; only the words change
#   lead     the next cut's sound comes in early, under the end of this one
#   cut      a plain cut, a few milliseconds of fade on the sound so it does not click
#   dip      down to black, and the next cut comes up out of it
#   loop     the last cut: its sound eases out so the loop back to the start is clean
# Take marks (seconds): ping 1.0, run 1.77, fire 3.5, sunk 4.4, second named 6.67, sunk 8.5,
# rise 9.1, periscope depth 14.33, scope up 15.1, fire 16.57, sunk 17.5, sighted 19.1,
# scope down 20.1, lost 25.53, report 28.57, title 33.63.
CUTS = {
    # A. It starts at the end: the boat going down, then back to the quiet start of the patrol.
    "A": [
        (22.6, 1.8, "This is your fault.", "freeze"),
        (-1.45, 1.35, "Earlier that patrol", "runs on"),
        (-0.1, 1.05, "you were told", "runs on"),
        (0.95, 1.65, "to keep her quiet.", "runs on"),
        (2.6, 3.4, None, "runs on"),
        (6.0, 3.0, "Not a scratch on her.", "cut"),
        (12.9, 1.6, "But then", "runs on"),
        (14.5, 2.0, "you wanted a look.", "runs on"),
        (16.5, 4.4, None, "lead"),
        (24.6, 3.4, None, "dip"),
        (28.6, 3.8, None, "dip"),
        (33.9, 3.0, None, "loop"),
    ],
    # B. The premise: every way to see them lets them see you.
    "B": [
        (-1.45, 1.6, "You can't see out.", "runs on"),
        (0.15, 1.5, "So you ping.", "runs on"),
        (1.65, 1.6, "And they hear it.", "runs on"),
        (3.25, 2.4, "Sink them first.", "runs on"),
        (5.65, 3.3, None, "cut"),
        (13.0, 1.6, "Or go up and look.", "runs on"),
        (14.6, 3.2, None, "runs on"),
        (17.8, 3.1, "They can see you too.", "lead"),
        (24.6, 3.4, None, "dip"),
        (28.6, 3.8, None, "dip"),
        (33.9, 3.0, None, "loop"),
    ],
    # C. One quick look: the shortest, all periscope.
    "C": [
        (15.3, 1.3, "One quick look.", "runs on"),
        (16.6, 1.6, "What could go wrong?", "runs on"),
        (18.2, 2.7, None, "lead"),
        (24.6, 3.4, None, "dip"),
        (28.6, 3.8, None, "dip"),
        (33.9, 3.0, None, "loop"),
    ],
}
FREEZE, LEAD, LEAD_DUCK, DIP, LOOP_TAIL = 0.3, 0.33, 0.55, 0.3, 0.35
# Captions sit in one band over the boat's cutaway: clear of the sonar disc above it and of
# what the apps cover (top 12%, bottom 25%). On after a cut, off before the next.
BAND_TOP, BAND_H, BAND_ALPHA = 1118, 186, 165
CAPTION_IN, CAPTION_RISE, CAPTION_OUT = 0.3, 24, 0.14
CAPTION_OPEN, CAPTION_AFTER, CAPTION_BEFORE, CAPTION_SWAP = 0.1, 0.2, 0.15, 0.04
CAPTION_SIZE, CAPTION_TRACK = 60, 8  # the title's 21 px and 3 px tracking, nearly 3x
# The title screen: one panel of ours over its buttons, under the game's own title.
PANEL = (60, 936, 1020, 1352)
LAST_LINE, LAST_SIZE, LAST_TRACK, LAST_Y = (
    "On Google Play and the App Store",
    34,
    4,
    1060,
)
MARK_SIZE, MARK_Y = 96, 1230
LAST_AT, MARK_AT, BALL_AT = 0.3, 0.55, 0.8
GAIN, CEILING = 1.5, 0.9

ease = reactor.ease
paste = reactor.paste
_sprites = {}


def tracked(text, size, fill, track, glow=True):
    """A line in the game's display type: capitals, letter-spaced, double-struck (DisplayType.gd),
    over a soft shadow and a glow of its own colour (a lit legend, SubmarineHUD._glow). Returns
    the image, its left pad, its baseline, its width and half its cap height."""
    key = (text, size, fill, track, glow)
    if key not in _sprites:
        f, pad = ImageFont.truetype(str(TYPE), size), 40
        text = text.upper()
        if text.endswith(".") and not text.endswith(".."):
            text = text[:-1]  # the game's lines carry no full stop at the end
        widths = [f.getlength(ch) + track for ch in text]
        width = sum(widths) - track
        ascent, descent = f.getmetrics()
        strike = max(1, round(size * 0.035))

        def draw(d, dy, colour):
            x = float(pad)
            for ch, w in zip(text, widths):
                for dx in (0, strike):
                    d.text((x + dx, pad + dy), ch, font=f, fill=colour or (*fill, 255))
                x += w

        im = reactor.shadowed(
            (int(width) + 2 * pad + strike, ascent + descent + 2 * pad),
            draw,
            glow=fill if glow else None,
        )
        cap = f.getbbox("H")
        _sprites[key] = (im, pad, pad + ascent, width, (cap[3] - cap[1]) / 2)
    return _sprites[key]


def caption_lines(text):
    """One line if it fits the band, else two, split near the middle."""
    im, _, _, width, _ = tracked(text, CAPTION_SIZE, AMBER, CAPTION_TRACK)
    if width <= W - 120:
        return [text]
    words = text.split()
    best = min(
        range(1, len(words)),
        key=lambda k: abs(len(" ".join(words[:k])) - len(" ".join(words[k:]))),
    )
    return [" ".join(words[:best]), " ".join(words[best:])]


def shots(marks, cut):
    take = marks["take"]
    out, at = [], 0
    for start, length, caption, ends in CUTS[cut]:
        shot = dict(first=take + round(start * FPS), run=round(length * FPS))
        shot.update(caption=caption, ends=ends, at=at, last=ends == "loop")
        shot["hold"] = round(FREEZE * FPS) if ends == "freeze" else 0
        out.append(shot)
        at += shot["run"] + shot["hold"]
    return out


def timeline(plan):
    return [(i, n) for i, s in enumerate(plan) for n in range(s["run"] + s["hold"])]


def overlay(plan, i, n):
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shot = plan[i]
    t, length = n / FPS, (shot["run"] + shot["hold"]) / FPS
    if shot["caption"]:
        swapped_in = (
            i > 0 and plan[i - 1]["ends"] == "runs on" and plan[i - 1]["caption"]
        )
        swaps_out = (
            shot["ends"] == "runs on" and i + 1 < len(plan) and plan[i + 1]["caption"]
        )
        start = (
            CAPTION_SWAP if swapped_in else CAPTION_OPEN if i == 0 else CAPTION_AFTER
        )
        gone = length - (0.0 if swaps_out else CAPTION_BEFORE)
        band = (1.0 if swapped_in else ease((t - start + 0.1) / 0.25)) * (
            1.0 if swaps_out else ease((gone - t) / 0.2)
        )
        ImageDraw.Draw(canvas).rectangle(
            (0, BAND_TOP, W, BAND_TOP + BAND_H), fill=(0, 0, 0, int(BAND_ALPHA * band))
        )
        arrive = ease((t - start) / CAPTION_IN)
        a = arrive * min(1.0, max(0.0, (gone - t) / CAPTION_OUT))
        lines = caption_lines(shot["caption"])
        step = CAPTION_SIZE * 1.3
        for k, line in enumerate(lines):
            im, pad, base, width, half = tracked(
                line, CAPTION_SIZE, AMBER, CAPTION_TRACK
            )
            mid = BAND_TOP + BAND_H / 2 + (k - (len(lines) - 1) / 2) * step
            y = mid + half - base + (1 - arrive) * CAPTION_RISE
            paste(canvas, im, ((W - width) / 2 - pad, y), a)
    elif shot["last"]:
        scrim = ease((t - LAST_AT + 0.1) / 0.35)
        d = ImageDraw.Draw(canvas)
        d.rounded_rectangle(PANEL, 18, fill=(6, 10, 16, int(250 * scrim)))
        d.rounded_rectangle(
            PANEL, 18, outline=(184, 140, 66, int(200 * scrim)), width=3
        )
        im, pad, base, width, _ = tracked(
            LAST_LINE, LAST_SIZE, STEEL, LAST_TRACK, glow=False
        )
        a = ease((t - LAST_AT) / 0.4)
        paste(canvas, im, ((W - width) / 2 - pad, LAST_Y - base + (1 - a) * 18), a)
        left, lpad, lbase, lw, _ = reactor.sprite("ai", MARK_SIZE, 700, tracking=-0.02)
        right, _, _, rw, _ = reactor.sprite("doo", MARK_SIZE, 700, tracking=-0.02)
        dot, gap = round(MARK_SIZE * 0.5), MARK_SIZE * 0.13
        x = (W - (lw + rw + dot + 2 * gap)) / 2
        a = ease((t - MARK_AT) / 0.4)
        rise = (1 - a) * 22
        paste(canvas, left, (x - lpad, MARK_Y - lbase + rise), a)
        paste(canvas, right, (x + lw + dot + 2 * gap - lpad, MARK_Y - lbase + rise), a)
        b = (t - BALL_AT) / 0.5
        if b > 0:
            drop = (
                0.0
                if b >= 1
                else (1 - b / 0.62) ** 2 * -150
                if b < 0.62
                else -14 * np.sin((b - 0.62) / 0.38 * np.pi)
            )
            paste(
                canvas,
                reactor.ball(dot),
                (x + lw + gap, MARK_Y - dot + drop),
                min(1.0, b / 0.12),
            )
    return canvas


def frame(film, plan, i, n):
    shot = plan[i]
    src = shot["first"] + min(n, shot["run"] - 1)
    game = Image.open(film / f"f{src:08d}.png").convert("RGBA")
    game.alpha_composite(overlay(plan, i, n))
    game = game.convert("RGB")
    t, left = n / FPS, (shot["run"] + shot["hold"] - n) / FPS
    arrived = plan[i - 1]["ends"] if i else None
    dark = 0.0
    if shot["ends"] == "dip" and left <= DIP:
        dark = 1 - (left - 1 / FPS) / DIP
    elif arrived == "dip" and t < DIP:
        dark = 1 - t / DIP
    if dark > 0:
        game = Image.blend(game, Image.new("RGB", (W, H), (0, 0, 0)), min(1.0, dark))
    return game


def sound(film, plan):
    with wave.open(str(film / "f.wav")) as wv:
        assert wv.getframerate() == RATE and wv.getnchannels() == 2
        kind = {2: np.int16, 4: np.int32}[wv.getsampwidth()]
        raw = np.frombuffer(wv.readframes(wv.getnframes()), dtype=kind).astype(
            np.float32
        )
        raw = (raw / np.iinfo(kind).max).reshape(-1, 2)
    per_frame, parts, click = RATE // FPS, [], int(RATE * 0.008)

    def up(n):
        return np.linspace(0.0, 1.0, n, dtype=np.float32)[:, None]

    for i, shot in enumerate(plan):
        a = shot["first"] * per_frame
        part = raw[a : a + shot["run"] * per_frame].copy()
        arrived = plan[i - 1]["ends"] if i else None
        if arrived == "dip":
            part[: int(RATE * DIP)] *= up(int(RATE * DIP))
        elif arrived not in ("runs on", "lead"):
            part[:click] *= up(click)
        if shot["ends"] == "lead":
            b = plan[i + 1]["first"] * per_frame
            n = min(int(RATE * LEAD), b, len(part))
            part[-n:] *= np.linspace(1.0, LEAD_DUCK, n, dtype=np.float32)[:, None]
            part[-n:] += raw[b - n : b] * up(n)
        elif shot["ends"] == "dip":
            part[-int(RATE * DIP) :] *= up(int(RATE * DIP))[::-1]
        elif shot["ends"] == "loop":
            part[-int(RATE * LOOP_TAIL) :] *= up(int(RATE * LOOP_TAIL))[::-1]
        elif shot["ends"] != "runs on":
            part[-click:] *= up(click)[::-1]
        parts.append(part)
        if shot["hold"]:
            parts.append(np.zeros((shot["hold"] * per_frame, 2), dtype=np.float32))
    mix = np.concatenate(parts) * GAIN
    over = np.abs(mix) > 0.8
    mix[over] = np.sign(mix[over]) * (
        0.8 + (CEILING - 0.8) * np.tanh((np.abs(mix[over]) - 0.8) / (CEILING - 0.8))
    )
    return mix


def strip(film, marks, cut, out, every=10):
    plan = shots(marks, cut)
    frames = [(i, n) for i, n in timeline(plan) if n % every == 0]
    cols, w, h = 9, W // 4, H // 4
    rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (w + 8) + 8, rows * (h + 30) + 8), (20, 19, 18))
    d = ImageDraw.Draw(sheet)
    label = reactor.font(18, 500)
    for k, (i, n) in enumerate(frames):
        x, y = 8 + (k % cols) * (w + 8), 8 + (k // cols) * (h + 30)
        sheet.paste(frame(film, plan, i, n).resize((w, h), Image.LANCZOS), (x, y + 24))
        d.text(
            (x, y), f"{(plan[i]['at'] + n) / FPS:.2f}s", font=label, fill=reactor.AMBER
        )
    sheet.save(out, quality=88)
    print(out, sheet.size)


TITLES = {
    "A": (
        "It starts at the end",
        "Reactor Panic's shape, in Submarine's words. Opens on the boat going down, "
        "goes back to the quiet start of the same patrol, and lets the report be the punchline.",
    ),
    "B": (
        "You can't see out",
        "The premise first: every way to see them lets them see you. Teaches the "
        "verbs (ping, sink, look) and lands on the same loss and report.",
    ),
    "C": (
        "One quick look",
        "The shortest: all periscope. A look, a kill, and what the look cost. "
        "Shows the least of the game.",
    ),
}


def board(film, marks, cut, out):
    """One still per cut, taken where its caption is fully on (or a telling moment), with notes."""
    plan = shots(marks, cut)
    fw, fh, gap, cols = 360, 640, 26, 6
    rows = (len(plan) + cols - 1) // cols
    head, cell = 170, 36 + fh + 60
    sheet = Image.new(
        "RGB", (cols * fw + (cols + 1) * gap, head + rows * cell + gap), (20, 19, 18)
    )
    d = ImageDraw.Draw(sheet)
    title, pitch = TITLES[cut]
    total = sum(s["run"] + s["hold"] for s in plan) / FPS
    d.text((gap, 24), cut, font=reactor.font(64, 800), fill=reactor.AMBER)
    d.text((gap + 70, 30), title, font=reactor.font(52, 700), fill=reactor.INK)
    d.text(
        (gap, 104),
        f"{total:.1f} s.  {pitch}",
        font=reactor.font(24, 500),
        fill=(170, 164, 154),
    )
    for k, shot in enumerate(plan):
        length = shot["run"] + shot["hold"]
        n = int(length * 0.62) if shot["caption"] else int(length * 0.55)
        if shot["last"]:
            n = length - 1
        x = gap + (k % cols) * (fw + gap)
        y = head + (k // cols) * cell
        at = shot["at"] / FPS
        d.text((x, y), f"{k + 1}", font=reactor.font(26, 800), fill=reactor.AMBER)
        d.text(
            (x + 30, y + 4),
            f"{at:.1f} to {at + length / FPS:.1f} s",
            font=reactor.font(20, 500),
            fill=(170, 164, 154),
        )
        sheet.paste(
            frame(film, plan, k, n).resize((fw, fh), Image.LANCZOS), (x, y + 36)
        )
        note = shot["caption"] or (
            "(end line over the title)" if shot["last"] else "(no words)"
        )
        d.text(
            (x, y + 36 + fh + 10), note, font=reactor.font(22, 600), fill=reactor.INK
        )
    sheet.save(out, quality=90)
    print(out, sheet.size, f"{total:.1f}s")


def render(film, marks, cut, out):
    import av
    from av.video.reformatter import ColorRange, Colorspace

    plan = shots(marks, cut)
    box = av.open(str(out), "w", options={"movflags": "faststart"})
    vs = box.add_stream("libx264", rate=FPS)
    vs.width, vs.height, vs.pix_fmt = W, H, "yuv420p"
    vs.options = {"crf": "18", "preset": "slow"}
    vs.codec_context.colorspace, vs.codec_context.color_range = (
        Colorspace.ITU709,
        ColorRange.MPEG,
    )
    vs.codec_context.color_primaries, vs.codec_context.color_trc = 1, 1
    snd = box.add_stream("aac", rate=RATE)
    snd.layout, snd.bit_rate = "stereo", 192000
    frames = timeline(plan)
    for k, (i, n) in enumerate(frames):
        vf = av.VideoFrame.from_ndarray(
            np.asarray(frame(film, plan, i, n)), format="rgb24"
        )
        vf = vf.reformat(
            format="yuv420p",
            dst_colorspace=Colorspace.ITU709,
            dst_color_range=ColorRange.MPEG,
        )
        vf.pts = k
        for p in vs.encode(vf):
            box.mux(p)
        if k % 90 == 0:
            print(f"  {k / FPS:.0f}s of {len(frames) / FPS:.1f}s", flush=True)
    for p in vs.encode():
        box.mux(p)
    mix = np.ascontiguousarray(sound(film, plan).T)
    for s in range(0, mix.shape[1], 1024):
        af = av.AudioFrame.from_ndarray(
            np.ascontiguousarray(mix[:, s : s + 1024]), format="fltp", layout="stereo"
        )
        af.sample_rate, af.pts = RATE, s
        for p in snd.encode(af):
            box.mux(p)
    for p in snd.encode():
        box.mux(p)
    box.close()
    print(out, f"{len(frames) / FPS:.2f}s")


if __name__ == "__main__":
    film, out = Path(sys.argv[1]), Path(sys.argv[2])
    marks = json.loads((film / "marks.json").read_text())["marks"]
    out.parent.mkdir(parents=True, exist_ok=True)
    args = sys.argv[3:]
    cut = args[args.index("--cut") + 1] if "--cut" in args else "A"
    if "--board" in args:
        board(film, marks, args[args.index("--board") + 1], out)
    elif "--strip" in args:
        strip(film, marks, args[args.index("--strip") + 1], out)
    else:
        render(film, marks, cut, out)

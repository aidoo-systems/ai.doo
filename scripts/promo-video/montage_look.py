"""The year montage's drawing: the five games, the colours, the type, the wordmark and the panel.

Used by montage.py. Trimmed from the prototype's look.py, which also drew looks A (a colour card)
and C (the game's own title) for the owner to pick from; the owner picked B, the studio frame,
so only what B draws is here.
"""

from PIL import Image, ImageDraw, ImageFont

# Bricolage Grotesque as a variable TTF (Pillow needs the named weights, which the site's latin
# WOFF2 subset in /fonts/ doesn't carry). Kitchen Panic ships it, with its OFL beside it.
FONT = r"C:/dev/repos/kitchen-panic/assets/fonts/BricolageGrotesque-Variable.ttf"
W, H = 1080, 1920
FRAME = (0x14, 0x13, 0x12)  # the studio frame, as body.studio in style.css
AMBER = (0xF5, 0xB5, 0x44)
AMBER_SHADE = (0xE0, 0x9A, 0x2E)
GLINT = (0xFF, 0xE9, 0xB8)
WHITE = (0xF4, 0xF1, 0xEA)


def hexc(s):
    s = s.lstrip("#")
    return tuple(int(s[i : i + 2], 16) for i in (0, 2, 4))


def font(size, weight="ExtraBold"):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_name(weight)
    return f


# In running order. key names the source clip in montage.py's SRC; on_dark is the name's colour
# on the dark frame, taken from each game's own end card.
GAMES = [
    dict(key="kitchen", name="Kitchen Panic", on_dark=hexc("ff6b57")),
    dict(key="thunee", name="Thunee", on_dark=hexc("e6c56f")),
    dict(key="reactor", name="Reactor Panic", on_dark=hexc("5ff0ee")),
    dict(key="submarine", name="Submarine Panic", on_dark=hexc("f0b040")),
    dict(key="pomo", name="Pomodorable", on_dark=hexc("f0564a")),
]

# The clip's panel: rounded, inset 108 px from each side, under the header and the name.
PANEL = (864, 1536)
PANEL_XY = (108, 300)


def wordmark(im, x, y, size, ink=WHITE, alpha=255):
    """ai.doo with the ball as its dot. (x, y) is the top-left of the text box. Returns the right edge."""
    f = font(size)
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.text((x, y), "ai", font=f, fill=ink + (alpha,))
    w_ai = d.textlength("ai", font=f)
    r = size * 0.15
    asc, _ = f.getmetrics()
    cx = x + w_ai + size * 0.07 + r
    cy = y + asc * 0.70
    d.text((cx + r + size * 0.07, y), "doo", font=f, fill=ink + (alpha,))
    right = cx + r + size * 0.07 + d.textlength("doo", font=f)
    im.paste(layer, (0, 0), layer)
    ball(im, cx, cy, r, alpha)
    return right, (cx, cy, r)


def ball(im, cx, cy, r, alpha=255):
    """The favicon's ball: amber, its shaded side lower right, a glint. Drawn 4x and scaled down."""
    k = 4
    R = int(r * k)
    size = 2 * R + 2
    disc = Image.new("L", (size, size), 0)
    ImageDraw.Draw(disc).ellipse((1, 1, size - 2, size - 2), fill=255)
    lit = Image.new("L", (size, size), 0)
    o = int(R * 0.22)
    ImageDraw.Draw(lit).ellipse((1 - o, 1 - o, size - 2 - o, size - 2 - o), fill=255)
    art = Image.new("RGBA", (size, size), AMBER_SHADE + (255,))
    art.paste(Image.new("RGBA", (size, size), AMBER + (255,)), (0, 0), lit)
    g = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    gx, gy = size * 0.35, size * 0.32
    gd.ellipse(
        (gx - R * 0.27, gy - R * 0.17, gx + R * 0.27, gy + R * 0.17),
        fill=GLINT + (255,),
    )
    g = g.rotate(38, center=(gx, gy), resample=Image.BICUBIC)
    art.alpha_composite(g)
    a = disc.point(lambda v: v * alpha // 255)
    art.putalpha(a)
    art = art.resize((max(1, size // k), max(1, size // k)), Image.LANCZOS)
    im.paste(art, (int(cx - art.width / 2), int(cy - art.height / 2)), art)


def rounded_mask(size, radius):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle(
        (0, 0, size[0] - 1, size[1] - 1), radius, fill=255
    )
    return m

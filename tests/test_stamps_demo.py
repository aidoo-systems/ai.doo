"""The stamp card demo at /stamps/: a guided walk-through a shop owner opens from a link.

The rules live in stamps/card.js and run here under Node; the page draws them. A business
is a link (?shop=Gelatory&icon=icecream&reward=free%20scoop&color=D74000), so every value
from the link is checked before the page shows it.
"""

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(
    0,
    os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"
    ),
)
import check_site  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent
DRIVER = REPO_ROOT / "tests" / "stamps_driver.cjs"


def run(query=None, actions=None):
    node = shutil.which("node")
    assert node, "Node.js is needed to run stamps/card.js in the tests"
    done = subprocess.run(
        [node, str(DRIVER), json.dumps(query or {}), json.dumps(actions or [])],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def _text(rel):
    return (REPO_ROOT / rel).read_text(encoding="utf-8")


# --- the link ------------------------------------------------------------------


def test_a_plain_link_is_the_plain_demo():
    s = run()["settings"]
    assert s["shop"] is None
    assert s["reward"] == "free coffee"
    # Little Gull Coffee, the made-up shop of the real test pass: its teal, its cream, 8 stamps
    assert s["stamps"] == 8
    assert (s["color"], s["fg"]) == ("#1f4e5a", "#f3e6cf")


def test_a_shops_link_puts_their_card_on_the_page():
    s = run(
        {
            "shop": "Gelatory",
            "icon": "icecream",
            "reward": "free scoop",
            "color": "D74000",
            "stamps": "8",
        }
    )["settings"]
    assert s == {
        "shop": "Gelatory",
        "icon": "🍦",
        "reward": "free scoop",
        "color": "#d74000",
        "ink": "#ffffff",
        "fg": "#ffffff",
        "stamps": 8,
        "logo": None,
    }


def test_a_shop_on_the_list_wears_its_own_logo():
    # A logo comes only from a fixed list of files we hold, never from the link itself
    s = run(
        {"shop": "Davison's", "logo": "davisons", "color": "296260", "fg": "FFFFFF"}
    )["settings"]
    assert s["logo"] == {"key": "davisons", "src": "logos/davisons.png", "tint": True}
    assert (REPO_ROOT / "stamps" / "logos" / "davisons.png").read_bytes()[
        :8
    ] == b"\x89PNG\r\n\x1a\n"


def test_a_full_colour_mark_is_shown_whole_not_tinted():
    # Madrina's heart (their site's icon): its own colours, and not cropped to a circle
    s = run({"shop": "Madrina", "logo": "madrina"})["settings"]
    assert s["logo"] == {
        "key": "madrina",
        "src": "logos/madrina.png",
        "tint": False,
        "whole": True,
    }


@pytest.mark.parametrize(
    "key, logo",
    [
        # The Roundhouse's round teal badge, in its own colours like Little Gull's
        (
            "theroundhouse",
            {"key": "theroundhouse", "src": "logos/theroundhouse.png", "tint": False},
        ),
        # Gourmet Shakes' shake cup, cut from their main logo: one colour, worn in the card's writing
        (
            "gourmetshakes",
            {"key": "gourmetshakes", "src": "logos/gourmetshakes.png", "tint": True},
        ),
    ],
)
def test_the_batch_3_shops_wear_their_own_logos(key, logo):
    assert run({"shop": "x", "logo": key})["settings"]["logo"] == logo
    assert (REPO_ROOT / "stamps" / logo["src"]).read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


@pytest.mark.parametrize(
    "query",
    [
        {"shop": "Gelatory", "logo": "gelatory"},
        {"shop": "Gelatory", "logo": "constructor"},
        {"shop": "Gelatory", "logo": "../little-gull"},
        {"shop": "Gelatory", "logo": "//evil.example/x.png"},
        {"logo": "davisons"},  # the plain page is Little Gull's, whatever the link says
    ],
)
def test_a_logo_off_the_list_is_no_logo(query):
    assert run(query)["settings"]["logo"] is None


def test_every_listed_logo_is_served():
    served = check_site.served_files(REPO_ROOT, check_site.deploy_excludes(REPO_ROOT))
    for entry in run({"shop": "x"})["logos"]:
        assert "stamps/" + entry["src"] in served, entry


def test_a_shop_can_bring_its_own_writing_colour_if_it_reads():
    # &fg= for the writing and stamps, as the service takes a shop's two colours (3:1 or more)
    shop = {"shop": "Roots", "color": "1F3B2D"}
    assert run({**shop, "fg": "F2E6C9"})["settings"]["fg"] == "#f2e6c9"
    assert (
        run({**shop, "fg": "26402F"})["settings"]["fg"] == "#ffffff"
    )  # too close: ink
    assert run({**shop, "fg": "url(x)"})["settings"]["fg"] == "#ffffff"


@pytest.mark.parametrize(
    "query",
    [
        {"shop": "<img src=x onerror=alert(1)>"},
        {"shop": "x" * 33},
        {"shop": " - "},
        {"reward": '"><script>'},
        {"color": "red;background:url(//evil)"},
        {"color": "#12345"},
        {"icon": "constructor"},
        {"stamps": "3"},
        {"stamps": "13"},
        {"stamps": "ten"},
    ],
)
def test_a_value_that_isnt_one_falls_back_to_the_plain_demo(query):
    plain = run()["settings"]
    s = run(query)["settings"]
    for key in query:
        field = "icon" if key == "icon" else key
        assert s[field] == plain[field], (key, s[field])


def test_a_pale_colour_gets_dark_writing():
    assert run({"color": "ffe066"})["settings"]["ink"] == "#1a1a1a"
    assert run({"color": "fff"})["settings"]["color"] == "#ffffff"


def test_a_name_ending_in_s_takes_a_bare_apostrophe():
    assert run()["possessive"] == ["Gelatory's", "Jess'"]


def test_card_codes_avoid_letters_that_read_as_others():
    for code in run()["codes"]:
        assert re.fullmatch(r"[ACDEFGHJKMNPQRTUVWXY34679]{5}", code)


# --- the card ------------------------------------------------------------------


def test_stamps_never_overfill_the_card():
    steps = run({"stamps": "10"}, [["stamp", 8], ["stamp", 5], ["stamp", 1]])["steps"]
    assert [s["count"] for s in steps] == [8, 10, 10]
    assert steps[1]["result"] == 2 and steps[1]["full"]
    assert steps[2]["result"] == 0


def test_the_free_item_comes_only_from_a_full_card():
    steps = run({"stamps": "4"}, [["stamp", 3], ["redeem"], ["stamp", 1], ["redeem"]])[
        "steps"
    ]
    assert steps[1] == {"kind": "redeem", "result": False, "count": 3, "full": False}
    assert steps[3] == {"kind": "redeem", "result": True, "count": 0, "full": False}


def test_undo_puts_back_the_last_change_once():
    steps = run(
        {"stamps": "4"}, [["stamp", 4], ["redeem"], ["undo"], ["undo"], ["stamp", 2]]
    )["steps"]
    assert [s["count"] for s in steps] == [4, 0, 4, 4, 4]
    assert steps[3]["result"] is False


# --- the page ------------------------------------------------------------------


def test_the_page_is_unlisted():
    html = _text("stamps/index.html")
    assert re.search(r'<meta name="robots" content="noindex', html)
    assert 'rel="canonical"' not in html
    assert "/stamps/" not in _text("sitemap.xml")


def test_the_page_keeps_and_sends_nothing():
    for rel in ("stamps/index.html", "stamps/card.js", "stamps/printed.js"):
        text = _text(rel)
        for api in (
            "localStorage",
            "sessionStorage",
            "indexedDB",
            "document.cookie",
            "XMLHttpRequest",
            "fetch(",
            "sendBeacon",
            "WebSocket",
            "<form",
            "<input",
            "umami",
        ):
            assert api not in text, f"{rel}: {api}"
    # No third-party anything: every script, stylesheet and font is the site's own.
    html = _text("stamps/index.html")
    assert not re.search(r'(src|href)="(https?:)?//', html)
    assert "url('/fonts/" in html


def test_the_link_is_never_written_into_the_page_as_html():
    # The shop, reward and icon reach the page only as text.
    script = _text("stamps/index.html").split("<script>")[-1]
    for line in script.splitlines():
        if "innerHTML" in line:
            assert not re.search(r"SHOP|REWARD|S\.\w+|query", line), line


def test_the_page_is_signed_by_ai_doo_and_says_how_to_ask_for_one():
    html = _text("stamps/index.html")
    assert 'Stamp cards by <a href="/">ai.doo</a>' in html
    assert "mailto:hello@aidoo.biz" in html
    # No demo framing (owner, 2026-11-02): the page is the stamp card, not a demo of one
    # (the words, the title, the share card's tags and the labels all come before the scripts)
    assert "demo" not in html.split("<script")[0].lower()
    assert '+ " demo' not in html


def test_the_page_names_the_deal():
    # D-047's deal on D-037's price, in the owner's words (2026-12-05, P2.1q)
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", _text("stamps/index.html")))
    assert (
        "Free until 50 of your customers have a card, then £15 a month. No setup fee, "
        "no contract, stop any time, and our first shops keep that price."
    ) in text
    for word in ("—", "promotional"):
        assert word not in text.lower(), word


def test_the_page_makes_no_promise_the_product_rules_out():
    # loyalty's D-001 and D-004: no accounts, no points, no marketing, no personal data.
    text = re.sub(r"<[^>]+>", " ", _text("stamps/index.html")).lower()
    for claim in ("sign up now", "earn points", "newsletter", "we'll text", "forever"):
        assert claim not in text, claim


def test_deploy_serves_the_demo():
    served = check_site.served_files(REPO_ROOT, check_site.deploy_excludes(REPO_ROOT))
    for rel in (
        "stamps/index.html",
        "stamps/card.js",
        "stamps/printed.js",
        "stamps/little-gull.png",
        "stamps/og.png",
        "images/stamps-pass.webp",
    ):
        assert rel in served, rel


def test_the_homepage_offers_the_stamp_card_in_a_quiet_band():
    # D-040: one dark band right after the promo band (D-042), linking the demo
    html = (REPO_ROOT / "index.html").read_text(encoding="utf-8")
    start = html.index('id="stamps"')
    band = html[start : html.index("</section>", start)]
    assert html.index('id="promo"') < start < html.index('id="apps"')
    assert 'href="stamps/"' in band and "data-tint=" in band
    assert "data-umami-event=" in band
    # the plain page's own pass, drawn by printed.js (internal/og-card/stamps.html), not a sketch of one
    assert 'src="images/stamps-pass.webp' in band and 'alt=""' in band
    assert "stampDots" not in html
    # the demo plays itself, so the Play button offers to show it, in the band's green
    assert (
        'data-play="Watch a stamp card" data-play-back="#2f6f5e" data-play-ink="#f3e6cf"'
        in band
    )
    text = re.sub(r"<[^>]+>", " ", band)
    assert "Free until your 50th customer has a card." in text
    # no wallet named, no price, no em dash (owner, 2026-10-28)
    for word in ("Google", "Apple", "£", "\u2014"):
        assert word not in text, word
    # the page's one bright band stays the promo game's: no gradient here
    assert "gradient" not in band


def _words(html):
    html = re.sub(r"<(script|style)\b.*?</\1>", " ", html, flags=re.S)
    html = html.replace("&pound;", "£").replace("&nbsp;", " ")
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))


def test_every_place_that_quotes_the_deal_says_free_until_50():
    # D-047 (P2.1q): the page, the homepage band and the shop pack say one deal. The service
    # counts and caps nothing, so none of them may promise a switch or a cap, and the old
    # two-week pilot is gone from all of them.
    home = _text("index.html")
    start = home.index('id="stamps"')
    places = {
        "/stamps/": _words(_text("stamps/index.html")),
        "homepage band": _words(home[start : home.index("</section>", start)]),
        "leaflet": _words(_text("internal/stamp-pack/templates/leaflet.html")),
        "talking points": _words(
            _text("internal/stamp-pack/templates/talking-points.html")
        ),
    }
    for name, text in places.items():
        low = text.lower()
        assert re.search(r"free until (your )?50", low), name
        for old in ("two-week", "two weeks", "pilot"):
            assert old not in low, (name, old)
        for promise in ("automatic", "switches to", "cap ", "capped", "\u2014"):
            assert promise not in low, (name, promise)
    # where the price is named, it's D-037's £15 a month after the 50
    for name in ("/stamps/", "leaflet", "talking points"):
        assert "£15 a month" in places[name], name
    # D-040: the homepage names no price
    assert "£" not in places["homepage band"]


def test_the_share_card_fits_a_link_preview():
    # 1200x630, and under WhatsApp's ~300KB or it shows the link bare; versioned so shares refetch it
    png = (REPO_ROOT / "stamps" / "og.png").read_bytes()
    assert png[:4] == bytes([0x89]) + b"PNG"
    assert (int.from_bytes(png[16:20], "big"), int.from_bytes(png[20:24], "big")) == (
        1200,
        630,
    )
    assert len(png) < 300_000
    assert 'og:image" content="https://aidoo.biz/stamps/og.png?v=' in _text(
        "stamps/index.html"
    )


def test_terrys_tatos_wears_terry_whole_and_has_a_potato():
    # Terry, cut whole from their Facebook logo (D-044's exception): a circle would cut his arms
    settings = run({"shop": "Terry's Tato's", "logo": "terrystatos", "icon": "potato"})[
        "settings"
    ]
    assert settings["logo"] == {
        "key": "terrystatos",
        "src": "logos/terrystatos.png",
        "tint": False,
        "whole": True,
    }
    assert settings["icon"] == "🥔"
    assert (REPO_ROOT / "stamps" / "logos" / "terrystatos.png").read_bytes()[
        :8
    ] == b"\x89PNG\r\n\x1a\n"


def test_get_stuffed_stamps_with_a_flame():
    # Their paper card's stamp is a flame, so the demo stamps one until their logo is in
    settings = run(
        {
            "shop": "Get Stuffed",
            "icon": "fire",
            "reward": "free meal",
            "stamps": "5",
            "color": "000000",
            "fg": "7B7FE0",
        }
    )["settings"]
    assert settings["icon"] == "🔥"
    assert settings["stamps"] == 5
    assert settings["color"] == "#000000"
    assert settings["fg"] == "#7b7fe0"

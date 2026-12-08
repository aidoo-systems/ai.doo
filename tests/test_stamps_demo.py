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


# --- the loop: the feed cut's three scenes (P2.1r, D-048) -------------------------


def _script():
    return _text("stamps/index.html").split("<script>")[-1]


def _camera():
    html = _text("stamps/index.html")
    start = html.index('id="vCamera"')
    return html[start : html.index('id="vPage"', start)]


def test_the_loop_is_a_scan_one_visit_then_the_week():
    # The owner's picks B, A, A (2026-12-08): the sign scanned, one visit at the till, then the
    # week fast-forwarded, in place of visits of 1, 2 and 4
    loop = run()["loop"]
    assert [b["name"] for b in loop] == [
        "scan",
        "page",
        "wallet",
        "till",
        "stamp",
        "week",
        "full",
        "give",
        "again",
    ]
    assert [b["cap"] for b in loop] == [0, 1, 1, 2, 3, 3, 4, 4, 4]
    till = loop[3]
    # the till's camera is held on the customer's card about 1.2 s before the sheet (0.8 s before)
    assert till["held"] >= 1200
    assert till["held"] < till["tap"] < till["done"] < till["ms"]
    for beat in loop:
        assert 1000 <= beat["ms"] <= 3500, beat


@pytest.mark.parametrize("stamps", list(range(4, 13)))
def test_the_week_lands_the_stamps_one_by_one_tue_to_fri(stamps):
    out = run({"stamps": str(stamps)})
    week, loop = out["week"], out["loop"]
    assert week[0] == {
        "count": 1,
        "day": "",
        "landed": 0,
        "lit": False,
    }  # the visit's one stamp
    counts = [w["count"] for w in week]
    assert all(0 <= b - a <= 1 for a, b in zip(counts, counts[1:])), counts
    assert counts[-1] == stamps
    days = [w["day"] for w in week if w["day"]]
    order = ["Tue", "Wed", "Thu", "Fri"]
    assert days[0] == "Tue" and days[-1] == "Fri"
    assert [order.index(d) for d in days] == sorted(order.index(d) for d in days)
    # the card lights after the last stamp, and the beat waits for the light (0.45 s)
    lit_at = next(i for i, w in enumerate(week) if w["lit"]) * 0.05
    last_at = next(i for i, w in enumerate(week) if w["count"] == stamps) * 0.05
    assert lit_at > last_at
    assert loop[5]["ms"] >= (lit_at + 0.45) * 1000
    # about 1.7 s for the plain card's week
    if stamps == 8:
        assert 1.5 <= lit_at <= 1.9


def test_the_scan_is_the_counter_scene_cropped_closer():
    # B: the video's counter scene, with the Camera app's shutter and modes row gone. The crop
    # is the demo's own: the video keeps its full chrome
    camera = _camera()
    for part in ('class="fc"', 'class="counter"', 'class="brk"', 'id="pill"'):
        assert part in camera, part
    for chrome in ("shut", "modes", "PHOTO", "zoom"):
        assert chrome not in camera, chrome
    html = _text("stamps/index.html")
    assert "url('/fonts/bricolage-grotesque-latin.woff2')" in html
    # the demo's dots read as Camera chrome over the viewfinder, so they wait for the page
    assert '$("dots").hidden = id === "vCamera"' in _script()


def test_the_till_holds_up_the_customers_own_card():
    # A: the customer's phone held up with their Wallet pass, under the live scanner's still white corners
    html = _text("stamps/index.html")
    assert 'class="seen"' not in html and "cardqr" not in html
    script = _script()
    assert "function holdUp()" in script and '"#vWallet .pass"' in script
    assert "function aimStaff(u)" in script


def test_the_week_runs_on_the_beat_clock_so_a_tap_or_pause_stops_it():
    # Every stamp of the week lands on the beat's own clock, never a CSS delay, so a tap moves
    # on to a whole card and Pause holds the week where it is
    script = _script()
    assert "transitionDelay" not in script
    assert "StampCard.weekAt(" in script and "StampCard.loop(" in script
    html = _text("stamps/index.html")
    # Pause holds a landing stamp mid-press, and nothing else: a view's own entrance held at its
    # first frame would leave a tap while paused on a blank screen
    assert ".stage.paused .strip .land{animation-play-state:paused}" in html
    assert ".stage.paused *" not in html
    assert 'id="day"' in html
    # the page's scripts are versioned so phones fetch the new loop
    assert 'src="card.js?v=9"' in html


# --- the page's loop, run on a stand-in page (tests/stamps_page_driver.cjs) --------------------

PAGE_DRIVER = REPO_ROOT / "tests" / "stamps_page_driver.cjs"
# beat starts for the plain card (8 stamps): scan 0, page 2.8, wallet 4.5, till 6.4, stamp 9.0,
# week 11.2 (2.45 s), full 13.65, give 15.45, again 17.45, and round again at 20.65
TILL, STAMP, WEEK, FULL, GIVE, AGAIN, ROUND = (
    6400,
    9000,
    11200,
    13650,
    15450,
    17450,
    20650,
)


def page(steps, query=None, still=False):
    node = shutil.which("node")
    assert node, "Node.js is needed to run the stamps page in the tests"
    done = subprocess.run(
        [
            node,
            str(PAGE_DRIVER),
            json.dumps(query or {}),
            json.dumps(steps),
            json.dumps({"still": still}),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert done.returncode == 0, done.stderr
    return {look["label"]: look for look in json.loads(done.stdout)["looks"]}


def test_the_page_plays_the_three_scenes_in_order():
    seen = page(
        [
            ["tick", 1000],
            ["look", "scan"],
            ["tick", TILL + 300 - 1000],
            ["look", "till aiming"],
            ["tick", 1300],
            ["look", "till held"],
            ["tick", 600],
            ["look", "till done"],
            ["tick", WEEK + 1000 - (TILL + 2200)],
            ["look", "week"],
            ["tick", FULL + 100 - (WEEK + 1000)],
            ["look", "full"],
            ["tick", GIVE + 1500 - (FULL + 100)],
            ["look", "given"],
        ]
    )
    scan = seen["scan"]
    assert (scan["view"], scan["dots"], scan["cap"]) == ("vCamera", False, 0)
    # the till: the customer's own card, as it is now, held up. The corners are the live
    # scanner's (loyalty's scan.html): white and still, so the page never sets them
    aiming, held, done = seen["till aiming"], seen["till held"], seen["till done"]
    assert (
        aiming["staffIn"]
        and aiming["till"] == "tCam"
        and aiming["held"]["count"] == "0 of 8"
    )
    for look in (aiming, held, done):
        assert look["aimColour"] is None and look["aimWidth"] is None
    assert held["till"] == "tSheet"
    assert done["till"] == "tDone" and done["tBig"] == "★ 1 of 8"
    week = seen["week"]
    assert week["note"] == week["count"] + " stamps" and week["count"] not in (
        "1 of 8",
        "8 of 8",
    )
    assert week["day"] in ("Tue", "Wed", "Thu", "Fri") and not week["dayDone"]
    full = seen["full"]
    assert (full["count"], full["note"], full["day"], full["dayDone"]) == (
        "8 of 8",
        "8 of 8 stamps",
        "Fri",
        True,
    )
    assert full["lit"] == 1 and full["waiting"] == 0
    # the reward is given from the customer's full card, held up to the till
    given = seen["given"]
    assert given["held"]["count"] == "8 of 8" and given["tBig"] == "Free item given"


def test_a_tap_in_the_week_moves_on_to_the_whole_card():
    seen = page(
        [
            ["tick", WEEK + 300],
            ["look", "mid"],
            ["tap"],
            ["look", "after"],
            ["tick", 3000],
            ["look", "later"],
        ]
    )
    assert seen["mid"]["waiting"] > 0
    after = seen["after"]
    assert (after["cap"], after["count"], after["day"], after["dayDone"]) == (
        4,
        "8 of 8",
        "Fri",
        True,
    )
    assert after["waiting"] == 0 and after["lit"] == 1
    # nothing left over from the week lands on the card after the tap
    assert seen["later"]["count"] == "8 of 8"


def test_pause_holds_the_week_where_it_is_and_play_carries_on():
    seen = page(
        [
            ["tick", WEEK + 700],
            ["pause"],
            ["look", "paused"],
            ["tick", 5000],
            ["look", "still paused"],
            ["pause"],
            ["tick", 3000],
            ["look", "played"],
        ]
    )
    paused, still_paused = seen["paused"], seen["still paused"]
    assert paused["cap"] == still_paused["cap"] == 3
    for key in ("count", "day", "note", "waiting", "lit"):
        assert paused[key] == still_paused[key], key
    assert paused["count"] != "8 of 8"
    assert seen["played"]["count"] == "8 of 8" and seen["played"]["pause"] == "Pause"


def test_a_hidden_tab_holds_the_till_and_a_paused_one_stays_paused():
    seen = page(
        [
            ["tick", TILL + 400],
            ["hide"],
            ["look", "hidden"],
            ["tick", 4000],
            ["look", "still hidden"],
            ["show"],
            ["tick", 1000],
            ["look", "shown"],
            ["pause"],
            ["hide"],
            ["show"],
            ["look", "paused"],
            ["tick", 5000],
            ["look", "still paused"],
        ]
    )
    hidden, still_hidden = seen["hidden"], seen["still hidden"]
    assert hidden["till"] == still_hidden["till"] == "tCam"
    assert hidden["held"]["transform"] == still_hidden["held"]["transform"]
    assert seen["shown"]["till"] == "tSheet"
    assert seen["paused"]["paused"]
    assert seen["paused"]["till"] == seen["still paused"]["till"]
    assert seen["paused"]["cap"] == seen["still paused"]["cap"]


def test_a_tap_while_paused_shows_the_next_beat_and_holds_it():
    # Paused, a tap moves on one beat: the beat sets everything it shows, then holds. Its timed
    # moves (the till's sheet at 1.2 s, the +1 at 2.05 s) wait for Play like the beat's end does.
    seen = page(
        [
            ["tick", TILL - 500],
            ["pause"],
            ["tap"],
            ["look", "tapped"],
            ["tick", 3000],
            ["look", "paused"],
            ["pause"],
            ["tick", 1300],
            ["look", "played"],
        ]
    )
    tapped, paused = seen["tapped"], seen["paused"]
    assert tapped["cap"] == 2 and tapped["staffIn"] and tapped["till"] == "tCam"
    assert paused["cap"] == 2
    assert paused["till"] == "tCam", "the till's sheet came up while paused"
    assert paused["held"]["transform"] == tapped["held"]["transform"]
    assert seen["played"]["till"] == "tSheet"


def test_a_tap_while_paused_into_the_stamp_keeps_the_count_with_the_stamp():
    # The landing stamp waits out its CSS delay while paused; the count, the reward line and the
    # lock-screen note wait with it, and all three come on Play
    seen = page(
        [
            ["tick", STAMP - 500],
            ["pause"],
            ["tap"],
            ["look", "tapped"],
            ["tick", 3000],
            ["look", "paused"],
            ["pause"],
            ["tick", 400],
            ["look", "played"],
        ]
    )
    for label in ("tapped", "paused"):
        look = seen[label]
        assert look["cap"] in (3, "3") and look["landing"] == 1, label
        assert look["count"] == "0 of 8" and look["note"] is None, label
        assert look["reward"] == "8 more for a free coffee.", label
    played = seen["played"]
    assert played["count"] == "1 of 8" and played["note"] == "1 of 8 stamps"
    assert played["reward"] == "7 more for a free coffee."


def test_pausing_as_the_stamp_lands_holds_the_count_with_it():
    seen = page([["tick", STAMP + 100], ["pause"], ["tick", 2000], ["look", "paused"]])
    assert seen["paused"]["count"] == "0 of 8" and seen["paused"]["note"] is None


def test_paused_the_page_asks_for_no_frames_and_play_starts_them():
    seen = page(
        [
            ["tick", 300],
            ["look", "running"],
            ["pause"],
            ["tick", 100],
            ["look", "paused"],
            ["pause"],
            ["tick", TILL - 500 - 400],
            ["pause"],
            ["tap"],
            ["tick", 100],
            ["look", "tapped"],
            ["pause"],
            ["look", "played"],
            ["tick", 100],
            ["look", "playing"],
        ]
    )
    assert seen["running"]["frames"] == 1
    assert seen["paused"]["frames"] == 0 and seen["tapped"]["frames"] == 0
    assert seen["played"]["frames"] == 1 and seen["playing"]["frames"] == 1


def test_a_tap_at_the_till_cancels_its_moves():
    seen = page(
        [
            ["tick", TILL + 500],
            ["tap"],
            ["look", "stamp"],
            ["tick", 2000],
            ["look", "later"],
        ]
    )
    stamp, later = seen["stamp"], seen["later"]
    assert stamp["cap"] == 3 and not stamp["staffIn"] and stamp["count"] == "0 of 8"
    assert later["count"] == "1 of 8"
    # the till's sheet and +1 were cancelled with its beat: the staff phone never says "1 of 8"
    assert later["tBig"] == "" and later["till"] == "tCam"


def test_reduced_motion_shows_each_beats_end_pose():
    seen = page(
        [
            ["tick", TILL + 50],
            ["look", "till"],
            ["tick", WEEK + 50 - (TILL + 50)],
            ["look", "week"],
        ],
        still=True,
    )
    assert seen["till"]["aimColour"] is None
    week = seen["week"]
    assert (
        week["count"],
        week["day"],
        week["dayDone"],
        week["waiting"],
        week["lit"],
    ) == ("8 of 8", "Fri", True, 0, 1)


def test_reduced_motion_doesnt_hold_the_full_card_for_the_weeks_time():
    # the week's beat is its end pose, so it stands for a moment, not the ~2.5 s of the motion
    seen = page([["tick", WEEK + 400], ["look", "after"]], still=True)
    assert seen["after"]["cap"] == "4" or seen["after"]["cap"] == 4
    assert (
        seen["after"]["count"] == "8 of 8" and seen["after"]["note"] == "8 of 8 stamps"
    )


@pytest.mark.parametrize("stamps", [4, 12])
def test_the_loop_comes_round_to_a_fresh_card(stamps):
    total = sum(b["ms"] for b in run({"stamps": str(stamps)})["loop"])
    till = sum(b["ms"] for b in run({"stamps": str(stamps)})["loop"][:3])
    week = sum(b["ms"] for b in run({"stamps": str(stamps)})["loop"][:6])
    seen = page(
        [
            ["tick", week - 50],
            ["look", "end of week"],
            ["tick", total - week + 100],
            ["look", "round"],
            ["tick", till + 2200 - 100],
            ["look", "till again"],
        ],
        {"stamps": str(stamps)},
    )
    assert seen["end of week"]["count"] == f"{stamps} of {stamps}"
    assert seen["end of week"]["dayDone"]
    rnd = seen["round"]
    assert (
        rnd["cap"] == 0
        and rnd["view"] == "vCamera"
        and rnd["count"] == f"0 of {stamps}"
    )
    assert rnd["bar"] and rnd["day"] is None and rnd["note"] is None
    assert seen["till again"]["tBig"] == f"★ 1 of {stamps}"


def _contrast(a, b):
    def lum(c):
        ch = [int(c[i : i + 2], 16) / 255 for i in (1, 3, 5)]
        ch = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in ch]
        return 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2]

    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


@pytest.mark.parametrize(
    "color",
    ["1f4e5a", "d74000", "000000", "296260", "ffe066", "ffffff", "7f7f7f", "777777"],
)
def test_the_week_day_reads_on_the_page_in_any_shop_colour(color):
    # D-048: the day sits on the page's cream in the shop's colour, or the page's ink if that won't read
    html = _text("stamps/index.html")
    root = re.search(r":root\{([^}]*)\}", html).group(1)
    cream = re.search(r"--bg:(#[0-9a-f]{6})", root).group(1)
    ink = re.search(r"--ink:(#[0-9a-f]{6})", root).group(1)
    s = run({"shop": "x", "color": color})["settings"]
    shown = page([["look", "x"]], {"shop": "x", "color": color})["x"]["dayInk"]
    used = ink if shown == "var(--ink)" else shown
    assert used in (s["color"], ink)
    # the pill's words are 13px bold: normal text, so 4.5:1 (WCAG AA)
    assert _contrast(used, cream) >= 4.5, (color, used)


@pytest.mark.parametrize(
    "query",
    [
        {"color": "ffe066"},
        {"color": "d74000"},
        {"color": "7f7f7f"},
        {"color": "ffffff"},
        {"color": "1f4e5a", "fg": "4a8a99"},
        {},
    ],
)
def test_the_full_days_pill_reads_on_the_shops_colour(query):
    # Full, the pill is filled with the shop's colour: its words read on that at 4.5:1, and a pale
    # fill keeps the pill's outline, in a colour that reads on the cream
    shown = page([["look", "x"]], {"shop": "x", **query})["x"]
    s = run({"shop": "x", **query})["settings"]
    assert _contrast(shown["dayDoneInk"], s["color"]) >= 4.5, (
        query,
        shown["dayDoneInk"],
    )
    html = _text("stamps/index.html")
    assert ".day.done{background:var(--brand);color:var(--dayDoneInk)}" in html
    assert "border:1.5px solid var(--dayInk)" in html

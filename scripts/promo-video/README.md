# Promo videos

Silent social videos for the pour game (`/play/pour/`) and the stamp card demo (`/stamps/`),
drawn from the real pages, one frame at a time. Nothing here is served: `scripts/` is in
deploy's exclude list.

| File | What it is |
|------|------------|
| `pour.html` | The pour game video: hook, scan, prize, pour, results, winner and staff tap, café → dairy → ice cream, end card |
| `stamps.html` | The stamp card video: hook, the demo's own phones (sign, Wallet, staff scan, full card), end card |
| `clock.js` | A virtual clock loaded into every frame, so each frame is exact however slow the screenshot |
| `render.mjs` | Serves the repo, plays the page, screenshots at 2x, encodes with ffmpeg |
| `submarine.html` | The Submarine Panic video: a stranger annihilated the owner's score on the live Fleet Board |
| `stills/` | Game plates for `submarine.html`, copied from submarine-panic's store screenshots |
| `reactor.py` | The Reactor Panic video: cuts footage recorded from the game itself (see below) |
| `submarine.py` | The Submarine Panic play video: cuts footage recorded from the game itself (see below) |
| `OpenSans-SemiBold-godot.ttf` | The game's own type for `submarine.py`, taken out of Godot 4.6 (its built-in font) |
| `montage.py` | The year montage, "What we made this year": five games' own videos in panels on the studio frame (see below) |
| `montage_look.py` | The montage's drawing: the games and their colours, the type, the wordmark and its ball |
| `encode.py` | Frames to MP4 with PyAV, for machines with no ffmpeg on the PATH |
| `posts.md` | Which video goes on which account, and the words to post with it |

## Setup (once)

Node, ffmpeg on the PATH, and Playwright:

```
cd scripts/promo-video
npm install
```

Then either `npx playwright install chromium`, or use the installed Edge with `PW_CHANNEL=msedge`
(PowerShell: `$env:PW_CHANNEL="msedge"`).

## Render

```
node render.mjs all                       # every public version: pour and stamps, full and short, 9:16 and 16:9
node render.mjs pour                      # pour, full, 9:16
node render.mjs pour --cut short --land   # pour, 15s, 16:9
node render.mjs pour --cut board          # pour, 15s, for players: the live weekly board
node render.mjs stamps --shop "shop=Gelatory&icon=icecream&reward=free%20scoop&color=D74000&stamps=10"
node render.mjs stamps --cut feed         # stamps, 24s, for a cold feed: light ground, no shop named
node render.mjs submarine                 # the Submarine Panic board video, 9:16. Not in `all`
node render.mjs pour --frames 0,345,640   # stills only, to check a layout
```

MP4s land in `out/` (ignored by git), named like `pour-full-9x16.mp4`. A full video takes one
to two minutes. If ffmpeg is missing, the frames stay in `out/<name>/`, and `encode.py` turns
them into the same MP4 with PyAV, which carries its own ffmpeg:

```
pip install av
python encode.py out/submarine-full-9x16        # -> out/submarine-full-9x16.mp4
```

| Video | Length | Notes |
|-------|--------|-------|
| pour full | 27.6s | scan → prize (spotlight) → pour → results (spotlight) → winner (camera push on the staff tap) → café, dairy, ice cream |
| pour short | 15.5s | scan → pour → winner → end card |
| pour board | 15s | for players, not venues: "Can you pour a perfect pint?" → pour → the live board (spotlight) → `aidoo.biz/play/pour`. Not in `all` |
| stamps full | 34s | the demo's whole loop; 30.6s for a card of 4 to 8 stamps, which fills in one visit fewer |
| stamps short | 21s | skips from the first stamp to the full card |
| stamps feed | 24s | for strangers in a feed, 9:16 only: a cream opening (three cups hop in and land as stamps on Little Gull's card; each cup is the card's own stamp, drawn larger by `stamps/printed.js`), short's footage on the light ground with the sign seen through a Camera app (the lock-on, then the pill) and the staff phone's camera locking onto the customer's card, the week fast-forwarded (stamps 2 to 8 land one by one under a ticking day word, Tue to Fri), a three-line end card. Wording is `stamps-feed-storyboard.md`, signed off: change it there first. Not in `all` |

`--shop` takes the demo's own link query (see the stamps emails in
`docs/design/2026-10-22-second-outreach-emails.md`); the end card then asks
"Want this for <shop>?". Those carry a real business's name: send each to that shop only,
never post them.

## The Reactor Panic video

`reactor.py` is the odd one out: real footage with sound, not a page played in a browser. It
cuts what reactor-panic's `tools/promo_film.gd` records (the staged takes, as 360x640 frames,
a WAV and `marks.json`) into "It starts at the end". Up to the report it is one run of the
game, so the score and clock agree throughout: it opens on that run's meltdown countdown ("This
is your fault"), goes back to the quiet night, and one sentence in pieces carries it through
the ejections ("Earlier that night / you were supposed / to sort the cores. / Nice and
steady."), the Overdrive button waiting ("But then"), the press and the runway ("You hit
Overdrive"). Then, with no words, Overdrive's mismatches climb the bar through CAUTION,
CRITICAL and MELTDOWN IMMINENT, the countdown reaches zero, the report is filed, and the
game's title screen comes up with one line of ours over its sky window. The press is real: the
night take taps the game's own button (it needs reactor-panic's `tools/promo_film_stage.gd` with
the one-run night take, reactor-panic PR #29). Captions and that line are in the game's own 5x7 stencil face, copied
from reactor-panic's `scripts/StencilFont.gd`, in the paper white of its incident report (the
owner's pick, face B); only the ai.doo wordmark is Bricolage. Nothing else is drawn on the game.

```
# 1. Record the takes, from a reactor-panic checkout (about seven minutes; a game window shows)
godot --path . --rendering-method gl_compatibility --resolution 360x640 --fixed-fps 60 --write-movie C:/tmp/rp-film4/f.png -s res://tools/promo_film.gd

# 2. Cut it (pip install av pillow numpy fonttools brotli; PyAV carries its own ffmpeg)
python reactor.py C:/tmp/rp-film4 out/reactor-starts-at-the-end-9x16.mp4
python reactor.py C:/tmp/rp-film4 out/reactor-strip.jpg --strip    # stills only, to check a change
```

The timeline is `CUTS` at the top of `reactor.py`: take, where it starts, how long, caption,
and how the cut hands over to the next one. No two cuts are joined the same way: the
countdown freezes in silence for a third of a second before the quiet night; the night
runs on through the captions; the climb jumps to the last moment of the countdown with the
klaxon coming in a third of a second early under it; the report dips to black and the title
comes up out of it. A cut names any mark in `marks.json` and may start before it, so the
opener and the zero are found from the recording's own `countdown_start` and `zero`. Captions are off
before every cut and on after it.
The takes themselves (boards, clocks, taps) are staged in reactor-panic's
`tools/promo_film_stage.gd`. Two things there are staged beyond the board: the climb is sped up
(through the game's own damage path, so the panic levels and the countdown are the game's), and
once the countdown starts the bar is held and no more cores come down, so the run reaches zero
instead of filling up first. Each recording differs a little (the intercom line, the orders on
the desk), so look at the strip before posting a new render. The sound is the game's, made
about 3.5 dB louder; nobody has listened to it on a phone until the owner does.

## The Submarine Panic video

`node render.mjs submarine` (9:16, about 26s, silent). Not in `all`: it is about one
moment on the live board, not an evergreen product video, so re-render it only on purpose.

The numbers are the real all-time endless board, read from `spsb.aidoo.biz` on
2026-11-24 and written into `ROWS` at the top of the page: ENS Wahoo 620 on 45,354,
the owner (Nauti Buoy) second on 34,403, and the board nine deep. The two figures it
draws are both arithmetic on those rows, so changing `ROWS` changes them: 10,951 from
first to the owner, 9,821 from the owner to ninth. **If you re-read the board, re-read
all nine rows**, because the claim the video makes ("the gap to first is bigger than
the gap to ninth") only holds for this snapshot.

Two things are deliberately left out:

- **Rows 10 and below.** Row 14 of the live board is a transliterated Russian slur that
  the backend's English-only wordlist (`BANNED_WORDS` in submarine-panic's
  `backend/app/main.py`) does not catch. Until that filter is fixed, nothing below row 9
  goes in a render.
- **The menu and board store screenshots** (`1_menu.png`, `4_board.png`). Both carry the
  harness's staged captain, "BEST 41,220 / #137 OF 5,120", which would contradict the
  real board in the same video. Only the two patrol plates in `stills/` are used.

The plates are stills with a slow drift, not footage: when it was made, submarine-panic had no
capture tool. It has one now (below).

## The Submarine Panic play video

`submarine.py` is `reactor.py`'s sibling: real footage with the game's own sound. It cuts what
submarine-panic's `tools/promo_film.ps1` records (one staged patrol as 1080x1920 frames at 30 a
second, `f.wav` and `marks.json`; submarine-panic PR #13) into "It starts at the end", 30.8s.
It opens on that patrol's loss, hull at 3% ("This is your fault"), goes back to the quiet start
("Earlier that patrol / you were told / to keep her quiet", the ping on the last line), two
ships sunk ("Not a scratch on her"), then "But then / you wanted a look" over the periscope.
With no words, the kill through the scope, "THEY HAVE US", the charges, the loss, the stamped
patrol report, and the title screen with "On Google Play and the App Store" and the wordmark.
Captions are the game's own type (Open Sans SemiBold, which Godot draws everything in), spaced
capitals double-struck like the title, in its amber, in a band over the boat's cutaway so they
stay off the sonar disc and out of the bottom quarter that YouTube's buttons cover. The owner
picked hook A of three (boards of stills, `--board A|B|C`) and approved cut 1 on 2026-12-18; it
is on YouTube and the Play listing's Video field. Words and settings are in the 2026-12-18 posts
note (`internal/linkedin/`).

```
# 1. Record the take, from a submarine-panic checkout (about a minute; a game window shows)
powershell -File tools/promo_film.ps1 -Out C:/tmp/sub-film2

# 2. Cut it (pip install av pillow numpy fonttools brotli)
py submarine.py C:/tmp/sub-film2 out/submarine-starts-at-the-end-9x16.mp4 --cut A
py submarine.py C:/tmp/sub-film2 out/submarine-strip.jpg --strip A    # stills only
```

The timeline is `CUTS` at the top of `submarine.py`, in seconds from the take's `take` mark, so
a new recording that runs the same way cuts the same. The ending is staged in submarine-panic's
`tools/promo_film_stage.gd`: she is sighted, and the hunter's charges are walked onto her depth
and hit three times as hard, so the loss comes in seconds. The report and title show a staged
captain and board dispatch; the owner's save is put back afterwards. The sound is the game's,
about 3.5 dB louder, peaking at -0.4 dB; nobody had listened to it on a phone before the owner.

## The year montage

`montage.py` makes "What we made this year", 33.8s at 1080x1920 and 30 fps: four games and an
app, each playing in a rounded panel on the dark studio frame with its name above it in the
game's colour, the ai.doo wordmark and "2026" across the top the whole time. It opens on "What
we made this year." in amber ("Four games and an app, from a small studio on the Isle of Man."),
pushes each panel off to the left as the next comes in, and ends with the ball dropping into the
wordmark, bouncing once, then "aidoo.im" and "Thanks for playing." Made on 2026-12-18; it went
out on Facebook, Instagram and TikTok through Buffer on 2026-12-22. The LinkedIn words are in
`internal/linkedin/2026-12-18-posts-and-youtube.md` (untracked); LinkedIn is posted by hand.

```
# Needs ffmpeg on the PATH (it reads the clips and writes the MP4) and pip install pillow
py montage.py            # -> out/year-montage-9x16.mp4, a few minutes
py montage.py --stills   # eight frames to out/montage-check-*.png, to check a change
```

Nothing is drawn on the games: every source keeps its own captions. The moments are `SRC` at
the top of `montage.py` (the clip and where it starts), and each gets one slot of 10 beats:

| # | Game | From | Why this bit |
|---|---|---|---|
| 1 | Kitchen Panic | its marketing preview, 0.0s | "One thumb. One busy chef." then "Drag, chop, cook, serve.", the diner then the hot-dog stand. Whole sentences |
| 2 | Thunee | `thunee-promo-FINAL.mp4`, 10.3s | "YOU CALL THUNEE!" with the hand going down, then "Somebody shuffled wrong." |
| 3 | Reactor Panic | the one-take cut, 9.6s | The Overdrive runway, then CAUTION and CRITICAL |
| 4 | Submarine Panic | a take recorded for the montage, 0.6s | Real play, no captions: PING lights the scope, a hunter turns red and closes, two taps put a fish in the water, and he is sunk ("SANK The Leviathan") |
| 5 | Pomodorable | its promo cut A, 12.6s | The tomato grows (Sprout to Legendary, confetti), then "Breaks. A garden." A calm last one before the end card |

The Submarine Panic take was recorded with submarine-panic's `tools/promo_film.ps1` (1080x1920
at 30 fps, 20.3s, no sound) and made into an MP4. It and Reactor's cut are untracked, in the primary checkout's
`internal/prototypes/` (the `PROTOTYPES` constant at the top of `montage.py`); the other three
clips are in their own games' repos. Each clip is scaled to the panel's height over a blurred,
darkened copy of itself, so a narrow one (Kitchen Panic's) fills the panel.

The timing is in beats of the music bed, Kitchen Panic's own Diner tune
(`kitchen-panic/assets/sfx/music_diner.ogg`, a swung 12-bar blues at 112 bpm, made in code, so
there is no licence question): the open is 5 beats, each game 10, the end card 8, and every cut
lands on a beat. The tune's build-up layer (`music_diner_build.ogg`) fades in under the third
and fourth games, the mix fades out over the last 1.6s and is levelled to -15 LUFS. The
sources' own sound is dropped. Nobody has listened to the mix on a phone.

The owner picked this look, B (the studio frame), from stills of three: A, a full card in each
game's colour rising over the clip; C, each game's own title lifted from its end card, on its
own colour. Those two, and the scripts that drew the stills, stayed in the untracked prototype
folder (`internal/prototypes/year-montage/`). Type is Bricolage Grotesque, read from Kitchen
Panic's variable TTF (`FONT` in `montage_look.py`), since Pillow needs the named weights that
the site's WOFF2 subset leaves out.

## Changing a video

Each page's timeline is the `CUTS` object near the top of its script: when each shot, caption,
spotlight or push starts and ends, in seconds. The copy is plain HTML above it. Check with
`--frames` before a full render.

## Rules

- **Say only what ships.** Every line must be on `/promo-games/` or `/stamps/` already. The
  stamp card isn't built: its video shows the demo and offers only the free pilot, no price.
- **Re-render when the game changes.** The pub's first pour is held for `HOLD` (1.66s) to land
  on the line, and the results screen comes from `HOLDS`. render.mjs prints the first pour's
  verdict and the results screen: if a skin's rounds change and the verdict isn't "A perfect
  pint", retune `HOLD`.
- The winner's screen clock is fixed to Fri 23 Oct, 19:42, so a render never shows when it
  was made.
- The live board's API (`/api/board`) isn't served here, so the game shows its labelled
  sample board ("Sample scores") and logs a few 404s. That is expected: the video never shows
  real players' names. The board cut stands in for it instead (an empty week, then the
  video's own score), so its board reads "Live this week", as on aidoo.biz, still with no
  real player on it.
- The 16:9 pour end card shows `images/promo/pour-qr.svg`; if the demo moves, that QR code
  and the video move with it.

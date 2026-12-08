# P2.1r: stills for the `/stamps/` demo upgrade

Mock stills of the three changes the feed cut made to the stamps video (PR #161), tried inside
the demo on `/stamps/`, for the owner to pick from before anything is built.

Nothing here is a drawing of the demo. `options.js` lays each option's code over the real page
and `shots.mjs` plays it on the promo renderer's virtual clock (`scripts/promo-video/clock.js`),
so a still shows what the built demo would actually look like. Most of the option code is lifted
straight from `scripts/promo-video/stamps.html` on `item/stamps-video-look`, which is where these
scenes already run.

```bash
cd internal/prototypes/stamps-demo
node shots.mjs            # every still and contact sheet, into stills/
node shots.mjs scan       # one change only: scan, till or week
```

Needs Playwright: `npm install` in `scripts/promo-video`. `PW_CHANNEL=msedge` uses the installed
Edge instead of Playwright's own Chromium. Shot at 390x844 at 2x — the demo as a phone draws it
(`--k:.8`), not as the 9:16 video frames it.

## The three changes, and what there is to pick

| Sheet | Change | A | B | C |
|---|---|---|---|---|
| `sheet-scan.png` | The customer scans the sign | The video's Camera-app scene as it is | The same scene cropped closer, the Camera's bottom chrome gone | Today's flat sign, with only the lock-on and iOS's pill |
| `sheet-till.png` | The till's camera | The customer's phone held up, corners closing yellow | The same, the phone's body gone so the card fills the view | Today's white card, with only the corners closing |
| `sheet-week.png` | The week, fast-forwarded | A day pill under the phone | The day on the lock-screen note | No day word at all |

`sheet-week-motion.png` is the week itself rather than the choice: today's jump (3 of 8, then four
stamps at once) beside the week playing out (Tue 2 of 8, Thu 6 of 8, Fri full and lit).

## The owner's pick (2026-12-08): B, A, A

- **Scan: B**, the video's counter scene cropped closer, with the Camera's shutter row gone. The
  page can't just copy the video here: at 390 wide that row takes a quarter of the screen and the
  sign's QR stops reading. The video keeps its own full-chrome version (A); only `/stamps/` crops.
- **Till: A**, the customer's phone held up with their own card, the corners closing on its code
  and turning yellow.
- **Week: A**, the day pill under the phone, ticking Tue to Fri and filling as the card lights.

So two of the three are the feed cut's scenes unchanged, and the scan is the one place the page
and the video differ on purpose. Build that difference where it can be seen: the crop belongs to
the demo, not to `stamps.html`.

## What the stills already showed

- The video's scene fits the demo's phone unchanged: it was drawn at 232x484 and scaled to the
  demo's own 278-wide screen, which is what the demo gives it on a page too.
- At phone size the Camera app's bottom chrome (modes, shutter, zoom) takes a quarter of the
  screen and pushes the sign small. That is the whole of option B.
- The demo's dots sit over the Camera chrome. They are the demo's, not the Camera's, and they
  read as a progress bar there. Worth a look when the pick is made.
- The caption never changes in any of these: the change is all picture.

## Not settled by a still

- **Timing.** The till's camera has to be held about 1.2 s before the sheet, against 0.8 s today,
  and the week needs about 1.7 s. The demo's beats get longer, so the loop does.
- **Tap-to-skip.** Each beat sets everything it shows, so a tap can cut it short. The week's
  stamps land on CSS delays, which a tap would have to clear.
- **The feed cut copies the demo's loop.** Once the scenes live in the demo, `stamps.html`'s
  `viewfinder()`, `staffcam()` and `skipWeek()` are overlays of something the demo now does
  itself, and the two have to be put back in step (PR #161 re-rendered).

# Stamps video: the cold-feed cut (loyalty P0.4)

Wording signed off by the owner on 2026-12-02, as a beat table, before any render.
Change the captions here first, and get them signed off again, before changing them in
`stamps.html`.

For a feed, not an inbox: it names no real shop (the demo's made-up Little Gull Coffee),
opens lighter than the 1:1 cuts, and runs 24 seconds at 9:16. Rendered as `--cut feed`;
`short` and `full` stay as they were.

| # | Seconds | On screen | Caption | Cut |
|---|---|---|---|---|
| 1 | 0.0-4.0 | Warm cream page. A small tag at the top. A takeaway coffee cup hops in from the left, already moving in the first half second, as the first line arrives. Little Gull's empty stamp card rises under it; the cup drops into the first box and becomes the first stamp. Two more cups follow, quicker, and land as stamps two and three as the second line arrives | Tag: "ISLAND CAFÉS". Line: "First coffee today." / "Regular by Friday." | Card slides down and out |
| 2 | 4.0-10.4 | Phone rises in on its Camera app: a counter seen through the lens, Little Gull's sign standing framed on it. The phone comes round to face the sign, iOS's yellow corners lock onto the code, the yellow link pill comes up and is tapped. Then the card page, the card in Wallet | "A card they can't leave at home." Sub-line: "They scan the sign by your till. No app, no sign-up." | Caption swaps |
| 3 | 10.4-14.8 | The staff phone slides in over the customer's card. Through its camera, the customer's phone held up with their Wallet card; the till's corners close on the card's code and turn yellow. Then the stamp buttons, a thumb taps, the first stamp lands | "Scan. Tap. Stamped." (each word as its moment happens) Sub-line: "With the phone you already have." | Runs on |
| 3b | 14.8-16.5 | The week, fast-forwarded: stamps 2 to 8 land one by one on the customer's card, 0.2 s apart, the count and the lock-screen note keeping up. Under the phone a small day pill ticks Tue, Wed, Thu, Fri, and fills in the shop's colour as the card lights | Beat 3's caption stays | Caption swaps as the card lights |
| 4 | 16.5-20.0 | The full card, resting a second, then the reward given | "Full card. On the house." Sub-line: "One tap gives the free coffee." | Page darkens into the end card |
| 5 | 20.0-24.0 | Dark studio frame, ai.doo mark, type only | Headline, amber: "Free until your 50th customer." / "Your paper stamp card, in their Wallet. No payment details." / "aidoo.biz/stamps" | Ends |

## Agreed with the wording

- Beat 1's cups are the customers (owner, 2026-12-02, after the first render): the opening
  needed people and a small story, as the WalliCards ad's cartoon faces give it, without
  drawing a row of cartoon customers like theirs. The cup is the card's own stamp art, the
  cup Little Gull's filled boxes already show, not a new illustration. First rendered 2026-12-02: what hops is the round stamp with
  the cup inside it, not a takeaway cup on its own; the owner has not yet judged it.
  If it comes out too cute, the fallback is a real two-second shot of a coffee handed over
  a counter, which needs filming.

- Beats 1 to 4 sit on the light page; only the end card is the dark studio frame. The shop's
  colour is a soft tint behind the phone there, not the glow made for the dark ground.
- "No app. No sign-up." is said once, in beat 2.
- The end card is three lines: no "no customer data, no marketing, no new kit" line, no
  email address.

## Left open by the owner (not objected to, not explicitly chosen)

- The tag: "ISLAND CAFÉS" fits the coffee demo; "ISLAND SHOPS" would take in Davison's kind of shop.
- Beat 1 shows three stamps, then beat 2 adds an empty card to Wallet. Judge the join in the render.
- "Regular by Friday." promises a speed; "Back again by Friday?" is the softer line.

## Settled since

- **The scan beat (owner, 2026-12-07, watching the feed cut):** beat 2's counter sign read as a
  phone showing a sign, not a camera scanning it. Three stills were mocked (A: a viewfinder over
  the counter, B: over the shoulder, C: the owner's own iPhone footage; in
  `internal/prototypes/stamps-video/scan-beat/`, not committed) and the owner chose **A**. Built
  the same day: the demo's own sign, QR and pill moved into a drawn Camera-app scene (`viewfinder()`
  and `aim()` in `stamps.html`), so the pill still shows and is pressed on the demo's clock. The
  counter is drawn, not a photo; C (a real screen recording) can replace the scene later on the
  same timing. Only the feed cut changes; `short` and `full` keep the flat sign.
- **The staff scan (owner, 2026-12-07):** "Scan." landed while the staff phone already showed
  the stamp buttons. The feed cut now holds the till's camera until just before the thumb taps
  (`staffcam()` and `aimStaff()` in `stamps.html`): the customer's phone held up, their own
  Wallet pass cloned from the customer phone, the corners locking on in yellow as beat 2's do.
  The demo's own timing is unchanged; the camera is a copy laid over it.
- **Sound (owner, 2026-12-07):** `stamps_sfx.py` lays synthesised effects on the beats (cup pops,
  a chime at each lock-on, taps, the stamp's thud, a ding for the reward) into
  `out/stamps-feed-9x16-sound.mp4`. Not yet heard by the owner. Music is the owner's pick, mixed
  under it later.

- **The offer leads the end card (owner, 2026-12-07):** the free-until-50 line was easy to miss
  under the Wallet headline. Three end cards were mocked as stills (1: the offer as the amber
  headline; 2: "Your first 50 cards are on us." with the price; 3: a badge in the shop's colour;
  in `internal/prototypes/stamps-video/end-card/`, not committed) and the owner chose **1**. Same
  words, swapped: the offer is the headline, the Wallet line under it. Kept off the opening: a
  price or "free" early turns the story into an ad.
- **The week, fast-forwarded (owner, 2026-12-07; built the same day):** beat 3 jumped from the first stamp to a full card, which reads as
  a glitch. Agreed direction: after "Stamped.", stamps 2 to 8 land quickly on the customer's
  phone (about a quarter second each), a small day word ticking past ("Tue", "Wed", "Thu"...)
  and the cup pop on each, paying off "Regular by Friday." About 1.5 to 2 s: the cut grows or
  the full-card beat is trimmed. Rejected: starting the scan at 7 of 8 (breaks beat 1's fresh
  card) and an "A week later" caption (words doing the picture's job). Built as beat 3b above:
  `skipWeek()` and `week()` in `stamps.html` rework the demo's last visit to land every stamp
  from the second on the week's beat (two a day from Wednesday, so Friday fills it), and the
  demo's clock stands still for a second on the full card, so the cut grew to 24 s rather than
  trimming the reward. `stamps_sfx.py` pops each stamp, a little higher each time. Not yet
  watched by the owner.

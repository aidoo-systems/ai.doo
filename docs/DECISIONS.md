# Decision Log — aidoo.biz

Keep superseded decisions. Link the replacement rather than rewriting history.

## D-001 — Adopted into the studio with a repo-specific gate runner

- **Status:** Accepted
- **Date:** 2026-09-30
- **Decision:** `scripts/gates.sh` written for this repo, honouring the gate contract (`studio/profiles/README.md`). The `docs` gate is copied verbatim from `python-service`.
- **Why:** No profile fits. `web-app` assumes Node/Vite/Vitest (this repo has no Node); `python-service` assumes `src/<pkg>` and `pyproject.toml` (this repo has `api/` and `requirements.txt`).
- **Alternatives:** Force `python-service` by adding a `pyproject.toml` (restructures a working deploy for the gate's sake); write a `static-site` profile now (rule of two: no second static site yet).
- **Consequences:** When the studio's `docs` gate changes, this copy must be synced by hand (`/adopt` sync step). Studio gap logged: `static-site` profile; `web-app` README wrongly lists this site as a user.
- **Revisit when:** A second static site joins the studio (e.g. bineeta, toy-site): build the `static-site` profile from this runner.

## D-002 — Studio docs live in `docs/`, excluded from MkDocs

- **Status:** Accepted
- **Date:** 2026-09-30
- **Decision:** `docs/PRODUCT_BRIEF.md`, `ARCHITECTURE.md`, `ROADMAP.md`, `CURRENT_SPRINT.md`, `DECISIONS.md` and `docs/design/` sit beside the customer docs and are listed in `mkdocs.yml` `exclude_docs`.
- **Why:** The studio's gates, `sb.py` and the watchdog all look for `docs/CURRENT_SPRINT.md` and `docs/ROADMAP.md`. Without the exclusion, MkDocs would publish internal planning to docs.aidoo.biz.
- **Alternatives:** Move the MkDocs source to `site-docs/` (touches deploy, links and the owner's in-flight docs edits); put studio docs elsewhere (breaks the studio's tooling).
- **Consequences:** **Any new internal file under `docs/` must be added to `exclude_docs`.** `sb.py publish` also mirrors the customer docs to the wiki under `Docs/`; they're public, so that's harmless.
- **Revisit when:** The exclusion is forgotten once, or the docs site moves repo.

## D-003 — Stay hand-authored static HTML; no framework or build step

- **Status:** Accepted
- **Date:** 2026-09-30
- **Decision:** Keep the site as hand-written HTML/CSS. Not listed as a product non-goal; held as a working rule.
- **Why:** 15 pages, rsync deploy, no Node toolchain or npm audit surface. The only real cost is nav/footer/head duplicated across pages, and P1.1's integrity gate catches the likely failure (a stale link in one copy). Owner asked for Claude's view; this was it, and the owner said go.
- **Alternatives:** A JS framework (Astro/Next): new toolchain for no user-visible gain. A small Python include step at deploy: the cheapest option if duplication starts to bite.
- **Consequences:** Shared chrome edits touch every page; the `site` gate is what keeps that safe.
- **Revisit when:** Duplicated chrome causes a shipped defect, or the site passes about 30 pages. Then a Python include step first, with a design doc.

## D-004 — Promise and non-goals

- **Status:** Accepted
- **Date:** 2026-09-30
- **Decision:** Promise: buyers understand ai.doo and can start a pilot conversation; operators get accurate docs; Labs and privacy pages are supporting duties. Non-goals: no light mode on the marketing site; the chatbot stays a guide (no lead capture, no support); no unproven claims.
- **Why:** Owner's answers in the adoption interview.
- **Alternatives:** "Buyers only" and "company front door (equal weight)" were offered and not chosen. A "stale copy sweep" outcome was offered and not chosen.
- **Consequences:** Operator docs are held to the same accuracy bar as sales copy.
- **Revisit when:** The owner changes the site's audience.

## D-005 — Phase 1 order: integrity → claims → commercial

- **Status:** Accepted
- **Date:** 2026-09-30
- **Decision:** P1.1 site integrity gate first, then P1.2 claims audit, then P1.3 commercial lite.
- **Why:** A machine gate first means the later copy-heavy edits can't silently break links. Recommended by Claude, chosen by the owner.
- **Alternatives:** Claims first (buyer accuracy soonest); commercial first (price band soonest).
- **Consequences:** P1.4 and P1.5 were found during adoption and are unordered; they can slot in between.
- **Revisit when:** A pilot conversation needs the price band before P1.2 is done.

## D-006 — Gates run beside deploy, not in front of it

- **Status:** Accepted (as found; not re-decided)
- **Date:** 2026-09-30
- **Decision:** `ci.yml` runs the gates on push and PR, but `deploy.yml` doesn't depend on it. A push to `main` deploys even if the gates fail.
- **Why:** Adoption doesn't change deploy behaviour without the owner deciding it; the owner edits `main` directly for quick copy changes.
- **Alternatives:** Make `deploy` `needs:` the gates job (safer; slows every hand edit by the gate time, about a minute).
- **Consequences:** **Run `bash scripts/gates.sh` before pushing to `main`.** Work through PRs where possible.
- **Revisit when:** A red gate reaches production.

## D-007 — Setup landed as its own PR from a worktree

- **Status:** Accepted
- **Date:** 2026-09-30
- **Decision:** Setup built in `C:/dev/worktrees/ai.doo-adopt` on `studio/adopt` off `origin/main`, landing as its own PR.
- **Why:** The owner had uncommitted edits to `.github/ROADMAP.md` and two docs pages on `main`, plus one unpushed commit.
- **Consequences:** Only one pre-existing file changed in content: `tests/test_chat.py`, reformatted by ruff so the `format` gate is green. The unpushed commit's `api/chat.py` also fails `ruff format`; it will go red on the first gate run after it merges.

## D-008 — Site rework next; claims and commercial fold into it

- **Status:** Accepted
- **Date:** 2026-10-01
- **Decision:** After P1.5 and P1.4, the next work is P2.1, a design doc for a full site rework (direction, structure, copy, visual, SEO/content). P1.2 (claims audit) and P1.3 (commercial lite) are delivered through that design rather than as separate edits to today's pages. Supersedes D-005's order for P1.2 and P1.3.
- **Why:** The owner wants the site to do more for marketing. A rework rewrites the copy, so auditing and extending the current copy first would mean doing it twice. P1.5 (shared chat rate limit) and P1.4 (unpinned docs build) come first because more traffic makes P1.5 worse, and P1.4 can break deploy mid-rework. Claude recommended; the owner agreed.
- **Alternatives:** D-005 as written (claims, then commercial, then rework): accurate copy sooner, but the work is redone in the rework.
- **Consequences:** Today's pages keep their current claims until the rework ships; the enterprise roadmap's stop-ship item on unsupported claims stays open that long. P2.1 may reopen D-003 and D-004.
- **Revisit when:** A pilot conversation needs accurate claims or a price band before the rework ships: then do P1.2/P1.3 on the current pages.

## D-009 — Chat limits: 10/min per visitor, 60/min site-wide, IPv6 by /64

- **Status:** Accepted
- **Date:** 2026-10-01
- **Decision:** The chat API trusts one `X-Forwarded-For` hop (Caddy's) and limits each visitor to 10 requests a minute, with a ceiling of 60 a minute across all visitors. Both are per gunicorn worker, in memory. An IPv6 visitor is keyed by its /64.
- **Why:** P1.5 made the limit per visitor. That removed the accidental cap on OpenAI spend the shared key gave, so a site-wide ceiling puts it back: a botnet or one IPv6 host rotating addresses gets 60/min per worker, no more. 60 is about six busy visitors at once, far above today's chat use.
- **Alternatives:** Per-visitor only (unbounded spend under rotation). A shared store such as Redis (multi-worker accuracy; a new service for a marketing chatbot). Caddy's own rate limiting (needs a plugin build).
- **Consequences:** Under a flood, real visitors are throttled with the attacker until the window clears. Limits multiply by the worker count.
- **Revisit when:** A 429 reaches a real visitor in the logs, or the rework (P2.1) makes chat central to the site.

## D-010 — No pivot yet: an eight-week, two-bet experiment decides it

- **Status:** Accepted; amended by D-011 (brand and homepage proceed now)
- **Date:** 2026-10-01
- **Decision:** ai.doo does not rebrand or redesign yet. Until 2026-11-26 it runs two bets (P2.0): **studio** (instrument the best 2 games plus Pomodorable, buy 500–1,000 installs each; pass at D1 ≥ 35% and D7 ≥ 10% on any title, kill if every title is under D1 25% or D7 5%) and **services, reshaped** to fixed-price promo and event web games for Isle of Man businesses and events (one unlisted offer page, 40–60 direct contacts; pass at one deposit of £300 or more, kill at none). Meanwhile: no new titles, no site redesign (P2.1 waits), and PIKA/VERA/Hub on security fixes only. If both bets fail, the site says honestly that ai.doo is a small studio, rather than being redesigned around a hope.
- **Why:** The A3 stress test (pivot brief) found the same thing three ways: building was never the bottleneck, distribution was. ~100 lifetime installs per game against roughly 150–400 a day needed for £300–£1k/month; local businesses buy outcomes that cheap tools already deliver, and Apple rejects thin business apps; one person can't run studio, client hosting and the suite at once. The owner's goal is side income within 12 months, with 0–1 selling hours a week normally and 2–3 for these eight weeks; studio leads, services are a side door.
- **Alternatives:** "Concept to store, we host it" for clients (rejected: store review risk, an open-ended maintenance tail, and it is a lead-dependent business like the one that failed). Keeping the suite in development at under 20% (owner's first answer; changed to a freeze on the panel's advice, because 20% of an undefined total can't be checked). The project manager's lighter bar of 20 contacts and 2 calls (rejected: conversations cost the prospect nothing, so they prove little).
- **Consequences:** D-004's promise (buyers start a pilot conversation) is suspended, not yet superseded. Suite repos take security fixes only until the review. The offer page is unlisted and built only once the owner approves its price and copy. About £300 of ad spend is the owner's to authorise.
- **Revisit when:** 2026-11-26, or earlier if a bet hits its pass bar. Further dates from the panel: stop new titles if no app passes £50/month by 2027-03-31; archive the suite if it has had no inbound interest by then.

## D-011 — Brand and homepage now (P2.1a); the full rework still waits for P2.0

- **Status:** Accepted
- **Date:** 2026-10-07
- **Decision:** Split P2.1. **P2.1a** starts now: the brand foundation (positioning line, voice, wordmark/logo, palette and type) and a homepage that leads with the studio, with Labs games first, the promo offer as a real way in, and the suite reduced to one honest line. **P2.1b** (the rest of P2.1: audience, pricing pages, SEO/content plan, D-003 at scale) still waits for the 2026-11-26 review. This amends D-010's "no site redesign" for P2.1a only.
- **Why:** The owner sees the site as the platform the brand derives from. Outreach now sends prospects to aidoo.biz, and a homepage selling self-hosted AI pilots from £3,000 contradicts the promo offer mid-experiment. "A small studio that makes games and apps" is true whichever bet wins, and D-010 already names it as the fallback, so the brand can be settled without guessing the result.
- **Alternatives:** The whole of P2.1 now (designs the audience-dependent parts before the data that decides them). Holding everything until 2026-11-26 (leaves the front door contradicting the offer during the experiment).
- **Consequences:** D-004's pilot-conversation promise stays suspended; the homepage stops leading with it. The owner's outreach (2–3 hours a week) keeps priority over P2.1a review time. Linking `/promo-games/` from the homepage changes the services bet from direct outreach only, so it is an owner decision inside P2.1a. Suite copy that remains is still held to "no unproven claims".
- **Revisit when:** P2.0's review on 2026-11-26; P2.1b builds on whatever P2.1a ships.

## D-012 — Homepage look: colour per game on the original dark chrome

- **Status:** Accepted (owner)
- **Date:** 2026-10-07
- **Decision:** The P2.1a homepage takes direction "C dark". Each game owns a colour: games with bright art are solid colour cards; games with dark art (Submarine Panic, Orbital Panic) get a dark card that glows in their colour (edge, title, hover). Heavy headline weight and big rounded cards, from C. The promo band is the page's one bright gradient (amber to orange). Kept from the original site: the sticky top bar, the faint dotted background and navy gradient, the outlined pill above the headline, blue gradient text on one phrase ("made with care."), the blue primary button with glow and hover lift, the outlined secondary button, and the dotted chip row, now carrying studio facts (Android, iOS, the web, Isle of Man) with game-coloured dots. No light mode: D-004's non-goal holds.
- **Why:** The owner rejected the first P2.1a build as too like the old site, picked C from three mocks (https://claude.ai/artifact/BsH33LcsQCU5gsJLGUVe9H), and the family preferred the original's dark, slick look. What read as "the old site" was the uniform grey work tiles, not the chrome, so the chrome comes back and the cards carry the change.
- **Alternatives:** A (light editorial), B (art-led full-bleed dark), C (colour per game on off-white); all mocked with the same copy and art.
- **Consequences:** Every new game needs a chosen colour (and a glow colour if its art is dark) as well as a feature graphic before it gets a card. Most chrome is already in `style.css`; the restyle mainly replaces the work tiles. If the blue glow mutes the cards, tone the glow down, not the cards.
- **Revisit when:** P2.1b reworks the other pages.

## D-013 — Labs is retired; game links land on homepage cards

- **Status:** Accepted
- **Date:** 2026-10-07 (owner)
- **Decision:** "ai.doo Labs" is no longer a name or a page. `/labs/` leaves the sitemap and redirects to `/#games`; every internal link to a game or app goes to its card on the homepage (`/#<card>`); `/promo-games/` takes the homepage's look (D-012). Answers `brand.md`'s open question "retire `/labs/` or make it the full catalogue". Built as P2.1c.
- **Why:** The owner doesn't want any link sending visitors to Labs. Since D-011 the homepage carries all nine titles, so `/labs/` was a second, older-looking catalogue to keep in step, and `/promo-games/`, where outreach sends prospects, still wore the Labs name.
- **Alternatives:** Keep `/labs/` as the full catalogue (two lists of the same nine titles). Delete it outright (breaks old links).
- **Consequences:** The `@aidoolabs` TikTok handle still says Labs (owner's call). If the catalogue outgrows the homepage, it comes back as `/games/` in the D-012 look, not as Labs.
- **Revisit when:** The homepage can't hold every title.

## D-014 — Custom apps for businesses are on offer, priced by email

- **Status:** Accepted
- **Date:** 2026-10-08 (owner)
- **Decision:** ai.doo builds apps for businesses as well as promo games. The homepage says so in its supporting line ("a game or app of its own") and meta descriptions, and the chatbot says so, with no fixed price: scoping and pricing start with an email to hello@aidoo.biz. No apps page and no starting price until the P2.0 review.
- **Why:** Asked "can you make an app instead?", the chatbot led with the promo-game pitch and only half-offered apps, improvising because nothing on the site said client apps were on offer. The owner would gladly build them.
- **Alternatives:** A starting price like the promo games' £750 (premature before the experiment reads out). Leave the site games-only (turns away work the owner wants).
- **Consequences:** Amends D-010's held commercial changes for this one line. P2.0 still measures the promo-game bet only; app enquiries that come in are noted in the brief's Results table but aren't one of its bars.
- **Revisit when:** The 2026-11-26 review, or P2.1b's pricing pages.

## D-015 — Studio bet runs on free traffic; the showcase game comes before outreach

- **Status:** Accepted
- **Date:** 2026-10-08 (owner)
- **Decision:** Amends D-010 in two ways. **(1)** The studio bet drops the ~£300 of Google App Campaigns. Reactor Panic, Submarine Panic and Pomodorable ship their analytics releases and are read on organic installs plus free promotion (TikTok @aidoolabs, Reddit, itch.io). The owner may run one small campaign (about £50) for one game only: **Submarine Panic**, chosen 2026-10-08 because it has had the most traffic. It runs after its analytics release is live, so the paid installs are measured. **(2)** Outreach waits for P2.0a, a playable browser showcase, because the offer page sells a no-download phone game and its only example is an Android app. P2.0a is kept to days; the leaderboard, claim screen and ai.doo discount follow in P2.0b alongside outreach.
- **Why:** The owner won't spend £300 on campaigns without a signal first. A prospect who is told "no app to download" and then shown a Play Store link sees the contradiction at once.
- **Alternatives:** Keep the £300 (rejected by the owner). Drop the studio bet entirely (no numbers on 26 November). Start outreach with Tea Tower (contradicts the offer).
- **Consequences:** Fewer studio installs, so the D1/D7 bars only count on roughly 100 or more players per title; below that the reading is a hint, not a pass or fail. Outreach starts about a week later, inside the same eight weeks. The ai.doo discount becomes D-016 when the owner sets it.
- **Revisit when:** The 2026-11-26 review, or as soon as one title's free numbers justify the one campaign.

## D-017 — The offer page is measured; the demo game is not

- **Status:** Accepted
- **Date:** 2026-10-11 (owner)
- **Decision:** `/promo-games/` loads the site's own Umami (cookieless, self-hosted, already on the homepage and in the privacy policy) and names its buttons as events: playing the demo, email, WhatsApp. A return from the game arrives as `?from=demo`, and outreach links carry `?for=cafe`, `?for=pub` or `?for=event`: the kind of venue, never a business's name. `/play/pint/` loads no analytics at all, and a test keeps it that way. WhatsApp (+44 7624 396325) joins email as a way to reply, and the page names Keith.
- **Why:** Without it the 26 November read can't tell an unopened email from a prospect who played and left. The game prints "Nothing is stored or sent", and a promo game's own promise is "not a data grab", so the measuring stops at the page that sells it. Island cafés and pubs answer WhatsApp more readily than a mail link, which often does nothing on a laptop with webmail.
- **Alternatives:** Analytics in the game too (breaks its printed promise). A per-prospect tag (identifies named businesses for no decision it would change). A contact form (D-004: no lead capture).
- **Consequences:** The owner's mobile number is public on the offer page. Play counts for a client's own game, promised in the page's Questions block, are a separate thing to build with the first sale and must count plays without identifying players.
- **Revisit when:** The 2026-11-26 review.

## D-018 — The studio pages get a flat, quiet frame; blue becomes the suite's colour

- **Status:** Accepted for stage 1 (owner, 2026-10-13); supersedes D-012's list of chrome to keep, for the homepage and `/promo-games/`
- **Date:** 2026-10-13
- **Decision:** The homepage and `/promo-games/` drop the original site's chrome: the navy gradient and blue glow, the dotted texture, the pill above the headline, the gradient phrase, the glowing button, the chip and dot rows, the label-with-a-rule, the scroll and hover motion, and the floating chat button. In their place: one flat warm near-black (`#141312`), solid surfaces, one plain button, underlined links, headings at 800 weight and no more than 68px, and the games as the only colour. The chat opens from "Ask the site a question" in the footer. This is all carried by `body.studio` in `style.css`, so PIKA and VERA, which don't have the class, keep the old chrome and their blue: blue is now their colour, as amber is Submarine Panic's. Stage 1 is subtraction only, with no new art or fonts. Stage 2 (a heading typeface, drawings from the games in the hero, gameplay images, PIKA and VERA brought into the frame) waits for the 2026-11-26 review as part of P2.1b.
- **Why:** The owner said the original chrome "is giving us very vibe-coded template feels". Two design reviews (an art director's critique and a benchmark of ten small-studio sites, including all six in `brand.md`) agreed and named the same tells; none of the ten sites uses any of them. The frame was built to sell enterprise AI and the games were slotted into it, so the loudest colour on a page whose rule is "every colour belongs to a game" was a blue that belonged to none. D-012 judged that what read as the old site was the grey tiles, not the chrome; fixing the tiles exposed the chrome.
- **Alternatives:** A light "paper" frame (direction C of 2026-10-07; the art director thinks it the stronger brand call, but it reverses D-004's non-goal and the family's preference, and splits PIKA and VERA into a visibly separate site). Leaving it until the review (the site is what outreach prospects see now). Doing stage 2 now (six to eight days that compete with outreach hours).
- **Consequences:** `brand.md`'s Look section is rewritten. D-012's colour-per-game rule stands; dark-art games change from a glowing edge to a solid deep tone of their colour. SPICE's card text goes dark, because white on its orange was 3.4:1. `og-image.jpg` still shows the old look until stage 2. Chat use may fall without the floating button: compare Umami before and after. The head-with-a-brain mark was flagged as AI-company imagery on a games studio; left for the review.
- **Revisit when:** The owner has lived with stage 1 for a week, and at the 2026-11-26 review. Judge it on a phone with two questions, not on which looks slickest: "What does this company make?" after five seconds, and "Does this look made by a person?"

## D-019 — The quiet frame carries play: a Play button, the page's tint, a ball in the wordmark, a heading typeface

- **Status:** Accepted (owner, 2026-10-13); builds on D-018
- **Date:** 2026-10-13
- **Decision:** Four additions to the studio pages, all from `studio.js` and `body.studio`. **(1)** A floating Play button, in the colour of the game it names, that opens something playable in a browser: the pour game, Pipes 98, or the itch.io builds of Submarine, Orbital and Reactor Panic. It offers the game in view when that one is playable. The chat is the small "?" beside it, and still opens from the footer. On `/promo-games/` it offers only the demo, and only once the page's own demo button has scrolled away. **(2)** The page's background takes a wash of the colour of the game in view (under the pointer with a mouse; across the middle of the screen on a phone), and the phone's browser bar follows. **(3)** The dot in the header's wordmark is a ball: click it and it bounces around the window with a blip, changing to a game's colour at each bounce, then goes home. **(4)** Headings are set in Bricolage Grotesque (SIL OFL 1.1), self-hosted as one 41 KB file with its licence beside it. Inter stays for everything else.
- **Why:** The owner liked the move away from the template but said the calm frame was not exciting enough: "We're a fun studio, and I need us to show this on our site." The earlier excitement was borrowed effects, and more effects would be another template. For a games studio the fun has to come from play and from the games' own colours, which no template has. The floating chat button was objected to as a stock support bubble advertising a chatbot; a floating button that starts a game says what the studio is.
- **Alternatives:** Bring back the blue chat bubble (the template tell). Cards that move, drawn in code from each game (the strongest idea, two to three days; held as stage 2). A playable toy in the hero (same). Motion and glow for their own sake (rejected: that is what was just removed).
- **Consequences:** Play links are marked in the page with `data-play`; a game that isn't playable in a browser must not be marked. The itch.io builds were taken from the cards' existing links and not played from this machine. `studio.js` stores and fetches nothing, and a test holds that. Reduced-motion visitors get no bouncing ball and no colour fade. Amends D-018's "no motion": these three move because someone made them move.
- **Revisit when:** The owner has used it on a phone for a week, and at the 2026-11-26 review. Check the `play-fab` event in Umami: if nobody presses it, it goes.

## D-020 — The mark is the ball; the head-and-brain logo is retired

- **Status:** Accepted on trial (owner, 2026-10-13: "Let's give the ball a try"); reverses `brand.md`'s "keep the head-and-brain mark"
- **Date:** 2026-10-13
- **Decision:** ai.doo's mark is the ball from its wordmark: an amber ball (`#f5b544`) with a shaded side (`#e09a2e`) and a glint (`#ffe9b8`), three flat shapes in `favicon.svg`. The logo is the wordmark "ai", the ball, "doo", set in Bricolage Grotesque 700, with the ball sitting on the baseline where the name's full stop would be; the header and footer show the wordmark alone, with no separate symbol beside it. At rest the ball is always amber; it takes the games' colours only while it bounces. For squares and circles (avatars, the phone home-screen icon, the image search engines are pointed at) the ball is shown at the top of a hop over its shadow on the studio's near-black. On PIKA and VERA pages the head is removed too and their wordmark keeps its blue dot.
- **Why:** The owner asked whether the blue brain should be updated to match the new look. An identity review found recolouring fixed one clash of four: the head was the only gradient left on a flat frame; it put the suite's blue in the top corner of every games page; it answered "what does this company make?" with "AI"; and it was a realistic silhouette beside a ball that hops and asks to be flicked. As a drawing it was an auto-trace nobody could edit, it lost its profile at 16px, and on a light background it all but vanished. The dot was already the liveliest part of the identity and the owner loved it, so a second symbol only competed with it.
- **Alternatives:** A flat redraw of the head (drawn for comparison: cleaner, readable small, still says "AI company" in the suite's colour). Recolour only. The two o's of "doo" as eyes watching the ball (the most character; muddy at 16px and the likeliest to resemble another mark; kept as a possible bit of play on the site, not as the logo). A joystick (generic, and leaves out the apps).
- **Consequences:** A plain amber circle is not distinctive on its own: it is owned through the wordmark and its behaviour, which is acceptable at this size and worth revisiting if the studio grows. Recognition lost is close to nil (about a hundred installs a game, a handful of followers). `og-image.jpg` was redrawn with the wordmark the same day. Still not carrying the mark: the docs site (MkDocs default icon, never had the head), and every avatar the owner controls by hand (GitHub, LinkedIn, TikTok, store developer pages); `images/brand/` holds the files for those. The name will still read as "AI" to some: the answer is to stop illustrating it and to pair the wordmark with "Small games and apps" wherever it first appears. The PNGs were drawn by a script to match the SVG, so a change to the mark means redrawing both.
- **Revisit when:** The owner has lived with it for a week; and at the 2026-11-26 review, with the share card.

## D-021 — The ball gets a paddle: a six-hit rally, with no game over

- **Status:** Accepted on trial (owner, 2026-10-13: "Yeah, let's build it"); builds on D-019
- **Date:** 2026-10-13
- **Decision:** Flicking the wordmark's dot now brings up a paddle at the bottom of the screen. Until the paddle first touches the ball, the bottom of the screen is a floor and the ball behaves as it did under D-019. From the first hit the paddle is the floor: each hit is counted on the paddle ("3 / 6"), the sixth sends the ball home and the Play button reads "Play a real one"; a miss lets the ball fall out of the bottom and drop back into the wordmark from the top. A mouse or a finger steers from anywhere, the arrow keys from a keyboard. So that the page doesn't scroll under a thumb, the bottom half of the screen takes the finger while the ball is out, and the whole screen once the paddle has hit it; on a phone the paddle says "drag to keep it up" until then. The Play button and the "?" step aside while the ball is out.
- **Why:** The owner asked whether the bounce could be a small game. A studio whose logo turns into a few seconds of play says what it makes better than a sentence does, and D-019 had already held "a playable toy in the hero" as the stronger idea. Six hits and no fail state keep it a toy: it ends by itself and points at the real games.
- **Alternatives:** The paddle as the floor from the start (built first: a visitor who only flicks the dot saw the ball for one second, and a phone thumb had under a second to get from the logo to the bottom of the screen). A score or a best (needs storage, which `studio.js` promises not to use). A finger steering only from a 150px strip under the paddle, so the rest of the page kept scrolling (built second: the owner's first go on a phone was "do I not get to move the paddle?", because nothing showed where to touch).
- **Consequences:** `studio.js` still stores and fetches nothing, and no analytics event was added, so whether anyone plays is not measured. The bottom half of the screen takes no taps or clicks while the ball is out, and none of it does during a rally (about ten seconds at most; a miss ends it in one): the court is there on every device, because a touchscreen laptop has both a mouse and a finger. Someone who only flicks the dot can still scroll with the top half. On a phone the paddle rides 92px above the bottom so a thumb doesn't cover it. Reduced-motion visitors get no ball, so no paddle. It landed inside D-018 to D-020's week of living with the look, which muddies that read a little.
- **Revisit when:** The owner has played it on a phone; and at the 2026-11-26 review with the rest of the play.

## D-022 — Keeping a promo game live costs £25 a month

- **Status:** Accepted (owner, 2026-10-13: "Yes, 25 sounds good")
- **Date:** 2026-10-13
- **Decision:** After the three months in the fixed price, a promo game switches off or stays live for £25 a month. The offer page and the chatbot say the number.
- **Why:** "A monthly price we agree first" left a prospect with an open cost and one more thing to negotiate. Claude suggested £25; the owner agreed.
- **Alternatives:** Leaving it to be agreed per client (the wording until now).
- **Consequences:** It is a published price, so it holds for anyone who has seen it. It covers keeping the game live as it is; anything more is priced in writing first, as the page's Questions say.
- **Revisit when:** The first client reaches month three, or at the 2026-11-26 review.

## D-023 — An About page is allowed before the review, as an exception to the P2.1b hold

- **Status:** Accepted (owner, 2026-10-19: captured with this decision; parked until the photo is in)
- **Date:** 2026-10-19
- **Decision:** One new page, `/about/` (P2.1g), may be built before the 2026-11-26 review. It is one page in the studio frame, linked from the footer and from `/promo-games/`, with no nav item and no header change. Everything else in the site rework stays held for P2.1b (D-010, D-011).
- **Why:** It serves the outreach bet, as `/promo-games/` did: outreach emails are signed "Keith", and a small-island café owner buys from someone they can picture, but there is no Keith to find on the site. A full page has room for a photo, why, and the games shipped, where a block on the offer page would crowd the price. Umami shows whether prospects open it, which is a signal for the review.
- **Alternatives:** A short "Who's behind this" block on `/promo-games/` (Claude's first suggestion: smaller, but competes with the price); waiting for P2.1b (leaves the emails without a face for the whole experiment).
- **Consequences:** The page is plainly one person working as "we": no implied team, no claims or numbers we can't back. It can't be built until the owner supplies a photo and a few sentences in the owner's own words.
- **Revisit when:** P2.1b, which folds the page into the reworked site.

## D-024 — The demo pub's prize is a drink, soft drinks included, labelled an example

- **Status:** Superseded by D-025 (2026-10-20). Accepted (owner, 2026-10-20: "a drink on us (pub skin, soft drinks included, labelled an example)")
- **Date:** 2026-10-20
- **Decision:** The made-up pub in the pour demo offers "a drink on us" for the week's top score, soft drinks included, called an example prize. It replaces crisps. This supersedes, for the demo only, P2.0b's "not alcohol" framing and the 2026-10-18 email rule that no prize is a drink.
- **Why:** A pub would offer a drink, so it's the prize that makes the demo look like their game; crisps read as a stand-in. Saying soft drinks count keeps it from being an alcohol promotion, and the example label keeps it from reading as an offer anyone can claim.
- **Alternatives:** Keep crisps until the Isle of Man rules are checked (the rule until now); a named soft drink only.
- **Consequences:** No prize may be a pint, beer or lager alone (a test holds it). A real pub's drinks prize still waits on the owner checking the Isle of Man rules on alcohol promotions; the outreach emails keep their rule until then. The café's prize doesn't change.
- **Revisit when:** The first pub client sets a prize, or the Isle of Man rules are checked.

## D-025 — The demo pub offers a pint, said plainly; the prize's rules are the business's

- **Status:** Accepted (owner, 2026-10-20: "A pint on us sounds more grabby"; "I'd shy away from 'example' wording. Let's make it deliberate and fun to read")
- **Date:** 2026-10-20
- **Decision:** The made-up pub's prize is "a pint on us", with no "soft drinks included" and no "example" label on the prize or the winner's screen. The demo stays honest about what it is through the credit line ("The Wobbly Gull is a made-up pub") and by saying the prize is the business's to set. The offer page says the business chooses the prize, runs it and checks it's allowed where they are. Supersedes D-024.
- **Why:** The demo sells by looking like the real thing a pub would run. Hedged copy read as a demo apologising for itself. The venue is made up and nothing is won, so it isn't a promotion; a real promotion, and its rules, are the business's.
- **Alternatives:** D-024's "a drink on us, soft drinks included", labelled an example.
- **Consequences:** The outreach emails' rule (no drink as a real prize until the Isle of Man rules are checked) relaxes to: the business sets and checks its own prize; we don't advise on promotion law (the chatbot already says so). If a pub asks us what's allowed, we say they should check.
- **Revisit when:** A prospect or the regulator raises it, or a pub client sets a drinks prize.

## D-026 — The offer page speaks as "we", and says we build it and look after it

- **Status:** Accepted (owner, 2026-10-20: "Let's go with we")
- **Date:** 2026-10-20
- **Decision:** `/promo-games/` keeps "we" throughout. Its hero line says "We build it and look after it", and the price card and the chatbot say the game is "hosted and looked after for three months". Outreach emails signed by Keith keep "I build it and look after it".
- **Why:** A café owner's first worry is who keeps the game running. The page already spoke as "we", and mixing voices on one page reads as careless.
- **Alternatives:** Switching the page to "I", to match the About page and the emails.
- **Consequences:** "Live in about two weeks" left the hero line; it stays in "How it goes" and the chatbot (#63).
- **Revisit when:** The About page or a client says the studio reads as bigger than it is.

## D-027 — A prospect hears from us once the demo pours their drink

- **Status:** Accepted (owner, 2026-10-20: "I don't want to reach out to the new prospects until I have a game that speaks their language"; "I like A ... It feels more like milk, for a dairy company"; asked whether a carton should pour it)
- **Date:** 2026-10-20
- **Decision:** A prospect whose drink isn't a pint or a latte isn't contacted until the demo has a skin that pours it. The Isle of Man Creamery waits on a milk skin (P2.0s); Wine Down and Wine Cellar wait on a wine skin (P2.0t, parked). The milk skin is mock A, plain milk, carried forward with a designer agent's review: a milk carton pours it (a new `carton` pourer, the carton's face a label for the dairy's logo), each glug a surge you learn to release between, no bubbles, a straight tumbler, a lighter morning room, and a prize such as "a week's milk on us". At the pitch it wears the Creamery's own colours.
- **Why:** A café's latte link won't persuade a dairy; the demo sells by looking like the thing the business would run. A carton reads as milk, where the steel jug reads as a café. Plain milk has no head, so the glug keeps it a skill.
- **Alternatives:** Emailing with today's links and building on a reply (Claude's first suggestion); a strawberry milkshake (mock B, the strongest skill, but less like a dairy); chocolate milk (mock C); a glass milk bottle (little label room, a steep tip).
- **Consequences:** Outreach to these three waits on a build; the five drafted emails don't. The bottle, an emptying carton, a moving line and a cereal-bowl round wait for a dairy's yes.
- **Revisit when:** The 2026-11-26 review, or a dairy or wine bar gets in touch first.

## D-028 — Outreach emails pitch the drink their link pours, and name no family

- **Status:** Accepted (owner, 2026-10-20: "I'd like for them to not mention the wife and son's name directly", "walk them through why this would be a good fit", "The cafe's should have the latte, not a water bottle suggestion. Bars should have the pints"; the About page stays as it is)
- **Date:** 2026-10-20
- **Decision:** Each outreach email pitches the game its demo link plays: a café the latte, a pub the pint, the Creamery the glass of milk. A custom idea (a bike café's bidon) waits for the conversation. The emails say "a small family studio" and name no family members; the About page, linked in the signature, keeps their names. Each email walks through why the game suits that business (the moment it fills, what they get, the effort on their side) with no claimed results, and says they play it before launch and owe nothing beyond the £300 deposit.
- **Why:** The demo sells by being what they'd run (D-027); asking them to picture something they can't play weakens it. Family names belong on the page someone chooses to open, not in a cold email.
- **Alternatives:** A custom idea per venue in the email (the first rewrite's "fill the bidon"); keeping the family names in the emails.
- **Consequences:** The panto and Hospice, which aren't cafés or bars, open the café link to show how the game plays and pitch their own idea in words. One exception went out before this was written down: the Noa Bakehouse email (sent 2026-10-20) says "pour the perfect flat white" while its link pours a latte. Its follow-up says latte.
- **Revisit when:** A prospect replies asking for something the demo doesn't show, or the 2026-11-26 review.

## D-029 — Ice cream shops join phase one, with a whippy whose serve rotates

- **Status:** Accepted (owner, 2026-10-21: the owner's wife's idea, "using the pour game but as a whippy ice cream server"; "I'd like to get that one done quick as we can add that to our phase one outreach, then wine"; of the three mocks, "I like them all ... they should rotate between each as sometimes it's a flake, sometimes it's in a cup")
- **Date:** 2026-10-21
- **Decision:** Ice cream shops join phase one outreach once the demo has a whippy skin (P2.0u), built before wine (P2.0t). One made-up kiosk, and each round serves something different: a 99 in a cone with a flake, a cup with sauce, a strawberry twist with sprinkles. A round can name its own serve (vessel, colours, topping) over the skin's; a skin whose rounds don't plays exactly as now. The pub and café take the same rotation afterwards (P2.0v: lager, ale, cider; flat white, latte, cappuccino).
- **Why:** Hold-and-release is how a soft-serve lever works, queues are the waiting moment the offer sells, and "a 99 on us" is a cheap, family-friendly prize. Rotating serves plays like a real queue and shows a shop its menu; head and foam depth make each drink a different skill.
- **Alternatives:** One serve per skin (Claude's first suggestion, mock A); a skin per serve.
- **Consequences:** The skin format grows a per-round serve, tested so the pub, café and dairy draw as before. Ice cream emails pitch the spring season: most island shops are quiet or closed until Easter, so a deposit before the 2026-11-26 read is unlikely. The next build is P2.0u, ahead of P2.1e.
- **Revisit when:** The 2026-11-26 review, or an ice cream shop replies.

## D-030 — The whippy is built in coils, not filled like a glass

- **Status:** Accepted (owner, 2026-10-21, picking look B, "one spiral", from three mock looks: each turn tilts into the next so it reads as one rope going round). Proposed first (owner, 2026-10-21: "the filling up of the shape like a glass doesn't feel right. I think we need a better mechanic here for a swirl effect"; a game designer agent's recommendation below; the owner picks from mock stills before it is built)
- **Date:** 2026-10-21
- **Decision:** P2.0u's first build (PR #72) reused the glass: the finished swirl's outline drawn faintly from the start and filled from the bottom, with fixed stripes and a dome. Replace it with a coil stack: the rope lays coils where it lands, each a little narrower than the one below; the grooves turn with the cone (faster in a surge); the stack climbs to the dashed line; on release a small curl goes on top, its tip exactly at the scored height; an over-pour narrows to a point, then leans and topples. Scoring stays height against the line (`scorePour` unchanged).
- **Why:** The scored thing (height) is the thing you watch grow, where the rope lands; the outline-and-fill read as a mould being revealed, with no cause and effect between the rope and the rise.
- **Alternatives:** Counting turns of a rotating cone (rejected: periodic, unreadable on a phone, asks the player to count); scoring the final curl's height alone (rejected: every target ends near the top, losing the rounds' variety; kept as the finish).
- **Consequences:** A generic `coil` top and `coils` count (overridable per serve) and an outline of `none`; the skin's `glass` becomes a smooth envelope with a flat top at least 20 wide; cup rounds get their own `serve.glass` starting at the cup's rim (about two coils were hidden in the cup); `drawSwirl` becomes `drawCoils`, which depends only on the level, shape, serve and whether it's topped, so the sliding-away serve doesn't keep spinning; the stream gets a landing point. About 200 lines and tests; the pub, café and dairy draw as before.
- **As built:** the turn being laid rises as it goes round, so the top of the stack is the level while pouring too; each tilted turn hangs from the top of its slot so nothing rises above the scored height (Codex, round 1). The cup moved down under the stack (its rim at the glass's bottom) in place of a per-round `serve.glass`. The grooves don't turn: the serve stays still as it slides away.
- **2026-10-21, owner on the first coil build:** "getting there", but the stack doesn't read as one piece, the tip isn't pretty, and the toppings appear from nowhere. Kept: coils, look B and height scoring. To mock next: one light across the stack, a tip that grows from the rope's end, more taper, and the curl and toppings arriving over about 600ms after release (sprint, next action).
- **2026-10-22, owner picked look (b) from the mocks**, plus new right-hand edges: one light over the whole stack (no drop shadow per turn), the tip grown from the top turn's right-hand end, taper `lerp(1, 0.55, i/n)`, and the finish arriving in stages (the tip forms over 180ms starting 65% grown, its top always the scored height; then the flake slides in along its length, foot hidden by the tip, 220ms; the sauce drops, spreads and runs down the turns, 400ms; the sprinkles fall, staggered, 350ms). No cap on a turn's right end (it read as pipe ends): the rope rolls away round the back into shadow, with a faint light along its rim, and the tip's foot is shaded the same. Not taken: (a) all at once, (c) a fatter tip pulled up into a peak.
- **2026-10-22, look (b) built** as mocked, the switches gone. The stages run from the live serve's own clock; the serve sliding away, and a reduced-motion screen, show the finish settled. Served exactly on a whole turn (0.6 of five), the tip forms in place of the last turn, so it still gets its finish (Codex, round 1, P2). The topple throws the same tip.
- **2026-10-22, owner picked line look (c)** after the usability review against the pub: with nothing round the swirl, the line was as wide as the hidden taper (a stub on the tall serves, covered by the rope) and floated above an empty cone. The whippy's line gets a fixed width drawn over the rope, and a faint silhouette of the finished swirl stands from the cone or cup up to the line, where the pub has its glass. Not taken: (a) the wider line alone, (b) a dashed outline.
- **2026-10-22, line look (c) built** as mocked: the soft serve's line is one width (0.9 of the serve's), drawn over the rope with its arrows, and glows on a hit as the pub's does; a silhouette of the finished serve, ink at 9%, stands from the vessel up to the line under the coils while a round is live. The pub, café and dairy draw exactly as before.
- **2026-10-22, owner (his wife's eye): a seam under the turn being laid.** Settled turns are drawn 12% taller than their slot and overlap the one below; the turn being laid is drawn exactly as tall as the pour so far (`drawCoils`), so it sits on the stack as a thin full-width disc with a seam until it settles. Owner picked **(a)**: the turn being laid reaches down into the one below as the settled turns do, its top still the scored height. Not taken for now: (b) the turn growing round from where the rope lands; revisit only if (a) still looks pasted on.
- **2026-10-22, fix (a) built:** the turn being laid is drawn `rest + 0.12` of a turn tall (a settled turn's overlap), its top still the scored height; at a whole turn it is a settled turn exactly. Pinned by a test that it reaches into the turn below by at least 12% of a slot.
- **2026-10-23, owner picked logo B and sauce 3** from mocks (`.loop/whippy-logo-sauce-options.png`; owner: the logo could "look a little better", the sauce "looks like an MS paint job"). Logo B: a round badge, the puffin's head (eye, two beak stripes) cut out of a ringed disc, drawn with an `evenodd` fill rule named in the skin's emblem (`emblem.rule`), so the pub, café and dairy draw as before. Sauce 3: a dripping cap: the top coated, thinning to nothing at both ends, with a scalloped edge of drips, shaded across, a broad shine and a bead on the long drips; the drop falls first as now. Not taken: logo A (head with a smile), C (head with a cone, busy on the machine's badge); sauce 1 (glossy ribbon), 2 (bottle zigzag).
- **2026-10-23, the finish ends where the turn being laid ended** (owner saw the base shift down at release). The tip's lowest point is the bottom of the turn it replaces; its top is still the scored height. With room, it stretches up; on a thin last turn, it shrinks, less across than up. Nothing poured below it changes. Not taken: squashing it to fit, or letting it replace the turn under a thin one. Built with logo B and sauce 3 on #72.
- **2026-10-23, owner: sauce 3 is out** once built ("isn't sitting right"); sauce 1 or 2 to be mocked on the built tip for the owner to pick. Logo B stays.
- **2026-10-23, owner picked sauce 1** ("Go with sauce 1, the glossy ribbon with bulb drips") from sauces 1 and 2 mocked on the built tip beside sauce 3 (`.loop/sauce-on-built-tip.jpg`). A glossy ribbon over the top, thick in the middle and shaded top to bottom, a broken gloss along it, and three drips that end in round bulbs. Held to the same rule as before: nothing above the scored height, nothing past the bottom turn, drips included.
- **2026-10-23, P2.0x: the drizzle's motion, owner picked mock C3 over A, B, C and C2** (strips in `.loop/drizzle-mocks/`). Sauce 1's look stayed, its movement changed because the crimson version "reads a bit like blood" in motion: it is strawberry pink (`#ec5b83`) with a lighter edge and softer shading, and it arrives slowly and thickly. A tapered thread (wide, rounded leading end, thin tail, no straight edges) falls onto the tip, pools into a round blob that swells as it is fed, necks, breaks and is absorbed; the blob then levels off and spreads out into the ribbon, always opaque (the owner: no fade, no translucent halo), which settles into the grooves; three short, fat drips gather, creep and stop, each a different length and let go at a different moment; one glint travels along it and is over by 700 ms after contact, before the next glass slides in at about 770 ms. Only the falling thread is ever above the scored height; everything after landing keeps the rule above. Not taken: A (lands and runs, splash beads), B (A plus eased drips), C (crimson, fast drop, long thin drips), C2 (a stream that read as a peg through a flat bar).
- **2026-10-23, owner played C3 on a phone from a local server:** "the drops feel a bit large ... less like a drizzle", and the ribbon "sort of squares off" at times. Made finer (thread, blob, ribbon and drips all smaller) and the ribbon one smooth curve with round ends, no step where it dips into the next turn (v37, tests for both). Open: at about +400ms the spreading blob still reads as a flat disc on the ribbon; the owner decides on the phone whether it needs smoothing.
- **Revisit when:** The owner plays the build on a phone.
- **2026-10-26, owner picked sprinkles spread A** from three mocks (tip and two turns, about 40% of the swirl; over B, three turns, and C, one turn): strands rest on the turns' faces, slanting with them, shaken from one point after the sparkle and fading in. A serve with a topping holds 350 ms longer than a plain pour, so its finish is seen (the game designer's review).

## D-031 — The studio is @studioaidoo on social, posted through Buffer

- **Status:** Accepted (owner, 2026-10-26)
- **Date:** 2026-10-26
- **Decision:** The studio's accounts are Instagram and TikTok `@studioaidoo` (TikTok renamed from `@aidoolabs`), a new Facebook Page, and the LinkedIn company page `ai-doo`. Posts go out through Buffer's free plan, whose three channels are Facebook, Instagram and TikTok; LinkedIn is posted by hand. Every profile carries the ball avatar and the site's line, "Small games and apps, made with care", and LinkedIn alone keeps the PIKA/VERA line, as the homepage does. Every footer links Facebook, Instagram, TikTok, LinkedIn and GitHub as plain text, not icons, in keeping with D-018 (#83, held by `tests/test_social_links.py`).
- **Why:** One composer for three channels for free, and one handle people can find everywhere. Facebook and Instagram are where the venues in the outreach look; LinkedIn is where business buyers do.
- **Alternatives:** LinkedIn as the third Buffer channel (not yet: the venues aren't there; revisit with a paid plan); icons in the footer (rejected: five brand marks in the quiet frame, and each platform's logo rules).
- **Consequences:** Facebook joined the footer on 2026-10-28, at its numeric address (`profile.php?id=61595609953908`) until the Page has a username. Facebook rejected the lowercase name, so the Page reads "Ai.doo"; the wordmark on its avatar and cover (#80) carries the brand. Claude can draft and schedule in Buffer but publishes nothing without the owner's yes on the text, channels and time.

## D-032 — No cookie banner; fonts stay self-hosted

- **Status:** Accepted (owner, 2026-10-26)
- **Date:** 2026-10-26
- **Decision:** aidoo.biz shows no cookie or consent banner, because it sets nothing that needs consent: no cookies, Umami self-hosted and cookieless, and the chat's `sessionStorage` is strictly necessary for a feature the visitor uses. No page loads a font or script from a third party; the last four that loaded Google Fonts (the PIKA changelog, three privacy pages) moved to `/fonts/` (#85, held by `tests/test_self_hosted_fonts.py`).
- **Why:** A banner is friction with no legal gain, and its absence says we don't track. Loading Google Fonts sends each visitor's IP to Google, which a German court fined a site for in 2022.
- **Alternatives:** A banner anyway, "to be safe" (rejected: it would claim tracking we don't do).
- **Consequences:** Anything new that sets a cookie, adds third-party analytics or embeds a third party (a video, a map, a social widget) reopens this, and needs a banner or a self-hosted alternative. Not checked: whether the Isle of Man has its own cookie rule; the site meets the UK and EU one.

## D-033 — Each drink pours into its own glass, and every glass is drawn soft

- **Date:** 2026-10-27 (owner)
- **Decision:** In the pour showcase a round's drink names its own glass (skin data, `serve.glass`): the pub's lager in a nonic, ale in a tulip, cider in a balloon; the café's flat white in a Gibraltar, latte in a tall glass, cappuccino in a stemless bowl. Every outline is drawn soft in `game.js` (corners rounded as far as each side allows, crisp heels and rim, light along the wall, a lit rim, a domed base), for every skin.
- **Why:** The owner wanted a glass to match each drink, then found the first mocks "very geometric"; a designer review traced that to the drawing (straight segments, a fixed small corner), not the shapes.
- **Alternatives:** Stems, handles and saucers (rejected for now: anything below the glass shrinks the whole venue's scene, and a vessel is one opaque colour); more points per outline without the drawing change (still faceted).
- **Consequences:** A new glass is a point list in a skin; gentle turns between points read as curves. The pour line's arrows still measure the straight outline, 1 to 2px off a curve.

## D-034 — The café's coffees get a saucer, steam and a handle

- **Date:** 2026-10-27 (owner)
- **Decision:** In the pour showcase the café's coffees stand on a cream saucer and steam once poured; the cappuccino's glass has a glass handle and cocoa on its foam (P2.1h). Handles and saucers are skin data, drawn generically.
- **Why:** The owner wanted the café to look more like a café. Mocks from the real game of four looks (a handle; a saucer; steam and cocoa; all three) showed the handle takes no room and, drawn like the glass, doesn't read as stuck on, and the saucer costs about 7% of the scene; the owner chose all three.
- **Alternatives:** A china cup with a handle (rejected: it hides the pour, and seeing the fill rise is the game); latte art (rejected: the glass is seen side on, so a heart on the foam can't show; cocoa reads instead); the glass alone (as D-033).
- **Consequences:** Supersedes D-033's "rejected for now" on handles and saucers, for the café. A saucer is a vessel wider than the glass, so the skin format must let a vessel reach past the glass's sides. Built in P2.1h: a vessel's x runs from -40 to 140, a `handle` is an open line of 3 to 24 points, `steam` is a boolean, and `dust` is a finish of its own (not the sprinkles' strands) so its grains can be fine and settle in half a second. The scene is sized so the widest vessel or handle fits the canvas (a no-op for today's skins).

## D-035 — The living tiles (#75) don't go in as built

- **Date:** 2026-10-27 (owner)
- **Decision:** P2.1e's drawn-in-code cards (#75: a sonar sweep, fanned cards, a probe in orbit) are not merged. The owner tried them on a phone: "not a fan"; they look nothing like the games. P2.1e is on hold.
- **Why:** A card that moves but doesn't look like its game says less than the game's own picture.
- **Alternatives:** Redrawing them from each game's own art, or dropping P2.1e; the owner's call, and #75 stays open until then.
- **Consequences:** The homepage keeps its store graphics. The cafe work (P2.1h) went first.

## D-036 — The demo's board is live, with names the game gives

- **Status:** Accepted (owner, 2026-10-27); amends D-017 for the demo game
- **Date:** 2026-10-27
- **Decision:** The demo (`/play/pour/`) has a real weekly board (P2.0c). Each visit is given a random name from a fixed word list; a finished game sends the skin, that name and the score to the site's own API, which stores those and the week, nothing else, and empties each Monday. The game's line "Nothing is stored or sent" becomes "Your score and a name the game picks go on this week's board. Nothing else is stored." D-017's other half stands: the game loads no analytics, and the board is not used to count or identify players.
- **Why:** The owner: "our demo of the thing that we are trying to sell should have a leaderboard". The demo has no prize and no real money, so P2.0b's claim codes and discount aren't needed for it. Given names remove the riskiest part of a public board (what people type) without a filter.
- **Alternatives:** Typed nicknames with a profanity filter (P2.0b, for clients). Waiting for the first paid game (the demo keeps showing a fake board to every prospect until then). Keeping the names in the phone's storage so a player keeps theirs (more to explain on the page for little gain in a demo).
- **Consequences:** A public write endpoint on the VPS. The database lives in the service user's `~/.local/share/aidoo-api/` (or `AIDOO_BOARD_DB`), outside the deploy's rsync. The privacy policy gets section 4b. The chatbot no longer calls the board samples.
- **Revisit when:** P2.0b is built for a client, which may reuse this API with typed names.
- **2026-10-27 (owner):** The pub keeps "Top score this week wins a pint on us" over the live board: the page says it is a made-up pub. A phone keeps its given name in the browser's own storage (the name only; no device ID or fingerprint, and the server can't link weeks), and the board keeps each name's best score for the week, so one player can't fill it.
- **2026-10-28:** On the VPS the database is `/var/lib/aidoo-api/board.db` (`AIDOO_BOARD_DB` in `/etc/aidoo-api.env`), not the default under the service user's home: that home is `/var/www`, which the service can't write.

## D-037 — The stamp card is £15 a month after a free two-week pilot

- **Status:** Accepted (owner, 2026-10-28, in his reply to Roots by the Sea); the two-week pilot superseded by D-047 (2026-12-05)
- **Date:** 2026-10-28
- **Decision:** After the free two-week pilot, the stamp card is £15 a month per shop, with no setup fee and no contract: a shop can stop any time, and its paper cards keep working either way. The first shops keep that price. No start date is promised until the build is finished.
- **Why:** The first reply of the experiment (Roots, by Facebook) asked about the stamp card, and "what happens after the pilot?" needed an answer. A small monthly price with no tie-in is an easy yes for a café.
- **Alternatives:** Free until the Gelatory pilot (the `/stamps/` page's position since 2026-10-22); a setup fee.
- **Consequences:** A stamp card yes can't meet D-010's services bar (one deposit of £300 or more), so the 2026-11-26 read counts "a shop agreed to pay for stamps" as its own signal and doesn't blur it with the promo-game bet. The `/stamps/` page still says only "a free pilot"; any price on it is the owner's call (named there 2026-11-02: D-040's update). Promises nothing beyond what's built: the start date waits on the build.
- **Revisit when:** The 2026-11-26 review, or the first shop's pilot ends.

## D-038 — The demo's start screen is the venue, the prize and the glass

- **Status:** Accepted (owner, 2026-10-28, picked mock A of three phone stills)
- **Date:** 2026-10-28
- **Decision:** The pour demo's title screen carries only the venue, the prize, the score to beat, Start, and one credit line naming the venue as made up and ai.doo as its maker. The board name ("On the board as … · Change"), the other venues and D-036's privacy line live on the results: the name under the score, the privacy line in the board's panel, the venue links where they already were. A name changed on the results is for the next game. `test_the_title_screen_leaves_the_room_to_the_glass` holds it (#104).
- **Why:** On a phone the glass gets what the text leaves, and it had about 140px of a 390×664 screen (its 120px floor on a small Android), smaller than the demo's own explaining. Trimmed, it gets about 336px.
- **Alternatives:** The credit as a line at the top (mock B); also dropping the kicker and shrinking the emblem (mock C, the most glass); a "Try another venue" link on the title (not wanted: outreach links pour the prospect's own drink, and the results is where switching makes sense).
- **Consequences:** A visitor can't switch venue before playing; the way to all four before a round is the offer page's "Try one now" (P2.0aa).


## D-039 — Split the mark is the pub's, with dark ales only

- **Status:** Accepted (owner, 2026-10-28, picked look A of the stills)
- **Date:** 2026-10-28
- **Decision:** P2.0ac's second way to play is for pubs, with a dark ale only (a stout, a porter, a dark ale), never the café, dairy or ice cream kiosk. The mark is the venue's emblem inside a printed ring with the gap cut on its right, the venue's name over the ring. The rules stay in `engine.js` with no venue or drink words; a skin opts in with its mark, gap and dark ale.
- **Why:** The game is a nod to a pub ritual; on a latte, a glass of milk or a shake it is a different and weaker joke, and the stills showed it.
- **Alternatives:** Every venue from its own emblem (the row as first written); a slit through the emblem (look B, lost in the thin gull); the gap between emblem and name (look C, clean but less of the ritual).
- **Consequences:** Only a pub prospect is pitched it. A pub prospect's own skin needs a dark ale and an emblem that reads inside a ring.

## D-040 — The homepage offers the stamp card, in a quiet band, ahead of the review

- **Status:** Accepted (owner, 2026-10-28, in a plain chat: "Let's get A live")
- **Date:** 2026-10-28
- **Decision:** The homepage gets one band for the stamp card, after "How a promo game gets made" and before the PIKA and VERA line: "Your stamp card, in their phone", no app and no sign-up, paper cards keep working, "Free two-week pilot for the first shops", and "See it work" to `/stamps/`. It names no wallet and no price. The band is dark (the steps' tile colour) with a drawn card in green, so the promo band stays the page's one bright band; it tints the page green like a game card, and its link isn't a Play button target (the demo plays itself; the button offers games). The click is counted (`stamps-demo-home`). `/stamps/` stays noindex and out of the sitemap.
- **Why:** The Google Wallet side is live at stamps.aidoo.biz and approved, and the stamp card got the experiment's first reply (Roots). Shops we email look us up and found only the pour game. The owner chose this look from three mocks (a cream band and a one-line strip were the others).
- **Alternatives:** Wait for the 2026-11-26 review (P2.1b's hold); a cream band in the demo's colours (a second bright band, and its tint washes the page grey); a single line under the promo band (reads as the promo game's footnote).
- **Consequences:** An exception to the P2.1b hold, like D-023. The `stamps-demo-home` clicks are their own signal at the review, not the promo game's. Naming Google or Apple, a price, or a start date is the owner's call later; Apple Wallet isn't built.
- **Revisit when:** The 2026-11-26 review, or when Apple Wallet is built.
- **Update (owner, 2026-11-02):** Apple Wallet is now live alongside Google (loyalty P1.19 onwards; the iPhone's pass is in the stamp card video). The price is now named on the site: `/stamps/` says "A free two-week pilot alongside your paper cards, then £15 a month. No setup fee, no contract, stop any time, and our first shops keep that price." That is D-037's decision, so it makes no new claim. The homepage band still names no wallet and no price; changing that is the owner's call.

## D-041 — More play on the homepage, ahead of the review: a finish, eyes, and the pint over the page

- **Status:** Accepted (owner, 2026-11-02, picked from the P2.1m stills and the 4A mock)
- **Date:** 2026-11-02
- **Decision:** P2.1m is built now, an exception to the P2.1b hold like D-023 and D-040, with the owner's picks. **1A:** the sixth keep-up throws six sparks off the paddle in the games' colours as the ball goes home. **2A with the blink:** while the ball is out, a pupil in each o of "doo" follows it; when it lands home, both o's blink. **3C:** the game cards stay still on hover ("nothing moves on hover" holds). **4A, made visible:** on a computer, the homepage's "Play the demo" opens the real `/play/pour/` in a sheet over the page (Esc, ×, a click outside or a swipe down puts it away; the Play button hides while it's up; the game goes when it closes); phones keep going to the page. Typing "pour" opens the same sheet, a trick for showing prospects in a meeting.
- **Why:** The mock showed the sheet is the good part: it acts out the promo pitch, a game living on top of a business's own site. A hidden word alone is seen by almost no one (owner: "no one is going to see it"), so the visible button carries it.
- **Alternatives:** 1B a trail home, 1C rings from the mark; 2B the blink alone, 2C pupils in the ball's colour; 3A a clip of the game on hover, 3B the art pushing in (both break the hover rule); 4B letters lit as you type, 4C the Play button answering (the same as scrolling to the promo band, which already offers "Pour a pint").
- **Consequences:** The eyes make the wordmark a face while the ball is out; at rest it is D-020's mark unchanged. The `play-demo-home` click is still counted. Links inside the game must leave the sheet, not load in it. Stills and the 4A mock are in `internal/prototypes/more-play*`.
- **Revisit when:** The 2026-11-26 review.

## D-042 — The homepage shows the games as a shelf, then the two offers

- **Status:** Accepted (owner, 2026-11-04, in a plain chat: "Yes, build it")
- **Date:** 2026-11-04
- **Decision:** The homepage runs: hero, the games as a shelf, the promo band, the stamp card band, the apps, the PIKA and VERA line, contact. The shelf shows each game's art and name; Submarine Panic, the newest, is the wide tile on top and the other four sit under it (two to a row on a phone, four on a computer). A tile is one link to its store: the App Store on an iPhone or iPad where the game has one, Google Play otherwise. Each keeps its Android and iOS links, "Play in browser" where an itch.io build exists (the Play button's games, D-019) and its privacy page in view. The game blurbs go. "How a promo game gets made" (the six steps) comes off the homepage; `/promo-games/` keeps the process. The hero's last line names both offers: "For local shops and events, we make promo games and stamp cards."
- **Why:** Most homepage visitors now are shops and cafés from outreach, looking us up. On a phone the promo band started at screen 6 and the stamp card at screen 9. Putting the offers first (mocked) failed D-018's five-second test: the first colour was an orange sales band. The shelf keeps the games as the first colour and the proof behind the offers, and brings the promo band to about screen 2 and the stamp card to screen 3. Chosen from three phone mocks and a designer review (stills in the PR).
- **Alternatives:** Offers first (reads as an agency that also makes games); today's order (offers out of reach); tiles that open to show their links (read as a FAQ accordion, and a ragged row).
- **Consequences:** An exception to the P2.1b hold, like D-040 and D-041. The chatbot no longer reads the game blurbs from the homepage, only names and store links. The tile picks the store by user agent. The floating Play button also offers what works right here and isn't a game (owner, 2026-11-04): "Watch a stamp card" on the stamp card band, in its green, to `/stamps/`, and "Plan a meal" on SPICE, to spice.aidoo.biz. D-019's rule reads "usable in a browser", not "a game"; Pomodorable and Reality Check, store links only, stay off it.
- **Revisit when:** The 2026-11-26 review, with the `play-demo-home` and `stamps-demo-home` clicks.

## D-043 — Say there are no cookies, and offer a biscuit

- **Status:** Accepted (owner, 2026-11-04, in a plain chat: picked the line, then the stills: "That looks bloody awesome")
- **Date:** 2026-11-04
- **Decision:** The studio pages' footers carry one line: "No cookie banner. There are no cookies. Have a biscuit instead." It plays (P2.1n): hold to dunk the biscuit in tea, tap to bite it. The claim is "no cookies", never "no tracking" or "nothing counted": Umami counts visits without cookies (the privacy page says so), and the chat keeps its history in `sessionStorage`, which goes when the tab closes. If anything on a studio page ever needs a cookie, the line comes off in the same change.
- **Why:** The owner worried that having no cookie banner reads as less professional. It is the opposite, a small proof of the privacy-first pitch, but nobody notices an absence, so the site says it. A footer line rather than a joke banner: a pop-up breaks D-018's quiet frame, and people close banners unread.
- **Alternatives:** A mock cookie banner; "This site doesn't need your sugary treats to work."; "No cookies here. We ate them all."; a hover-only trigger (phones have no hover, and most visitors are on phones).
- **Consequences:** An exception to the P2.1b hold, like D-040 to D-042. The dotted underline and the biscuit are the visible way in (D-041). The stills are in `internal/prototypes/biscuit-stills.html`.
- **Revisit when:** Anything on a studio page needs a cookie.
- **Update (owner, 2026-11-04, after playing it):** tap-only: no hover and no hold. The instruction ("Tap to pull it out.") shows only after the first tap, because a hold and a hover felt like things happening without him. The 2-second snap is the only thing that happens by itself.

## D-044 — A stamp card prospect's own logo, from a fixed list

- **Status:** Accepted (owner, 2026-11-04, in a plain chat: "Add Davison's logo to their stamps link... from a fixed list"; then "should we scrape some other business logos as well? All the potential outreach clients?")
- **Date:** 2026-11-04
- **Decision:** A shop's `/stamps/` link can carry its own logo, `&logo=<key>`, named from a fixed list (`LOGOS` in `stamps/card.js`) of files we hold in `stamps/logos/`. A link never names a file, and a logo needs `shop=`. A logo is taken only from the shop's own website, never Facebook or a directory. A one-colour line mark is tinted to the card's writing colour (`tint`); a full-colour mark is shown whole (`whole`) when a circle would cut it.
- **Why:** Davison's asked to see the card, and their own mark on it makes the sample theirs. A fixed list keeps the link from loading anything we haven't checked.
- **Alternatives:** A logo URL in the link (it would load any image from anywhere); the shop's icon only (the default, still used where no clean mark exists).
- **Consequences:** Every logo is checked at real size first (Madrina's site icon was clipped at its edges, so the heart was cut from their main logo). A shop's logo is for its private sample only: not in any post or video unless they say yes. The list in `card.js` is public, so it names the shops we've pitched.
- **Revisit when:** A shop signs up and uploads its own logo to the real service.
- **Exception (owner, 2026-11-10):** Terry's Tato's has no website, so its logo is the one on its Facebook page, which the owner saved and chose ("Let's go with this for terry's"). Terry is cut out whole from it (`whole`), on the logo's own black, writing in its orange `#F7A504`. A Facebook logo is taken only when the owner picks it; still for the private sample only.

## D-045 — One stamp card per business, £15 a month for all its counters

- **Status:** Accepted (owner, 2026-11-10, in a plain chat preparing the Davison's meeting: "Yes, 15 for business")
- **Date:** 2026-11-10
- **Decision:** A business with several counters (Davison's: Peel, Douglas and Ramsey) is one shop on the stamps service: one card that stamps at every counter, a paired phone per counter, and D-037's £15 a month once for the whole business, not per parlour.
- **Why:** Customers don't think in parlours: stamps from Peel should count in Ramsey, and three separate cards would feel broken. One of the first shops, and a known Island name, is worth more as a happy reference than the extra £30.
- **Alternatives:** One shop and £15 per parlour.
- **Consequences:** D-037's "per shop" means per business. Phones are paired by the owner only, in person or over a video call, never by a link in a message.
- **Revisit when:** A business with many counters, or the 2026-11-26 review.

## D-046 — Kitchen Panic is cream with a red title, and went on the shelf once both its store pages were live

- **Status:** Accepted (owner, 2026-11-30: the request, then cream chosen from stills of four colours)
- **Date:** 2026-11-30
- **Decision:** Kitchen Panic's tile is cream, `#faeed6`, the cream of the name on its feature graphic, with dark text (`#2a2320`) and its name in the art's red, deepened from `#e84834` to `#c43d2c` so it reads at 4.5:1 on the cream. It is a light tile like Reactor Panic's, with no glow. It sits second on the shelf, straight after Submarine Panic. The shelf's five small tiles share one row on a computer; on a phone they go two to a row and the last takes the whole row, shaped like the lead. The tile is one link to its store, the App Store on an iPhone or iPad and Google Play otherwise (D-042), with Android and iOS links and its privacy page; no "Play in browser" and no `data-play`, because there is no public browser build. The game was submitted to Google Play and the App Store on 2026-11-30, and the tile was held until both store pages were live. They are, checked 2026-12-05: `https://play.google.com/store/apps/details?id=com.aidoo.kitchenpanic` and `https://apps.apple.com/gb/app/kitchen-panic/id6841050795`. It merges after Pomodorable's new art (#159).
- **Why:** D-012 asks for a colour and a feature graphic before a game gets a card. The first build used the art's navy, `#24304a`, and the owner turned it down: it is the same colour as the art's own background, so the art melted into the tile, and navy says nothing about a cosy cooking game; it is the suite's colour (PIKA and VERA), not a game's. On cream the navy art stands clear of the tile, the red name picks up "Panic" from the art, and it is the one light tile among the small ones. The hold is the sprint's own rule (2026-11-30: not on the shelf until the game has a Play link), and the owner's call that the site goes live when the game does: the Play address returned 404 on 2026-11-30, `main` is production, and a tile is nothing but a link to the store. A sixth tile left one alone on the last row at every width, wherever Kitchen Panic sat.
- **Alternatives:** Stills of four, side by side (`internal/prototypes/asset-refresh-stills/kp-colour-*`): navy with the name in a lifted red (as first built); the game icon's teal, deepened to `#277875` (too near Thunee's green, a tile away); the art's red, deepened to `#c43d2c` (fights Reactor Panic's amber beside it, and SPICE's orange). Last on the shelf (stills taken; it is the newest game after Submarine Panic, so second). Four across with one tile left over (stills taken).
- **Consequences:** The App Store address was in no repo while the game was under review, so the tile was built Android only and took its iOS link on 2026-12-05, once Apple's own lookup for the bundle gave the Apple ID. With it the shelf's heading, "Out now on Android and iOS", is true of every tile, and a test now holds every tile to both stores. The shelf's columns are now the number of small tiles: a seventh game fails the test until the layout is thought about again. On a computer the tiles are narrower (about 160px at the narrowest), so "Play in browser" wraps to its own line. A card can now colour its own title (`--h`, read by `.work h3`); a test holds any such title, every dark-art title and this tile's quiet link to 4.5:1. The cream is close to Reality Check's `#f3e7da`, but the two are never side by side: Reality Check is in the apps grid, three bands further down. As a light tile it tints the page cream, not red, when it is in view. The share image and the banners draw each game's tile colour as a frame round its art, so they were redrawn for the cream. The share image is `og-image.jpg?v=7`; the Facebook cover and the four profile banners are redrawn and are the owner's to upload. The share image and banners were drawn with Pomodorable's new art, which lands in its own PR. The chatbot learns the game and its store links from the homepage on the first deploy after merge.
- **Revisit when:** The owner has seen it on a phone; and when a seventh game needs a tile.

## D-047 — Stamp cards are free until a shop has 50 cards, then £15 a month

- **Status:** Accepted (owner, 2026-12-05, in a plain chat: "Yes, please" to the three answers below). Supersedes D-037's free two-week pilot; D-037's price, terms and first-shops promise stand, and so does D-045
- **Date:** 2026-12-05
- **Decision:** A shop uses the stamp card free until 50 of its customers have a card, then pays £15 a month (D-037: no setup fee, no contract, stop any time; the first shops keep that price; D-045: once per business). The three open points from P2.1q: (1) **what counts** is cards ever issued, leaving out the ones made on setup day (staff and test cards); (2) **at card 51** nothing stops: every card keeps stamping, new cards keep issuing, and ai.doo gets in touch about the £15; (3) **shops already in** move to the new terms, so none is worse off: Davison's, at 14 cards when their two weeks ended on 2026-12-04, is free again until 50.
- **Why:** Two shops chose paper over a card that charges from the start: paper is free and proven, the card is unproven to them. Two weeks is too short to see a card fill (Davison's had 3 real cards in the week after setup). 50 cards is enough for a shop to see its regulars use it before it pays. Counting cards issued is easy to say and easy to read from the server; "cards in use" is fairer but hard to define or explain.
- **Alternatives:** Keep the two-week pilot (D-037); a longer time-limited pilot (until spring); count active cards instead of cards issued; stop issuing new cards at 50 (customers' stamps held hostage, and the shop's sign stops working).
- **Consequences:** Say only what ships: the stamps service counts and caps nothing and has no billing, so the 50 is watched by hand (loyalty P3.7, an all-shops activity page, would show it); no copy may promise an automatic switch or a cap. A quiet shop can stay free for months; accepted, since a shop that reaches 50 has seen it work. Every place that quotes the deal changes together (P2.1q): `/stamps/`, the homepage band, the shop pack, the outreach drafts and `posts.md`. Telling Davison's is the owner's.
- **Revisit when:** The first shop reaches 50 cards, or billing is built.

## D-048 — The stamps demo plays the feed cut's scenes: the scan cropped, the till held, the week fast-forwarded

- **Status:** Accepted (owner, 2026-12-08, picking B, A, A from the stills of P2.1r, #168)
- **Date:** 2026-12-08
- **Decision:** The demo on `/stamps/` plays three of the feed cut's scenes (PR #161). **Scan (B):** the counter scene through the Camera app, the sign at an angle, iOS's yellow corners locking on, cropped closer with the Camera's shutter and modes row left out. **Till (A):** the customer's phone held up to the till's camera with their own Wallet card, held about 1.2 s before the sheet (amended 2026-12-08, below: the corners stay white and still). **Week (A):** one visit at the till, then stamps 2 to N landing one by one, a day pill under the phone ticking Tue to Fri, the card filling and lighting (about 1.7 s for 8 stamps), in place of visits of 1, 2 and 4. The stamp landing itself stays. The loop and the week's timing live in `card.js` (`loop()`, `weekAt()`), which the tests run under Node. Three calls the stills left open, made in the build: (1) the loop is shorter, not longer (about 20.6 s against 23.3 s), since one visit and the week replace three visits; (2) the week lands its stamps on the beat's own clock, not CSS delays, so a tap moves on to the whole card and Pause holds the week where it is; (3) the demo's five dots are hidden while the Camera app is on screen, where they read as its controls, and come back with the page (the caption names the first step).
- **Why:** The owner picked from stills of the real page. At phone size the Camera's bottom chrome took a quarter of the screen and the sign's QR stopped reading, so the crop is the page's own; the video keeps its full chrome.
- **Alternatives:** The video's scene unchanged (A), or today's flat sign locked on (C); the pass alone filling the till's view (B), or today's white card (C); the day on the lock-screen note (B) or no day (C). Keeping the dots on the scan beat, or giving them a backdrop.
- **Consequences:** `scripts/promo-video/stamps.html` (#161) copied the old loop (`demoBeats()`) and laid its own scan, till and week over it; once this lands those are things the demo does itself, so #161 is re-rendered against the new loop (an owner gate, not this item). A pale shop colour's day pill takes the page's ink, since the colour won't read on the cream.
- **Amended (owner, 2026-12-08, after the deep review):** the till's corners stay **white and still**. The picked still had them closing on the card's code and turning yellow, but the real loyalty scanner (`loyalty/src/loyalty/web/static/scan.html`, `#aim`) has a fixed white guide frame that never moves or changes colour, and the page says only what ships (CLAUDE.md). The held phone and the ~1.2 s hold stay; the stamp sheet coming up is the moment it reads. The scan beat's yellow corners stay: they are iOS's own Camera app, not ours. Also from that review: the day pill's words reach 4.5:1 on what they sit on (the shop's colour on the cream only if it does, else the page's ink; full, the card's writing on the shop's colour only if it does, else black or white).
- **Revisit when:** The owner has watched it on a phone; or #161 is re-rendered; or the live scanner's guide frame changes.

## D-049 — The site answers on aidoo.im too; aidoo.biz stays the official name

- **Status:** Accepted (owner, 2026-12-14: "Can they both not function as the main", then the Caddy change and #172)
- **Date:** 2026-12-14
- **Decision:** The owner bought aidoo.im and pointed it at the VPS. Caddy serves the same folder on aidoo.biz, www.aidoo.biz, aidoo.im and www.aidoo.im, each with its own certificate, and a visitor stays on the name they typed: neither redirects to the other. aidoo.biz is the official name: every canonical, Open Graph URL and the sitemap name it, so search results and link previews show aidoo.biz. A page calls the API by a relative path (`/api/chat`), never a full address (#172; `tests/test_api_calls_relative.py` checks), and the API's CORS allowlist stays aidoo.biz only. `docs.`, `stamps.` and `board.` stay on aidoo.biz, and aidoo.im has no mail records: mail is `hello@aidoo.biz`.
- **Why:** The owner wanted both names to work as the site. Serving both costs one Caddy line and one relative path; the canonicals already in every page keep search engines from seeing two sites.
- **Alternatives:** Redirect aidoo.im to aidoo.biz (the smallest change, but the new name never shows). Make aidoo.im the official name and redirect aidoo.biz (it suits an Isle of Man studio, but touches 416 mentions in 68 files, Search Console, the store listings and the social profiles, and aidoo.biz must keep redirecting for good: printed QR codes, store privacy links and every outreach email sent point at it). Add aidoo.im to the CORS allowlist and keep the full address (two lists to keep in step).
- **Consequences:** A link pasted as aidoo.im previews as aidoo.biz. A new page that names the API by a full address breaks on the other name; the test fails first. Both domains have to be kept renewed.
- **Amended (owner, 2026-12-17: "The .im domain has this trust factor on the island and I'd like to monopolise on it"):** the studio's Facebook, Instagram and TikTok bios link aidoo.im in place of aidoo.biz, one address per bio, never both side by side. Nothing else moves: aidoo.biz stays the official name, so a page shared from aidoo.im still previews as aidoo.biz, and mail stays `hello@aidoo.biz` (the Facebook bio keeps it). The owner changes the bios by hand.
- **Revisit when:** The owner wants aidoo.im to be the name people see (flip the canonicals and redirect aidoo.biz, as its own item); or wants mail on aidoo.im; or the site rework (P2.1b) settles the address.

## D-050 — Consulting is sold under the owner's own name; the studio site stays the studio

- **Status:** Accepted (owner, 2026-12-15, in a plain chat: "Agreed re .im", "It would be via aidoo systems")
- **Date:** 2026-12-15
- **Decision:** The owner leans towards software consultancy (data engineering, automation, practical AI, bespoke software) for income, without turning aidoo.biz into a consultancy site. Three parts. (1) aidoo.biz keeps its hero, nav and voice, and gains one band under "For business" for work made to order, priced by email (D-014; P2.1t). No enquiry form yet. (2) Consulting is sold in the first person from a one-page personal site on a `.im` domain in the owner's own name, with the studio's shipped work as its proof and a line that work is contracted through Aidoo Systems. (3) Facebook, Instagram and TikTok stay the studio's; the owner's personal LinkedIn profile is the only social that changes, and it comes before the personal site.
- **Why:** The side-income goal (D-010) is nearer one or two consulting days a month than the games (£0 so far), the stamp card (£15 a month a shop) or promo games (no deposit recorded from 67 prospects). The owner's 17 years in IT operations, DevOps, data and financial services is the strongest thing to sell, and the shipped games are what set it apart from a CV. But a café owner following a stamp card link and a technical buyer are different readers, and one homepage can't serve both. The earlier consultancy homepage drew no leads (the pivot brief): the page wasn't the bottleneck, so the selling goes where those buyers already are.
- **Alternatives:** Codex's write-up (2026-12-15): a new hero ("We build software that does something useful"), a Services page, a CV-style About page, case studies and a new nav on aidoo.biz (rejected: it is the whole of P2.1b, it puts two audiences on one page, and the headline could be any agency's). `keithn.aidoo.biz` (rejected: the person becomes a sub-page of the studio, and the address isn't portable). An enquiry form now (held: a form shapes enquiries, it doesn't create them, and it brings spam handling and a privacy policy change).
- **Consequences:** The personal site is a new project, captured as the idea `Ideas/personal-site`, not part of this repo: anything at this repo's root is served on aidoo.biz. The owner registers the domain, and first checks that his employment terms allow outside work in the same field; nothing goes public under his name before that. The owner said the site is in a good position and that PIKA and VERA are not the focus, so their pages stay as they are. The LinkedIn personal banner (redrawn 2026-11-12 with the shop offers) will need redrawing for the new profile. P2.0's review (due 2026-11-26) is still unread.
- **Amended (owner, 2026-12-17: "seems fun because it's my name", "If I ever sold it, I can just nuke it"):** the personal page also lives at `keithn.aidoo.biz`. One page answers on two names, as aidoo.biz and aidoo.im do (D-049): `keithn.aidoo.biz` because it's fun, and the owner's own `.im` domain because it is his to keep. The portability objection above still holds for the subdomain alone, so the `.im` is the address anything lasting points at (LinkedIn, an email signature, a proposal) and the page's canonical names it; the subdomain comes down if the studio is ever sold. It is a page about the owner (who he is, what he does, what he takes on), the other half of `/about/`, which stays the studio's "I make small games". Still its own small repo with its own Caddy site block (as `docs.` has), not a folder in this repo. Gate cleared (owner, 2026-12-15): the domain is registered and his employer is fine with the outside work. The LinkedIn profile is parked (owner, 2026-12-17); its first draft is in `internal/linkedin/2026-12-15-profile-draft.md` (untracked), so the page needn't wait for it.
- **Amended (owner, 2027-01-01, in the `/go personal-site` interview: "Keithn.aidoo.im", "Both could go, that's fine"):** there is no separate domain in the owner's own name. The `.im` address is `keithn.aidoo.im`, a name on the studio's own aidoo.im, and it is the page's canonical and the one LinkedIn and an email signature point at; `keithn.aidoo.biz` answers too. Both names go with the studio if it is ever sold: the page would move and the LinkedIn link would be changed by hand. Claude raised the portability point once and the owner accepted the risk, so the line above that the `.im` "is his to keep" no longer holds. The page reaches him on `hello@aidoo.biz` at first, with a named address later. The project is its own private repo, `aidoo-systems/personal-site`, started with the owner's go on 2027-01-02; its decisions (the look, the order of proof, the PDF CV on hold) are in that repo's `docs/DECISIONS.md`, not here.
- **Revisit when:** The new band gets clicks but no emails (then the form); or the first consulting conversation; or 2027-03-31 (D-010's date).

## D-051 — Reality Check's card is the desk's green, and its art is the feature graphic as drawn

- **Status:** Proposed by Claude (P2.1s); the owner judges it on the PR
- **Date:** 2026-12-16
- **Decision:** The homepage card for Reality Check takes the desk's green: `--c:#3e4c42`, text `#f4ead9`, `--g:#8fb39b`. It is a dark solid card like Thunee's, so it loses the `light` class. Its art is the game's 1024x500 feature graphic exactly as the game's repo has it (`assets/marketing/play/feature-graphic.png`), as a webp at quality 86 (45 KB, near Kitchen Panic's 50 KB), overwriting `images/work/reality-check.webp`. Its alt text now describes the clippings and the stamp. The card's paragraph stays: it still matches the store listing. The share image, the Facebook cover and the profile banners that draw the game in the old art on `#f3e7da` are redrawn with the new colour behind the new art, and the share image is `og-image.jpg?v=8`.
- **Why:** The roadmap row asks for the desk's green. The art's own green runs from about `#323d35` to `#4d5a50`, so on this card the clippings look as if they lie on the card itself. D-046 turned down a navy Kitchen Panic tile because its art melted into the tile. This is different: here the card being the desk is the idea, and the cream paper, the cream title and the red stamp stand clear of the green, so the art does not vanish. Claude picked it from stills of the old cream, desk green, a deeper green, newsprint with a red title, and stamp red; the owner has not picked yet.
- **Alternatives:** Newsprint `#efece5` with the title in the stamp's red `#b3261e` (the runner-up; the art then sits in a dark frame on a pale card; still in `internal/prototypes/asset-refresh-stills/rc-newsprint-1200.png`). A deeper green. Stamp red. The old cream. Recomposing the art for the card: no, the feature graphic is the approved image.
- **Consequences:** `light` is only a marker class (no CSS or script reads it, and `studio.js` tints the page from `--c`, or `--g` on `.glow` cards only), so dropping it changes nothing but the page tint: with the green card in view, the page tints green, not cream. All the card's text reads at 4.5:1 (the existing card contrast test covers it). The banner redraws changed only the Reality Check tiles; the header and personal LinkedIn banners come out byte for byte the same, because the tile is not in their frame. The redrawn Facebook cover and YouTube banner are the owner's to upload by hand; the LinkedIn company banner changed by a 2-pixel sliver at its right edge, so it needs no new upload.
- **Revisit when:** The owner has seen the card on a phone and a desktop.

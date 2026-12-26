# ai.doo — Repo Context for Claude

## What this repo is

Pure static HTML/CSS/JS site — no framework, no build tool, no bundler. Every page is a hand-authored HTML file with inline `<style>` blocks. Changes deploy automatically via GitHub Actions → rsync to VPS.

There is also a small Python/Flask backend (`api/`) that powers the chat widget. It runs as a systemd service on the VPS, proxied through Caddy.

It is a studio project (adopted 2026-09-30).

## Working rules

1. Read `docs/CURRENT_SPRINT.md`, then `docs/DECISIONS.md`, before non-trivial work. The site's roadmap is `docs/ROADMAP.md`; `.github/ROADMAP.md` is the **suite's** enterprise roadmap (PIKA/VERA/Hub), not this repo's.
2. **Say only what ships.** No page or doc may claim behaviour the suite hasn't implemented and tested. Check product claims against `.github/ROADMAP.md`.
3. The chatbot stays a guide: no lead capture, no support flows.
4. Run the gates before pushing to `main`. **`main` is production**, and deploy doesn't wait for the gates (D-006).

## Gates

```bash
bash scripts/gates.sh              # all: lint, format, tests, build, site, audit, docs (~70s)
SKIP_SLOW=1 bash scripts/gates.sh  # skip audit for the inner loop; never to land
bash scripts/gates.sh tests        # one gate
bash scripts/gates.sh site         # broken links, missing assets, sitemap/canonical mismatches
```

Needs Node (any current version) and `python -m pip install -r api/requirements.txt -r scripts/docs-requirements.txt pytest ruff pip-audit`. CI runs the same script (`.github/workflows/ci.yml`).

## Traps

- **`docs/` is two things.** It's the MkDocs source for docs.aidoo.biz *and* the studio's docs. Studio files are kept off the public site by `exclude_docs` in `mkdocs.yml`. A new internal file under `docs/` must be added there too, or it goes live.
- **The deploy rsync is an exclude list.** Every new non-web file or folder at the repo root (like `AGENTS.md` and `scripts/`) must be added to the `--exclude` list in `deploy.yml`, or it's served publicly at aidoo.biz. Excluding it later doesn't take it down: `rsync --delete` never removes an excluded path from the server, so remove it there by hand. The deploy's `check-served` job fails (without holding up the docs or API deploys) if a known internal path is served (`.git`, `CLAUDE.md`, `internal/`, 2026-10-01).
- **`CHANGELOG.md` means two things.** Locally it's the site's changelog. In deploy, it's overwritten with PIKA's changelog before `build-changelog.py` runs. Running `python build-changelog.py` locally with no `--changelog` renders the *site's* changelog into `pika/changelog.html`. Don't commit that.
- **`build-changelog.py` rewrites `pika/changelog.html` in place.** The `build` gate deliberately doesn't run it; the `tests` gate covers the renderer.
- **The chat rate limit isn't per visitor.** It keys on `request.remote_addr`, which behind Caddy is loopback, so all visitors share about 10 requests/min per gunicorn worker (P1.5).
- **The chatbot learns from `sitemap.xml`.** `api/site_context.py` loads every sitemap page at API startup. A page missing from the sitemap is invisible to the bot, and a new page needs an API restart (any deploy restarts it).
- **The docs build is pinned** in `scripts/docs-requirements.txt`, which both `ci.yml` and `deploy.yml` install. MkDocs 2.0 drops theme overrides, which `overrides/` relies on; bump the pins only in a PR so CI proves them first. CI doesn't prove everything: it builds on a fresh Python with the newest of whatever isn't pinned, while the deploy job uses the runner's system Python and its older packages (Pygments 2.19.2 on 2026-12-14, when an unpinned `pymdown-extensions` 14.0 failed the deploy and passed CI). Pin what Material pulls in when it bites.
- **The promo showcase (`play/pour/`) is one engine and a skin.** `engine.js` holds the rules and runs under Node in `tests/test_promo_showcase.py`, so the `tests` gate needs Node on the PATH. A venue is a JSON file in `play/pour/skins/` (four ship: a pub, a café, a dairy and an ice cream kiosk, switched with `?skin=`); a round can name its own serve (`rounds[].serve`: colours, glass, a vessel drawn but never filled, a topping) over the skin's drink; what pours the drink is the skin's too (`drink.pourer`: a new kind is a new draw function in `game.js` and a name in `engine.js`'s `POURERS`); `skins/default.js` names the default and the list. No venue or drink word belongs in `engine.js`, `game.js` or `index.html` (a test checks). Bump the `?v=` on the script tags when a script changes, or phones keep the old one. The page is noindex and out of the sitemap, so the chatbot doesn't know it. It loads no analytics (D-017): the game prints "Nothing is stored or sent". `tests/pint_ui_driver.cjs` runs `game.js` against a stand-in page; put input, sound and timing fixes under test there. **Split the mark** (P2.0ac, D-039) is the pub's second way to play, at `?mode=split`: a skin opts in with a `mark` (the gap, its three dark ales, its own words and sample board); the rules are `createSplit` in `engine.js`, the drawing `split.js`, and the screens are `game.js`'s with the skin swapped by `splitSkin`. Its board is the skin's id with `/split` after it. A mark's drinks must be dark (the engine refuses a pale one), and its copy says "sip", never down, neck or chug (UK advertising rules; a test checks).
- **The site answers on two names.** Caddy serves the same folder on aidoo.biz and aidoo.im (and both `www.`), since 2026-12-14. aidoo.biz is the official one: canonicals, Open Graph URLs and the sitemap name it. A page calls the API by a relative path (`/api/chat`), never a full address, or it breaks on the other name: the API's CORS allowlist is aidoo.biz only (`tests/test_api_calls_relative.py` checks). `docs.`, `stamps.` and `board.` are aidoo.biz only.
- **Line endings.** Some files are CRLF (`deploy.yml`, `mkdocs.yml`); preserve them when editing.
- The pages table below is incomplete; `sitemap.xml` plus the `privacy-*/` folders are the full list.

## Pages and paths

| URL path | File |
|----------|------|
| `/` | `index.html` |
| `/pika/` | `pika/index.html` |
| `/pika/changelog` | `pika/changelog.html` |
| `/vera/` | `vera/index.html` |
| `/promo-games/` | `promo-games/index.html` |
| `/play/pour/` | `play/pour/index.html` (promo showcase game) |
| any missing path | `404.html` (noindex; served by Caddy's `handle_errors`, so every path in it is absolute) |
| `/privacy/` | `privacy/index.html` |
| `/privacy-pomodorable/` | `privacy-pomodorable/index.html` |

## Design system

**Two frames (D-018).** The homepage and `/promo-games/` carry `<body class="studio">`: a flat near-black frame (`#141312`) defined at the end of `style.css`, where every rule is scoped to `body.studio`. No glow, gradient text, pills, chips or floating chat there; the games are the only colour. PIKA, VERA and the privacy pages don't carry the class and keep the navy chrome described below, with blue as the suite's colour. A new studio page takes the class; `tests/test_quiet_frame.py` holds the line. `studio.js` (root, served) adds the play (D-019): the floating Play button, the page tint and the ball in the wordmark, with its paddle (D-021: six keep-ups, no game over, nothing stored; `tests/studio_driver.cjs` plays it frame by frame with `RALLY=`). Mark a link `data-play="Play <name>"` only if it plays in a browser; give a card or band `data-tint="#hex"` if it isn't a `.work` card. Headings use Bricolage Grotesque from `/fonts/` (OFL licence file beside it).

Shared styles live in `style.css` (loaded by all pages). Individual pages may add inline `<style>` blocks for page-specific components (e.g. the chat widget on the homepage).

### CSS variables (defined in `:root`)
```css
--bg0: #0b1020       /* deepest background */
--bg1: #111a33       /* secondary background */
--ink: #eaf0ff       /* primary text */
--muted: rgba(234,240,255,0.72)  /* secondary/body text */
--accent: #2a8bc9    /* primary accent (buttons, links) */
--accent2: #4db8ff   /* highlight accent (chips, underlines) */
--card: rgba(255,255,255,0.06)
--card2: rgba(255,255,255,0.09)
--stroke: rgba(255,255,255,0.12)
--radius: 16px
--max: 1080px
```

### Typography
- Font: **Inter** — self-hosted variable WOFF2 at `/fonts/inter-latin.woff2` (declared in `style.css` via `@font-face`; no Google Fonts CDN dependency)
- Body line-height: 1.6–1.7
- Headings: `font-weight:700`, negative `letter-spacing`
- Muted body text uses `--muted`, white headings use `#fff` or `--ink`

### Background pattern (used on every page)
```css
background:
  radial-gradient(800px 600px at 20% 8%, rgba(77,184,255,.10), transparent 65%),
  radial-gradient(700px 500px at 80% 25%, rgba(42,139,201,.07), transparent 60%),
  linear-gradient(180deg, var(--bg0), var(--bg1));
```

### Responsive breakpoint
`@media (max-width: 920px)` — collapses nav, stacks grid columns.

### Component patterns
- **Cards**: `border:1px solid var(--stroke); background:var(--card); border-radius:14px; padding:24px`
- **Buttons**: `.btn` (ghost), `.btn.primary` (filled accent), `.btn.subtle` (transparent)
- **Chips**: pill-shaped labels with `--accent2` dot indicator
- **Footer**: `.footerRow` flex row with `.footerCol` columns
- **Steps**: `.steps` 4-column grid, `.step` with `.step-num` label in `--accent2`; connector line via `::after`
- **Pricing cards**: `.pricingTier` (flex-column to pin CTA to bottom), `.pricingCard` (highlighted variant), `.featureList` (bullet list with accent dots)
- **Chat widget**: `.chatFab` (fixed FAB), `.chatPanel` (fixed panel, toggled with `.open`), `.chatMsg.user` / `.chatMsg.assistant`

## Homepage sections (in order)

| Section id | Content |
|-----------|---------|
| `.hero.studioHero` (no id) | Headline "Small games and apps, made with care.", tagline linking to `#promo` and `#stamps` |
| `#games` | Games shelf: six game tiles (Submarine Panic, Kitchen Panic, Reactor Panic, Thunee, Orbital Panic, Tea Tower), each with store links and a privacy link |
| `#promo` | Promo band: branded mini-game pitch for businesses/events, CTA to play the demo (`play/pour/`) and to `promo-games/` (how it works and the price) |
| `#stamps` | Stamp card band: digital stamp card pitch for shops/cafés, CTA to `stamps/` (see it work) |
| `#apps` | Apps & web toys grid: Pomodorable, Reality Check: News Bluff, SPICE, Pipes 98 |
| `#also` | One-line mention of PIKA and VERA (self-hosted AI tools), linking to `pika/`, `vera/` and the docs site |
| `#contact` | CTA line (email) + footer |

## Conventions
- Dark theme only — no light mode
- No external CSS frameworks; no Google Fonts CDN (fonts self-hosted in `/fonts/`)
- Logo (D-020): the wordmark, with the ball as its dot. `favicon.svg` is the ball (referenced as `../favicon.svg` from subdirectories, and used by `style.css` as the studio wordmark's dot); `apple-touch-icon.png` and `images/brand/` hold the avatar versions. There is no separate symbol beside the wordmark: don't add one
- Copyright year injected via `document.getElementById("year").textContent = new Date().getFullYear()`
- Legal/privacy pages use `<meta name="robots" content="noindex">`

## Docs site (`docs.aidoo.biz`)

MkDocs Material site at `docs/` + `mkdocs.yml`. Built automatically during deploy.

- Source: `docs/` (Markdown), `mkdocs.yml` (config)
- Build: `mkdocs build -f mkdocs.yml` → `_docs_build/`
- Deploy target: `/var/www/docs.aidoo.biz/` on VPS
- Caddy vhost must be configured manually on VPS to serve `docs.aidoo.biz`

## Deployment

Two-job GitHub Actions workflow on push to `main`:

1. **`deploy`** — fetches PIKA changelog, builds `pika/changelog.html`, builds MkDocs docs site, rsyncs static files to `/var/www/aidoo.biz/` (excludes `api/`, `docs/`, and other non-web files), rsyncs built docs to `/var/www/docs.aidoo.biz/`
2. **`deploy-api`** (runs after `deploy`) — rsyncs `api/` to `/opt/aidoo-api/`, pip-installs requirements, restarts the `aidoo-api` systemd service

## Chat API backend (`api/`)

- **`api/chat.py`** — Flask app, `POST /api/chat`, uses `gpt-4o-mini`, CORS restricted to `aidoo.biz`
- **`api/site_context.py`** — builds chatbot context at service startup from sitemap pages and other public HTML pages with canonical URLs; reads the repository root locally and `/var/www/aidoo.biz` in production (`AIDOO_SITE_ROOT` overrides discovery)
- **`api/requirements.txt`** — `flask`, `openai`, `gunicorn`
- Runs as a systemd service (`aidoo-api`) on the VPS at `127.0.0.1:8765`
- Caddy proxies `location /api/*` to the service
- `OPENAI_API_KEY` stored in `/etc/aidoo-api.env` on VPS and as a GitHub Actions secret

### VPS one-time setup
1. `python3 -m venv /opt/aidoo-api/venv && pip install flask openai gunicorn`
2. Create `/etc/aidoo-api.env` with `OPENAI_API_KEY=...`
3. Install systemd unit at `/etc/systemd/system/aidoo-api.service`
4. Add `reverse_proxy /api/* localhost:8765` to Caddy vhost. The vhost's address line is `aidoo.biz, www.aidoo.biz, aidoo.im, www.aidoo.im`
5. Add sudoers rule so deploy user can `sudo systemctl restart aidoo-api`
6. The pour demo's board (D-036): `sudo mkdir -p /var/lib/aidoo-api`, `chown` it to the service user (`systemctl show -p User --value aidoo-api`), and add `AIDOO_BOARD_DB=/var/lib/aidoo-api/board.db` to `/etc/aidoo-api.env`. Without it `/api/pour/*` returns 500 (the user's home is `/var/www`), and the game quietly shows its sample board
7. The 404 page (P2.1l): add this inside the aidoo.biz site block, then `sudo systemctl reload caddy`. Without it a missing page is a blank white response
   ```
   handle_errors {
       @notfound expression {err.status_code} == 404
       handle @notfound {
           rewrite * /404.html
           file_server
       }
   }
   ```
8. Caddy retries a failed start (2026-12-25): put this in `/etc/systemd/system/caddy.service.d/restart.conf`, then `sudo systemctl daemon-reload`. The packaged unit only restarts after a crash, so a start that finds port 443 taken leaves every site on the box down until someone starts Caddy by hand
   ```
   [Service]
   Restart=on-failure
   RestartSec=5
   ```
9. No certbot (2026-12-25): `sudo systemctl disable --now certbot.timer`. Caddy gets its own certificates, and nginx can't run while Caddy holds ports 80 and 443. A leftover certbot renewal for a dead domain started nginx in the same second an automatic update restarted Caddy; both lost the ports, and aidoo.biz, aidoo.im, `docs.`, `stamps.` and `board.` were down for 12 hours

## Products

### PIKA
- Self-hosted document intelligence application — designed to be deployed within an organisation's own infrastructure
- Runs entirely within the customer's own infrastructure — ai.doo never receives or stores customer data
- No cloud dependency; uses local inference models
- Features: RAG, citations, access control, multi-user support
- No user accounts currently; account/deletion flows are planned for future versions
- Marketing/landing page at `/pika/` with a changelog at `/pika/changelog`
- Changelog is auto-generated on deploy (built by the GitHub Actions workflow)

### Pomodorable
- Android focus/productivity app by Aidoo Systems
- Uses Notification Listener Service, Do Not Disturb control, Firebase Analytics, Firebase Crashlytics, Google AdMob
- Privacy policy at `/privacy-pomodorable/`

## Privacy policies

| File | URL | Covers |
|------|-----|--------|
| `privacy/index.html` | `/privacy/` | aidoo.biz website and PIKA |
| `privacy-pomodorable/index.html` | `/privacy-pomodorable/` | Pomodorable Android app |

Both pages use `<meta name="robots" content="noindex">`.

## Key contacts / identity
- Trading as: **ai.doo** / **Aidoo Systems**
- Domain: `aidoo.biz`
- Contact email: `hello@aidoo.biz`
- Jurisdiction: Isle of Man — Data Protection Act 2018 (equivalent to UK GDPR and EU GDPR)

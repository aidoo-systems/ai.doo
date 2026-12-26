# Architecture — aidoo.biz

Last updated: 2026-12-20
Status: Accepted (kept current with the shipped site, not just its state at adoption)

## Quality goals

1. **Accurate**: nothing on the site or docs claims more than ships.
2. **Intact**: every link, asset and sitemap entry resolves.
3. **Cheap to change**: editing a page is editing one HTML file; no build.
4. **Private**: no third-party fonts, CDNs or cookies.

## Context and constraints

One Ubuntu VPS running Caddy. GitHub Actions deploys on push to `main`. The
owner edits pages by hand. The repo also hosts the customer-facing suite docs.
Caddy serves the same folder on both aidoo.biz and aidoo.im (D-049); aidoo.biz
stays the canonical name for search, Open Graph and the sitemap.

## System / data-flow diagram

```
             push to main
 repo ──────────────────────▶ GitHub Actions
                               ├─ deploy:     fetch PIKA CHANGELOG → build-changelog.py → pika/changelog.html
                               │              mkdocs build → _docs_build/
                               │              rsync site  → VPS /var/www/aidoo.biz      (Caddy file_server)
                               │              rsync docs  → VPS /var/www/docs.aidoo.biz
                               ├─ deploy-api: rsync api/  → VPS /opt/aidoo-api, pip install, restart aidoo-api
                               └─ gates (ci.yml): scripts/gates.sh — parallel, does NOT block deploy

 browser ─▶ Caddy ─┬─ static files                 /var/www/aidoo.biz
                   └─ /api/* ─▶ gunicorn -w 2 :8765 ─▶ api/chat.py ─▶ OpenAI gpt-4o-mini
                                  (site_context.py reads the deployed pages from sitemap.xml at startup)
```

## Domain boundaries and dependency direction

| Part | Files | Depends on |
|---|---|---|
| Marketing site | `index.html`, `pika/`, `vera/`, `labs/`, `about/`, `style.css`, `fonts/`, `favicon.svg` | nothing at runtime |
| Promo game | `play/` (`play/pour/`) | nothing at runtime; posts scores to the Leaderboard API |
| Stamp cards | `stamps/` | nothing at runtime (static demo page) |
| Stamp pack generator | `internal/stamp-pack/` | loyalty repo (external), Pillow, qrcode; internal tooling, not deployed |
| Privacy policies | `privacy*/index.html` (noindex) | nothing; linked from app stores |
| Chat API | `api/chat.py`, `api/site_context.py` | OpenAI; reads the deployed site's `sitemap.xml` and pages |
| Leaderboard | `api/board.py` | sqlite3 (file DB at `AIDOO_BOARD_DB`, default `~/.local/share/aidoo-api/board.db`); reads `play/pour/skins/*.json` and `nicknames.json` to validate scores (D-036) |
| Changelog pages | `build-changelog.py` → `pika/changelog.html` | PIKA repo's `CHANGELOG.md`, fetched in deploy |
| Docs site | `docs/` (customer docs), `mkdocs.yml`, `overrides/` | mkdocs-material |
| Studio docs | `docs/PRODUCT_BRIEF.md` … `docs/design/` | excluded from MkDocs by `exclude_docs` |

The chat API depends on the site (its context is the site's own public text),
never the reverse. Adding a page to `sitemap.xml` teaches the chatbot about it
at the next API restart.

## Proposed stack, and alternatives considered

Hand-authored HTML/CSS with inline page styles plus `style.css`; Flask + gunicorn
for the one endpoint; MkDocs Material for docs. A static-site generator or JS
framework was considered at adoption and not taken (D-003).

## Data model — ownership, lifecycle, migration

The chat API keeps an in-memory per-IP request log (lost on restart) and
receives the browser's conversation history per request (last 10 messages);
none of that is persisted. The one exception is the pour demo's leaderboard
(`api/board.py`, D-036): a SQLite file (`AIDOO_BOARD_DB`, default
`~/.local/share/aidoo-api/board.db`) holds one `scores` table of skin, week,
name and score. One row per name per skin (or skin/mode, for a skin's split
board) per week, kept as that name's best for the week; rows from a prior
week are deleted on the next score post, so the board starts empty each
Monday. No device, address or time of day is stored.

## Privacy, security, safety, accessibility

- Fonts self-hosted (`/fonts/inter-latin.woff2`). Analytics: self-hosted Umami, cookieless.
- Chat API: CORS restricted to aidoo.biz, called by a relative path so it also
  works on aidoo.im (D-049); `max_tokens=500`; rate limit 10 requests / 60 s per
  visitor, keyed on the one trusted `X-Forwarded-For` hop Caddy adds (IPv6
  grouped by /64, forged leading values ignored), plus a 60/min site-wide
  ceiling (D-009, P1.5).
- `OPENAI_API_KEY` lives in `/etc/aidoo-api.env` on the VPS and a GitHub secret.
- Deploy rsync uses an exclude list: anything new at the repo root that isn't a
  web file must be added to it, or it is served publicly.

## External services and failure behaviour

| Service | If it fails |
|---|---|
| OpenAI | Chat widget shows an error; the rest of the site is unaffected |
| PIKA repo fetch in deploy | `curl -sf` fails the deploy job; the site is not updated |
| PyPI (`mkdocs`/`mkdocs-material` pinned, P1.4; their transitive deps not) | Deploy fails if a transitive dep ships a breaking release CI didn't prove (2026-12-14, `pymdown-extensions`) |

## Testing strategy — and which gates enforce it

`scripts/gates.sh`: `lint`, `format` (ruff) · `tests` (pytest: changelog renderer,
chat endpoint, site context) · `build` (`mkdocs build --strict`) · `site`
(`scripts/check_site.py`: every local `href`/`src` resolves, every `sitemap.xml`
URL maps to a page with a matching canonical, P1.1) · `audit` (pip-audit on
`api/requirements.txt`, slow tier) · `docs`.

## Performance and reliability budgets

None defined. Pages are small static files with one self-hosted font.

## Deployment and operations

See `README.md` (VPS setup) and `.github/workflows/deploy.yml`. There is no
staging environment: `main` is production.

## Known risks and debt

- Gates don't block deploy (D-006).
- `mkdocs-material` pulls in transitive deps unpinned; one (`pymdown-extensions`
  14.0, 2026-12-14) broke the deploy before CI caught it, because CI builds on
  a fresh Python while deploy uses the runner's older system packages. Pinned
  now; watch for the next one Material pulls in.
- Nav, footer and `<head>` are copied into every page; drift is caught only by
  review (the `site` gate, P1.1, checks links/assets/canonicals, not markup).

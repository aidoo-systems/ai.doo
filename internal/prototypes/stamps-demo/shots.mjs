// P2.1r: renders the mock stills for the stamps page demo upgrade.
//
// It serves the repo, plays the real /stamps/ demo on the promo renderer's virtual clock
// (scripts/promo-video/clock.js), lays each option's code over it (options.js) and screenshots
// the stage at the moment that shows the change. Then a contact sheet per change.
//
//   node shots.mjs                 every still, into stills/
//   node shots.mjs scan            one change only (scan, till, week)
//
// Needs Playwright, which lives in scripts/promo-video/node_modules (npm install there).
// PW_CHANNEL=msedge uses the installed Edge instead of Playwright's own Chromium.
import { createRequire } from 'node:module';
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '..', '..', '..');
const PV = path.join(ROOT, 'scripts', 'promo-video');
const OUT = path.join(HERE, 'stills');
const { chromium } = createRequire(path.join(PV, 'noop.js'))('playwright');

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.woff2': 'font/woff2', '.css': 'text/css' };
function serve() {
  const server = http.createServer((req, res) => {
    const url = decodeURIComponent(req.url.split('?')[0]);
    let file = path.join(ROOT, url);
    if (url.endsWith('/')) file = path.join(file, 'index.html');
    if (!file.startsWith(ROOT) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) {
      res.writeHead(404); res.end(); return;
    }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' });
    fs.createReadStream(file).pipe(res);
  });
  return new Promise(ok => server.listen(0, '127.0.0.1', () => ok(server)));
}

// Each shot: the option's code laid on the demo, the demo's clock stepped, then the moment drawn.
// `at` is where the demo's own clock stands; `u` is seconds into the scene the option draws.
const SHOTS = {
  scan: [
    { id: 'scan-now', label: 'Now', note: 'The sign flat on a brown blur. Nothing says a camera is looking at it.' },
    { id: 'scan-A', opt: 'A', label: 'A · the video’s scene', note: 'The feed cut’s Camera app, as it is: counter, framed sign at an angle, iOS’s corners, its pill.' },
    { id: 'scan-B', opt: 'B', label: 'B · the same, closer in', note: 'The same scene with the Camera’s bottom chrome gone and the sign a third bigger: the QR reads on a phone.' },
    { id: 'scan-C', opt: 'C', label: 'C · today’s sign, locked on', note: 'Today’s picture, with only the yellow corners and iOS’s pill added. The smallest change.' },
  ],
  till: [
    { id: 'till-now', label: 'Now', note: 'A white card in the dark, white corners that never move, gone in 0.8 s.' },
    { id: 'till-A', opt: 'A', label: 'A · the video’s scene', note: 'The customer’s phone held up with their own card; the corners close on its code and turn yellow.' },
    { id: 'till-B', opt: 'B', label: 'B · the card fills the view', note: 'The same lock-on with the phone’s body gone, so the card is big enough to recognise.' },
    { id: 'till-C', opt: 'C', label: 'C · today’s card, locked on', note: 'Today’s card, with only the corners closing and turning yellow. The smallest change.' },
  ],
  week: [
    { id: 'week-now', label: 'Now', note: 'Visits of 1, then 2, then 4: four stamps land at once. It reads as a jump, not a week.' },
    { id: 'week-A', opt: 'A', label: 'A · a day under the phone', note: 'Stamps land one by one; a pill under the phone ticks Tue to Fri and fills as the card does.' },
    { id: 'week-B', opt: 'B', label: 'B · the day on the note', note: 'The same landing, with the day on the lock-screen note the demo already shows. No new furniture.' },
    { id: 'week-C', opt: 'C', label: 'C · no day at all', note: 'The same landing with no day word: the speed alone says a week has gone by.' },
  ],
};

// The week is a change a single frame can't show: these are the two versions playing out, the
// jump beside the week. Each is [id, caption under the frame, the demo's clock in ms, u].
const MOTION = [
  { label: 'Now · a visit, then four stamps at once', note: 'The card sits at 3; the till adds 4; the next visit fills it. Nothing says a week has gone by.',
    frames: [['week-m-now1', 'Before: 3 of 8', 6, 1200], ['week-m-now2', 'The +4 lands', 8, 1400]] },
  { label: 'The week, fast-forwarded', note: 'Stamps 2 to 8 land a fifth of a second apart, the day ticking Tue to Fri, and the card lights on Friday.',
    frames: [['week-m-a1', 'Tue', 'A', 400], ['week-m-a2', 'Thu', 'A', 1250], ['week-m-a3', 'Fri', 'A', 2100]] },
];

async function shot(browser, base, change, spec) {
  const page = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, reducedMotion: 'no-preference' });
  await page.addInitScript({ path: path.join(PV, 'clock.js') });
  page.on('console', m => { if (m.type() === 'error') console.log('   page error:', m.text()); });
  page.on('pageerror', e => console.log('   page error:', e.message));
  await page.goto(base + '/stamps/');
  await page.waitForLoadState('networkidle');
  await page.evaluate(() => document.fonts.ready);
  await page.addScriptTag({ path: path.join(HERE, 'options.js') });

  if (change === 'scan') {
    if (spec.opt) await page.evaluate(o => { window.AIM = window.MOCK.scan(o); }, spec.opt);
    await page.evaluate(() => window.__step(1000));
    if (spec.opt && spec.opt !== 'C') await page.evaluate(() => window.AIM(1.0));
  } else if (change === 'till') {
    if (spec.opt) await page.evaluate(o => { window.AIM = window.MOCK.till(o); }, spec.opt);
    await page.evaluate(() => window.MOCK.toBeat(3));
    await page.evaluate(() => window.__step(700));
    if (spec.opt) await page.evaluate(() => window.AIM(0.95, 1.2));
  } else {
    if (spec.opt) {
      await page.evaluate(o => { window.AIM = window.MOCK.week(o); }, spec.opt);
      await page.evaluate(() => window.__step(1250));
      await page.evaluate(() => window.AIM(1.25));
    } else {
      await page.evaluate(() => window.MOCK.toBeat(8));
      await page.evaluate(() => window.__step(700));
    }
  }

  await stage(page, spec.id);
  await page.close();
  console.log('  ', spec.id + '.png');
}

// the stage and the caption under it, which is where a day word would otherwise have to go
async function stage(page, id) {
  const clip = await page.evaluate(() => {
    const a = document.querySelector('.stagewrap').getBoundingClientRect();
    const b = document.querySelector('.caption').getBoundingClientRect();
    return { x: 0, y: Math.round(a.top), width: document.documentElement.clientWidth, height: Math.round(b.bottom - a.top) };
  });
  await page.screenshot({ path: path.join(OUT, id + '.png'), clip });
}

// A frame of the week playing out: `how` is a beat number (the demo as it is) or an option letter.
async function motionShot(browser, base, id, how, ms) {
  const page = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, reducedMotion: 'no-preference' });
  await page.addInitScript({ path: path.join(PV, 'clock.js') });
  page.on('pageerror', e => console.log('   page error:', e.message));
  await page.goto(base + '/stamps/');
  await page.waitForLoadState('networkidle');
  await page.evaluate(() => document.fonts.ready);
  await page.addScriptTag({ path: path.join(HERE, 'options.js') });
  if (typeof how === 'number') {
    await page.evaluate(n => window.MOCK.toBeat(n), how);
    await page.evaluate(ms => window.__step(ms), ms);
  } else {
    await page.evaluate(o => { window.AIM = window.MOCK.week(o); }, how);
    await page.evaluate(ms => window.__step(ms), ms);
    await page.evaluate(ms => window.AIM(ms / 1000), ms);
  }
  await stage(page, id);
  await page.close();
  console.log('  ', id + '.png');
}

// A sheet is as tall as what is on it, not as tall as a viewport.
async function fit(page, width) {
  const h = await page.evaluate(() => Math.ceil(document.body.getBoundingClientRect().height));
  await page.setViewportSize({ width, height: h });
}

// One sheet per change: Now beside the options, each with its label and a line of why.
async function sheet(browser, change, specs) {
  const w = 430, head = 112;
  const html = `<!doctype html><meta charset="utf-8"><style>
    @font-face{font-family:'Inter';font-weight:100 900;src:url('file:///${path.join(ROOT, 'fonts', 'inter-latin.woff2').replace(/\\/g, '/')}') format('woff2')}
    body{margin:0;background:#f7f4ef;font:15px/1.45 Inter,sans-serif;color:#1f1d1b;display:flex;align-items:flex-start}
    .col{width:${w}px;padding:22px 16px 26px;border-left:1px solid #e6dfd6}
    .col:first-child{border:0}
    h2{margin:0 0 4px;font-size:19px;font-weight:800;letter-spacing:-.01em}
    p{margin:0;color:#6b655e;font-size:13.5px;min-height:${head - 56}px}
    img{display:block;width:${w - 32}px;margin-top:4px}
  </style>${specs.map(s => `<div class="col"><h2>${s.label}</h2><p>${s.note}</p><img src="file:///${path.join(OUT, s.id + '.png').replace(/\\/g, '/')}"></div>`).join('')}`;
  const file = path.join(OUT, 'sheet-' + change + '.html');
  fs.writeFileSync(file, html);
  const page = await browser.newPage({ viewport: { width: w * specs.length, height: 900 }, deviceScaleFactor: 2 });
  await page.goto('file:///' + file.replace(/\\/g, '/'));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(250);
  await fit(page, w * specs.length);
  await page.screenshot({ path: path.join(OUT, 'sheet-' + change + '.png') });
  await page.close();
  console.log('   sheet-' + change + '.png');
}

// The two versions of the week, one row each, every frame of each row side by side.
async function motionSheet(browser) {
  const w = 1320, f = 250;
  const row = r => `<div class="row"><h2>${r.label}</h2><p>${r.note}</p><div class="fr">` +
    r.frames.map(([id, under]) => `<figure><img src="file:///${path.join(OUT, id + '.png').replace(/\\/g, '/')}"><figcaption>${under}</figcaption></figure>`).join('<div class="arrow">›</div>') +
    '</div></div>';
  const html = `<!doctype html><meta charset="utf-8"><style>
    @font-face{font-family:'Inter';font-weight:100 900;src:url('file:///${path.join(ROOT, 'fonts', 'inter-latin.woff2').replace(/\\/g, '/')}') format('woff2')}
    body{margin:0;background:#f7f4ef;font:15px/1.45 Inter,sans-serif;color:#1f1d1b;width:${w}px}
    .row{padding:22px 24px 26px;border-top:1px solid #e6dfd6}
    .row:first-child{border:0}
    h2{margin:0 0 4px;font-size:19px;font-weight:800;letter-spacing:-.01em}
    p{margin:0 0 10px;color:#6b655e;font-size:13.5px}
    .fr{display:flex;align-items:center;gap:10px}
    figure{margin:0;width:${f}px}
    img{display:block;width:${f}px}
    figcaption{margin-top:4px;text-align:center;font-size:12.5px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#6b655e}
    .arrow{font-size:26px;color:#c3bbb0;padding-bottom:18px}
  </style>${MOTION.map(row).join('')}`;
  const file = path.join(OUT, 'sheet-week-motion.html');
  fs.writeFileSync(file, html);
  const page = await browser.newPage({ viewport: { width: w, height: 900 }, deviceScaleFactor: 2 });
  await page.goto('file:///' + file.replace(/\\/g, '/'));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(250);
  await fit(page, w);
  await page.screenshot({ path: path.join(OUT, 'sheet-week-motion.png') });
  await page.close();
  console.log('   sheet-week-motion.png');
}

const only = process.argv[2];
const changes = only ? [only] : Object.keys(SHOTS);
fs.mkdirSync(OUT, { recursive: true });
const server = await serve();
const browser = await chromium.launch(process.env.PW_CHANNEL ? { channel: process.env.PW_CHANNEL } : {});
try {
  const base = 'http://127.0.0.1:' + server.address().port;
  for (const change of changes) {
    console.log(change);
    for (const spec of SHOTS[change]) await shot(browser, base, change, spec);
    await sheet(browser, change, SHOTS[change]);
    if (change === 'week') {
      for (const r of MOTION) for (const [id, , how, ms] of r.frames) await motionShot(browser, base, id, how, ms);
      await motionSheet(browser);
    }
  }
} finally {
  await browser.close();
  server.close();
}

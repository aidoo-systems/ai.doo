// Runs the /stamps/ page's own script against a stand-in page, on a clock the test turns by hand,
// for tests/test_stamps_demo.py.
//
//   node tests/stamps_page_driver.cjs '<query>' '<steps>' '<options>'
//
// The page's body is parsed into a small element tree (enough of the DOM for the script: ids,
// classes, descendant selectors, hidden, text, classList and style), and card.js and printed.js
// run as they are. <steps> is a JSON array of ["tick", ms], ["tap"], ["pause"] (the Pause
// button), ["hide"] / ["show"] (the tab) and ["look", label]; each look records what the page
// shows then. <options> may set {"still": true} for prefers-reduced-motion.

const fs = require("fs");
const path = require("path");
const vm = require("vm");

const ROOT = path.join(__dirname, "..");
const html = fs.readFileSync(path.join(ROOT, "stamps", "index.html"), "utf8");
const query = JSON.parse(process.argv[2] || "{}");
const steps = JSON.parse(process.argv[3] || "[]");
const options = JSON.parse(process.argv[4] || "{}");

// --- the clock -----------------------------------------------------------------------------
let now = 1000;
let timers = [];
let timerId = 0;
let frames = [];
function setTimeout(fn, ms) {
  timerId += 1;
  timers.push({ id: timerId, at: now + Math.max(0, ms || 0), fn });
  return timerId;
}
function clearTimeout(id) {
  timers = timers.filter((t) => t.id !== id);
}
function requestAnimationFrame(fn) {
  frames.push(fn);
  return frames.length;
}
function advance(ms) {
  const end = now + ms;
  while (true) {
    const nextFrame = Math.floor(now / 16) * 16 + 16;
    const due = timers.reduce((m, t) => (t.at < m ? t.at : m), Infinity);
    const step = Math.min(nextFrame, due);
    if (step > end) break;
    now = step;
    if (due === step) {
      const t = timers.filter((x) => x.at === step).sort((a, b) => a.id - b.id)[0];
      clearTimeout(t.id);
      t.fn();
    } else {
      const run = frames;
      frames = [];
      run.forEach((fn) => fn(now));
    }
  }
  now = end;
}

// --- a small DOM ---------------------------------------------------------------------------
const VOID = new Set(["br", "img", "input", "meta", "link", "hr", "source", "wbr"]);
class ClassList {
  constructor(el) { this.el = el; }
  get list() { return (this.el.attrs.class || "").split(/\s+/).filter(Boolean); }
  set list(v) { this.el.attrs.class = v.join(" "); }
  contains(c) { return this.list.includes(c); }
  add(...cs) { const l = this.list; cs.forEach((c) => { if (!l.includes(c)) l.push(c); }); this.list = l; }
  remove(...cs) { this.list = this.list.filter((c) => !cs.includes(c)); }
  toggle(c, on) {
    const has = this.contains(c);
    const want = on === undefined ? !has : !!on;
    if (want && !has) this.add(c);
    if (!want && has) this.remove(c);
    return want;
  }
}
function style() {
  const s = { props: {} };
  s.setProperty = (k, v) => { s.props[k] = v; };
  return s;
}
function ctx2d(canvas) {
  return {
    canvas,
    drawImage() {},
    fillText() {},
    putImageData() {},
    getImageData: (x, y, w, h) => ({ data: new Uint8ClampedArray(w * h * 4) }),
  };
}
class El {
  constructor(tag, attrs) {
    this.tagName = tag.toUpperCase();
    this.attrs = attrs || {};
    this.children = [];
    this.parentNode = null;
    this.text = "";
    this.style = style();
    this.classList = new ClassList(this);
    this.dataset = {};
    this.hidden = "hidden" in this.attrs;
    this.listeners = {};
    this.offsetLeft = 0; this.offsetTop = 0; this.offsetWidth = 40; this.offsetHeight = 40;
    this.offsetParent = null; this.clientWidth = 240; this.clientHeight = 240;
  }
  get id() { return this.attrs.id || ""; }
  get className() { return this.attrs.class || ""; }
  set className(v) { this.attrs.class = v; }
  get firstChild() { return this.children[0] || null; }
  get lastChild() { return this.children[this.children.length - 1] || null; }
  get textContent() { return this.text + this.children.map((c) => c.textContent).join(""); }
  set textContent(v) { this.children.forEach((c) => (c.parentNode = null)); this.children = []; this.text = String(v); }
  set innerHTML(v) { this.textContent = ""; parseInto(this, v); }
  insertAdjacentHTML(where, v) { parseInto(this, v); }
  appendChild(c) { if (c.parentNode) c.remove(); c.parentNode = this; this.children.push(c); return c; }
  insertBefore(c, ref) {
    if (c.parentNode) c.remove();
    const i = ref ? this.children.indexOf(ref) : -1;
    c.parentNode = this;
    if (i < 0) this.children.push(c); else this.children.splice(i, 0, c);
    return c;
  }
  remove() { if (this.parentNode) { const p = this.parentNode; p.children = p.children.filter((x) => x !== this); this.parentNode = null; } }
  cloneNode(deep) {
    const c = new El(this.tagName.toLowerCase(), Object.assign({}, this.attrs));
    c.text = this.text; c.hidden = this.hidden;
    if (this.tagName === "CANVAS") { c.width = this.width; c.height = this.height; }
    if (deep) this.children.forEach((k) => c.appendChild(k.cloneNode(true)));
    return c;
  }
  removeAttribute(k) { delete this.attrs[k]; if (k === "hidden") this.hidden = false; }
  addEventListener(type, fn) { (this.listeners[type] = this.listeners[type] || []).push(fn); }
  getContext() { return ctx2d(this); }
  descendants() { const out = []; const walk = (e) => e.children.forEach((k) => { out.push(k); walk(k); }); walk(this); return out; }
  querySelectorAll(sel) { return this.descendants().filter((e) => matches(e, sel, this)); }
  querySelector(sel) { return this.querySelectorAll(sel)[0] || null; }
}
function compound(e, part) {
  const m = part.match(/^([a-z0-9]*)((?:[#.][\w-]+)*)$/i);
  if (!m) throw new Error("selector not supported: " + part);
  if (m[1] && e.tagName !== m[1].toUpperCase()) return false;
  const bits = m[2].match(/[#.][\w-]+/g) || [];
  return bits.every((b) => (b[0] === "#" ? e.id === b.slice(1) : e.classList.contains(b.slice(1))));
}
function matches(e, sel, scope) {
  return sel.split(",").some((one) => {
    const parts = one.trim().split(/\s+/);
    if (!compound(e, parts[parts.length - 1])) return false;
    let i = parts.length - 2;
    for (let p = e.parentNode; p && i >= 0 && p !== scope; p = p.parentNode) if (compound(p, parts[i])) i -= 1;
    return i < 0;
  });
}
function parseInto(root, src) {
  src = src.replace(/<!--[\s\S]*?-->/g, "");
  const re = /<\/?([a-zA-Z][\w-]*)((?:\s+[^\s=>/]+(?:="[^"]*")?)*)\s*(\/?)>|([^<]+)/g;
  let cur = root, m;
  while ((m = re.exec(src))) {
    if (m[4] !== undefined) { if (m[4].trim()) cur.appendChild(Object.assign(new El("#text"), { text: m[4] })); continue; }
    const tag = m[1].toLowerCase();
    if (m[0][1] === "/") { if (cur !== root) cur = cur.parentNode; continue; }
    const attrs = {};
    (m[2].match(/[^\s=]+(?:="[^"]*")?/g) || []).forEach((a) => {
      const k = a.split("=")[0];
      attrs[k] = a.includes("=") ? a.slice(k.length + 2, -1) : "";
    });
    const el = new El(tag, attrs);
    cur.appendChild(el);
    if (!VOID.has(tag) && !m[3]) cur = el;
  }
}

const bodySrc = html.slice(html.indexOf("<body"), html.indexOf("<script"));
const body = new El("body");
parseInto(body, bodySrc.replace(/^<body[^>]*>/, ""));
const docListeners = {};
const document = {
  hidden: false,
  body,
  documentElement: { style: style() },
  getElementById: (id) => body.querySelector("#" + id),
  querySelector: (s) => body.querySelector(s),
  querySelectorAll: (s) => body.querySelectorAll(s),
  createElement: (t) => new El(t),
  createTextNode: (t) => Object.assign(new El("#text"), { text: t }),
  addEventListener: (type, fn) => { (docListeners[type] = docListeners[type] || []).push(fn); },
};
class Image {
  constructor() { this.complete = true; this.attrs = {}; }
  cloneNode() { return new El("img"); }
}
function ImageData(data, w, h) { this.data = data; this.width = w; this.height = h; }

const sandbox = {
  document,
  location: { search: "?" + new URLSearchParams(query).toString() },
  URLSearchParams,
  setTimeout,
  clearTimeout,
  requestAnimationFrame,
  performance: { now: () => now },
  Date: { now: () => now },
  Image,
  ImageData,
  matchMedia: () => ({ matches: !!options.still }),
  Uint8ClampedArray,
  Math,
  console,
};
sandbox.window = sandbox;
sandbox.self = sandbox;
vm.createContext(sandbox);
vm.runInContext(fs.readFileSync(path.join(ROOT, "stamps", "card.js"), "utf8"), sandbox);
vm.runInContext(fs.readFileSync(path.join(ROOT, "stamps", "printed.js"), "utf8"), sandbox);
// The printed strip's pixels aren't under test here: a blank strip of the right size keeps it quick
sandbox.PrintedCard.render = (o, w, h) => ({ data: new Uint8ClampedArray(w * h * 4) });
const pageScript = html.slice(html.lastIndexOf("<script>") + 8, html.lastIndexOf("</script>"));
vm.runInContext(pageScript, sandbox);

// --- what the page shows -------------------------------------------------------------------
const $ = (id) => document.getElementById(id);
function look(label) {
  const shown = (id) => !$(id).hidden;
  const wallet = $("vWallet").querySelector(".pass");
  const held = body.querySelector("#tCam .held");
  return {
    label,
    t: now,
    cap: $("caption").dataset.cap,
    view: ["vCamera", "vPage", "vWallet"].find(shown) || null,
    dots: !$("dots").hidden,
    staffIn: $("stage").classList.contains("staffin"),
    till: ["tCam", "tSheet", "tDone"].find(shown) || null,
    status: $("tStatus").textContent,
    tCount: $("tCount").textContent,
    tBig: $("tBig").textContent,
    note: $("note").classList.contains("show") ? $("noteText").textContent : null,
    day: $("day").classList.contains("show") ? $("day").textContent : null,
    dayDone: $("day").classList.contains("done"),
    count: wallet.querySelector(".pass-count .now") ? wallet.querySelector(".pass-count .now").textContent : null,
    reward: wallet.querySelector(".pass-field span") ? wallet.querySelector(".pass-field span").textContent : null,
    waiting: wallet.querySelectorAll(".strip .land.wait").length,
    landing: wallet.querySelectorAll(".strip .land").length,
    lit: wallet.querySelectorAll(".strip .lit.on").length,
    seen: $("vCamera").classList.contains("seen"),
    held: held ? { transform: held.style.transform || "", count: (held.querySelector(".pass-count .now") || {}).textContent || null } : null,
    aimColour: (body.querySelector("#tCam .aim").style.props["--c"]) || null,
    aimWidth: body.querySelector("#tCam .aim").style.width || null,
    frames: frames.length,
    pause: $("pause").textContent,
    paused: $("stage").classList.contains("paused"),
    bar: $("bar").classList.contains("show"),
    dayInk: document.documentElement.style.props["--dayInk"],
    dayDoneInk: document.documentElement.style.props["--dayDoneInk"],
  };
}

const looks = [];
for (const [kind, arg] of steps) {
  if (kind === "tick") advance(arg);
  else if (kind === "tap") (($("stage").listeners.click) || []).forEach((fn) => fn({}));
  else if (kind === "pause") $("pause").onclick();
  else if (kind === "hide" || kind === "show") {
    document.hidden = kind === "hide";
    (docListeners.visibilitychange || []).forEach((fn) => fn({}));
  } else if (kind === "look") looks.push(look(arg));
  else throw new Error("unknown step " + kind);
}
process.stdout.write(JSON.stringify({ looks }));

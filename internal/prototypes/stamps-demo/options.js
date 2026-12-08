// P2.1r mocks: the three changes the feed cut made to the stamps video, tried inside the real
// demo at /stamps/. Loaded into the demo page by shots.mjs, which drives the demo's own clock
// (scripts/promo-video/clock.js) and screenshots each option.
//
// Nothing here is a drawing of the demo: it is the demo, with each option's code laid over it,
// mostly lifted from scripts/promo-video/stamps.html on item/stamps-video-look (PR #161), so a
// still shows what the build would actually look like.
//
//   change 1, the sign scan:   scan('A' | 'B' | 'C')
//   change 2, the till camera: till('A' | 'B' | 'C')
//   change 3, the week:        week('A' | 'B' | 'C')
window.MOCK = (function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); };
  function clamp(x) { return x < 0 ? 0 : x > 1 ? 1 : x; }
  function out3(x) { x = clamp(x); return 1 - Math.pow(1 - x, 3); }
  function css(text) {
    var s = document.createElement("style");
    s.textContent = text;
    document.head.appendChild(s);
  }
  // iOS's own lock-on: four yellow corners hugging the code
  var BRK = [
    ".brk{position:absolute;inset:-6px;opacity:0}",
    ".brk i{position:absolute;width:12px;height:12px;border:2.4px solid #ffd60a}",
    ".brk i:nth-child(1){left:0;top:0;border-right:0;border-bottom:0;border-top-left-radius:4px}",
    ".brk i:nth-child(2){right:0;top:0;border-left:0;border-bottom:0;border-top-right-radius:4px}",
    ".brk i:nth-child(3){left:0;bottom:0;border-right:0;border-top:0;border-bottom-left-radius:4px}",
    ".brk i:nth-child(4){right:0;bottom:0;border-left:0;border-top:0;border-bottom-right-radius:4px}",
  ].join("\n");

  // ------------------------------------------------------------------ change 1: the sign scan
  // A and B: the feed cut's Camera app (viewfinder() and aim() in stamps.html), the demo's own
  // sign, QR and pill moved into a counter scene. B trims the Camera chrome and stands the sign
  // bigger, because the demo's phone is smaller on a page than it is in a 9:16 frame.
  // C: today's flat sign, with only the lock-on and iOS's pill added.
  var VF = null;
  function viewfinder() {
    var cam = $("vCamera"), sign = cam.querySelector(".sign"), pill = $("pill");
    css([
      "@font-face{font-family:'Bricolage Grotesque';font-weight:200 800;src:url('/fonts/bricolage-grotesque-latin.woff2') format('woff2')}",
      "#vCamera{padding:0;background:#000}",
      ".fc{position:absolute;left:0;top:0;width:232px;height:484px;transform:scale(1.1983);transform-origin:0 0;overflow:hidden}",
      ".fc .sc{position:absolute;inset:0;overflow:hidden;background:linear-gradient(180deg,#d9cbb6 0%,#c8b59c 45%,#b49d82 62%)}",
      ".fc .lt{position:absolute;inset:0;background:radial-gradient(70% 50% at 70% 10%,rgba(255,240,215,.45),transparent 70%)}",
      ".fc .shelf{position:absolute;left:-10%;right:-10%;top:17%;height:9px;background:#7a5a40;filter:blur(2.5px);box-shadow:0 6px 10px rgba(60,40,20,.25)}",
      ".fc .jar{position:absolute;border-radius:6px 6px 4px 4px;filter:blur(3px)}",
      ".fc .counter{position:absolute;left:0;right:0;top:56%;bottom:0;background:linear-gradient(180deg,#8a6446 0%,#6e4c33 8%,#5a3d29 100%)}",
      '.fc .counter::before{content:"";position:absolute;left:0;right:0;top:0;height:3px;background:rgba(255,230,200,.35)}',
      ".fc .blur{position:absolute;filter:blur(2.2px)}",
      ".fc .grain{position:absolute;inset:0;opacity:.16;mix-blend-mode:multiply;background:url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='160' height='160'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/></filter><rect width='160' height='160' filter='url(%23n)'/></svg>\")}",
      ".fc .stand{position:absolute;left:50%;top:56%;width:0;height:0}",
      ".fc .shadow{position:absolute;left:-58px;top:-6px;width:126px;height:16px;border-radius:50%;background:rgba(30,18,8,.55);filter:blur(6px)}",
      // the demo's sign, framed: the frame is a border, the sign itself the mat
      ".fc .sign{position:absolute;left:-59px;bottom:-2px;width:118px !important;height:162px;margin:0;border:6px solid #2b2420;border-radius:3px;background:#fbfaf7;overflow:visible;transform-origin:50% 100%;display:flex;flex-direction:column;align-items:center;padding:6px 6px 0;color:var(--brand);box-shadow:0 8px 14px rgba(30,18,8,.35)}",
      '.fc .sign::before{content:"";position:absolute;inset:3px;border:1px solid color-mix(in srgb,var(--brand) 45%,#fff);border-radius:3px;pointer-events:none}',
      ".fc .sign-top{background:none;color:var(--brand);padding:0;font:800 9.5px/1.1 'Bricolage Grotesque',Inter,sans-serif;letter-spacing:-.01em}",
      ".fc .sign-top .icon{width:22px;height:22px;margin:0 auto 3px;border-radius:50%;background:var(--brand);color:var(--brandInk);font-size:12px;line-height:22px;overflow:hidden}",
      ".fc .qw{position:relative;width:58px;height:58px;margin-top:6px}",
      ".fc .qw svg{width:100%;height:100%;margin:0;display:block}",
      ".fc .sign small{padding:0;margin-top:6px;font-size:5.6px;line-height:1.3;color:#555}",
      BRK,
      // the Camera app's own chrome
      ".fc .top{position:absolute;left:0;right:0;top:0;height:46px;background:rgba(0,0,0,.55)}",
      '.fc .top b{position:absolute;bottom:9px;width:16px;height:16px;border-radius:50%;border:1.6px solid rgba(255,255,255,.85)}',
      ".fc .top b.l{left:16px}.fc .top b.r{right:16px}",
      ".fc .bot{position:absolute;left:0;right:0;bottom:0;height:118px;background:#000}",
      ".fc .modes{position:absolute;top:10px;left:0;right:0;display:flex;justify-content:center;gap:14px;font:600 9.5px Inter,sans-serif;letter-spacing:.06em;color:rgba(255,255,255,.75)}",
      ".fc .y{color:#ffd60a}",
      ".fc .shut{position:absolute;left:89px;top:36px;width:54px;height:54px;border-radius:50%;border:3.5px solid #fff;padding:3px}",
      '.fc .shut::after{content:"";display:block;width:100%;height:100%;border-radius:50%;background:#fff}',
      ".fc .last{position:absolute;left:22px;top:48px;width:30px;height:30px;border-radius:6px;background:linear-gradient(135deg,#a58a6c,#4b3626)}",
      ".fc .flip{position:absolute;right:22px;top:48px;width:30px;height:30px;border-radius:50%;background:#2a2a2a}",
      ".fc .zoom{position:absolute;left:76px;bottom:128px;display:flex;gap:5px;padding:3px;border-radius:999px;background:rgba(0,0,0,.3)}",
      ".fc .zoom span{width:24px;height:24px;border-radius:50%;background:rgba(0,0,0,.45);color:#fff;font:700 8.5px/24px Inter,sans-serif;text-align:center}",
      ".fc .zoom span.y{color:#ffd60a;font-size:9.5px}",
      // the demo's pill, as iOS draws it over a code it has found
      ".fc .pill{position:absolute;left:0;right:0;bottom:166px;width:max-content;margin:auto;display:flex;align-items:center;gap:6px;padding:7px 12px 7px 8px;font-size:11px;white-space:nowrap}",
      '.fc .pill::before{content:"";width:15px;height:15px;border-radius:50%;background:#111;box-shadow:inset 0 0 0 3.5px #111,inset 0 0 0 5px #ffd60a}',
    ].join("\n"));
    var fc = document.createElement("div");
    fc.className = "fc";
    fc.innerHTML = '<div class="sc"><div class="lt"></div><div class="shelf"></div>' +
      '<div class="jar" style="left:8%;top:6%;width:22px;height:30px;background:#e9dcc6"></div>' +
      '<div class="jar" style="left:20%;top:8%;width:18px;height:26px;background:#5a7a6a"></div>' +
      '<div class="jar" style="left:74%;top:5%;width:26px;height:34px;background:#f1e6d3"></div>' +
      '<div class="counter"></div>' +
      '<svg class="blur" style="left:72%;top:45%;width:42px;height:58px" viewBox="0 0 42 58"><path d="M5 6h32l-4 50H9z" fill="#f4efe6"/><rect x="3" y="1" width="36" height="8" rx="3" fill="#2a2320"/><rect x="8" y="22" width="26" height="16" fill="var(--brand)"/></svg>' +
      '<svg class="blur" style="left:6%;top:49%;width:52px;height:30px" viewBox="0 0 52 30"><ellipse cx="26" cy="24" rx="26" ry="6" fill="#efe9df"/><rect x="6" y="2" width="40" height="20" rx="8" fill="#c9884f"/></svg>' +
      '<div class="stand"><div class="shadow"></div></div><div class="grain"></div></div>' +
      '<div class="top"><b class="l"></b><b class="r"></b></div>' +
      '<div class="zoom"><span>.5</span><span class="y">1×</span><span>2</span></div>' +
      '<div class="bot"><div class="modes"><span>VIDEO</span><span class="y">PHOTO</span><span>PORTRAIT</span></div><div class="last"></div><div class="shut"></div><div class="flip"></div></div>';
    var qr = sign.querySelector("svg"), qw = document.createElement("div");
    qw.className = "qw";
    qr.parentNode.insertBefore(qw, qr);
    qw.appendChild(qr);
    qw.insertAdjacentHTML("beforeend", '<div class="brk"><i></i><i></i><i></i><i></i></div>');
    fc.querySelector(".stand").appendChild(sign);
    fc.insertBefore(pill, fc.querySelector(".bot"));
    cam.appendChild(fc);
    VF = { sc: fc.querySelector(".sc"), sign: sign, brk: qw.querySelector(".brk") };
  }
  // u: seconds into the camera beat. The phone comes round to face the sign in its first 0.9 s;
  // the corners lock on at 0.7, before the demo shows the pill at 0.9; the hand never quite stops.
  function aim(u) {
    if (!VF) return;
    var a = out3(u / 0.9), k = out3((u - 0.7) / 0.16), w = Math.max(0, u);
    VF.sign.style.transform = "translate(" + ((1 - a) * 16 + 1.2 * Math.sin(w * 2.1)) + "px," + (0.8 * Math.sin(w * 2.9 + 1)) + "px) " +
      "perspective(520px) rotateY(" + (-26 + 9 * a) + "deg) rotateZ(" + (-2.6 + 1.6 * a) + "deg) scale(" + (0.86 + 0.14 * a) + ")";
    VF.sc.style.filter = "blur(" + (1.1 * (1 - a)) + "px)";
    VF.brk.style.opacity = k;
    VF.brk.style.transform = "scale(" + (1.3 - 0.3 * k) + ")";
  }

  function scan(opt) {
    if (opt === "C") {
      // today's sign and ground, with the lock-on and iOS's pill
      var sign = document.querySelector(".sign"), qr = sign.querySelector("svg");
      var qw = document.createElement("div");
      qw.className = "qw";
      qr.parentNode.insertBefore(qw, qr);
      qw.appendChild(qr);
      qw.insertAdjacentHTML("beforeend", '<div class="brk"><i></i><i></i><i></i><i></i></div>');
      css([
        ".qw{position:relative;width:96px;height:96px;margin:10px auto 2px}",
        ".qw svg{width:100%;height:100%;margin:0;display:block}",
        BRK.replace(/inset:-6px/, "inset:-9px").replace(/width:12px;height:12px/, "width:17px;height:17px").replace(/2\.4px/g, "3px"),
        ".brk{opacity:1 !important}",
        '.pill{display:flex;align-items:center;gap:7px;padding:9px 16px 9px 11px}',
        '.pill::before{content:"";width:18px;height:18px;border-radius:50%;background:#111;box-shadow:inset 0 0 0 4px #111,inset 0 0 0 6px #ffd60a}',
      ].join("\n"));
      return function () {};
    }
    viewfinder();
    if (opt === "B") css([
      // closer in: the same shot, cropped tighter on the sign, with the Camera's bottom chrome gone
      ".fc .bot,.fc .zoom{display:none}",
      ".fc .sc{transform:scale(1.46);transform-origin:50% 39%}",
      ".fc .pill{bottom:46px}",
    ].join("\n"));
    return aim;
  }

  // ------------------------------------------------------------- change 2: the till's camera
  // A and B: the feed cut's staff scan (staffcam() and aimStaff() in stamps.html): the customer's
  // phone held up with their own Wallet pass, the till's corners closing on its code and turning
  // yellow. B drops the phone's body so the pass itself fills the view.
  // C: today's white card in the camera, with only the corners closing and turning yellow.
  var SF = null;
  function staffcam(opt) {
    var cam = $("tCam"), screen = cam.parentNode;
    css(".sfc{z-index:5;opacity:0}.sfc .cam{display:block}" +
      ".sfc .held{position:absolute;left:0;top:0;width:262px;padding:46px 8px 0;height:540px;background:#0c0c0e;border-radius:38px;box-shadow:0 0 0 5px #1d1d20,0 14px 30px rgba(0,0,0,.6)}" +
      ".sfc .held .pass{width:246px}.sfc .shade{position:absolute;inset:0;background:radial-gradient(90% 70% at 50% 50%,transparent 55%,rgba(0,0,0,.45))}" +
      (opt === "B" ? ".sfc .held{background:none;box-shadow:none;padding:0;height:auto;width:246px;border-radius:0}" : ""));
    var ov = cam.cloneNode(true);
    ov.removeAttribute("id");
    ov.hidden = false;
    ov.classList.add("sfc");
    ov.querySelector(".seen").remove();
    ov.querySelector(".status").textContent = "Point the camera at the card";
    screen.insertBefore(ov, screen.querySelector(".island"));
    SF = { ov: ov, cam: ov.querySelector(".cam"), aim: ov.querySelector(".aim"), held: null, s: opt === "B" ? 0.92 : 0.62 };
  }
  function holdUp() {
    var pass = document.querySelector("#vWallet .pass");
    if (!pass) return false;
    var held = document.createElement("div");
    held.className = "held";
    held.appendChild(pass.cloneNode(true));
    // a clone keeps no canvas pixels: copy the printed strip across
    var from = pass.querySelectorAll("canvas"), to = held.querySelectorAll("canvas");
    for (var i = 0; i < to.length; i++) to[i].getContext("2d").drawImage(from[i], 0, 0);
    SF.cam.insertBefore(held, SF.aim);
    SF.cam.insertAdjacentHTML("beforeend", '<div class="shade"></div>');
    // where the pass's code sits in the held phone, measured untransformed
    var code = held.querySelector(".code"), x = 0, y = 0;
    for (var el = code; el && el !== held; el = el.offsetParent) { x += el.offsetLeft; y += el.offsetTop; }
    SF.qx = x + code.offsetWidth / 2; SF.qy = y + code.offsetHeight / 2; SF.qw = code.offsetWidth;
    held.style.left = SF.cam.clientWidth / 2 - SF.qx + "px";
    held.style.top = SF.cam.clientHeight / 2 - SF.qy + "px";
    held.style.transformOrigin = SF.qx + "px " + SF.qy + "px";
    SF.held = held;
    return true;
  }
  // u: seconds into the first visit; T: when the thumb taps +1
  function aimStaff(u, T) {
    if (!SF) return;
    var on = u >= 0 && u < T;
    SF.ov.style.opacity = on ? 1 - clamp((u - (T - 0.2)) / 0.12) : 0;
    if (!on || (!SF.held && !holdUp())) return;
    var a = out3(u / 0.75), k = out3((u - 0.6) / 0.18), s = SF.s;
    SF.held.style.transform = "translate(" + ((1 - a) * -22 + 1.5 * Math.sin(u * 2.4)) + "px," + ((1 - a) * 40 + Math.sin(u * 3.1)) + "px) " +
      "rotate(" + (-11 + 7 * a) + "deg) scale(" + s + ")";
    SF.held.style.filter = "blur(" + (1.2 * (1 - a)) + "px)";
    var full = SF.cam.clientWidth * 0.66, tight = SF.qw * s + 22;
    SF.aim.style.width = full + (tight - full) * k + "px";
    SF.aim.style.setProperty("--c", "rgba(255," + Math.round(255 - 41 * k) + "," + Math.round(255 - 245 * k) + "," + (0.87 + 0.13 * k) + ")");
  }

  function till(opt) {
    if (opt === "C") return function (u) {
      // the corners close on the card the demo already shows, and turn yellow
      var aimEl = $("tCam").querySelector(".aim"), cam = $("tCam").querySelector(".cam");
      var seen = cam.querySelector(".seen"), k = out3((u - 0.6) / 0.18);
      var full = cam.clientWidth * 0.66, tight = seen.offsetWidth + 16;
      aimEl.style.width = full + (tight - full) * k + "px";
      aimEl.style.setProperty("--c", "rgba(255," + Math.round(255 - 41 * k) + "," + Math.round(255 - 245 * k) + "," + (0.87 + 0.13 * k) + ")");
    };
    staffcam(opt);
    return aimStaff;
  }

  // ------------------------------------------------------------------- change 3: the week
  // The feed cut's week (skipWeek() and week() in stamps.html), moved into the demo: the last
  // visit's pass is reworked so stamps 2 to 8 land one by one on the week's beat. The options are
  // where the week shows: A a day pill under the phone, B on the lock-screen note, C not at all.
  var W = { first: 0.2, gap: 0.2, need: 8 };
  W.lit = W.first + W.gap * (W.need - 2) + 0.3;
  var WK = null;
  function dayName(i, need) { return ["Tue", "Wed", "Thu", "Fri"][Math.min(3, Math.floor(i * 4 / need))]; }
  function fastForward() {
    var empty = document.querySelector("#vWallet .strip canvas");   // the card as it stood on its first visit
    var st = $("stage"), cap = $("caption");
    for (var k = 0; cap.dataset.cap !== "4" && k < 20; k++) st.click();
    var pass = document.querySelector("#vWallet .pass"), strip = pass.querySelector(".strip"), base = strip.querySelector("canvas");
    var P = window.PrintedCard, w = P.STRIP_WIDTH, h = P.STRIP_HEIGHT, b = P.boxes(W.need, w, h, false), r = b.radius + 2;
    var have = W.need - strip.querySelectorAll(".land").length;   // stamps the base already shows
    var one = document.createElement("canvas"), g = one.getContext("2d");
    one.width = w; one.height = h;
    g.drawImage(base, 0, 0);
    var lands = [];
    for (var i = 1; i < have; i++) {
      var c = b.centres[i], land = document.createElement("canvas");
      land.width = land.height = Math.ceil(2 * r);
      land.getContext("2d").drawImage(base, c[0] - r, c[1] - r, 2 * r, 2 * r, 0, 0, 2 * r, 2 * r);
      g.clearRect(c[0] - r, c[1] - r, 2 * r, 2 * r);
      g.drawImage(empty, c[0] - r, c[1] - r, 2 * r, 2 * r, c[0] - r, c[1] - r, 2 * r, 2 * r);
      land.className = "land";
      land.style.cssText = "left:" + (c[0] - r) / w * 100 + "%;top:" + (c[1] - r) / h * 100 + "%;width:" + 2 * r / w * 100 + "%;height:" + 2 * r / h * 100 + "%";
      lands.push(land);
    }
    one.className = base.className;
    strip.replaceChild(one, base);
    var rest = strip.querySelectorAll(".land"), after = rest[0] || null;
    lands.forEach(function (l) { strip.insertBefore(l, after); });
    strip.querySelectorAll(".land").forEach(function (l, i) { l.style.animationDelay = W.first + W.gap * i + "s"; });
    var lit = strip.querySelector(".lit");
    if (lit) {
      lit.classList.remove("on");
      lit.style.transition = "opacity .45s ease-out " + W.lit + "s";
      void lit.offsetWidth;
      lit.classList.add("on");
    }
    $("note").classList.add("show");   // the first stamp's note stays up and counts
    var count = pass.querySelector(".pass-count span"), reward = pass.querySelector(".pass-field span"), wide = 0;
    for (var n = 1; n <= W.need; n++) { count.textContent = n + " of " + W.need; count.parentNode.style.minWidth = ""; wide = Math.max(wide, count.parentNode.offsetWidth); }
    count.parentNode.style.minWidth = Math.ceil(wide) + "px";
    WK = { count: count, reward: reward, full: reward.textContent, note: $("noteText") };
  }
  function week(opt) {
    var pill = null;
    if (opt === "A") {
      // the day word under the phone, in the shop's colour, filled once the card is
      css(".stagewrap{position:relative;padding-bottom:34px}" +
        "#day{position:absolute;left:0;right:0;bottom:0;width:max-content;margin:auto;padding:4px 11px;border:1.5px solid var(--brand);border-radius:999px;font-size:13px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--brand);opacity:0;transition:none}" +
        "#day.done{background:var(--brand);color:#fff}");
      pill = document.createElement("div");
      pill.id = "day";
      document.querySelector(".stagewrap").appendChild(pill);
    }
    fastForward();
    // The fast-forward borrows the demo's last beat to get at its pass, so put the beat back as
    // the build's would be: the week lands under the stamp's own caption, and the full card's
    // caption waits for the card to light.
    var cap = $("caption");
    cap.dataset.cap = "3";
    cap.firstChild.textContent = "The stamp lands on their phone";
    Array.prototype.forEach.call(document.querySelectorAll("#dots i"), function (d, n) { d.className = n <= 3 ? "on" : ""; });
    // u: seconds since the fast-forward. A stamp counts once its press is home, 0.15 s in.
    return function (u) {
      if (!WK || u < 0) return;
      var n = 1;
      for (var i = 1; i < W.need; i++) if (u >= W.first + W.gap * (i - 1) + 0.15) n = i + 1;
      var d = n > 1 ? dayName(n - 2, W.need - 1) : "";
      WK.count.textContent = n + " of " + W.need;
      WK.reward.textContent = n < W.need ? (W.need - n) + " more for a free coffee." : WK.full;
      WK.note.textContent = (opt === "B" && d ? d + " · " : "") + n + " of " + W.need + " stamps";
      if (pill) {
        var since = u - (W.first + W.gap * (n - 2) + 0.15);
        var fresh = n > 1 && (n === 2 || d !== dayName(n - 3, W.need - 1)) ? clamp(since / 0.18) : 1;
        if (d) pill.textContent = d;
        pill.style.opacity = d ? 1 : 0;
        pill.style.transform = "scale(" + (1.18 - 0.18 * out3(fresh)) + ")";
        pill.classList.toggle("done", n === W.need);
      }
    };
  }

  // Clicks the demo on to beat `n` (one click is one beat; the demo starts on beat 0).
  function toBeat(n) { for (var i = 0; i < n; i++) $("stage").click(); }

  return { scan: scan, till: till, week: week, toBeat: toBeat };
})();

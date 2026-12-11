// Comic-book effects over a clip with its subject cut out: moving words, solid shapes, a travelling
// line and circles round things. Everything about one particular shot is in shot.js; this file draws it.
// render(t) draws one picture for any time t. Same t, same picture.
import { W, H, DUR, VOICE, COLORS, WORDS, BURSTS, SWIPES, LINE, CIRCLES, POSTER, HITS, LOOK } from './shot.js';

const { INK, PINK, CYAN, YELLOW, WHITE, VIOLET } = COLORS;
let FPS, FRAMES, PLACE;
const TAU = Math.PI * 2;

/* ---------- helpers ---------- */
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const mix = (a, b, k) => a + (b - a) * k;
const span = (t, a, b) => clamp((t - a) / (b - a));
const inOut = k => k < .5 ? 4 * k * k * k : 1 - (-2 * k + 2) ** 3 / 2;
const out = k => 1 - (1 - k) ** 3;
const into = k => k * k * k;
const back = (k, s = 2.2) => 1 + (s + 1) * (k - 1) ** 3 + s * (k - 1) ** 2;
const rand = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const twos = t => Math.floor(t * 12);          // drawn things redraw 12 times a second, like hand animation
const make = (w = W, h = H) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };

export const canvas = make()[0];
const screen = canvas.getContext('2d');
const [stage, ctx] = make(), [man, manCtx] = make(), [lines, lineCtx] = make(), [tint, tintCtx] = make();
const [red, redCtx] = make(), [blue, blueCtx] = make();

/* ---------- pictures ---------- */
let frames, mattes, head, dotsPink, dotsCyan, flatDots;
const load = src => new Promise((done, fail) => { const im = new Image(); im.onload = () => done(im); im.onerror = () => fail(new Error(src)); im.src = src; });
const many = (dir, ext) => Promise.all(Array.from({ length: FRAMES }, (_, i) => load(`assets/${dir}/${String(i).padStart(3, '0')}.${ext}`)));

/* printing dots that grow towards one corner */
function dotField(color, cx, cy, reach, gap = 22, most = 8.5) {
  const [pic, c] = make();
  c.fillStyle = color;
  for (let row = 0, y = 0; y < H + gap; y += gap * .866, row++) {
    for (let x = (row % 2) * gap / 2; x < W + gap; x += gap) {
      const r = most * clamp(1 - Math.hypot(x - cx, y - cy) / reach);
      if (r > .7) { c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); }
    }
  }
  return pic;
}

export const ready = (async () => {
  const fonts = [['Comic', 'anton.woff2'], ['Slant', 'Montserrat-BlackItalic.otf']];
  await Promise.all(fonts.map(async ([name, file]) => document.fonts.add(await new FontFace(name, `url(assets/fonts/${file})`).load())));
  const info = await fetch('assets/track.json').then(r => r.json());
  ({ fps: FPS, frames: FRAMES, head } = info);
  const k = Math.max(W / info.width, H / info.height);       // the clip fills the picture
  PLACE = [(W - info.width * k) / 2, (H - info.height * k) / 2, info.width * k, info.height * k];
  head = head.map(([x, y, w]) => [x * k + PLACE[0], y * k + PLACE[1], w * k]);
  [frames, mattes] = await Promise.all([many('frames', 'jpg'), many('matte', 'png')]);
  dotsPink = dotField(PINK, -40, H + 40, 900);
  dotsCyan = dotField(CYAN, W + 40, -40, 760);
  flatDots = dotField(VIOLET, W / 2, H * 1.25, 1700, 34, 17);
  for (let t = 0; t < DUR; t += 1) render(t);                // warm up fonts and filters
})();

/* ================= words ================= */
/* slams in, holds while creeping bigger, snaps away */
function pop(t, from, to, inTime = .2) {
  if (t < from || t >= to) return null;
  const a = span(t, from, from + inTime), b = into(span(t, to - .12, to));
  return { scale: mix(2.1, 1, back(a, 1.6)) * (1 + .05 * span(t, from, to)) * (1 - b * .75), alpha: clamp(a * 3) * (1 - b), turn: (1 - out(a)) * .22 };
}
function bigWord(c, text, x, y, size, t, from, to, { fill = WHITE, tilt = -.07 } = {}) {
  const p = pop(t, from, to);
  if (!p) return;
  c.save();
  c.translate(x, y); c.rotate(tilt + p.turn); c.transform(1, 0, -.1, 1, 0, 0); c.scale(p.scale, p.scale); c.globalAlpha = p.alpha;
  c.font = `${size}px Comic`; c.textAlign = 'center'; c.textBaseline = 'alphabetic'; c.lineJoin = 'round';
  const m = c.measureText(text), low = (m.actualBoundingBoxAscent - m.actualBoundingBoxDescent) / 2;
  c.translate(0, low);
  const slip = size * .035 + 3 + 26 * (1 - span(t, from, from + .3));       // colour plates start apart and settle
  c.fillStyle = CYAN; c.fillText(text, -slip, -slip * .35);
  c.fillStyle = PINK; c.fillText(text, slip, slip * .35);
  c.lineWidth = size * .1 + 6; c.strokeStyle = INK;
  const deep = size * .05 + 4;
  for (let i = 3; i >= 0; i--) c.strokeText(text, i * deep / 3, i * deep / 3);
  c.fillStyle = fill; c.fillText(text, 0, 0);
  c.restore();
}
/* a comic narration box */
function caption(c, text, x, y, size, t, from, to, { fill = YELLOW, tilt = -.06 } = {}) {
  const p = pop(t, from, to, .18);
  if (!p) return;
  c.save();
  c.translate(x, y); c.rotate(tilt - p.turn); c.scale(p.scale, p.scale); c.globalAlpha = p.alpha;
  c.font = `${size}px Slant`; c.textAlign = 'center'; c.textBaseline = 'middle';
  const w = c.measureText(text).width + size * .8, h = size * 1.35;
  c.fillStyle = INK; c.fillRect(-w / 2 + 12, -h / 2 + 14, w, h);
  c.fillStyle = fill; c.fillRect(-w / 2, -h / 2, w, h);
  c.lineWidth = 6; c.strokeStyle = INK; c.strokeRect(-w / 2, -h / 2, w, h);
  c.fillStyle = INK; c.fillText(text, -size * .03, size * .04);
  c.restore();
}

/* ================= solid shapes ================= */
function poly(c, pts, fill, stroke = 0) {
  c.beginPath(); pts.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); c.closePath();
  c.fillStyle = fill; c.fill();
  if (stroke) { c.lineWidth = stroke; c.strokeStyle = INK; c.lineJoin = 'miter'; c.stroke(); }
}
/* a spiky explosion shape that redraws itself */
function burst(c, x, y, r, t, from, to, fill, spikes = 15) {
  if (t < from || t >= to) return;
  const k = back(span(t, from, from + .18), 2) * (1 - into(span(t, to - .12, to))), f = twos(t);
  const pts = Array.from({ length: spikes * 2 }, (_, i) => {
    const a = i / (spikes * 2) * TAU + f * .045;
    const len = r * k * (i % 2 ? .58 + .08 * rand(i + f) : .86 + .34 * rand(i * 3 + f));
    return [x + Math.cos(a) * len, y + Math.sin(a) * len * .86];
  });
  poly(c, pts.map(([a, b]) => [a + 16, b + 18]), INK);
  poly(c, pts, fill, 7);
}
/* thin wedges rushing out from a point */
function rays(c, x, y, inner, t, color, n = 38, alpha = 1) {
  const f = twos(t);
  c.save(); c.globalAlpha = alpha;
  for (let i = 0; i < n; i++) {
    const a = (i + rand(i + f * 41) * .8) / n * TAU, w = .006 + .024 * rand(i * 7 + f), r = inner * (1 + .55 * rand(i * 13 + f));
    poly(c, [[x + Math.cos(a) * r, y + Math.sin(a) * r], [x + Math.cos(a - w) * 1900, y + Math.sin(a - w) * 1900], [x + Math.cos(a + w) * 1900, y + Math.sin(a + w) * 1900]], color);
  }
  c.restore();
}
/* slanted colour bars crossing the picture */
function bars(c, t, from, dir = 1) {
  [[PINK, 0, 330, 250], [CYAN, .05, 640, 130], [YELLOW, .1, 850, 70]].forEach(([color, lag, y, thick]) => {
    const k = span(t, from + lag, from + lag + .36);
    if (k <= 0 || k >= 1) return;
    const head = mix(-200, W + 1500, inOut(k)), tail = head - 1250;
    const px = x => dir > 0 ? x : W - x;
    poly(c, [[px(tail), y + (tail - W / 2) * -.28], [px(head), y + (head - W / 2) * -.28], [px(head - 110), y + (head - W / 2) * -.28 + thick], [px(tail - 110), y + (tail - W / 2) * -.28 + thick]], color, 7);
  });
}
/* ================= the travelling line ================= */
const PATH = (() => {
  const TRACK = LINE.points, pts = [];
  if (TRACK.length < 2) return pts;
  for (let i = 0; i < TRACK.length - 1; i++) {
    const [p0, p1, p2, p3] = [TRACK[Math.max(0, i - 1)], TRACK[i], TRACK[i + 1], TRACK[Math.min(TRACK.length - 1, i + 2)]];
    for (let s = 0; s < 24; s++) {
      const u = s / 24, at = n => .5 * (2 * p1[n] + (p2[n] - p0[n]) * u + (2 * p0[n] - 5 * p1[n] + 4 * p2[n] - p3[n]) * u * u + (3 * p1[n] - p0[n] - 3 * p2[n] + p3[n]) * u * u * u);
      pts.push({ x: at(0), y: at(1), behind: u < .5 ? p1[2] : p2[2] });
    }
  }
  let d = 0;
  pts.forEach((p, i) => { if (i) d += Math.hypot(p.x - pts[i - 1].x, p.y - pts[i - 1].y); p.d = d; });
  return pts;
})();
const LONG = PATH.length ? PATH[PATH.length - 1].d : 0;
function travelling(c, t, behind) {
  const front = inOut(span(t, ...LINE.draw)) * LONG;
  const tail = inOut(span(t, ...LINE.reel)) * LONG;
  if (front - tail < 4) return;
  c.lineCap = 'round'; c.lineJoin = 'round';
  for (const [color, wide, dx] of [[INK, 30, 7], [CYAN, 17, 0], [WHITE, 5, -2]]) {
    c.strokeStyle = color; c.lineWidth = wide;
    for (let i = 1; i < PATH.length; i++) {
      const a = PATH[i - 1], b = PATH[i];
      if (b.d < tail || a.d > front || !!b.behind !== behind) continue;
      const thin = clamp((b.d - tail) / 260, .25, 1);                       // the tail tapers
      c.lineWidth = wide * thin;
      c.beginPath(); c.moveTo(a.x + dx, a.y + dx); c.lineTo(b.x + dx, b.y + dx); c.stroke();
    }
  }
}

/* ================= circles round the things in the room ================= */
function keyed(keys, f) {
  if (f <= keys[0][0]) return keys[0].slice(1);
  for (let i = 1; i < keys.length; i++) if (f <= keys[i][0]) return keys[i - 1].slice(1).map((v, n) => mix(v, keys[i][n + 1], (f - keys[i - 1][0]) / (keys[i][0] - keys[i - 1][0])));
  return keys[keys.length - 1].slice(1);
}
function circles(c, t) {
  const f = twos(t);
  c.save(); c.lineCap = 'round'; c.lineJoin = 'round';
  CIRCLES.forEach(({ at, color, keys }, n) => {
    if (t < at) return;
    const [x, y, rx, ry] = keyed(keys, t * FPS), drawn = inOut(span(t, at, at + .34));
    const start = -2.2 + n * 1.3, turns = 1.14 * drawn, lean = (n % 2 ? 1 : -1) * .1;
    const path = () => {
      c.beginPath();
      const steps = Math.ceil(90 * turns);
      for (let i = 0; i <= steps; i++) {
        const u = i / 90, a = start + u * TAU, grow = 1 + .09 * (u - .5) + .022 * Math.sin(a * 3 + f * 2.3 + n);
        const px = Math.cos(a) * rx * grow, py = Math.sin(a) * ry * grow;
        const X = x + px * Math.cos(lean) - py * Math.sin(lean), Y = y + px * Math.sin(lean) + py * Math.cos(lean);
        i ? c.lineTo(X, Y) : c.moveTo(X, Y);
      }
    };
    c.strokeStyle = INK; c.lineWidth = 19; path(); c.stroke();
    c.strokeStyle = COLORS[color]; c.lineWidth = 9; path(); c.stroke();
  });
  c.restore();
}

/* ================= the man ================= */
function silhouette(matte, color, dx, dy) {
  tintCtx.globalCompositeOperation = 'source-over'; tintCtx.clearRect(0, 0, W, H); tintCtx.drawImage(matte, ...PLACE);
  tintCtx.globalCompositeOperation = 'source-in'; tintCtx.fillStyle = color; tintCtx.fillRect(0, 0, W, H);
  ctx.drawImage(tint, dx, dy);
}
function outline(matte, color, r) {
  tintCtx.globalCompositeOperation = 'source-over'; tintCtx.clearRect(0, 0, W, H); tintCtx.drawImage(matte, ...PLACE);
  tintCtx.globalCompositeOperation = 'source-in'; tintCtx.fillStyle = color; tintCtx.fillRect(0, 0, W, H);
  for (let i = 0; i < 20; i++) { const a = i / 20 * TAU; ctx.drawImage(tint, Math.cos(a) * r, Math.sin(a) * r); }
}

const splash = t => !!POSTER && t >= POSTER.from && t < POSTER.to;   // the flat poster moment

function words(t, front) {
  for (const { kind, front: f = false, text, at: [x, y], size, from, to, fill, tilt } of WORDS) {
    if (f !== front) continue;
    const look = {}; if (fill) look.fill = COLORS[fill]; if (tilt !== undefined) look.tilt = tilt;
    (kind === 'caption' ? caption : bigWord)(ctx, text, x, y, size, t, from, to, look);
  }
}

/* ================= one picture ================= */
export function render(t) {
  const f = clamp(Math.floor(t * FPS + 1e-4), 0, FRAMES - 1), frame = frames[f], matte = mattes[f];
  const [hx, htop, hw] = head[f], hy = htop + hw * .62;
  for (let i = f + 1; i < Math.min(FRAMES, f + 10); i++) { frames[i].decode().catch(() => {}); mattes[i].decode().catch(() => {}); }

  /* the room */
  ctx.filter = 'saturate(1.25) contrast(1.07)'; ctx.drawImage(frame, ...PLACE); ctx.filter = 'none';
  ctx.globalCompositeOperation = 'soft-light'; ctx.fillStyle = 'rgba(88,40,230,.5)'; ctx.fillRect(0, 0, W, H);
  ctx.globalCompositeOperation = 'screen'; ctx.globalAlpha = LOOK.dots; ctx.drawImage(dotsPink, 0, 0); ctx.drawImage(dotsCyan, 0, 0);
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';

  if (splash(t)) {                                // the room gives way to flat colour, then wipes back
    const gone = inOut(span(t, POSTER.to - .14, POSTER.to)), edge = mix(-420, W + 120, gone);
    ctx.save();
    ctx.beginPath(); ctx.moveTo(edge + 300, 0); ctx.lineTo(W + 20, 0); ctx.lineTo(W + 20, H); ctx.lineTo(edge, H); ctx.closePath(); ctx.clip();
    ctx.fillStyle = PINK; ctx.fillRect(0, 0, W, H);
    ctx.globalAlpha = .75; ctx.drawImage(flatDots, 0, 0); ctx.globalAlpha = 1;
    rays(ctx, hx, hy, 400, t, YELLOW, 30);
    ctx.restore();
  }

  /* shapes, circles, the far side of the line, then words, all behind him */
  for (const { at: [x, y], r, from, to, color, spikes } of BURSTS) burst(ctx, x, y, r, t, from, to, COLORS[color], spikes);
  circles(ctx, t);
  travelling(ctx, t, true);
  words(t, false);
  for (const { from, dir } of SWIPES) bars(ctx, t, from, dir);

  /* him, with colour edges slightly out of register */
  const slip = LOOK.edge + LOOK.kick * Math.max(0, ...HITS.map(([at]) => t >= at ? Math.exp((at - t) / .1) : 0));
  if (splash(t)) { outline(matte, INK, 25); outline(matte, WHITE, 15); }
  else { silhouette(matte, CYAN, -slip, -2); silhouette(matte, PINK, slip, 2); }
  manCtx.globalCompositeOperation = 'source-over'; manCtx.clearRect(0, 0, W, H);
  manCtx.filter = 'saturate(1.15) contrast(1.05) brightness(1.17)'; manCtx.drawImage(frame, ...PLACE); manCtx.filter = 'none';
  manCtx.globalCompositeOperation = 'destination-in'; manCtx.drawImage(matte, ...PLACE);
  ctx.drawImage(man, 0, 0);

  /* lines: the far side is cut away where he stands */
  lineCtx.globalCompositeOperation = 'source-over'; lineCtx.clearRect(0, 0, W, H);
  lineCtx.lineCap = 'round'; lineCtx.lineJoin = 'round';
  lineCtx.globalCompositeOperation = 'destination-out'; lineCtx.drawImage(matte, ...PLACE);
  lineCtx.globalCompositeOperation = 'source-over';
  travelling(lineCtx, t, false);
  ctx.drawImage(lines, 0, 0);

  /* in front of him */
  words(t, true);

  panel(t);
  finish(t);
}

/* the comic panel edge, drawing in at the start */
function panel(t) {
  const k = out(span(t, 0, .34));
  const q = [[30, 36], [W - 26, 24], [W - 22, H - 32], [22, H - 22]].map(([x, y]) => [mix(x < W / 2 ? -40 : W + 40, x, k), mix(y < H / 2 ? -40 : H + 40, y, k)]);
  ctx.beginPath(); ctx.rect(-60, -60, W + 120, H + 120);
  q.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.closePath();
  ctx.fillStyle = WHITE; ctx.fill('evenodd');
  ctx.beginPath(); q.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.closePath();
  ctx.lineWidth = 9; ctx.strokeStyle = INK; ctx.lineJoin = 'miter'; ctx.stroke();
}

/* hits: the picture jolts and its colours split apart for a moment */
function finish(t) {
  let split = 0, jolt = 0;
  for (const [at, size] of HITS) if (t >= at) { const k = Math.exp((at - t) / .085); split += size * k; jolt = Math.max(jolt, size * k); }
  const f = twos(t), dx = jolt > 2 ? (rand(f) - .5) * jolt * 1.3 : 0, dy = jolt > 2 ? (rand(f + 9) - .5) * jolt * 1.3 : 0;
  const zoom = 1 + jolt * .0016, w = W * zoom, h = H * zoom, x = (W - w) / 2 + dx, y = (H - h) / 2 + dy;
  screen.globalCompositeOperation = 'source-over';
  screen.fillStyle = INK; screen.fillRect(0, 0, W, H);
  if (split < 1.5) { screen.drawImage(stage, x, y, w, h); return; }
  for (const [c, pic, color] of [[redCtx, red, '#ff0000'], [blueCtx, blue, '#00ffff']]) {
    c.globalCompositeOperation = 'source-over'; c.drawImage(stage, 0, 0);
    c.globalCompositeOperation = 'multiply'; c.fillStyle = color; c.fillRect(0, 0, W, H);
  }
  screen.fillStyle = '#000'; screen.fillRect(0, 0, W, H);
  screen.globalCompositeOperation = 'lighter';
  screen.drawImage(red, x - split, y, w, h);
  screen.drawImage(blue, x + split, y, w, h);
  screen.globalCompositeOperation = 'source-over';
}

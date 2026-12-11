// Draws one frame of the video for any time t. Same t, same picture.
// One line moves through a single big world. As its front travels on (loops,
// shoots up, falls) and draws the next shape, its start shrinks along behind it
// at the same time, so no trail is left.
import * as THREE from 'three';
import { word, heart, star, knot, loops } from './shapes.js';

const gsap = window.gsap;

/* ---------- the story: edit this list to change what the tube draws and where it travels ----------
   at: where the shape sits in the world.
   via: points the line sweeps through on its way there, as [x, y, direction x, direction y].
   time: how long the journey and drawing take.
   level: true for a shape that brings its own depth (the woven knot).
   beat: true to give this one shape two heartbeats once it is drawn (one scene at most). */
const SCENES = [
  { shape: word('hello'), at: [0, 0], colors: ['#ff3d8b', '#ffa63d'], bg: '#2a0f3a' },
  { shape: heart(), at: [19, -1], colors: ['#ff2150', '#ff6aa8'], bg: '#3d0a1f', time: 2.2, beat: true, // loop the loop
    via: [[10.6, 0, 1, 0], [12.5, 1.9, 0, 1], [10.9, 3.6, -1, 0], [9.4, 1.9, 0, -1], [11.6, 0, 1, 0], [15.8, -5.4, 1, 0]] },
  { shape: word('wow'), at: [24, 23], colors: ['#2fd3ff', '#8b5cff'], bg: '#0c1f52', time: 2.5, // shoot up
    via: [[23.2, -6.4, 1, 0], [27.5, 0, 0, 1]] },
  { shape: star(), at: [43, 27], colors: ['#ffe03d', '#ff8a1a'], bg: '#3b1f06', time: 2.1,     // hop across
    via: [[34.6, 27.4, 1, 0], [38, 22.6, 1, 0]] },
  { shape: knot(), at: [45, 3], colors: ['#2dffc4', '#2f8bff'], bg: '#052f35', level: true, time: 2.8, // fall and swing
    via: [[40, 4, 0, -1]] },
  { shape: loops(), at: [65, 1], colors: ['#c6ff3d', '#ff4fd8'], bg: '#22103f', time: 2.0,     // dash along
    via: [[52, -1.6, 1, 0]] },
  { shape: word('hello'), at: [82, 15], colors: ['#ff3d8b', '#ffa63d'], bg: '#2a0f3a', time: 2.3, // swing upward
    via: [[77.4, 4.6, 0, 1]] },
];

/* ---------- one long path ---------- */
const LAYER = .2;              // how fast later strokes rise above earlier ones
const path = [];               // { x, y, z, c: [r, g, b], s: distance along the path }
const rgb = hex => [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16) / 255);
const mix = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
/* the same, but going round the colour wheel so a change of colour never turns muddy */
function blend(a, b, k) {
  const [p, q] = [a, b].map(c => new THREE.Color().setRGB(...c, THREE.LinearSRGBColorSpace).getHSL({}, THREE.LinearSRGBColorSpace));
  const turn = ((q.h - p.h + 1.5) % 1) - .5;
  return new THREE.Color().setHSL((p.h + turn * k + 1) % 1, p.s + (q.s - p.s) * k, p.l + (q.l - p.l) * k, THREE.LinearSRGBColorSpace).toArray();
}
let length = 0, layer = 0;

function add(p, color, rise) {
  const last = path[path.length - 1];
  const step = last ? Math.hypot(p.x - last.x, p.y - last.y) : 0;
  if (last && step < 1e-4) return;
  length += step; if (rise) layer += step * LAYER;
  path.push({ x: p.x, y: p.y, z: layer + p.z, c: color, s: length });
}
const heading = (a, b) => new THREE.Vector3(b.x - a.x, b.y - a.y, 0).normalize();

/* a flowing line through [point, direction] pairs, with arcs as round as the turn allows */
function sweep(knots) {
  const curve = new THREE.CurvePath();
  for (let k = 1; k < knots.length; k++) {
    const [a, from] = knots[k - 1], [b, to] = knots[k];
    const turn = Math.acos(Math.min(1, Math.max(-1, from.dot(to))));
    const reachOut = a.distanceTo(b) * (2 / 3) / (1 + Math.cos(turn / 2));
    curve.add(new THREE.CubicBezierCurve3(a, a.clone().addScaledVector(from, reachOut), b.clone().addScaledVector(to, -reachOut), b));
  }
  return curve;
}

SCENES.forEach((sc, i) => {
  const shift = new THREE.Vector3(...sc.at, 0);
  const pts = sc.shape.map(p => p.clone().add(shift));
  sc.focus = shift;
  const [from, to] = sc.colors.map(rgb);
  if (i) {
    // the journey that carries the pen from the last shape to this one
    const prev = SCENES[i - 1], n = prev.points.length;
    const a = prev.points[n - 1].clone().setZ(0), d = pts[0].clone().setZ(0);
    const journey = sweep([
      [a, heading(prev.points[n - 6], a)],
      ...sc.via.map(([x, y, dx, dy]) => [new THREE.Vector3(x, y, 0), new THREE.Vector3(dx, dy, 0).normalize()]),
      [d, heading(d, pts[5])]]);
    journey.getSpacedPoints(900).forEach((p, k) => add(p, blend(rgb(prev.colors[1]), from, k / 900), true));
  }
  sc.start = length;
  pts.forEach((p, k) => add(p, mix(from, to, k / (pts.length - 1)), !sc.level));
  sc.end = length;
  sc.points = pts;
});

function at(s) {
  let lo = 0, hi = path.length - 1;
  while (hi - lo > 1) { const m = (lo + hi) >> 1; path[m].s > s ? hi = m : lo = m; }
  const a = path[lo], b = path[hi], k = Math.min(1, Math.max(0, (s - a.s) / (b.s - a.s || 1)));
  return { x: a.x + (b.x - a.x) * k, y: a.y + (b.y - a.y) * k, z: a.z + (b.z - a.z) * k, c: mix(a.c, b.c, k) };
}

/* ---------- timeline ---------- */
const WRITE = 2.1, HOLD = .65;
const first = SCENES[0];
const BEAT = SCENES.findIndex(sc => sc.beat), BEATS = BEAT > 0 ? BEAT : -9;   // -9 matches no part of the line
const s = { write: 0, zoom: .9, beat: 0 };
SCENES.forEach((_, i) => s['go' + i] = 0);
const tl = gsap.timeline({ paused: true });
const ft = (key, when, duration, ease, from = 0, to = 1) =>
  tl.fromTo(s, { [key]: from }, { [key]: to, duration, ease, immediateRender: false }, when);

ft('write', .1, WRITE, 'power1.inOut');
ft('zoom', 0, 2.4, 'power2.out', .9, 1);
let now = .1 + WRITE + HOLD;
for (let i = 1; i < SCENES.length; i++) {
  const sc = SCENES[i];
  ft('go' + i, now, sc.time, 'power2.inOut');
  if (i === BEAT) ft('beat', now + sc.time + .05, .85, 'none');
  now += sc.time + HOLD + (i === BEAT ? .35 : 0);
}
export const DUR = Math.ceil((now + 1) * 10) / 10;

const lerp = (a, b, k) => a + (b - a) * k;
function current() { let i = SCENES.length - 1; while (i > 0 && s['go' + i] <= 0) i--; return i; }

/* how far along the line the pen has got */
function reach() {
  const i = current();
  return i ? lerp(SCENES[i - 1].end, SCENES[i].end, s['go' + i]) : lerp(first.start, first.end, s.write);
}

/* where the line currently starts: it reels in while the front travels, so the
   line is short on the journey and grows again as it draws the next shape */
const SHRINK = .27, SHORTEST = 11;
function trail() {
  const i = current();
  if (!i) return first.start;
  const a = SCENES[i - 1], b = SCENES[i], go = s['go' + i];
  const reel = Math.min(1, go + SHRINK * Math.sin(Math.PI * go));
  const keep = Math.min(SHORTEST, a.end - a.start, b.end - b.start);
  return Math.min(lerp(a.start, b.start, reel), reach() - keep);
}

/* the box around the whole of the line that is on screen */
function framed() {
  const i = current();
  const from = i ? trail() : first.start, to = i ? reach() : first.end;
  const box = new THREE.Box2(), p = new THREE.Vector2();
  for (let d = from; d < to; d += .15) { const q = at(d); box.expandByPoint(p.set(q.x, q.y)); }
  const q = at(to); box.expandByPoint(p.set(q.x, q.y));
  return box;
}

/* the whole camera move is worked out once: it glides after the middle of the line,
   and pulls back early enough that the line never leaves the frame */
const FPS = 60, FOLLOW = 9, GLIDE = 17;
const boxes = Array.from({ length: Math.ceil(DUR * FPS) + 1 }, (_, f) => { tl.time(Math.min(tl.duration(), f / FPS), false); return framed(); });
tl.time(0, false);
function smooth(values, span) {
  return values.map((_, f) => {
    let sum = 0, total = 0;
    for (let k = -span; k <= span; k++) {
      const w = span + 1 - Math.abs(k);
      sum += values[Math.min(values.length - 1, Math.max(0, f + k))] * w; total += w;
    }
    return sum / total;
  });
}
const camX = smooth(boxes.map(b => (b.min.x + b.max.x) / 2), FOLLOW), camY = smooth(boxes.map(b => (b.min.y + b.max.y) / 2), FOLLOW);
/* the closest zoom that still fits the line, with room for its thickness and shadow */
const fits = boxes.map((b, f) => Math.min(1,
  8.1 / (Math.max(b.max.x - camX[f], camX[f] - b.min.x) + .6),
  4.3 / (Math.max(b.max.y - camY[f], camY[f] - b.min.y) + .6)));
const camZoom = smooth(fits.map((_, f) => Math.min(...fits.slice(Math.max(0, f - GLIDE), f + GLIDE + 1))), GLIDE);
function view(t) {
  const x = Math.min(boxes.length - 1, Math.max(0, t * FPS)), a = Math.floor(x), b = Math.min(a + 1, boxes.length - 1);
  const read = v => lerp(v[a], v[b], x - a);
  return { x: read(camX), y: read(camY), zoom: read(camZoom) };
}

/* ---------- drawing: flat colour with a shaded side, a glint and a drop shadow ----------
   The line is a very close row of round beads fixed in place along the path. Beads
   never move once drawn, so tight turns stay clean and nothing shimmers. */
const W = 1920, H = 1080, VIEW = 18, RADIUS = .3, STEP = .02;
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H, false);
renderer.setPixelRatio(Math.max(1, window.devicePixelRatio || 1));
export const canvas = renderer.domElement;
/* the preview only draws as many pixels as the screen shows; exports use the full size */
export const sharpness = ratio => { renderer.setPixelRatio(ratio); renderer.setSize(W, H, false); };

const scene = new THREE.Scene();
scene.background = new THREE.Color();
const camera = new THREE.OrthographicCamera(-VIEW / 2, VIEW / 2, VIEW * H / W / 2, -VIEW * H / W / 2, 1, 2000);
camera.position.z = 800;

function beads(count) {
  const geometry = new THREE.InstancedBufferGeometry(), square = new THREE.PlaneGeometry(2.2, 2.2);
  geometry.setIndex(square.index);
  geometry.setAttribute('position', square.attributes.position);
  for (const [name, size] of [['center', 3], ['tint', 3], ['part', 1], ['along', 1]]) geometry.setAttribute(name, new THREE.InstancedBufferAttribute(new Float32Array(count * size), size));
  geometry.instanceCount = count;
  return geometry;
}
function place(geometry, k, d) {
  const p = at(d), a = geometry.attributes;
  a.center.setXYZ(k, p.x, p.y, p.z);
  a.along.setX(k, d);
  a.tint.setXYZ(k, ...p.c);
  a.part.setX(k, SCENES.findIndex(sc => d >= sc.start && d <= sc.end));
}
const TOTAL = Math.floor(length / STEP) + 1;
const line = beads(TOTAL), tip = beads(1);
for (let k = 0; k < TOTAL; k++) place(line, k, k * STEP);

/* the heartbeat grows only its own shape, from the point where the line joins it */
const join = at(SCENES[Math.max(0, BEAT)].start);
const shared = { back: { value: new THREE.Vector3() }, beat: { value: new THREE.Vector3(join.x, join.y, 1) }, start: { value: 0 } };
const vertex = shadowed => `attribute vec3 center, tint; attribute float part, along; uniform vec3 beat; uniform float start;
  varying vec3 vTint; varying vec2 vCorner; varying float vDepth; varying vec2 vProj;
  void main(){
    if (along < start) { gl_Position = vec4(0.0, 0.0, -2.0, 1.0); return; }   // already pulled in
    vec3 c = center;
    if (abs(part - (${BEATS}.0)) < .5) c.xy = beat.xy + (c.xy - beat.xy) * beat.z;
    ${shadowed ? 'c.xy += vec2(.34, -.46);' : ''}
    vec4 p = modelViewMatrix * vec4(c, 1.0);
    ${shadowed ? 'p.z = -1200.0;' : ''}
    p.xy += position.xy * ${RADIUS};
    vTint = tint; vCorner = position.xy; vDepth = p.z; vProj = vec2(projectionMatrix[2][2], projectionMatrix[3][2]);
    gl_Position = projectionMatrix * p;
  }`;
const body = new THREE.ShaderMaterial({
  uniforms: shared, alphaToCoverage: true, vertexShader: vertex(false),
  fragmentShader: `varying vec3 vTint; varying vec2 vCorner, vProj; varying float vDepth;
    float band(float edge, float v){ float w = fwidth(v) + .012; return smoothstep(edge - w, edge + w, v); }
    void main(){
      float d = length(vCorner), cover = clamp((1.0 - d) / fwidth(d) + .5, 0.0, 1.0);
      vec3 n = vec3(vCorner / max(d, 1.0), sqrt(max(0.0, 1.0 - d * d)));
      float lit = dot(n, normalize(vec3(-.45, .72, .53)));
      vec3 colour = mix(vTint * vec3(.76, .62, .72), vTint, band(.2, lit));
      colour = mix(colour, mix(vTint, vec3(1.0), .62), band(.935, lit));
      colour *= mix(.74, 1.0, band(.3, n.z));   // a fine darker edge keeps crossings readable
      if (cover <= 0.0) discard;
      gl_FragDepth = (vProj.x * (vDepth + n.z * ${RADIUS}) + vProj.y) * .5 + .5;
      gl_FragColor = vec4(colour, cover);
    }`,
});
const shadow = new THREE.ShaderMaterial({
  uniforms: shared, alphaToCoverage: true, vertexShader: vertex(true),
  fragmentShader: `uniform vec3 back; varying vec2 vCorner;
    void main(){ float d = length(vCorner), cover = clamp((1.0 - d) / fwidth(d) + .5, 0.0, 1.0);
      if (cover <= 0.0) discard; gl_FragColor = vec4(back * .58, cover); }`,
});

const pan = new THREE.Group(); scene.add(pan);
for (const geometry of [line, tip]) for (const material of [body, shadow]) {
  const mesh = new THREE.Mesh(geometry, material); mesh.frustumCulled = false; pan.add(mesh);
}

export function render(t) {
  const cam = view(t);
  tl.time(t, false);
  const head = reach(), shown = head > .02;
  pan.visible = shown;
  line.instanceCount = Math.min(TOTAL, Math.floor(head / STEP) + 1);
  place(tip, 0, head);
  shared.start.value = trail();
  for (const name of ['center', 'tint', 'part', 'along']) tip.attributes[name].needsUpdate = true;

  let bg = rgb(SCENES[0].bg);
  for (let k = 1; k < SCENES.length; k++) bg = blend(bg, rgb(SCENES[k].bg), Math.min(1, s['go' + k] * 1.2));
  scene.background.setRGB(...bg, THREE.SRGBColorSpace);
  shared.back.value.set(...bg);

  // two quick heartbeats
  const beat = Math.exp(-(((s.beat - .22) / .09) ** 2)) + .75 * Math.exp(-(((s.beat - .6) / .09) ** 2));
  shared.beat.value.z = 1 + beat * .09;
  pan.position.set(-cam.x, -cam.y, 0);
  camera.zoom = s.zoom * cam.zoom;
  camera.updateProjectionMatrix();

  renderer.render(scene, camera);
}

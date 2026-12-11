// Every shape is one continuous line that starts and ends where the pen can travel on.
import * as THREE from 'three';

const N = 900;

/* ---------- joined-up letters: [c1x, c1y, c2x, c2y, x, y] curves, baseline 0, small letters 1 tall ---------- */
const LETTERS = {
  h: { w: 1.62, d: [
    [.35,.75, .88,1.7, .84,2.15], [.8,2.52, .42,2.48, .34,1.98], [.26,1.45, .22,.6, .2,.02],
    [.3,.55, .6,1.02, .9,1.02], [1.2,1.02, 1.14,.68, 1.08,.4], [1.02,.12, 1.08,0, 1.24,0], [1.38,0, 1.5,.15, 1.62,.35]] },
  e: { w: 1.12, d: [
    [.35,.4, .84,.55, .82,.85], [.8,1.14, .4,1.12, .24,.8], [.08,.46, .16,0, .55,0], [.8,0, .98,.15, 1.12,.35]] },
  l: { w: 1.0, d: [
    [.35,.75, .9,1.7, .86,2.15], [.82,2.52, .44,2.48, .34,1.98], [.22,1.35, .08,0, .52,0], [.72,0, .88,.15, 1.0,.35]] },
  o: { w: 1.34, d: [
    [.1,.7, .32,1.02, .64,1.02], [.34,1.02, .14,.76, .14,.47], [.14,.18, .32,0, .56,0], [.84,0, 1.04,.24, 1.04,.55],
    [1.04,.84, .86,1.02, .64,1.02], [.46,1.0, .5,.66, .84,.66], [1.04,.66, 1.2,.74, 1.34,.86]] },
  w: { w: 1.92, d: [
    [.08,.7, .24,.98, .4,1.02], [.3,.72, .12,0, .46,0], [.72,0, .9,.6, .96,1.02], [.88,.66, .74,0, 1.08,0],
    [1.38,0, 1.58,.55, 1.54,1.02], [1.5,.72, 1.66,.66, 1.92,.78]] },
};

function wordPath(word) {
  const path = new THREE.CurvePath();
  let x = 0, pen = new THREE.Vector2(-.15, .08);
  const first = LETTERS[word[0]];
  for (const ch of word) {
    const g = LETTERS[ch];
    for (const [a, b, c, d, e, f] of g.d) {
      const end = new THREE.Vector2(x + e, f);
      path.add(new THREE.CubicBezierCurve(pen, new THREE.Vector2(x + a, b), new THREE.Vector2(x + c, d), end));
      pen = end;
    }
    x += g.w;
  }
  return first ? path : null;
}

/* even spacing along the line */
function resample(pts, n = N) {
  const len = [0];
  for (let i = 1; i < pts.length; i++) len.push(len[i - 1] + pts[i].distanceTo(pts[i - 1]));
  const total = len[len.length - 1], out = [];
  let j = 0;
  for (let i = 0; i < n; i++) {
    const s = (i / (n - 1)) * total;
    while (j < pts.length - 2 && len[j + 1] < s) j++;
    const k = (s - len[j]) / Math.max(len[j + 1] - len[j], 1e-9);
    out.push(pts[j].clone().lerp(pts[j + 1], Math.min(Math.max(k, 0), 1)));
  }
  return out;
}

/* rounds off sharp turns so the tube never pinches */
function soften(pts, passes) {
  for (let p = 0; p < passes; p++) {
    const prev = pts.map(v => v.clone());
    for (let i = 1; i < pts.length - 1; i++) pts[i].copy(prev[i - 1]).add(prev[i + 1]).addScaledVector(prev[i], 2).multiplyScalar(.25);
  }
  return pts;
}

function fit(pts, width, height) {
  const box = new THREE.Box3().setFromPoints(pts), size = box.getSize(new THREE.Vector3()), mid = box.getCenter(new THREE.Vector3());
  const k = Math.min(width / size.x, height / size.y);
  for (const p of pts) p.sub(mid).multiplyScalar(k);
  return pts;
}

export function word(text, width = 11.4, height = 5.2) {
  const flat = wordPath(text).curves.flatMap((c, i) => c.getPoints(80).slice(i ? 1 : 0));
  return fit(soften(resample(flat.map(p => new THREE.Vector3(p.x + p.y * .2, p.y, 0))), 16), width, height);
}

const sample = (fn, steps = 1600) => Array.from({ length: steps + 1 }, (_, i) => fn(i / steps));

/* from the bottom tip, round the right side first */
export function heart() {
  return fit(soften(resample(sample(u => {
    const a = Math.PI - u * Math.PI * 2, s = Math.sin(a);
    return new THREE.Vector3(16 * s * s * s, 13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a), 0);
  })), 8), 7, 5.8);
}

/* from the tip of the lower left arm */
export function star() {
  const corners = Array.from({ length: 11 }, (_, i) => {
    const k = i + 9, a = -Math.PI / 2 + k * Math.PI / 5, r = k % 2 ? 3.2 : 1.45;
    return new THREE.Vector3(Math.cos(a) * r, Math.sin(a) * r, 0);
  });
  const flat = [];
  for (let i = 0; i < 10; i++) for (let k = 0; k < 120; k++) flat.push(corners[i].clone().lerp(corners[i + 1], k / 120));
  flat.push(corners[10].clone());
  return fit(soften(resample(flat), 60), 7, 6.2);
}

/* a woven knot: depth only decides which strand passes over */
export function knot() {
  return resample(sample(u => {
    const a = Math.PI + u * Math.PI * 2;   // from the tip of the bottom loop
    return new THREE.Vector3(Math.sin(a) + 2 * Math.sin(2 * a), Math.cos(a) - 2 * Math.cos(2 * a), -Math.sin(3 * a) * 1.25).multiplyScalar(1.12);
  }));
}

/* a row of loose handwritten loops */
export function loops() {
  return fit(resample(sample(u => {
    const a = u * Math.PI * 2 * 4;
    return new THREE.Vector3(u * 15 + Math.sin(a) * 1.25, -Math.cos(a) * 1.7, 0);
  })), 11.6, 5);
}

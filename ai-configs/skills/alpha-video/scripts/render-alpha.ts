// Render an HTML video page with a TRANSPARENT background.
//
// bun render-alpha.ts <page.html> <out.mov|out.webm|outdir> --duration 5 [options]
//
//   --format mov|webm|png   default from the output name: .mov = ProRes 4444, .webm = VP9 alpha, folder = PNG frames
//   --duration S            length in seconds (default: window.__dur from the page)
//   --fps N                 default 30
//   --width W --height H    stage size in CSS px (default 1920x1080)
//   --scale F               output scale (deviceScaleFactor)
//   --selector CSS          element to capture (default #stage)
//   --workers N             parallel browsers (default 3)
//   --crf N                 webm quality, lower = better (default 24)
//   --keep                  keep the temp folder
//
// The page must expose window.__seek(t) (async) and have NO background on html, body or the stage.
// No audio: alpha clips are overlays and carry no sound.
import { chromium } from "../../reanimate/scripts/node_modules/playwright/index.mjs";
import { spawn } from "child_process";
import { mkdirSync, writeFileSync, rmSync, renameSync } from "fs";
import { resolve, dirname, basename } from "path";

const argv = process.argv.slice(2);
const pos: string[] = [], opt: Record<string, string[]> = {};
for (let i = 0; i < argv.length; i++) {
  if (argv[i].startsWith("--")) { const k = argv[i].slice(2); const v = (argv[i + 1] && !argv[i + 1].startsWith("--")) ? argv[++i] : "true"; (opt[k] ??= []).push(v); }
  else pos.push(argv[i]);
}
const [html, outArg] = pos;
if (!html || !outArg) { console.error("usage: bun render-alpha.ts <page.html> <out.mov|out.webm|outdir> --duration S [--format mov|webm|png] [--fps 30] [--width W --height H]"); process.exit(1); }
const o = (k: string, d?: string) => opt[k]?.[opt[k].length - 1] ?? d;
const FPS = Number(o("fps", "30")), WK = Math.max(1, Number(o("workers", "3")));
const VW = Number(o("width", "1920")), VH = Number(o("height", "1080")), SCALE = Number(o("scale", "1"));
const SEL = o("selector", "#stage")!, CRF = o("crf", "24")!;
const out = resolve(outArg), page = resolve(html);
const FORMAT = o("format", /\.webm$/i.test(out) ? "webm" : /\.mov$/i.test(out) ? "mov" : "png")!;
const tmp = resolve(dirname(out), ".alpha-" + Date.now());
mkdirSync(tmp, { recursive: true });

const root = dirname(page);
const srv = Bun.serve({ port: 0, async fetch(r) {
  const u = decodeURIComponent(new URL(r.url).pathname);
  const f = Bun.file(root + (u === "/" ? "/" + basename(page) : u));
  if (!(await f.exists())) return new Response("404", { status: 404 });
  const range = r.headers.get("range");
  if (range) {
    const m = /bytes=(\d*)-(\d*)/.exec(range)!; const size = f.size;
    const a = m[1] ? Number(m[1]) : 0, z = m[2] ? Number(m[2]) : size - 1;
    return new Response(f.slice(a, z + 1), { status: 206, headers: { "Content-Range": `bytes ${a}-${z}/${size}`, "Accept-Ranges": "bytes", "Content-Length": String(z - a + 1), "Content-Type": f.type } });
  }
  return new Response(f, { headers: { "Accept-Ranges": "bytes" } });
} });
const url = `http://localhost:${srv.port}/?play=0&chrome=0&t=0`;

const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=gl", "--ignore-gpu-blocklist", "--enable-gpu-rasterization"] });

const probe = await (await b.newContext({ viewport: { width: VW, height: VH } })).newPage();
await probe.goto(url);
await probe.waitForFunction(() => typeof (window as any).__seek === "function", null, { timeout: 60000 });
await probe.waitForFunction(() => (window as any).__ready !== false, null, { timeout: 90000 });
const pageDur = await probe.evaluate(() => (window as any).__dur ?? 0);
await probe.close();
const DUR = Number(o("duration", String(pageDur || 0)));
if (!DUR) { console.error("no duration: pass --duration or expose window.__dur"); process.exit(1); }
const N = Math.round(DUR * FPS), per = Math.ceil(N / WK);
let done = 0; const t0 = Date.now();

const enc = FORMAT === "webm"
  ? ["-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", CRF, "-auto-alt-ref", "0"]
  : ["-c:v", "prores_ks", "-profile:v", "4", "-pix_fmt", "yuva444p10le", "-vendor", "apl0"];
const ext = FORMAT === "webm" ? "webm" : "mov";

async function worker(k: number) {
  const a = k * per, z = Math.min(N, a + per); if (a >= z) return null;
  const part = `${tmp}/p${k}.${ext}`;
  const ff = FORMAT === "png" ? null : spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", String(FPS), "-c:v", "png", "-i", "-", ...enc, "-r", String(FPS), part], { stdio: ["pipe", "inherit", "inherit"] });
  const ctx = await b.newContext({ viewport: { width: VW, height: VH }, deviceScaleFactor: SCALE });
  const p = await ctx.newPage();
  await p.goto(url);
  await p.waitForFunction(() => (window as any).__ready !== false, null, { timeout: 90000 });
  await p.evaluate(() => (document as any).fonts?.ready);
  const el = p.locator(SEL);
  await p.evaluate((s: string) => { const e = document.querySelector(s) as HTMLElement; if (e) e.style.transform = "none"; }, SEL);
  if (FORMAT === "png") mkdirSync(out, { recursive: true });
  for (let i = a; i < z; i++) {
    await p.evaluate((t: number) => (window as any).__seek(t), i / FPS);
    const buf = await el.screenshot({ type: "png", omitBackground: true, timeout: 180000 });
    if (ff) { if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once("drain", r)); }
    else writeFileSync(`${out}/${String(i).padStart(5, "0")}.png`, buf);
    if (++done % 30 === 0) console.log(`frame ${done}/${N}  ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  }
  if (ff) { ff.stdin.end(); await new Promise(r => ff.on("close", r)); }
  await ctx.close(); return ff ? part : null;
}
const parts = (await Promise.all(Array.from({ length: WK }, (_, k) => worker(k)))).filter(Boolean) as string[];
await b.close(); srv.stop();

if (FORMAT !== "png") {
  if (parts.length === 1) renameSync(parts[0], out);
  else {
    writeFileSync(`${tmp}/list.txt`, parts.map(p => `file '${p}'`).join("\n"));
    await new Promise<void>(r => spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", `${tmp}/list.txt`, "-c", "copy", out], { stdio: "inherit" }).on("close", () => r()));
  }
}
if (!opt["keep"]) rmSync(tmp, { recursive: true, force: true });
console.log(`done ${out}  (${N} frames, ${FORMAT}, ${((Date.now() - t0) / 1000).toFixed(0)}s)`);
process.exit(0);

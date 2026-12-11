// Render an HTML video page to MP4. One command, GPU first, parallel, audio mixed in.
//
// bun render.ts <page.html> <out.mp4> --duration 19.8 [options]
//
//   --duration S        length in seconds (default: window.__dur from the page)
//   --fps N             default 30
//   --width W --height H  stage size in CSS px (default 1920x1080)
//   --scale F           output scale (deviceScaleFactor), e.g. 1.3333 for 2560x1440 from 1920x1080
//   --selector CSS      element to capture (default #stage)
//   --workers N         parallel browsers (default 3)
//   --gpu auto|on|off   default auto: try the GPU, fall back to software rendering
//   --audio FILE[@start][:vol]   add a track (repeatable). start in seconds, vol 0..1
//   --fade-out S        fade all audio out over the last S seconds
//   --crf N             default 17
//   --keep              keep the temp folder
//
// The page must expose window.__seek(t) (async, resolves when the frame is final).
// Optional: window.__ready (true when loaded), window.__dur.
import { chromium } from "../../reanimate/scripts/node_modules/playwright/index.mjs";
import { spawn } from "child_process";
import { mkdirSync, writeFileSync, rmSync } from "fs";
import { resolve, dirname, basename } from "path";

const argv = process.argv.slice(2);
const pos: string[] = [], opt: Record<string, string[]> = {};
for (let i = 0; i < argv.length; i++) {
  if (argv[i].startsWith("--")) { const k = argv[i].slice(2); const v = (argv[i + 1] && !argv[i + 1].startsWith("--")) ? argv[++i] : "true"; (opt[k] ??= []).push(v); }
  else pos.push(argv[i]);
}
const [html, outArg] = pos;
if (!html || !outArg) { console.error("usage: bun render.ts <page.html> <out.mp4> --duration S [--fps 30] [--width W --height H] [--scale F] [--workers 3] [--gpu auto|on|off] [--audio f@start:vol ...] [--fade-out S]"); process.exit(1); }
const o = (k: string, d?: string) => opt[k]?.[opt[k].length - 1] ?? d;
const FPS = Number(o("fps", "30")), W = Math.max(1, Number(o("workers", "3")));
const VW = Number(o("width", "1920")), VH = Number(o("height", "1080")), SCALE = Number(o("scale", "1"));
const SEL = o("selector", "#stage")!, GPU = o("gpu", "auto")!, CRF = o("crf", "17")!;
const out = resolve(outArg), page = resolve(html);
const tmp = resolve(dirname(out), ".render-" + Date.now());
mkdirSync(tmp, { recursive: true });

// Static server on the page's folder so relative assets, modules and video seeking all work.
const root = dirname(page);
const srv = Bun.serve({ port: 0, async fetch(r) {
  const u = decodeURIComponent(new URL(r.url).pathname);
  const f = Bun.file(root + (u === "/" ? "/" + basename(page) : u));
  if (!(await f.exists())) return new Response("404", { status: 404 });
  const range = r.headers.get("range");               // needed so <video> can seek
  if (range) {
    const m = /bytes=(\d*)-(\d*)/.exec(range)!; const size = f.size;
    const a = m[1] ? Number(m[1]) : 0, z = m[2] ? Number(m[2]) : size - 1;
    return new Response(f.slice(a, z + 1), { status: 206, headers: { "Content-Range": `bytes ${a}-${z}/${size}`, "Accept-Ranges": "bytes", "Content-Length": String(z - a + 1), "Content-Type": f.type } });
  }
  return new Response(f, { headers: { "Accept-Ranges": "bytes" } });
} });
const url = `http://localhost:${srv.port}/?play=0&chrome=0&t=0`;

const GPU_ARGS = ["--use-gl=angle", "--use-angle=gl", "--ignore-gpu-blocklist", "--enable-gpu-rasterization"];
const SOFT_ARGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"];
const launch = (args: string[]) => chromium.launch({ args, env: { ...process.env, __NV_PRIME_RENDER_OFFLOAD: "1", __GLX_VENDOR_LIBRARY_NAME: "nvidia" } as any });
async function renderer(b: any) {
  const p = await b.newPage();
  const r = await p.evaluate(() => { const g = document.createElement("canvas").getContext("webgl2"); if (!g) return "none"; const e = g.getExtension("WEBGL_debug_renderer_info"); return e ? String(g.getParameter(e.UNMASKED_RENDERER_WEBGL)) : "?"; });
  await p.close(); return r;
}
let b: any, mode = "software";
if (GPU !== "off") {
  try { b = await launch(GPU_ARGS); const r = await renderer(b); if (/swiftshader|llvmpipe|software/i.test(r) || r === "none") { await b.close(); b = null; } else { mode = "gpu: " + r; } }
  catch { b = null; }
  if (!b && GPU === "on") { console.error("GPU requested but not available"); process.exit(1); }
}
if (!b) b = await launch(SOFT_ARGS);
console.log("rendering with", mode);

// Probe duration + readiness once.
const probe = await (await b.newContext({ viewport: { width: VW, height: VH } })).newPage();
await probe.goto(url);
await probe.waitForFunction(() => typeof (window as any).__seek === "function", null, { timeout: 60000 });
await probe.waitForFunction(() => (window as any).__ready !== false, null, { timeout: 90000 });
const pageDur = await probe.evaluate(() => (window as any).__dur ?? 0);
await probe.close();
const DUR = Number(o("duration", String(pageDur || 0)));
if (!DUR) { console.error("no duration: pass --duration or expose window.__dur"); process.exit(1); }
const N = Math.round(DUR * FPS), per = Math.ceil(N / W);
let done = 0; const t0 = Date.now();

async function worker(k: number) {
  const a = k * per, z = Math.min(N, a + per); if (a >= z) return null;
  const part = `${tmp}/p${k}.mp4`;
  const ff = spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", String(FPS), "-c:v", "mjpeg", "-i", "-",
    "-c:v", "libx264", "-preset", "veryfast", "-crf", CRF, "-pix_fmt", "yuv420p", "-g", String(FPS * 2), part], { stdio: ["pipe", "inherit", "inherit"] });
  const ctx = await b.newContext({ viewport: { width: VW, height: VH }, deviceScaleFactor: SCALE });
  const p = await ctx.newPage();
  await p.goto(url);
  await p.waitForFunction(() => (window as any).__ready !== false, null, { timeout: 90000 });
  await p.evaluate(() => (document as any).fonts?.ready);
  const el = p.locator(SEL);
  await p.evaluate((s: string) => { const e = document.querySelector(s) as HTMLElement; if (e) e.style.transform = "none"; }, SEL);
  for (let i = a; i < z; i++) {
    await p.evaluate((t: number) => (window as any).__seek(t), i / FPS);
    const buf = await el.screenshot({ type: "jpeg", quality: 95, timeout: 180000 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once("drain", r));
    if (++done % 60 === 0) console.log(`frame ${done}/${N}  ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  }
  ff.stdin.end(); await new Promise(r => ff.on("close", r));
  await ctx.close(); return part;
}
const parts = (await Promise.all(Array.from({ length: W }, (_, k) => worker(k)))).filter(Boolean) as string[];
await b.close(); srv.stop();

// Join video parts.
const silent = `${tmp}/video.mp4`;
writeFileSync(`${tmp}/list.txt`, parts.map(p => `file '${p}'`).join("\n"));
await new Promise<void>(r => spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", `${tmp}/list.txt`, "-c", "copy", silent], { stdio: "inherit" }).on("close", () => r()));

// Mix audio (any number of tracks) and mux.
const tracks = (opt["audio"] ?? []).map(s => { const m = /^(.*?)(?:@([\d.]+))?(?::([\d.]+))?$/.exec(s)!; return { f: resolve(m[1]), at: Number(m[2] ?? 0), vol: Number(m[3] ?? 1) }; });
const fade = Number(o("fade-out", "0"));
const ffArgs = ["-y", "-loglevel", "error", "-i", silent];
if (!tracks.length) ffArgs.push("-c", "copy");
else {
  tracks.forEach(t => ffArgs.push("-i", t.f));
  const lab = tracks.map((t, i) => `[${i + 1}:a]adelay=${Math.round(t.at * 1000)}:all=1,volume=${t.vol}[a${i}]`).join(";");
  let chain = `${lab};${tracks.map((_, i) => `[a${i}]`).join("")}amix=inputs=${tracks.length}:duration=longest:normalize=0[mx]`;
  chain += `;[mx]atrim=0:${DUR}${fade ? `,afade=t=out:st=${Math.max(0, DUR - fade)}:d=${fade}` : ""}[a]`;
  ffArgs.push("-filter_complex", chain, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k");
}
ffArgs.push("-t", String(DUR), "-movflags", "+faststart", out);
await new Promise<void>(r => spawn("ffmpeg", ffArgs, { stdio: "inherit" }).on("close", () => r()));
if (!opt["keep"]) rmSync(tmp, { recursive: true, force: true });
console.log(`done ${out}  (${N} frames, ${((Date.now() - t0) / 1000).toFixed(0)}s, ${mode})`);
process.exit(0);

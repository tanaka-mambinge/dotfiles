// Frame sheets of the video page, saved in ./tmp/. Run from the project folder:
//   bun sheet.ts http://localhost:PORT name from to step [cols] [tileWidth]
//   bun sheet.ts http://localhost:PORT name --at 1.2,3.4        (single full frames)
import { chromium } from '../../reanimate/scripts/node_modules/playwright/index.mjs';

const [base, name, ...rest] = process.argv.slice(2);
await Bun.$`mkdir -p tmp`;
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: 1080, height: 1440 } });
const errors: string[] = [];
page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
page.on('pageerror', e => errors.push(String(e)));
await page.goto(`${base}/?play=0&chrome=0`);
try { await page.waitForFunction('window.__ready === true', null, { timeout: 90000 }); }
catch { console.log('page not ready', errors); process.exit(1); }

const shots = await page.evaluate(async (args: string[]) => {
  const { canvas } = await import(new URL('scene.js', location.href).href);
  const seek = (window as any).__seek;
  if (args[0] === '--at') {
    const out = [];
    for (const t of args[1].split(',').map(Number)) { await seek(t); out.push([`t${t}`, canvas.toDataURL('image/jpeg', .9)]); }
    return out;
  }
  const [from, to, step, cols = 6, w = 270] = args.map(Number), h = w * canvas.height / canvas.width;
  const times: number[] = [];
  for (let t = from; t <= to + 1e-6; t += step) times.push(+t.toFixed(3));
  const sheet = document.createElement('canvas');
  sheet.width = cols * w; sheet.height = Math.ceil(times.length / cols) * h;
  const c = sheet.getContext('2d')!;
  for (let i = 0; i < times.length; i++) {
    await seek(times[i]);
    const x = i % cols * w, y = Math.floor(i / cols) * h;
    c.drawImage(canvas, x, y, w, h);
    c.fillStyle = '#000'; c.fillRect(x, y, 46, 18); c.fillStyle = '#fff'; c.font = '13px sans-serif'; c.fillText(times[i].toFixed(2), x + 5, y + 13);
    c.strokeStyle = '#fff'; c.strokeRect(x, y, w, h);
  }
  return [['sheet', sheet.toDataURL('image/jpeg', .8)]];
}, rest);
for (const [tag, url] of shots) {
  const file = `tmp/screenshot-${name}${tag === 'sheet' ? '' : '-' + tag}.jpg`;
  await Bun.write(file, Buffer.from(url.split(',')[1], 'base64'));
  console.log(file);
}
if (errors.length) console.log(errors.slice(0, 8));
await browser.close();

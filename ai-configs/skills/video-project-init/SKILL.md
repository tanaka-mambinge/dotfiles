---
name: video-project-init
description: Start a new HTML video project. Use whenever the user asks to make, start or build a video, ad, promo, explainer or animation as an HTML page. Decides where the project lives (asks if not stated), creates the folder and the starter page with the seekable-clock contract and a built-in player (play/pause, seek bar, time, mute, audio that starts on first run), then hands off to video-direction (look and transitions), elevenlabs-script (voiceover) and html-render (export).
---

# Video project init

A video here is **one HTML page** with a clock that can be set to any second. Nothing plays by itself while editing and exporting. That is what makes iteration fast (seek, screenshot, look) and export a dumb loop.

## 1. Where does it go?

- If the user named a folder, use it.
- If not, **ask once**: "Where should I create this video? (default: `~/Documents/Claude/<short-name>/`)". If they don't care, use the default.
- Never put it inside another project's folder unless told to.

## 2. Ask only what changes the work

Collect these from the request; ask only for what is genuinely missing:

- Format: 16:9 1920x1080, 4:5 1080x1350, 9:16 1080x1920, 1:1 1080x1080. If unsaid, pick from the destination (ad for Instagram feed = 4:5, TikTok/Reels = 9:16, YouTube = 16:9).
- Length target, and whether there is voiceover (then the voiceover sets the timing, see `elevenlabs-script`).
- Brand: palette, fonts, logo, any must-use assets.

## 3. Create the project

```
<project>/
  index.html        the video (single file, plus assets/)
  assets/           images, video clips, audio (voiceover.mp3, music.mp3)
  tmp/              screenshots and scratch (add `tmp/` to .gitignore if it is missing)
```

Starter `index.html` must expose this contract (the render skill depends on it):

- `#stage` element at the exact video size (e.g. 1080x1350), scaled to fit the window for preview.
- `window.__seek(t)`: async, jumps to time `t` seconds, applies all state, and resolves **only when the frame is final** (videos finished seeking, fonts loaded, textures updated).
- `window.__ready`: `false` until fonts, models and clips are loaded, then `true`.
- `window.__dur`: total length in seconds.
- URL options: `?play=0` stops the page's own clock and hides the start overlay; `?chrome=0` hides the player bar and overlay; `?t=5.2` starts at a time; `?loop=1` loops instead of stopping at the end.
- Playback for preview uses the same render function driven by `requestAnimationFrame`. Audio elements are synced to the clock.
- Motion is a pure function of time `t`. No `setTimeout`/`Date.now()` animation, no randomness without a seed. Same `t` must give the same pixels.

Use GSAP (a paused timeline) for DOM scenes and a `render(t)` function for three.js or canvas scenes.

## 3b. Player (every video page has one)

The user must be able to watch, pause and scrub the video without a tool. Build this into the starter page, **outside `#stage`** so it is never in screenshots or renders.

**Controls bar** (fixed to the bottom of the window, below the scaled stage, never overlapping the picture):
- **Play / pause button.** Lucide `play` and `pause` icons (inline SVG), never Unicode glyphs. At the end the button shows Lucide `rotate-ccw` and restarts from 0.
- **Seek bar.** A range input over `0..__dur` with a fill showing progress. Dragging scrubs live: it calls `__seek(t)` (throttled, latest value wins), pauses while dragging, and resumes afterwards only if it was playing.
- **Time readout** `0:04 / 0:15` in tabular numerals.
- **Mute button** (Lucide `volume-2` / `volume-x`), shown only when the page has audio.
- **Keyboard:** Space = play/pause, Left/Right = -1 s / +1 s, Home = 0. Clicking the stage also toggles play/pause.
- Plain, big, touch-friendly controls (44 px targets), low-contrast until hover, same font as the page UI, light and dark safe. No jargon in labels.

**Audio plays on the first run.**
- On load, once `__ready` is true, start playback from 0 and try to play the audio **with sound**.
- Browsers may block sound before a click. If `audio.play()` is rejected, do not silently run muted: show one centred **"Tap to play with sound"** overlay (Lucide `play` icon, large) over the stage, hold the clock at 0, and start video and audio together on the first click, tap or key press.
- Audio is driven by the clock, not the other way round: while playing, correct `audio.currentTime` whenever it drifts more than 0.15 s; on seek, set it directly. Pause and play the audio with the clock. Scrubbing never makes sound by itself.
- Voiceover and music are separate `<audio>` elements, each with its own start offset. Video clips inside the page are muted unless they carry wanted sound.
- With `?play=0` or `?chrome=0` (screenshots and renders) no audio plays and no overlay shows.

**Minimum skeleton**

```html
<div id="fit"><div id="stage">…</div></div>
<div id="bar" data-chrome>
  <button id="pp" aria-label="Play or pause">(Lucide play / pause svg)</button>
  <input id="seek" type="range" min="0" max="1000" value="0" aria-label="Position">
  <span id="time">0:00 / 0:00</span>
  <button id="mute" aria-label="Sound on or off">(Lucide volume svg)</button>
</div>
<button id="tap" data-chrome>(Lucide play svg) Tap to play with sound</button>
```

```js
// clock owns time; media follows
let playing=false, t=0, t0=0, wasPlaying=false;
function tick(now){ if(!playing) return; t=(now-t0)/1000;
  if(t>=__dur){ t=__dur; if(LOOP){ t=0; t0=now; } else { pause(); } }
  render(t); syncAudio(t); ui(t); requestAnimationFrame(tick); }
async function play(){ if(t>=__dur-0.01) t=0; t0=performance.now()-t*1000; playing=true;
  try{ for(const a of AUDIO){ await a.el.play(); } hideTap(); }
  catch(e){ playing=false; showTap(); return; }   // blocked: wait for a click
  requestAnimationFrame(tick); }
function pause(){ playing=false; AUDIO.forEach(a=>a.el.pause()); ui(t); }
seek.oninput=()=>{ wasPlaying=playing; pause(); __seek(seek.value/1000*__dur); };
seek.onchange=()=>{ if(wasPlaying) play(); };
addEventListener('keydown',e=>{ if(e.code==='Space'){ e.preventDefault(); playing?pause():play(); } });
// start: after __ready, if PLAY (not ?play=0): play(); the first click starts it if the browser blocked sound.
```

`__seek(t)` must also set `t`, update the seek bar and move audio, but never start playing.

Use GSAP (a paused timeline) for DOM scenes and a `render(t)` function for three.js or canvas scenes.

## 3c. Always open it from a local server, never a file

Videos, fonts and images load reliably only over `http://`. A `file://` path or a pasted copy of the page breaks relative assets and can leave the page blank.

- After creating the project, start a static server from the project folder (run it in the background) and give the user the link, for example `http://localhost:8123/`. Pick a free port.
- Example: `bun -e 'Bun.serve({port:8123,fetch(r){const p=new URL(r.url).pathname;return new Response(Bun.file("."+(p=="/"?"/index.html":p)))}})'`
- Tell the user the exact link to open, and which folder it serves, so they do not open the wrong item.
- Test and screenshot through that same link, not the file path.
- Page code must not depend on the load order of assets: draw the first frame immediately, and stop waiting for assets after a few seconds.

## 4. Look-and-fix loop (no rendering yet)

- Seek to several times, screenshot `#stage`, combine into one montage image and look at it.
- Prefer text/DOM checks when they answer the question.
- Do not render an MP4 until the user asks.

## 5. Rules that apply to every video

- Plain, local, human wording in all on-screen copy. No jargon.
- Icons from an icon library (Lucide). Never emoji or Unicode glyphs as icons.
- The page always has the player from section 3b. Check it before saying the page is done: press play, pause, drag the seek bar, hear the audio start, and confirm the bar never appears in a `#stage` screenshot.
- Small requested changes only. Do not restyle what was not mentioned.
- No git actions unless asked. Scratch files go in `./tmp/`.

Next: read `video-direction` before designing scenes, `elevenlabs-script` if there is a voiceover, `html-render` to export.

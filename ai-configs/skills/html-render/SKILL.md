---
name: html-render
description: Export an HTML video page to MP4, fast. GPU first with software fallback, parallel workers, any number of audio tracks mixed in with volume, start offset and fade-out. Use whenever the user asks to render, export or make an MP4 of an HTML video. Only render when asked.
---

Before running the examples, set `SKILL_DIR` to the absolute path of the `html-render` skill directory (the folder containing its `SKILL.md`).

# HTML render

One command turns a seekable HTML page into an MP4.

```bash
bun "$SKILL_DIR/scripts/render.ts" <page.html> <out.mp4> \
  --duration 19.8 --width 1080 --height 1350 \
  --audio assets/voiceover.mp3 --audio assets/music.mp3:0.3 --fade-out 1.2
```

Options: `--fps 30`, `--scale 1.3333` (for 1440p from a 1920x1080 stage), `--selector '#stage'`, `--workers 3`, `--gpu auto|on|off`, `--crf 17`, `--keep`.
Audio: `--audio FILE[@startSeconds][:volume]`, repeat for as many tracks as needed. Different videos can have different audio; nothing is assumed.
Duration defaults to `window.__dur` if the page exposes it.

## Page contract (see `video-project-init`)

- `window.__seek(t)` async, resolves when the frame is final.
- Optional `window.__ready` (false until loaded) and `window.__dur`.
- Loaded with `?play=0&chrome=0&t=0`. The renderer sets the stage transform to `none`, so the stage must be the true output size.

## How it works (so it can be tuned)

1. Starts a small static server on the page's folder (supports range requests so `<video>` can seek).
2. Tries Chromium with the real GPU (ANGLE/GL). If the reported renderer is SwiftShader/software, it falls back to software rendering. It prints which one it used.
3. Splits frames across workers. Each worker seeks, screenshots as JPEG q95, and pipes into its own ffmpeg (x264 veryfast). Parts are joined with no re-encode.
4. Audio tracks are delayed, volume-scaled, mixed (no auto normalisation), trimmed to the duration, optionally faded out, then muxed with the video copy.

## Rules

- **Render only when asked.** Preview with seek and screenshots.
- **Don't peg the CPU.** Default 3 workers. Don't run two renders at once. If the user's machine is busy, use fewer workers.
- **Software rendering is slow for 3D** (about 5 s per three.js frame at 1080x1350). DOM/GSAP pages are fast either way.
- Use the user's requested size; default to 1080p unless they ask for more.
- After a render: `ffprobe` the file, view two or three frames (start, middle, end), and report the path, size, duration, and what was not checked (audio is not audible to Claude).
- If a hiccup appears (frozen or repeated frames), the page's `__seek` is resolving before videos/textures finish seeking. Fix it in the page, then re-render only the affected frames.

## Known issues / to improve

- On this machine the GPU path works for DOM pages. A three.js page (DJI Mic ad) timed out loading in GPU mode while the CPU was busy; this still needs a diagnosis. Check for models or video files that don't load under the GPU flags.
- With two GPUs (AMD iGPU + NVIDIA RTX 3060), auto mode picked the AMD one in one test and NVIDIA in another. If the NVIDIA card is wanted, check the printed renderer and force it with `__NV_PRIME_RENDER_OFFLOAD=1 __GLX_VENDOR_LIBRARY_NAME=nvidia`.
- Idea: pipe canvas pixels directly instead of screenshots; add `--range a-b` to re-render a section only.

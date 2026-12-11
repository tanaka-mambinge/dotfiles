---
name: motion-blur
description: Export an HTML video page to MP4 with real motion blur, so fast movement, transitions, slides and zooms smear like a camera instead of looking steppy. Use whenever the user asks for motion blur, a more filmic or smoother render, or complains that movement or transitions look choppy or sharp. Only render when asked.
---

Before running the examples, set `SKILL_DIR` to the absolute path of the `motion-blur` skill directory (the folder containing its `SKILL.md`).

# Motion blur

Every output frame is built from several sub-frames taken at slightly different moments inside a "shutter" window, then averaged. Everything that moves gets blurred in the direction it moves: transitions, slides, zooms, text, cursors. Still things stay sharp. It applies to the whole video, not just transitions.

```bash
bun "$SKILL_DIR/scripts/render-blur.ts" <page.html> <out.mp4> \
  --duration 19.8 --width 1080 --height 1350 \
  --audio assets/voiceover.mp3 --audio assets/music.mp3:0.3 --fade-out 1.2
```

Same options as `html-render` (`--fps`, `--scale`, `--selector`, `--workers`, `--gpu`, `--audio FILE[@start][:vol]`, `--fade-out`, `--crf`, `--keep`) plus:

| Option | Default | Meaning |
|---|---|---|
| `--samples K` | 4 | Sub-frames per frame. 4 is fine for most; 8 for very fast motion (whips, big zooms) so the smear is smooth instead of ghosted |
| `--shutter F` | 0.5 | How much of a frame the shutter stays open. 0.5 is the film look (180 degrees). 1.0 is very smeary. 0.25 is a light touch |
| `--from S --to S` | whole video | Render only this time range, to test the look. Audio is trimmed to match |

## Cost

It takes `K` screenshots per frame, so a 4-sample render takes roughly 4 times as long as `html-render`. So:

1. **Test first.** Render 1-2 seconds around the fastest transition with `--from` / `--to`, look at it, then decide.
2. Use `--samples 4` for the final render unless the test shows ghosting steps (then 8).
3. If the page is mostly still with a few moves, the cost is still paid on every frame. Say so when the video is long.

## What the page needs

Same contract as `video-project-init`: `window.__seek(t)` async, resolving only when the frame is final, plus `__ready` and `__dur`. It also has to be **deterministic for any `t`, in any order**: no CSS transitions or timers running on their own, no state carried from the previous frame. The renderer calls `__seek` with times slightly before and after each frame time; a page that only works when stepping forward in whole frames will flicker or jump.

Things that will not blur correctly:
- Video elements: the sub-frame times inside a clip are fine, but frozen frames in the source video have nothing to smear.
- Particle or random effects that are not seeded by `t`.
- Opaque only. For transparent clips see `alpha-video` (it has no blur step).

## After a render

1. `ffprobe` the file (size, duration, frame count).
2. View a frame in the middle of the fastest move and one of a still moment. The move should be smeared in the direction of motion; the still frame should be as sharp as before.
3. Report the path, size, duration, samples and shutter used, render time, and what was not checked (audio is not audible to Claude).

## Rules

- **Render only when asked.** Do not run two renders at once, and keep workers at 3 or fewer.
- Default look is `--samples 4 --shutter 0.5`. Do not raise the shutter above 0.5 unless the user asks for a heavier look.
- Averaging is done in the video's own colour space with ffmpeg `tmix`. Bright highlights can look slightly dimmer in the smear than in a physical camera; this is expected.

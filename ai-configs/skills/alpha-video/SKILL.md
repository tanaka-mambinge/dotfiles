---
name: alpha-video
description: Export an HTML video page as a video with a transparent background (alpha), so it can be laid over other footage in an editor or a web page. ProRes 4444 .mov for editors, WebM for browsers, or PNG frames. Use whenever the user asks for a transparent video, alpha video, overlay clip, lower third, cutout layer, "no background", or something to drop on top of other footage. Only render when asked.
---

Before running the examples, set `SKILL_DIR` to the absolute path of the `alpha-video` skill directory (the folder containing its `SKILL.md`).

# Alpha video

One command turns a seekable HTML page into a clip with a see-through background.

```bash
bun "$SKILL_DIR/scripts/render-alpha.ts" <page.html> <out.mov> \
  --duration 5 --width 1080 --height 1920
```

| Output name | Result | Use it for |
|---|---|---|
| `out.mov` | ProRes 4444, 10-bit alpha, big files | Editors (Premiere, Resolve, Final Cut, CapCut desktop) |
| `out.webm` | VP9 with alpha, small files | Web pages, Chrome and Firefox. Safari may show a black box |
| `outdir/` (no extension) | one PNG per frame | Anything that wants an image sequence |

Options: `--fps 30`, `--scale 2`, `--selector '#stage'`, `--workers 3`, `--crf 24` (WebM quality, lower is better), `--format mov|webm|png` to override the guess from the name.

There is no audio. Overlays are silent layers; the sound lives on the footage underneath.

## The page must be truly transparent

Same page contract as `video-project-init` (`__seek`, `__ready`, `__dur`), plus:

- No background on `html`, `body` or the stage. A stray background colour, gradient, vignette or grain overlay becomes solid in the clip.
- The stage must be the real output size (the renderer removes any scale transform).
- Everything that should be see-through is genuinely empty. A white `div` that covers the whole frame is not transparent.
- Soft shadows and glows work; they come out as semi-transparent pixels.
- Video elements and three.js canvases are opaque unless the page makes them transparent (`alpha: true`, `setClearColor(0, 0)`).
- Some blend modes (`mix-blend-mode`, `backdrop-filter`) need something behind them. Against nothing they look wrong, so avoid them in overlay clips.

For a preview, add `?bg=checker` support to the page or place the clip on a grey/checkerboard stage. Do not judge transparency on a white page.

## After a render

1. `ffprobe` the file. ProRes shows `prores` with `yuva444p...`; WebM shows `vp9` (ffprobe may print `yuv420p`, but `ffprobe -c:v libvpx-vp9` shows `yuva420p`).
2. Check the alpha is real: `ffmpeg -i out.mov -vf "select=eq(n\,0),alphaextract,signalstats" -f null -` should show a minimum alpha near 0 on a frame with empty space.
3. Put a frame over a coloured background to look at edges: `ffmpeg -f lavfi -i color=c=0x2266ff:s=WxH -i out.mov -filter_complex overlay -frames:v 1 check.png`.
4. Report the path, size, duration and format, and say which formats work where.

## Rules

- **Render only when asked.** Preview with seek and screenshots.
- ProRes 4444 is large (roughly 20-50 MB per second at 1080p). Say so before rendering long clips.
- A transparent clip lives on its own. Exporting the same page with a background is the normal `html-render`.
- Need transparency and motion blur together? `motion-blur` is opaque only, because averaging sub-frames that have alpha leaves dark fringes. For overlays, add blur in the page itself (a short CSS `filter: blur()` on fast elements) or export PNG frames and blur in the editor.

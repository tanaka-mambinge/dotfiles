---
name: image-gen-prefs
description: How to generate realistic photos with the Codex image tool in this project. Use before generating any image asset - covers the run command, realism prompt rules, when to batch into a grid versus generate one image, and how to cut sheets up. Not about any specific subject.
---

# Image generation preferences

## Running it
- Command (from the project root, run in the background, never poll, wait for the completion notice):
  `codex exec --skip-git-repo-check -m gpt-6-luna -C <project dir> - < tmp/p-NAME.txt > tmp/codex-NAME.log 2>&1`
- Write the prompt to `tmp/p-NAME.txt` first. Begin it with: `Generate ONE image and save it as <absolute path>.png.` plus size, orientation and "no text, no watermark, no borders".
- Do not add bypass or "dangerous" flags; the permission check rejects them. If `--skip-git-repo-check` is missing it fails with "Not inside a trusted directory".
- If it cannot save to the requested path, the image is in `~/.codex/generated_images/<session id>/exec-*.png`; copy the newest.
- Output ceiling is about 1536x1024. Ask for the largest size, but plan crops and zooms around that limit.
- Many arguments in one command breaks it ("argument limit"); always feed the prompt through stdin as above.

## Realism rules for the prompt
- Say it is a real, candid photograph, not illustrated. Name the camera and lens: iPhone candid, or full-frame with an 85mm f/1.8 for portraits, 35mm for environments.
- Ask for natural skin texture with visible pores, no beauty filter, no plastic skin, slight motion softness, honest light (window, golden hour, shade).
- State the light direction and mood, the setting, the outfit, the pose or action, and where the subject sits in frame.
- Leave deliberate empty space where UI, text or a crop will go (for example "face right of centre, open space left").
- Say what to avoid in plain words (no glasses, no text, no logos) rather than hoping.
- Never ask for the likeness of a real person. When the user shares reference photos of someone, describe a different, original person with the same general qualities (skin tone, build, vibe), never the same face, hair or outfit.

## Batch or single?
- Single image: a hero or final asset, a specific composition that must be right, anything that needs the full output resolution, or the follow-up after the user has picked one.
- Grid of 4 (2x2, 3:2 cells, thin white gutters): when the user needs to choose between variations (looks, people, styles). Give each cell its own short distinct description. Cells are only about 768 px wide, so regenerate the winner as a single image if it needs more detail.
- Contact sheet of 6 to 9 (3x3): many small, similar supporting assets such as thumbnails, tiles, avatars. Fine when each ends up under about 400 px.
- Never batch when a single subject needs fine detail, or when iterating on feedback about one image.
- Always ask for "no text, no labels" in a grid and refer to cells by position (top-left, and so on) when talking to the user.

## Grids you will cut out: purple key background
- When the cells will be used as cut-outs (stickers, floating cards, anything without its own backdrop), ask for a flat, even, solid purple (#8A2BE2-ish, no gradient, no vignette, no floor shadow) behind each subject and in the gutters, instead of white.
- Tell it: no purple in the subject (clothing, props, light spill) and keep clean, hard edges with a little space around each subject.
- Key it out after cutting the sheet: `magick cell.png -fuzz 18% -transparent '#8A2BE2' -channel A -blur 0x0.6 -level 40%,100% +channel cell.webp`, then check the edges on a light and a dark background and despill any purple fringe.
- Do not use it for scenes that keep their background (candid photos, heroes, feed posts); the plain white-gutter grid stays the default for choosing between looks.

## After generating
1. Look at a downscaled copy first (`magick in.png -resize 900x900\> -quality 70 view.webp`).
2. Cut sheets with ImageMagick (`magick sheet.png -crop 3x3@ +repage cell-%d.png`), then convert for use: WebP, quality about 82, longest side 2000 px for heroes, 360 to 410 px for tiles.
3. Keep originals in `tmp/` and send the user the original grid or image, not only the processed one.
4. Iterate on one attribute at a time from the user's feedback ("less heavy", "darker skin") and change only that in the prompt.

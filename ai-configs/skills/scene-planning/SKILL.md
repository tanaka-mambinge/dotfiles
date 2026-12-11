---
name: scene-planning
description: Plan a generated video with Codex CLI images. A comic-book sketch storyboard of the whole video, then a sketch plan for each scene, plus asset sheets (characters, cars, products and so on) with no background and flat lighting to use as video model references. Use whenever the user asks for a storyboard, scene planning, shot planning, asset sheets, character sheets or reference sheets.
---

# Storyboard, scene planning and asset sheets

Three separate stages. Do only the one the user asked for, then stop and let them react.

| Stage | Output | Looks like |
|---|---|---|
| 1. Storyboard | One sheet for the whole video | Rough comic-book sketch |
| 2. Scene planning | One sheet per scene | The same sketch style, closer in |
| 3. Asset sheets | One sheet per character, car, product and so on | Realistic, flat light, no background |

## Before any stage

- Use what the conversation and project already settle: idea, voice over, length, format. Ask only for what is missing.
- If there is voice over audio, transcribe it with the `video-production` skill's `scripts/transcribe.py` so scenes follow what is actually said and when.
- Project layout: `<project>/assets/` for sheets, `<project>/tmp/` for prompts and logs (add `tmp/` to `.gitignore` if missing).

## Running Codex

Write the prompt to a file, then run in the background and wait for the completion notice:

```bash
codex exec --skip-git-repo-check -m gpt-6-luna -c model_reasoning_effort='"medium"' -s workspace-write -C <project> - < tmp/p-NAME.txt > tmp/log-NAME.log 2>&1
```

- Begin the prompt with `Generate ONE image and save it as <absolute path>.png.` and the size and orientation. The largest size is about 1536x1024, or 1024x1536 upright.
- If the file is not at that path, copy the newest one from `~/.codex/generated_images/<session id>/`.
- Never overwrite an earlier version: `name.png`, `name-v2.png`, and so on.
- To keep something consistent with an existing image, attach it with `-i <file>` and say what to take from it.

## 1. Storyboard

One sheet showing the whole video in order.

Prompt for:
- A hand-drawn comic-book page: black ink line art, rough confident strokes, simple grey shading, white paper. No colour, no photographic detail.
- One panel per beat, in a grid read left to right, top to bottom, each panel in the video's aspect ratio, thick black borders, white gutters.
- A small panel number, and a caption box with the words spoken over that panel, **spelled exactly as given**.
- The same simple character and prop designs in every panel.
- Clear staging: shot size, pose, expression, and a few hand-drawn arrows for movement or camera moves.

In chat, send the image with a short table: panel, what happens, camera. Name the assets that will need sheets, without making them yet.

## 2. Scene planning

After the storyboard is approved. A scene is one generated clip, which may cover one or several storyboard panels.

One sheet per scene (`assets/scene-01.png`), same sketch style, with the storyboard attached for consistency:
- Panels for the key moments of that scene in order: start, action, end. Four is a good default.
- Arrows showing how the subject and the camera move.
- The same framing logic from panel to panel, so positions can be followed.
- Panel numbers only. No captions.

With each sheet give: the voice over lines it covers, its length in seconds, the camera move, and which asset sheets it uses.

## 3. Asset sheets

Only for things that must look the same across clips or must be exact: characters, cars, products, key props, and a recurring location if one is needed.

The point is to show what the thing looks like **without telling the video model how to light it or where to put it**. So:

- **No background.** The subject sits alone on plain solid white: no setting, floor, horizon, props or decoration. If a true cut-out is needed, key it to a transparent PNG.
- **Flat, even, neutral lighting.** No shadows, rim light, glow, reflections of surroundings, colour grade, depth of field, grain or lens effects.
- Neutral pose and expression, straight camera, no perspective distortion.
- Realistic, matching the intended footage, not sketched (unless the video itself is drawn).
- Several views of the same item, identical in every view:
  - Character: full body front, side and back, plus face close-ups from front and three-quarter.
  - Car: front, side, rear, front three-quarter, and the interior if a scene goes inside.
  - Product: front, side, back, top, three-quarter and a detail close-up.
- No text, labels, watermarks or invented logos. For a real product, attach its photos and say to keep it exactly.
- Invent original people. Never copy a real person's likeness.

One subject per sheet (`assets/sheet-<name>.png`). The video prompt should say the sheet is for appearance only.

## Check before showing

Read a downscaled copy. Check panel count and order, caption spelling, that characters and items match across panels, and for asset sheets that the background is empty and the light is flat. Regenerate if not. Say what was not fixed.

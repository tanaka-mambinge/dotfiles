---
name: storyboard
description: Make a storyboard for a video or ad as ONE image showing all scenes (generated with Codex), plus a short text table of the same scenes. Use whenever the user wants to see an ad, promo or short film planned before building it, is unsure what the video should look like, or says "storyboard". Run it before building any HTML video.
---

# Storyboard

A storyboard turns "I'm confused what this will look like" into one picture the user can react to. It comes **before** any build, photo generation or render.

## 1. Get the story, not a questionnaire

Use what the conversation already says. Ask only for what is missing, in one message, recommended option first:

- **What is the one message?** One sentence people should leave with. If unsure, propose one from the brand's own words.
- **Format and length.** For example 9:16, 14 s. Pick from the destination if unsaid (Reels = 9:16).
- **Hard limits.** No local or recognisable places, no faces, no brand names, no invented logos. Ask for any public post.
- **Reference.** If the user shares a reference video, read it first (frames at about 3 fps, montage sheets) and borrow its structure and transitions, never its content.

If the user says the ideas are bad, do not pitch five more. Ask what exactly is off, or give one sharper concrete concept.

## 2. Write the scene list

Seven scenes is a good default for 14 s (2 s each). One idea per scene. Each scene has:

| # | Time | Shot (subject, camera, light) | On-screen text (exact) | Transition out |

Rules:
- Every shot is a **metaphor or an action**, not a layout.
- Text is short, typed or revealed, and spelled exactly. It follows the beat.
- The last two scenes carry the brand and the call to action.
- Name a real transition for every cut (see `video-direction`).
- Vary shots: macro, wide, aerial, UI-like graphic. No two similar in a row.

Show the table to the user in the reply together with the image.

## 3. Generate the one-image storyboard

Write a prompt file in `<project>/tmp/` and run Codex in the background:

```
codex exec --skip-git-repo-check -m gpt-6-luna -c model_reasoning_effort='"medium"' -s workspace-write -C <project> - < tmp/p-storyboard.txt > tmp/log-storyboard.txt 2>&1 &
```

Prompt must say:
- One image: a clean dark sheet with N vertical frames in a grid (4 on top, the rest below), thin white borders, small mono scene numbers and second ranges under each frame, one cell with "<length> / <ratio>".
- Each frame: a realistic cinematic photograph (35mm, film grain, moody low-saturation grade) plus its typed text, **spelled exactly as given**.
- Show the glitch or transition style in the frame where a cut happens.
- The global limits (no local places, no real brands, no identifiable country).
- `Save the final PNG to <absolute path>/assets/storyboard.png`

Save versions as `storyboard.png`, `storyboard-v2.png`, and so on. Never overwrite an earlier version.

The Codex job is finished when the PNG exists, not when the shell command returns. Wait for the file (poll the folder), do not trust the first completion notice.

## 4. Check, then show

1. Make an optimised preview (`magick in.png -resize '1600x1600>' -quality 70 tmp/preview.webp`) and read it.
2. Check: all text spelled right, every scene present, limits respected, nothing local or recognisable, no invented logo presented as the real one.
3. Send the PNG to the user and show the scene table.
4. Note anything the image tool invented (for example a logo) and say it will be replaced with the real asset in the build.

## 5. Iterate by scene number

The user answers with a scene number and a change. Change only that scene (and what it forces), regenerate as the next version, show it again. Keep the previous version.

## 6. Hand-off

When the user approves, the storyboard becomes the build spec:
- Scene list and times go into the project brief.
- Next: shot prompts with `cinematic-shots`, then the HTML build with `video-project-init` and `video-direction`.
- Do not render until asked (see `html-render`).

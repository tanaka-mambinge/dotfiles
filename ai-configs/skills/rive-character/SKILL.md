---
name: rive-character
description: How to build and animate the user's 2D presenter character in Rive for YouTube videos - drawing, rigging, the .riv file writer, animation principles and lip sync to a voice recording. Use when creating or changing a Rive character that talks or presents in a video. Not for games.
---

# Rive presenter character

A cartoon version of the user that presents in YouTube videos, driven by a voice recording.

## Rules from the user
- For YouTube, not a game. It lives in its own new Rive file, apart from the fighting game.
- Character consistency is key: colours, face, hair and outfit are the same in every pose, shot and
  video. The left figure of `flat.png` is the master drawing and its colours are the only palette.
  Anything borrowed from another drawing (extra hands) is recoloured to that palette.
- Style: "flat outline" (`rive-character/presenter/art/looks/flat.png`), a slightly angled front view.
- Rigging and motion must be smooth. Earlier work felt janky; study before building.
- Rive is used without an account (it costs money). Never sign in to it.
- Use the `video-production` skill alongside this one.
- Video work: deliver the HTML page first. Make an MP4 only when asked.

## References
Read the one that matches the step.

| File | When |
|---|---|
| [references/drawing.md](references/drawing.md) | Drawing the character and its parts |
| [references/rigging.md](references/rigging.md) | Bones, weights, head turn, swaps, state machine |
| [references/rive-file.md](references/rive-file.md) | Writing and checking `.riv` files without the editor |
| [references/animation.md](references/animation.md) | Timing, arcs, overlap, gestures, blinks |
| [references/lip-sync.md](references/lip-sync.md) | Voice recording to mouth shapes and head accents |

## Where things are (`~/Documents/Claude/rive-character`)
- `presenter/art/photo.jpg`: the user's photo
- `presenter/art/ref/body.png`, `hands-face.png`: larger tracing references (not yet checked)
- `presenter/audio/test-voice.mp3` and `.json`: 19.07 s test narration and its transcript
- `tools/riv.py` writer, `tools/icons.py` path reader, `tools/frames.html` frame sheets
- The new character file goes in `presenter/presenter.riv`

## State on 26 Nov 2026
Study and references done, audio transcribed. Nothing is drawn, rigged or animated yet.

---
name: spider-verse
description: Add comic-book effects in the style of the animated Spider-Verse films to real footage of a person - words that pop in with the voice, solid comic shapes, a travelling line, hand-drawn circles round objects, printing dots and colour-split hits, with the person cut out so things pass behind them. Use whenever the user asks for Spider-Verse style, comic style effects, or moving words, lines and shapes on a video.
---

Before running the examples, set `SKILL_DIR` to the absolute path of the `spider-verse` skill directory (the folder containing its `SKILL.md`).

# Spider-Verse style effects

Real footage stays real and smooth. The effects are drawn around the person, timed to what they say. The result is one HTML page (`index.html`) that plays the clip, the voice and the effects together.

## Restraint comes first

The first full version of this look was judged "too many effects". The template ships at the toned-down level. **Start there and only add more when the user asks.**

- One main thing at a time: a word, or a shape, or the line, or circles. The poster moment and the biggest word are the only peaks.
- At most one spiky burst behind a word, one set of speed rays (inside the poster moment), one colour swipe, three circles on screen.
- No squiggles over the head, no spark flicks, no opening swipe, unless asked.
- Printing dots stay faint (`LOOK.dots` about 0.28), the colour edge thin (`edge` 5, `kick` 11), jolts short (strongest about 20, ordinary 5 to 11).
- Leave quiet stretches where only the person and a small caption are on screen.

When asked to tone it down a little, remove the extra layers first (second ray set, sparks, swipes, spare circles), then soften dots, edges and jolts. Keep the words and the peaks.

## The ingredients

| Effect | Where in `shot.js` | Use it for |
|---|---|---|
| Big slanted words with cyan and pink offset and a thick dark edge | `WORDS`, `kind: 'big'` | Stressed words |
| Yellow or white narration boxes | `WORDS`, `kind: 'caption'` | Small linking words |
| Spiky burst | `BURSTS` | Behind the one or two biggest words |
| Flat travelling line that loops round the person | `LINE` | Carrying the eye through a quiet stretch |
| Hand-drawn circles | `CIRCLES` | Marking real objects as they are talked about |
| Flat-colour poster with a white sticker edge | `POSTER` | One exclamation, under half a second |
| Slanted colour bars | `SWIPES` | Wiping out of the poster moment |
| Jolt and colour split | `HITS` | The start of stressed words |
| Dots, colour grade, comic panel edge | `LOOK`, built in | The whole clip |

## Rules that make it work

- **Time everything from the voice.** Get word times with the `video-production` skill's `scripts/transcribe.py`. Those word times are estimates, so check them against the sound.
- **Use the user's audio exactly as recorded.** Never shift or stretch it.
- **Depth.** Words, shapes and circles sit behind the person by default. Only punch words and captions go in front (`front: true`), and never over the face.
- **Footage is smooth, drawings step.** Drawn things redraw 12 times a second (`twos`), the video plays at its own rate.
- **The person stays the brightest thing.** The background is graded cooler and the cut-out is lifted.
- **Nothing drawn crosses lettering.** Circles, sparks and lines go under words. Every word stays inside the frame, clear of the hair and of other words.
- **Same time, same picture.** No random numbers or running state in `render(t)`; use `rand(n)`.
- **Never jump the audio while it plays.** It sets the clock. Correcting it during playback makes the sound choppy.

## Steps

1. **Project.** Follow `video-project-init`. Copy this skill's `template/` contents into the project folder, and put the clip and the voice recording in `assets/`.
2. **Watch the clip** (a frame sheet) and note where the person, the empty space and the nameable objects are, and how the camera moves.
3. **Cut out the person** over the whole clip with the `rotoscope` skill. Check its preview before going on. Keep furniture and held objects in or out deliberately, since they decide what passes behind.
4. **Prepare the pictures**, from the project folder:

```bash
~/.venvs/rotoscope/bin/python "$SKILL_DIR/scripts/prepare.py" assets/clip.mp4
```

It writes the frames, soft-edged cut-outs and `assets/track.json` (clip size, rate and head position).

5. **Write `shot.js` for this shot.** Replace every example value: length, voice, words, bursts, line points, circle keys, poster time, hits. Do not leave the example's positions in. `scene.js` stays as it is unless the user wants a new kind of effect; add it there and keep its settings in `shot.js`.
6. **Preview** through the preview tool (a static server on the project folder, set up in `.claude/launch.json`).
7. **Check the frames** before saying it works, from the project folder with the preview running:

```bash
bun "$SKILL_DIR/scripts/sheet.ts" http://localhost:PORT all 0 6 0.17 9 240
```

Then `sheet.ts http://localhost:PORT name --at 1.5,2.3` for full frames. Cover every moment, and sample about every 0.04 to 0.08 seconds where something enters, leaves or wipes. Look for words that are clipped, overlapping or on the face, lines over lettering, circles that drift off their object, holes or halos in the cut-out, and anything too busy. The side preview pane slows animation, so it cannot judge smoothness.

8. **Hand over** the preview link and say what was added and what was not checked. Make an MP4 only when asked (`html-render` skill).

## Placing things

- Positions in `shot.js` are in picture pixels (1080 x 1440 by default). The clip is scaled to fill the picture.
- Line points are `[x, y, behind]`. Start and end off screen. Set `behind` to 1 where the line goes round the back of the person; switch between front and back outside their outline, or where the crossing should read as going round them.
- Circle keys are `[frame, x, y, half width, half height]`. Read the object's position off frames every 6 to 12 frames while the camera moves.
- The head position is taken from the top of the cut-out. Raised hands or something held above the head will mislead it; it only steers the rays in the poster moment.
- The frame sheet tool uses the Playwright already installed with the `reanimate` skill.

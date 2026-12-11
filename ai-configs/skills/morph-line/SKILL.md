---
name: morph-line
description: Make a "morph line" video - one flat-3D line that writes a word, travels (loops, shoots up, falls) across one big world and draws the next shape, its tail reeling in behind it. Use whenever the user asks for a morph line, tube line, 3D tube text that turns into other things, a single line that draws words and shapes one after another, or "the line thing". Starts from a working three.js + GSAP template.
---

Before running the examples, set `HTML_RENDER_SKILL_DIR` to the absolute path of the `html-render` skill directory and `SKILL_DIR` to the absolute path of the `morph-line` skill directory (the folder containing its `SKILL.md`).

# Morph line

One thick line. It writes "hello", then sets off: the front travels on and draws the next shape while the start shrinks along behind it. A camera follows it through one large world.

A working copy is in `template/` (22 s, 1920x1080, seven scenes: hello, heart, wow, star, knot, loops, hello). Start from it. Do not rebuild the drawing, camera or tail from scratch; they took several rounds to get right.

## What the effect must be

These came from the user rejecting earlier versions. Keep all of them unless they ask otherwise.

| Do | Do not |
|---|---|
| Draw each new shape with the same pen, starting from nothing like handwriting | Morph one shape's outline into the next |
| Shrink the tail **while** the front travels and draws | Leave the old line behind as a trail |
| Let the old shape be pulled along into the journey | Make the old shape vanish before the new one has started |
| Look flat 2D with a 3D feel: flat colour, one shaded side, a glint, a drop shadow | Glossy realistic 3D tubes |
| Make it one big scene: pan and pull back, shoot up, fall, loop | Separate scenes with cuts |
| Keep the background one plain colour that changes gently | Drifting dots, blur, streaks, camera tilt or sway, ripples along the line |
| Keep tight turns (the top of an "h") completely still once drawn | Geometry that rebuilds every frame and flickers |

## Start a project

Read `video-project-init` for where the project goes, then:

```bash
mkdir -p <project>/tmp && cp "$SKILL_DIR"/template/* <project>/
```

```bash
cd <project> && bun install
```

`bun install` fetches `three` and `gsap`. Serve the folder over `http://` (never `file://`) and open the link it prints; run this from the project folder in the background. It picks a free port, so it never clashes with another preview:

```bash
bun -e 'console.log(Bun.serve({port:0,async fetch(r){const p=new URL(r.url).pathname,f=Bun.file("."+(p=="/"?"/index.html":p));return await f.exists()?new Response(f):new Response("",{status:404})}}).url.href)'
```

Needs `bun` and a browser with 3D graphics.

| File | Holds | Edit it |
|---|---|---|
| `scene.js` | The story (`SCENES`), path, timeline, camera, drawing. Exports `DUR`, `canvas`, `render(t)`, `sharpness` | Always |
| `shapes.js` | Joined-up letters and the shapes | When new letters or shapes are needed |
| `index.html` | Stage, player bar, `__seek` / `__ready` / `__dur` | Rarely (title, size) |

The template has no sound, so its player has no mute button. If the user adds sound, add the audio handling from `video-project-init` section 3b.

## Direct the story: `SCENES`

The list at the top of `scene.js` is the whole film, in order.

| Field | Meaning |
|---|---|
| `shape` | Points from `shapes.js`, e.g. `word('hello')`, `heart()` |
| `at` | `[x, y]` centre of the shape in the world. y is up |
| `colors` | Two colours, graded along the shape. Six-digit `#rrggbb` only, same for `bg` |
| `bg` | Background colour while this shape is the subject. Dark and tinted |
| `via` | Points the line sweeps through on the way here: `[x, y, directionX, directionY]` |
| `time` | Seconds for the journey **and** drawing together |
| `level` | `true` for a shape with its own depth (`knot()`) |
| `beat` | `true` for two heartbeats after drawing (one scene at most, not the first) |

The first scene needs no `via` or `time`: it is simply written on. Every later scene needs both (`via` may be `[]`).

### Journeys

The view is 18 units wide and about 10 tall. Neighbouring shapes sit roughly 17 to 26 units apart.

- The line leaves along the last stroke of the old shape and arrives along the first stroke of the new one. `via` only describes what happens between.
- `via` points are in world coordinates, like `at`. The direction can be any length: `[1, 1]` means up and to the right.
- A shape begins at `at` plus its start offset, and ends at `at` plus its end offset (table under Shapes). Use these to aim the points before and after it.
- Give each journey one clear idea: loop the loop, shoot up, hop, fall and swing, dash along.
- A loop is a ring of points with the direction turning steadily (the heart journey: right, up, left, down, right).
- A shoot-up needs very few points: one heading right, one heading straight up.
- Use few points, spaced well apart. Crowded points or directions that disagree give boxy loops and kinks.
- Place `at` so the last `via` point leads naturally to where the new shape begins (words begin at their lower left, the heart at its bottom tip).

### Length

Total seconds = 0.1 + `WRITE` + `HOLD`, plus (`time` + `HOLD`) for every later scene, plus 0.35 if a scene has `beat`, plus 1, rounded up to a tenth. The template: 0.1 + 2.1 + 0.65 + 13.9 + 6 x 0.65 + 0.35 + 1 = 22. To hit a target length, change the `time` values (2 to 2.8 works) or `HOLD`.

## Shapes

Offsets are from `at`. Headings are in degrees: 0 is right, 90 is up, -90 is down.

| Call | Drawn size | Starts at, heading | Ends at, heading |
|---|---|---|---|
| `word('hello')` | 11.4 x 4.2 | -5.7, -2.0 at 47 | 5.7, -0.6 at 31 |
| `word('wow')` | 11.4 x 2.1 | -5.7, -0.9 at 60 | 5.7, 0.6 at 19 |
| `heart()` | 6.4 x 5.8 | 0, -2.9 at 78 (goes round the right side first) | 0, -2.9 at -78 |
| `star()` | 6.4 x 6.2 | -2.0, -3.1 at 31 | -2.0, -3.1 at -103 |
| `knot()`, needs `level: true` | 6.1 x 5.7 | 0, -3.4 at 3 | 0, -3.4 at -3 |
| `loops()` | 11.6 x 2.6 | -5.8, -1.3 at 3 | 5.8, -1.3 at -3 |

Other words start at their lower left and end at their lower or middle right. For exact numbers, read the first and last point of the returned list.

### Word size

`word(text, width, height)` shrinks the word to fit inside `width` x `height` (default 11.4 x 5.2). The line stays equally thick, so a long word at the default size clogs up: ten letters become an unreadable blob.

- Up to about 6 letters: leave the default.
- Longer: allow about 2 units of width per letter and a height of 6, e.g. `word('hellohello', 18, 6)`.
- Beyond about 16 wide the camera pulls back to fit, so everything looks smaller. Two scenes often read better than one very long word.

### New letters

**Only `h e l o w` exist.** Any other character crashes `word()`, so draw the missing ones in `LETTERS` first.

Add entries like these. All three are tested; `n` and `y` are not in the template, so paste them in if wanted.

```js
// small letter, already in the template
e: { w: 1.12, d: [[.35,.4, .84,.55, .82,.85], [.8,1.14, .4,1.12, .24,.8], [.08,.46, .16,0, .55,0], [.8,0, .98,.15, 1.12,.35]] },
// small letter with two humps
n: { w: 1.3, d: [[.1,.7, .24,1.02, .38,1.0], [.52,.96, .22,.2, .18,0], [.3,.5, .58,1.02, .86,1.02], [1.16,1.0, .74,0, 1.0,0], [1.12,0, 1.2,.15, 1.3,.35]] },
// letter that drops below the line
y: { w: 1.45, d: [[.1,.7, .24,1.0, .38,1.0], [.54,.98, .06,0, .46,0], [.74,0, .98,.6, 1.08,1.02], [.96,.4, .86,-.9, .46,-1.08], [.12,-1.2, .1,-.55, 1.45,.35]] },
```

- `w` is how far the pen advances. `d` is a chain of curves `[c1x, c1y, c2x, c2y, x, y]`.
- Baseline is 0, small letters are 1 tall, tall letters reach about 2.15.
- Each curve starts where the pen already is, including the first, which starts at the previous letter's exit. Finish near `(w, .35)` heading up and right so the next letter joins. Letters like `o` and `w` leave higher (about `.8`).
- Tails go down to about -1.1.
- Only lowercase has been drawn. A space crashes too, and because the line never lifts, words in one `word()` stay joined. Put separate words in separate scenes.
- One stroke only, in handwriting order. No pen lifts: dot an `i` or cross a `t` with a small loop back, or choose another word.
- After adding a letter, look at it at full size next to its neighbours. The slant and smoothing are applied for you.

### New shapes

Export a function that returns evenly spaced `THREE.Vector3` points as one continuous line:

```js
export function bolt() { return fit(soften(resample(corners), 40), 7, 6); }
```

- In the example, `corners` is the outline as many points in drawing order, filling in each straight side, as `star()` does.
- Pass it through `resample` (even spacing) and `fit` (centres it and sets the size).
- `soften` rounds corners; the star uses 40 to 60 passes, curves need about 8.
- Pick start and end points the pen can enter and leave without doubling back.
- Keep `z` at 0, except to say which strand passes over in a weave.
- Choose shapes that suit the subject. Keep them simple: a coiled, busy outline reads badly.

## How it works

1. **One path.** All journeys and shapes are joined into one list of points with a running distance. Height (`z`) rises slowly along it, so newer strokes pass over older ones.
2. **Front and tail.** `reach()` is how far the pen has got. `trail()` is where the visible line begins. During a journey the tail moves ahead of schedule in the middle (`SHRINK`), so the line gets short while travelling and grows again while drawing. It never drops below `SHORTEST`.
3. **Camera.** Worked out once for the whole film: it glides after the middle of the visible line and starts pulling back early enough that nothing leaves the frame.
4. **Drawing.** A very close row of round beads, each fixed to its place on the path, shaded in flat bands, plus an offset shadow pass. Beads never move once drawn, which is why there is no flicker. A single extra bead rounds off the moving tip.
5. **Colour.** Changes go round the colour wheel (`blend`), not straight through RGB, which turns grey. So a journey between far-apart colours shows the ones in between: orange to blue passes through yellow and green. Pick the next scene's first colour close to the last one's second if that is unwanted.

Everything depends only on `t`.

## Settings in `scene.js`

| Name | Now | Raise it to |
|---|---|---|
| `WRITE` | 2.1 | Write the first word more slowly |
| `HOLD` | 0.65 | Rest longer on each finished shape |
| `SHRINK` | 0.27 | Make the line shorter mid-journey |
| `SHORTEST` | 11 | Keep more line visible while travelling |
| `FOLLOW` | 9 | Smoother, lazier camera following |
| `GLIDE` | 17 | Earlier, gentler zoom changes |
| `VIEW` | 18 | Show more of the world (also change the framing numbers below) |
| `RADIUS` | 0.3 | A thicker line |
| `STEP` | 0.02 | Keep low: larger gaps show beads |
| `LAYER` | 0.2 | Separate crossing strokes more in depth |

Another frame shape (4:5, 9:16) is **untested**. Change `W` and `H` in `scene.js`; the 1920 / 1080 values in `index.html`; and in `fits`, set `8.1` to about 0.9 of half the view width and `4.3` to about 0.85 of half the view height. Then re-place the shapes.

## Watch it before saying it is done

Single stills are not enough: they have passed while transitions ran off the frame and loops looked boxy. Look at the whole film in 0.2 s steps.

Run this in the page (opened with `?play=0&chrome=0`). It lays frames out as a sheet and lists the times when the line reaches the frame edge. Screenshot it, a few seconds at a time.

```js
window.__sheet = async (from, to, step = .2, cols = 5) => {
  document.getElementById('sheet')?.remove();
  const times = []; for (let t = from; t <= to + 1e-6; t += step) times.push(+t.toFixed(2));
  const w = 1600 / cols, h = w * 9 / 16, src = document.querySelector('#stage canvas');
  const sheet = Object.assign(document.createElement('canvas'), { id: 'sheet', width: 1600, height: Math.ceil(times.length / cols) * h });
  const g = sheet.getContext('2d'), probe = new OffscreenCanvas(192, 108).getContext('2d', { willReadFrequently: true }), edge = [];
  for (const [i, t] of times.entries()) {
    await __seek(t);
    const x = (i % cols) * w, y = Math.floor(i / cols) * h;
    g.drawImage(src, x, y, w, h); g.fillStyle = '#fff'; g.font = '16px sans-serif'; g.fillText(t + 's', x + 6, y + 18);
    g.strokeStyle = '#aaa'; g.strokeRect(x, y, w, h);
    probe.drawImage(src, 0, 0, 192, 108);
    const d = probe.getImageData(0, 0, 192, 108).data, rim = [];
    for (let py = 0; py < 108; py++) for (let px = 0; px < 192; px++) if (!px || !py || px === 191 || py === 107) rim.push((py * 192 + px) * 4);
    const usual = [0, 1, 2].map(c => rim.map(k => d[k + c]).sort((a, b) => a - b)[rim.length >> 1]);
    if (rim.some(k => usual.some((v, c) => Math.abs(d[k + c] - v) > 40))) edge.push(t);
  }
  sheet.style.cssText = 'position:fixed;left:0;top:0;width:100%;height:100%;object-fit:contain;object-position:top;z-index:9;background:#000';
  document.body.append(sheet);
  return { frames: times.length, touchingEdge: edge };
};
await __sheet(0, 5);
```

Look for:

- anything touching the edge, or a nearly empty frame with a tiny line;
- the line too short or too long during a journey;
- a word too small or clogged to read;
- boxy loops, kinks where a journey meets a shape, strokes crossing so a letter cannot be read;
- muddy colours partway between two scenes;
- a finished word that cannot be read during its hold.

Then play it through once for jumps in the camera. Fix what looks worst first.

## When something looks wrong

| Symptom | Fix |
|---|---|
| Old shape stays as a trail | The tail is not following: check `trail()` and that every scene after the first has its `go` tween |
| Old shape disappears too early | Lower `SHRINK` or raise `SHORTEST` |
| Frame nearly empty mid-journey | Shorten the journey, or raise `SHORTEST` |
| Line leaves the frame on a fast move | Raise that scene's `time`, or raise `GLIDE` |
| Boxy loop or kink | Fewer `via` points, spaced further apart, directions turning one way |
| Corner pinches or letter looks lumpy | More `soften` passes |
| Grey or olive between scenes | Choose neighbouring hues for `colors` and `bg`. Known: the template's star to knot background passes through dark olive |

## Export

Only when the user asks. Use `html-render` (the page already meets its contract), or `motion-blur` if they want smeared movement.

```bash
cd <project> && bun "$HTML_RENDER_SKILL_DIR/scripts/render.ts" index.html morph-line.mp4 --fps 30
```

This page draws in 3D, so check which graphics the renderer reports; without the graphics card it is very slow.

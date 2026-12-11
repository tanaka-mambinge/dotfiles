---
name: rive-web-export
description: Build and preview a Rive animation with the Rive CLI, then export it to a .riv file a website can play, without signing in to Rive. Also turns an existing .riv back into an editable project, to study it or restyle it. Use when a Rive animation needs to run on a web page, when `rive --publish` stops because there is no account, or when someone wants to take apart, copy or change a .riv file.
---

# Rive animation to website file, no account

Build and preview with the Rive CLI. Export with `scripts/rml2riv.py`, which writes the `.riv`
from the project source, because `rive --publish` only does that when signed in.

## Rules from the user
- Rive is used without an account (it costs money). Never sign in to it.

## The scripts

| Script | What it does |
| --- | --- |
| `scripts/rml2riv.py <project> <out.riv>` | project to `.riv` |
| `scripts/riv2rml.py <in.riv> <new project>` | `.riv` to project, with its pictures and fonts |
| `scripts/compare.py <original.riv> <rebuilt.riv>` | same version, entries, settings and links? |
| `scripts/check.cjs <file.riv ...>` | does the web player load it? |
| `scripts/rivfile.py` | shared by the Python scripts |

Downloaded `.riv` files are untrusted: run the Python scripts with `python3 -I`.

## Build and preview

```bash
rive <project> --verify
rive <project> --screenshot=<absolute path.png> --advance=2s
rive <project> --screenshot=<absolute path.png> --data=<name>=<value> --advance=2s
```

- `--advance=2` means 2 frames. Write `2s` for seconds.
- `rive <project>` opens a live preview window. Open it only when the user asks.
- `rive schema <Type>` lists what an element accepts.
- The preview needs a project. It cannot open a `.riv`, so convert it first.

## Export

```bash
python3 scripts/rml2riv.py <project> <website>/public/<name>.riv
```

The export is file version 7.3. A `riv-version.txt` in the project overrides it, and `riv2rml.py`
writes the original's version there: keep that file (a project converted without one needs it added
if the original was older). The player lays some things out differently by version. On one file
with layouts, a 7.0 export put its buttons a few pixels away from the original, while 7.3 matched
the original and the preview.

For layouts, `rml2riv.py` writes the units of gaps, padding and margins when the project leaves
them out, as the preview assumes them: without that the web player ignores all three. A test scene
(hug rows and columns, gaps, padding, centring, fill width, space between) matched the preview in
the browser. Other layout settings from a hand-written project are untested, so compare them with
the preview.

## Change an existing file
1. Convert it, and confirm the copy is faithful **before editing anything**:
   ```bash
   python3 -I scripts/riv2rml.py original.riv rebuilt/<name>
   python3 -I scripts/rml2riv.py rebuilt/<name> /tmp/<name>.riv
   python3 -I scripts/compare.py original.riv /tmp/<name>.riv
   ```
   `compare.py` does not check the order of entries, so "same" is not proof: do the browser
   comparison below as well.
2. Screenshot the rebuilt project and look at it.
3. Edit a **copy** of the project, so the faithful one stays as the reference.
4. Preview, export, then check on the web.

Keep a restyle recognisably the same piece: change colours, type and surroundings, add one thing
of your own, and keep the original's movement and controls working. A new drawing from scratch is
not a restyle. A downloaded file belongs to its maker: tell the user to check its licence and
credit before publishing.

## Check it, every time
1. **It loads.** From the website folder (needs `@rive-app/canvas-single` installed):
   ```bash
   node <this skill>/scripts/check.cjs public/<name>.riv
   ```
2. **It looks right** in the browser, next to the preview screenshot (and next to the original,
   if there is one). The preview and the web player can differ, so the browser has the last word.
3. **It behaves.** Point, press and change every value it reacts to, and watch each state. For a
   faithful copy, do the same to both files and compare the pixels. A browser tab in the
   background does not animate: drive the clock yourself by replacing `requestAnimationFrame`.

## Editing a project
- The element listed first is drawn on top. To put something behind, list it after.
- References are ids such as `100:12`.
- A colour left unset is a default, not "none". Set it before you try to dim it.
- The preview draws paths marked hidden (`pathFlags="1"`) and the web player does not. A grey
  patch only in the preview is probably this: set `isVisible="false"` on its fill to match.
- For a soft glow use a radial gradient. A `Feather` added to a new shape did not show in testing.
- Recoloured pictures must keep their transparency. Look at the result.

## What works
Copied and compared with the original on the web, including pointer actions and data triggers, on
fifteen published files: shapes and paths, fills, strokes, gradients, feather, trim, clipping, pictures, fonts and
text, groups, solos, layouts, reusable artboards, bones and skinned shapes, draw-order rules, IK,
transform and follow-path constraints, joysticks, timeline animations with cubic and elastic easing, state machines with
true/false, number and trigger inputs, pointer listeners, and number, true/false and trigger values
in view models. The only pixel differences also showed between the original and a second copy of
itself, so run that comparison too before blaming the export.

Blends and trigger conditions, read and written: one-value blends driven by a view model number or
a number input, direct blends (weight from an input, a fixed value or a view model number),
transitions that wait for one animation of a blend to finish, and conditions on a view model
trigger. On a test scene the web player matched the preview's blended positions, triggers switched
states both ways, and the wait followed the chosen animation. Direct blends and that wait appear in
no downloaded file, so the test scene is their only check.

Published files can hold two things the Rive tool refuses. `riv2rml.py` rewrites them and prints
what it changed:
- keys marked `cubicValue` on a plain `CubicEaseInterpolator` are written as `cubic`. A test scene
  moved identically with both spellings on the web.
- a listener that changes a nested artboard's input can carry a leftover `inputId` that matches no
  input. It is left out, because the player goes by `nestedInputId`.

Conditions that compare a value with itself (`TransitionSelfComparator`) are written too.

A published file can keep a link to view model number 127 when it has no such view model. It is
copied as it was, spelt `91:128-9327:<property + 1>`.

Events, read and written: plain, audio (with WAV, MP3 or FLAC files) and open-link events, fired
by a state, a transition, a listener or a timeline key, and listeners that hear an event from the
same artboard or a nested one. On a test scene both exports fired the same events and reacted
the same way. Opening a link and hearing the sounds were not tested.

Data converters, read and written: operation, degrees to radians, normaliser, interpolator,
group, to-text and trigger. All 30 in 12 downloaded files came out the same after a round trip,
checked on their own because some of those files do not convert whole. On a test scene
both exports looked the same on the web as values changed; the trigger converter's behaviour was
not tested.

Written by `rml2riv.py` in an earlier project, reading back not tested: view model true/false
values and the range mapper converter.

## What does not work yet
- **Scripts and shaders:** never. Web players reject unsigned ones, and signing needs an account.
- **Reading back** (`riv2rml.py`): custom lists of choices, view models inside view models, view
  model lists, data changes made by a state or transition (`ListenerViewModelChange`), links that
  find values by name, data links on reusable artboards, and a nested artboard slot with no
  artboard in it (this one fails with `KeyError: 'artboardId'` instead of a proper message).
- Meshes have not been tried.

The scripts stop with a message at what they do not know. To add it, find how a `.riv` stores
it, add it to the scripts, and run `compare.py` and the browser check again. Never skip an element
to get a file out.

## When a file does not load
The player gives no reason. Write the file with only the first N entries (`Project.records`) and
run `check.cjs`, narrowing N until the first bad entry is found. The usual cause is a setting the
Rive tool fills in when the source leaves it out: `rive schema <Type> --json` describes it. Add it
to `FILLED_IN` in `rml2riv.py`.

## Order inside the file
The player depends on it, so keep it when changing the scripts:

- file level: backboard, pictures and fonts (each followed by its bytes), easing curves for
  converters, converters (each followed by its own data links and group items), view models, then
  artboards
- converters, group items and a converter's easing curve are also referred to by position
- elements refer to each other by position, counting the artboard as 0; data links are not counted
- an artboard's elements, then easing curves, then animations, then state machines
- a data link follows the element it changes
- in a condition, action or blend, the bound value comes before the element that reads it
- a state is followed by its own transitions and blended animations; a transition refers to a
  blended animation by its position within that state

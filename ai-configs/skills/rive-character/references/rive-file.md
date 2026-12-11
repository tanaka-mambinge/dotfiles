# Rive files without the editor

`rive-character/tools/riv.py` writes version 7 files: `RivFile(id).add(type, **props)`, then `.save(path)`.
Type and property numbers come from the generated headers in `rive-app/rive-runtime`
(`include/rive/generated/*_base.hpp`). Files made this way likely do not open in the Rive editor.

Play them with `https://unpkg.com/@rive-app/canvas-advanced@2`.

## Already in the writer
Artboard, node, bones, skin, tendon, weight, images and meshes, IK constraint, shapes, points path,
detached cubic vertex, rectangle, fill, stroke, solid colour, text and font, events, listeners, linear
animation with number keys, state machine with layers, states, transitions, booleans and triggers.

## Still to add (numbers must be read from the headers, do not guess)
Straight and mirrored vertices, curve weights, clipping, solo, joystick, cubic interpolators, draw rules,
number input and blend states.

## Gotchas
- Vertex positions use `vx` / `vy` (24 / 25), not `x` / `y`; wrong keys draw dots.
- Read reported events before advancing the state machine.
- `tools/frames.html` draws frame sheets synchronously, so it works while the browser pane is hidden.
  Live playback checks need a visible or headless browser, because hidden pages stall animation frames.

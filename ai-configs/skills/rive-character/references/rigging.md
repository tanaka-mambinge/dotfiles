# Rigging

## From Rive's docs
- Parent rigid parts (hands, shoes, glasses) to a bone.
- Bind bending parts to bones with weights. Blend weights between both bones at a joint and weight curve
  handles separately from their points. Rigid and bound parts can be mixed in one rig.
  https://rive.app/docs/editor/manipulating-shapes/bones
- Joysticks blend one timeline per axis from one handle: head turn on x, nod on y.
  https://rive.app/docs/editor/manipulating-shapes/joysticks
- Solos show one child at a time and skip drawing the rest: hand and prop swaps.
- Blend states mix timelines from a number; additive blends layer face poses.
  https://rive.app/docs/editor/animate-mode/animation-mixing

## Plan (not yet tried)
- Bones: hips, spine, chest, neck, head; each arm upper, forearm, hand; each leg thigh, shin, foot.
- Elbows must keep their width when bent. Options: a half-angle helper bone, or two overlapping rounded
  shapes in one Shape with the stroke drawn under the fill so they merge into one outline.
- Head turn by parallax: nose, mouth, glasses, ears and hair shift by different amounts.
- Mouth: one set of paths with the same points in every shape, so it can morph; teeth and tongue clipped
  to the opening.
- Glasses on their own node so they can slide down the nose and show the eyes and brows.
- State machine layers that key different things: body idle, gestures, eyes and brows, mouth.

## Proven in the fighting game (`fighter/tools/build.py`)
- Early-exit flag (32) on transitions stops triggers being lost during a blend.
- Draw order: items listed earlier in the file draw on top.

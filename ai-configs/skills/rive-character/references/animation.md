# Animation

Notes in our own words from Richard Williams, The Animator's Survival Kit (user's copy in `~/Downloads`;
PDF page = printed page + 6). Read so far: PDF pages 40-63, 90-101, 222-261, 279-294, 309-332. Walks and
runs are covered in the fighting game's `fighter/tools/motion.py`.

- Spacing: slow in and slow out. The middle pose sets the character of a move, so place it off-centre.
- Arcs on every path. On a head turn, dip through the middle and blink during it.
- Overlap: parts start one after another (hips, chest, shoulder, elbow, wrist, fingers).
- Counteraction: one part goes forward or up while another balances it.
- Anticipation: a smaller, slower move the opposite way first; 1-2 frames of it gives snap.
- Takes: anticipate down, accent up, settle. A hard accent bounces back, a soft one carries on.
- Acting: eyes, then head, then body. Change expression before or after a big move, not during it.
- Offset the two hands so they never mirror each other exactly.
- Moving holds: keep breathing and tiny weight shifts, never freeze.
- Blink: starts slow and speeds into closed; opens in small steps first, then to open.
  With sunglasses on, show life through brows, head and mouth.

## Rive easing
Cubic for slow in and out, cubic value or elastic for overshoot, hold for swaps.
https://rive.app/docs/editor/animate-mode/interpolation-easing

## Checking
Look at dense frame sheets of every move and every transition between moves, and judge how it looks,
before saying it works.

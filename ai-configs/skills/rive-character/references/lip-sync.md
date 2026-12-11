# Lip sync

## Timing from audio
```bash
python3 ~/.claude/skills/video-production/scripts/transcribe.py <audio> --output <file>.json
```
Word timings are estimates spread inside each segment, not measured. Tighten them against the loudness of
the recording (word starts, pauses) before placing mouth shapes.

## Principles (Williams, dialogue chapter)
- Animate word shapes and phrases, not every letter.
- Closed shapes (M, B, P, F, V) need at least 2 frames at 24 fps.
- Pop into the stressed vowels; the mouth opens on the sound.
- Head accent lands 3-4 frames (about 125-170 ms) before the sound: dip first, then up.
- Upper teeth stay fixed while the jaw moves. The tongue snaps, never eases.
- Plan one gesture per thought, with the body leading and the mouth last.

## Mouth shapes
Rest/smile, closed (M B P), teeth on lip (F V), wide (EE), open (AH), round (OH), small round (OO/W),
teeth (S T D), tongue (L TH).

## Test narration (`presenter/audio/test-voice.mp3`, 19.07 s)
| Seconds | Line | Gesture idea |
|---|---|---|
| 0-2 | This is the DJI Mic Mini. | present with palm up |
| 2-4 | Two small wireless mics. | show two fingers |
| 4-7 | A receiver that plugs right into your phone. | small plug-in motion |
| 7-9 | Just press record and you'll sound great, | press, then thumbs up |
| 9-11 | at home or outdoors, | one side, then the other |
| 11-14 | with noise cancelling for the wind and the crowd. | calm hand, head shake |
| 14-16 | Two mics and a receiver. | two fingers again |
| 16-17 | $100. | strong accent, brows up |
| 17-19 | Message us to order. | point to the viewer |

A "two fingers" hand drawing is needed in addition to the list in `drawing.md`.

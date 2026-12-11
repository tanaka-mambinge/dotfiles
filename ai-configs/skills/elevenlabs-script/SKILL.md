---
name: elevenlabs-script
description: Write a voiceover script for ElevenLabs. Gives 3 clearly different variations by default, each as raw paste-ready text with [tone] tags before words, phrases or sentences, no timestamps and no blank lines. Use whenever the user asks for a script, voice over, VO, narration, or text to paste into ElevenLabs.
---

# ElevenLabs script

## What to produce

Raw text the user pastes straight into ElevenLabs, given in chat. Nothing else. Do not save it to a file unless asked.

- **3 variations by default**, or the number the user asks for. Make them clearly different in angle, wording and delivery, not the same lines with swapped tags. Each goes in its own plain code block so it copies cleanly.
- **Nothing before, between or after the blocks.** No intro, notes or explanations unless the user asked.
- **Tone goes in square brackets directly before what it affects**: a whole sentence, a phrase, or one word. A tag can sit mid-sentence.
  `[warm] Meet the DJI Mic Mini.`
  `[excited] Clip it on, [whispers] and go.`
- **No timestamps, scene numbers, labels, titles, speaker names or visual directions**, inside the blocks or around them.
- **One line per sentence or beat.** A line can be as short as one word.
- **Never leave an empty line**: not between lines, and not at the start or end of a block. Use `[pause]` on its own line for a break instead.

```
[calm] You've had that idea for a while.
[curious] The one you keep [emphasized] almost starting.
[pause]
[confident] Start.
```

## Tone tags

Use short, natural, ElevenLabs-friendly tags. A tag is usually one word; use a few words only when one is not enough. Common ones that work:

`[warm]` `[confident]` `[excited]` `[calm]` `[curious]` `[playful]` `[serious]` `[whispers]` `[softly]` `[laughs]` `[sighs]` `[pause]` `[short pause]` `[emphasized]` `[slowly]` `[fast]` `[deadpan]` `[sarcastic]` `[surprised]`

- Use only as many tags as the delivery needs. One or two per line is enough; do not stack five.
- A tag applies from where it sits until the next tag, so state a new tag when the delivery changes.
- Use `[pause]` for a beat in the delivery, not for timing the video.
- Match the tone to the content and the brand: an ad should sound like a person talking, not an announcer reading.

## Writing the words

- Write from what the user gave: the idea, the footage, the storyboard, the length and the feel. Read the project's `index.html` or brief if it exists.
- Write it to be spoken: short sentences, plain words, contractions, plain local wording. No jargon, no corporate filler.
- One sentence per beat so each can later be matched to a scene.
- Spell out numbers and symbols the way they should be said ("a hundred dollars", not "$100") unless the voice handles them well.
- Fit the length: about 2.5 words per second of narration. State no timings in the output, but use this to size it.
- If a target length was given, hit it. If not, size it to the video.
- When asked to change it, send the whole updated script.

## Check before sending
- The right number of variations, each clearly different, each in its own code block.
- Every line starts with a tone tag (or deliberately continues the previous tone).
- No blank lines, no timestamps, no labels, nothing outside the blocks.
- It reads naturally out loud.

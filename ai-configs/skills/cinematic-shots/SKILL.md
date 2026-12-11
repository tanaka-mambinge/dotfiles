---
name: cinematic-shots
description: Write prompts for cinematic, photoreal still images and short video clips (MiniMax, Codex image gen and similar). Asks the user a short set of questions FIRST, and only then gives the prompt. Use whenever the user wants a prompt for a shot, scene, photo, b-roll clip or "cinematic" visual that should look like real film or photography, not AI or CGI.
---

# Cinematic shots

The goal is a prompt that produces a frame that looks **shot**, not generated: a real camera, a real lens, real light, real imperfections.

## Rule 1: ask first, prompt second

Never give a prompt on the first reply. First ask the questions below, in **one message**, using AskUserQuestion when available (max 4 questions per call, recommended option first). Skip a question only if the request already answers it. Never ask for something already said in the conversation.

1. **What is the shot?** Subject, action and what it must say (one line). If the user is unsure, offer 2 to 3 concrete options instead of an open question.
2. **Still or video?** Stills need a frame; clips need a camera move and a subject action.
3. **Which tool?** MiniMax (video), Codex image gen (stills), other. This sets the prompt format (see below).
4. **Aspect ratio and size.** 9:16, 3:4 portrait, 4:5, 1:1, 16:9. Ask what the final post is, and warn when a crop later will throw resolution away (for example, 16:9 at 768p cropped to 9:16 leaves about 432x768).
5. **Look and mood.** Time of day, colour grade (teal and amber, cold blue, warm tungsten, low saturation), contrast, calm or tense.
6. **Hard limits.** Things that must not appear: faces, text, logos, brand names, local or recognisable places, specific people. Ask this whenever the shot is for a public post.

Then give a one-line summary of what you understood and the prompt(s). Do not explain the prompt unless asked.

## Rule 2: build the prompt in this order

1. **Format line.** Start with the tool's opening (see Formats).
2. **Camera and lens.** Name a real body and lens (see tables). This single line does most of the work.
3. **Subject and action.** One clear subject, one clear action. Concrete nouns, no adjectives piles.
4. **Light.** Where it comes from, its colour, what it does to the subject (rim, spill, glow from below).
5. **Texture and imperfection.** Pores, fingerprint ridges, dust in the beam, fabric weave, wet asphalt, lens smudge, slight vignette, halation around lights.
6. **Depth of field.** Name the focus point and what falls out of focus.
7. **Motion (video only).** Subject movement and camera movement, stated separately, with speed ("slowly", "steady").
8. **Grade.** Contrast, saturation, black level.
9. **Closing guard.** `photorealistic, no text` plus the user's hard limits.

Write it as one paragraph of plain sentences. No bullet lists, no keyword soup, no "8k, masterpiece, ultra detailed".

## Formats

**MiniMax (video).** Start with the tool and size, then the shot line, e.g.:

`use minimax 768p Cinematic 3:4 portrait shot, shot on ARRI Alexa 35 with a 40mm anamorphic lens, natural film grain, gentle anamorphic flare. <subject, action, light, camera move, depth of field, grade>. Shallow depth of field, rich contrast, photorealistic, no text.`

Keep the user's wording for the opening if they have given one. Write the aspect as they said it.

**Codex image gen (stills).** `Create ONE photograph, vertical 9:16 (1080x1920). <shot>. ... Save the final PNG to <absolute path>.` Run with:
`codex exec --skip-git-repo-check -m gpt-6-luna -c model_reasoning_effort='"medium"' -s workspace-write -C <dir> - < prompt.txt > log 2>&1 &`
Only run it when the user wants the image made, not just the prompt.

## Camera and lens cheat sheet

| Want | Say |
|---|---|
| Premium film look | ARRI Alexa 35 or Alexa Mini LF, 40mm or 50mm anamorphic, T2.8 |
| Intimate skin, hands, faces | Sony A7S III or Canon R5, 85mm f/1.4 at f/1.8 |
| Product and macro | 100mm f/2.8 macro, f/4, focus stacked |
| Low light and handheld | Sony A7S III, ISO 3200, 1/50s |
| Epic wide, landscape, cities | 24mm or 35mm, f/4, tripod, 1/125s |
| Space or orbit photo | Nikon D5, 50mm f/1.4, ISO 25600, slight motion softness |
| Telephoto compression | 135mm or 200mm, f/2.8 |

## Camera moves (video)

`slow push-in` `slow pull-back` `slow orbit to the right` `drifts forward` `tilts down` `rack focus from X to Y` `locked-off with subject moving` `handheld, gentle breathing`. One move per clip. Subject action and camera move must not fight each other.

## Realism checklist

- Real camera body and lens named.
- Light source named, with a direction.
- At least two physical imperfections.
- One thing sharp, everything else allowed to blur.
- Black level not pure CGI-clean: "crushed blacks", "lifted shadows" or "slight halation".
- No faces unless asked. No text, logos or brand names. No identifiable place unless asked.
- Skin, hair, fabric, water and glass are where AI shows: name their texture.

## Film grain

Do not rely on the generator for grain. Prompt for "natural film grain" lightly, and add a consistent animated grain overlay in the HTML so every clip, still and black card shares one look. If clips already look grainy, lower the overlay.

## After the prompt

Offer, in one line, to adjust a single thing (camera, light, mood, aspect). Do not repeat the whole prompt unless it changed.

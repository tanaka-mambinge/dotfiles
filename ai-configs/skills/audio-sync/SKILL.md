---
name: audio-sync
description: Sync the user's recorded audio to a video whose speech timing does not match it, by transcribing both and cutting and moving pieces of the recording so they land roughly where the video speaks. Use whenever the user asks to sync, align, fit or retime their voice over or recording to a clip, or says the audio and lips are off. Use together with the video-production skill.
---

Before running the examples, set `SKILL_DIR` to the absolute path of the `audio-sync` skill directory (the folder containing its `SKILL.md`).

# Sync a recording to a video

The video's speech (usually generated) sets the times. The user's recording is the sound that is kept. Cut the recording into phrases and move each one to where the video says it. The goal is a rough match.

**Only when the user asks for syncing.** A plain "mute the video and add my audio" means the recording goes on exactly as it is.

Also load the `video-production` skill: its `scripts/transcribe.py` does the transcribing here.

## Allowed and not allowed

| Allowed | Not unless the user asks |
|---|---|
| Cutting the recording in pauses | Changing its speed or pitch |
| Moving pieces earlier or later | Dropping, repeating or reordering words |
| Lengthening or shortening the pauses | Changing the video's timing or length |
| Very short fades at the cuts | Using the video's own voice for any word |

Never overwrite the video or the recording. Use new names (`clip-synced.mp4`, `clip-synced-v2.mp4`).

## 1. Look

From the project folder:

```bash
python3 "$SKILL_DIR/scripts/sync.py" look assets/clip.mp4 assets/voice.mp3 --language en
```

For each file it prints the transcript by sentence and the stretches where sound is heard, and saves them in `work/sync/`.

- **The start and end of each heard stretch are measured.** Use these for cutting and placing.
- **Sentence times come from the transcriber.** They catch quiet words the measured stretches miss, and show which sounds are not speech (a mug set down, a footstep). Use both together.
- **Word times are estimates** spread inside each sentence. Use them only to tell which words are in which stretch.
- If the video has music or room noise and shows one long stretch, raise `--video-noise` (for example `-28`). If soft word endings are being cut off, lower it. `--gap 0.06` finds shorter pauses.

## 2. Compare the two transcripts

If the video says different words from the recording (missing, extra or changed), tell the user which, then sync what does match. A phrase the video never says has no time to go to: ask before leaving it out.

If the video has no speech at all, say so. There is nothing to match.

## 3. Write the plan

Pair each video phrase with the same words in the recording and save `work/sync/plan.json`:

```json
{
  "video": "assets/clip.mp4",
  "audio": "assets/voice.mp3",
  "out": "assets/clip-synced.mp4",
  "pieces": [
    { "words": "So,", "from": 0.20, "to": 0.86, "at": 0.34 },
    { "words": "what do I use AI for?", "from": 0.98, "to": 2.28, "at": 1.20 }
  ]
}
```

`from` and `to` are times in the recording. `at` is where that piece starts in the video.

- **Match the start of each phrase first.** That is where a mismatch shows most, when the mouth opens.
- Cut inside pauses only, leaving about 0.03 to 0.05 s of quiet before the first sound and after the last, so no breath or ending is clipped. Take that margin off `at` too, so the speech itself lands on the video's start.
- Split further only where the recording really pauses. A smaller piece matches better, but a cut inside connected speech sounds broken.
- When a recorded phrase is longer than the video's slot, close up the small pauses inside it first, then let it run into the following pause and start the next piece a little late (or start it a little early). When it is shorter, the pause after it grows.
- Pieces cannot overlap or run past the end of the video. Never solve that by chopping words. Report it.
- Several recordings or clips: one plan for each clip.

## 4. Build and check

```bash
python3 "$SKILL_DIR/scripts/sync.py" build work/sync/plan.json
```

It writes the video with the new sound and a matching `.wav`, then prints where speech is heard in the video and in the result. Compare them and adjust the plan (new `out` name) until the starts are close, normally within about 0.1 s.

Fix every `CHECK:` line, or confirm it is a quiet join. If a time is doubtful, look at frames from the video around it to see when the mouth opens and closes.

In an HTML video project, point the page's voice at the `.wav`.

## 5. Hand over

Send the synced video with a short table: phrase, time in the video, how far off it is. Say plainly which words could not be matched, and that lips will match roughly, not exactly. Say if you have not listened to it.

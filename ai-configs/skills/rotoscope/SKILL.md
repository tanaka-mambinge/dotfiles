---
name: rotoscope
description: Cut a person, hand or product out of a video, on the user's own computer, using SAM 2. Gives a green preview video, one mask per frame, and an optional transparent cutout. Use whenever the user says "rotoscope", "roto", "cut out", "isolate the subject", "remove the background", "separate the subject" or wants something placed behind or between layers of a clip.
---

Before running the examples, set `SKILL_DIR` to the absolute path of the `rotoscope` skill directory (the folder containing its `SKILL.md`).

# Rotoscope

Separate one subject from its background in a video. Everything runs locally; nothing is uploaded.

All the work is done by one script. **Use it as it is; do not rewrite its steps in your own code.** Run it from the project folder:

```
~/.venvs/rotoscope/bin/python "$SKILL_DIR/scripts/rotoscope.py" <command>
```

| Command | What it does |
|---|---|
| `check` | Says `READY`, or lists what is missing |
| `grid VIDEO` | Saves one frame with a coordinate grid, for picking click points |
| `preview VIDEO --on X,Y ...` | Traces the subject; writes the masks, a green preview and a check sheet |
| `cutout` | Makes the subject transparent, from masks already on disk |
| `download` | Fetches the model. Only after the user says yes |

Everything goes into `work/` in the current folder. `--work FOLDER` changes that.

## 1. Check

Run `check`. If it says `READY`, go to step 3. If `~/.venvs/rotoscope/bin/python` does not exist, or it lists problems, go to step 2.

## 2. Set up (only when the check fails)

**Ask before anything is downloaded.** Work out what is actually missing, tell the user in plain words with sizes, and wait for a yes. Never install anything unasked, and take extra care if they mentioned a metered or slow connection. Sizes: model about 323 MB; torchvision about 7 MB; other Python packages up to about 1 GB; torch, only if there is none, about 200 MB (CPU) or several GB (NVIDIA).

One shared environment at `~/.venvs/rotoscope`, **Python 3.14**, made with `uv` (no conda). If `uv`, `ffmpeg` or `python3.14` is missing, tell the user. First make sure no other install is running (`pgrep -af "uv pip install"`).

Create it only if it does not exist:

```
test -d ~/.venvs/rotoscope || uv venv ~/.venvs/rotoscope --python 3.14
```

**Reuse a torch that is already on the machine**, never download a second copy. This prints the folder it is in, or `none` (it only looks; try `/usr/bin/python3.14` as well before concluding there is none):

```
python3.14 -c "import importlib.util as u, pathlib; s = u.find_spec('torch'); print(pathlib.Path(s.origin).parents[1] if s else 'none')"
```

If it printed a folder, let the environment see it:

```
echo "THE_FOLDER" > ~/.venvs/rotoscope/lib/python3.14/site-packages/user-site.pth
```

Install the other packages. Add `--dry-run` first and read the list: it must not include `torch` or any `nvidia-*` package.

```
uv pip install --python ~/.venvs/rotoscope/bin/python transformers opencv-python-headless pillow numpy filelock typing_extensions
```

Only when there was no torch anywhere: install `torch` into the environment as well. On a machine without an NVIDIA card use `--index-url https://download.pytorch.org/whl/cpu` in its own command, to avoid the huge CUDA build.

**torchvision** must match torch. Get torch's version with `~/.venvs/rotoscope/bin/python -c "import torch; print(torch.__version__)"`. torchvision's middle number is torch's plus 15 (torch 2.13 goes with torchvision 0.28). The end of the index address is the tag after `+` in torch's version (`cu130`, `cpu`); if there is no tag, leave `--index-url` out. Keep `--no-deps`. For torch `2.13.0+cu130`:

```
uv pip install --python ~/.venvs/rotoscope/bin/python --no-deps --index-url https://download.pytorch.org/whl/cu130 "torchvision==0.28.*"
```

If `check` reports `No module named '_cffi_backend'`, link the system's copy (no download). Find it with `/usr/bin/python3.14 -c "import _cffi_backend as c; print(c.__file__)"`, then `ln -sf <that file> ~/.venvs/rotoscope/lib/python3.14/site-packages/`. If the system has none, `uv pip install --python ~/.venvs/rotoscope/bin/python cffi`.

If `check` names another missing module, install it by name (never `torch` this way). If it reports the model as not downloaded, run `download`. The model is always `facebook/sam2.1-hiera-base-plus`; do not pick another.

Finish by running `check` again until it says `READY`. After that everything works offline.

## 3. Pick click points

```
... rotoscope.py grid "/path/to/clip.mp4" --frame 0
```

**Open `work/grid.jpg` and look at it** before choosing points. Read the coordinates off the grid (the picture is 960 wide, whatever the video's size). `--frame` must be the same frame you will start tracing from, and the subject must be visible in it.

- `--on X,Y` marks the subject. For a person, put one on **every differently coloured part**: face, hair, each side of the top, each hand, and clip-on items such as a microphone. A few points on the face and body tend to select only the skin. A single plain object may need only 2 or 3.
- `--off X,Y` marks what must stay out: furniture and objects touching the subject (laptop, table, mug, chair), or fingers holding a product.
- Put points well inside an area, not on its edge.

If the request does not make clear what the subject is, ask the user.

## 4. Test, then trace

Test about 20 frames first (`--end` is the last frame included):

```
... rotoscope.py preview "/path/to/clip.mp4" --start 0 --end 19 \
  --on 540,400 --on 545,215 --on 250,700 --off 50,950
```

**Open `work/check.jpg`.** Green should cover the whole subject and nothing else. Green on the wrong thing: add an `--off` point there. Part of the subject missing: add an `--on` point there. Run again with all the points until it is right.

Then run the same command for the range the user wants (leave out `--end` to go to the end of the clip). Outputs:

- `work/preview.mp4`: the clip with the subject tinted green, with its sound.
- `work/check.jpg`: up to six evenly spaced frames from it.
- `work/masks/00000.png ...`: one mask per frame, white = subject, same size as the video, numbered by the video's frame number.

Look at `check.jpg` again, and at any moment where something passes in front of the subject or the shot changes. To pull one frame (`N` = video frame number minus `--start`):

```
ffmpeg -v error -y -i work/preview.mp4 -vf "select=eq(n\,N)" -frames:v 1 work/frame.jpg
```

Each `preview` run replaces the masks, preview and cutouts already in that folder. Use another `--work` folder to keep earlier results, or for a second subject.

## 5. Transparent cutout (only if asked)

```
... rotoscope.py cutout                    # PNG frames in work/cutout/
... rotoscope.py cutout --format webm      # work/cutout.webm, for the web
... rotoscope.py cutout --format prores    # work/cutout.mov, for editing software
```

It reuses the saved masks, so there is nothing to trace again. The video formats also leave the PNG frames in `work/cutout/`. No sound.

## 6. Hand over

Tell the user, in plain words, where the preview, masks and any cutout are, what you looked at, and that the masks can be reused (B-roll behind the subject, colour changes on only the subject, text between subject and background). Offer clean-up: delete `~/.venvs/rotoscope` (packages it borrowed from elsewhere stay) and `~/.cache/huggingface/hub/models--facebook--sam2.1-hiera-base-plus`.

## Notes

- Measured on an RTX 3060 laptop (6 GB): a 192-frame 768x960 clip took under 2 minutes including model load, using about 2.3 GB of video memory. A camera cut that only reframes the same person was tracked through.
- Without an NVIDIA or Apple graphics chip it runs on the processor and is slow (a few seconds per frame). Suggest trimming to the section needed.
- Masks are clean on objects and hands; hair and other soft edges are less perfect.
- Anything attached to the subject counts as the subject (packaging, peel-off film). Add an `--off` point on it.
- Variable frame rate video is refused, with the command that makes a converted copy.
- Run one `preview` at a time. It needs about 2.3 GB of free graphics memory. If it runs out, see what is using it with `nvidia-smi`; never stop another program without asking the user.
- If a run ends in a hard crash (core dump), run it once more. If it happens again, report it.
- If the user also wants motion graphics around the cut-out, run this first and give them `work/masks/`.

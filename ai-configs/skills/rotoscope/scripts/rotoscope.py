"""Cut one subject out of a video with SAM 2, on this computer.

  rotoscope.py check
  rotoscope.py download
  rotoscope.py grid VIDEO [--frame N]
  rotoscope.py preview VIDEO --on X,Y [--on X,Y ...] [--off X,Y ...] [--start N] [--end N]
  rotoscope.py cutout [--format png|webm|prores]

grid, preview and cutout take --work FOLDER (default: work). Frames start at 0 and --end is included.
Only `download` uses the network.
"""
import argparse, itertools, json, os, re, shutil, subprocess, sys
from fractions import Fraction
from pathlib import Path

MODEL = "facebook/sam2.1-hiera-base-plus"
MODEL_FILES = ["config.json", "processor_config.json", "preprocessor_config.json",
               "video_preprocessor_config.json", "model.safetensors"]
W = 960       # working width for click points and tracking; SAM 2 resizes to 1024 itself
CHUNK = 60    # frames tracked at a time, to keep memory low
SCRIPT = Path(__file__).resolve()


def die(message):
    sys.exit(f"ERROR: {message}")


def model_missing():
    from huggingface_hub import try_to_load_from_cache
    return [f for f in MODEL_FILES if not isinstance(try_to_load_from_cache(MODEL, f), str)]


def device():
    import torch
    if torch.cuda.is_available(): return "cuda"
    if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available(): return "mps"
    return "cpu"


# ---------------------------------------------------------------- check / download

def check(_):
    problems = []
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool): problems.append(f"{tool} is not installed")
    if shutil.which("ffmpeg"):
        encoders = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True).stdout
        for name in ("libx264", "libvpx-vp9", "prores_ks"):
            if f" {name} " not in encoders: problems.append(f"ffmpeg cannot encode with {name}")
    os.environ["HF_HUB_OFFLINE"] = "1"
    imports = {"torch": "import torch", "torchvision": "import torchvision", "cv2": "import cv2",
               "numpy": "import numpy", "PIL": "import PIL",
               "transformers (SAM 2)": "from transformers import Sam2VideoModel, Sam2VideoProcessor"}
    for name, line in imports.items():
        try:
            exec(line, {})
        except Exception as e:
            problems.append(f"{name}: {type(e).__name__}: {e}")
    try:
        import torch
        print(f"torch {torch.__version__}, device: {device()}")
    except Exception:
        pass
    try:
        missing = model_missing()
        if missing: problems.append(f"model {MODEL} is not downloaded (missing: {', '.join(missing)})")
    except ImportError:
        problems.append("huggingface_hub is missing, so the model could not be checked")
    if problems:
        print("NOT READY:")
        for p in problems: print("  -", p)
        sys.exit(1)
    print("READY")


def download(_):
    os.environ["HF_HUB_OFFLINE"] = "0"
    from huggingface_hub import snapshot_download
    print(snapshot_download(MODEL, allow_patterns=MODEL_FILES))


# ---------------------------------------------------------------- video

def frame_rate(video):
    if not Path(video).is_file(): die(f"video not found: {video}")
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=r_frame_rate,avg_frame_rate", "-of", "json", str(video)],
                       capture_output=True, text=True)
    streams = json.loads(r.stdout or "{}").get("streams")
    if not streams: die(f"no video stream in {video}")
    nominal = Fraction(streams[0]["r_frame_rate"])
    n, d = streams[0]["avg_frame_rate"].split("/")
    average = Fraction(int(n), int(d)) if int(d) else nominal
    if average and abs(nominal - average) / nominal > Fraction(1, 100):
        fixed = round(float(nominal if nominal <= 60 else average))
        die("this video has a variable frame rate. Convert a copy first, then use the copy:\n"
            f'  ffmpeg -i "{video}" -fps_mode cfr -r {fixed} -crf 18 "{Path(video).with_suffix("")}-cfr.mp4"')
    return str(nominal)


def frames(video, start):
    """Full-size BGR frames from `start` on, read in order so frame numbers are exact."""
    import cv2
    cap = cv2.VideoCapture(str(video))
    for _ in range(start):
        if not cap.grab(): die(f"the video ends before frame {start}")
    while True:
        ok, im = cap.read()
        if not ok: break
        yield im
    cap.release()


def working(im):
    import cv2
    return cv2.cvtColor(cv2.resize(im, (W, int(im.shape[0] * W / im.shape[1]))), cv2.COLOR_BGR2RGB)


def ffmpeg(args):
    if subprocess.run(["ffmpeg", "-v", "error", "-y", *args]).returncode: die("ffmpeg failed (see above)")


# ---------------------------------------------------------------- grid

def grid(a):
    import cv2
    if a.frame < 0: die("--frame cannot be negative")
    frame_rate(a.video)
    first = next(frames(a.video, a.frame), None)
    if first is None: die(f"the video ends before frame {a.frame}")
    im = cv2.cvtColor(working(first), cv2.COLOR_RGB2BGR)
    h, w = im.shape[:2]
    for x in range(0, w, 80):
        cv2.line(im, (x, 0), (x, h), (0, 255, 255), 1)
        cv2.putText(im, str(x), (x + 2, 12), 0, 0.4, (0, 255, 255), 1)
    for y in range(0, h, 60):
        cv2.line(im, (0, y), (w, y), (0, 255, 255), 1)
        cv2.putText(im, str(y), (2, y - 2), 0, 0.4, (0, 255, 255), 1)
    work = Path(a.work); work.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(work / "grid.jpg"), im)
    print(f"{work / 'grid.jpg'}: frame {a.frame}, coordinates run 0-{w - 1} across and 0-{h - 1} down")


# ---------------------------------------------------------------- preview (trace + green video)

def clean(m, frac=0.001):
    """Drop stray specks and fill pinholes."""
    import cv2, numpy as np
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    small = int(m.size * frac)
    for value in (1, 0):                       # specks of subject first, then holes inside it
        n, lab, stats, _ = cv2.connectedComponentsWithStats((m == value).astype(np.uint8))
        for i in range(1, n):
            if stats[i, cv2.CC_STAT_AREA] < small: m[lab == i] = 1 - value
    return m.astype(bool)


def soft(path, feather):
    import cv2, numpy as np
    m = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    if m is None: die(f"mask missing: {path}. Run preview again.")
    return cv2.GaussianBlur(m.astype(np.float32) / 255, (feather, feather), 0)


def clear_outputs(work):
    for folder in ("masks", "cutout"):
        for f in (work / folder).glob("*.png"):
            if re.fullmatch(r"\d{5,}", f.stem): f.unlink()
    for name in ("job.json", "preview.mp4", "check.jpg", "cutout.webm", "cutout.mov"):
        (work / name).unlink(missing_ok=True)


def preview(a):
    os.environ["HF_HUB_OFFLINE"] = "1"
    if a.start < 0 or (a.end is not None and a.end < a.start): die("need 0 <= --start <= --end")
    fps = frame_rate(a.video)
    video = Path(a.video).resolve()

    def source():
        count = None if a.end is None else a.end - a.start + 1
        return itertools.islice(frames(video, a.start), count)

    first = next(source(), None)
    if first is None: die(f"the video ends before frame {a.start}")
    full_h, full_w = first.shape[:2]
    work_h, work_w = working(first).shape[:2]
    points, labels = [], []
    for values, label in ((a.on, 1), (a.off or [], 0)):
        for text in values:
            try:
                x, y = (int(v) for v in text.split(","))
            except ValueError:
                die(f"a point must look like 540,400 (got {text!r})")
            if not (0 <= x < work_w and 0 <= y < work_h):
                die(f"point {text} is outside the {work_w}x{work_h} grid")
            points.append([x, y]); labels.append(label)

    try:
        import cv2, numpy as np, torch
        from transformers import Sam2VideoModel, Sam2VideoProcessor
        missing = model_missing()
    except ImportError as e:
        die(f"setup is not complete ({e}). Run: {sys.executable} {SCRIPT} check")
    if missing: die(f"model not downloaded. Ask the user first, then run: {sys.executable} {SCRIPT} download")
    dev = device()
    print(f"loading {MODEL} on {dev}")
    model = Sam2VideoModel.from_pretrained(MODEL).to(dev).eval()
    proc = Sam2VideoProcessor.from_pretrained(MODEL)

    def segment(batch, mask=None):
        session = proc.init_video_session(video=batch, inference_device=dev, video_storage_device="cpu",
                                          inference_state_device="cpu", dtype=torch.float32)
        if mask is None:
            proc.add_inputs_to_inference_session(inference_session=session, frame_idx=0, obj_ids=1,
                                                 input_points=[[points]], input_labels=[[labels]])
        else:
            proc.add_inputs_to_inference_session(inference_session=session, frame_idx=0, obj_ids=1,
                                                 input_masks=mask.astype(np.uint8))
        result = {}
        with torch.inference_mode():
            model(inference_session=session, frame_idx=0)
            for out in model.propagate_in_video_iterator(session, start_frame_idx=0):
                m = proc.post_process_masks([out.pred_masks], original_sizes=[[work_h, work_w]], binarize=True)[0]
                result[out.frame_idx] = m.squeeze().cpu().numpy().astype(bool)
        return result

    src = (working(f) for f in source())
    batch = list(itertools.islice(src, CHUNK + 1))
    seed = clean(segment(batch[:1])[0])        # the click-point mask is speckled: clean it, then track from it
    if not seed.any(): die("the points selected nothing. Check them against the grid.")

    work = Path(a.work); (work / "masks").mkdir(parents=True, exist_ok=True)
    clear_outputs(work)
    offset, count, empty = a.start, 0, []
    while True:
        result = segment(batch, mask=seed)
        for k, m in result.items():
            f = offset + k
            full = cv2.resize(m.astype(np.float32), (full_w, full_h)) > 0.5
            cv2.imwrite(str(work / "masks" / f"{f:05d}.png"), full.astype(np.uint8) * 255)
        count = offset - a.start + len(batch)
        print(f"traced {count} frames", flush=True)
        more = list(itertools.islice(src, CHUNK))
        if not more: break
        seed = result[len(batch) - 1]
        offset += len(batch) - 1
        batch = [batch[-1], *more]

    # green preview video plus a still sheet of evenly spaced frames
    picks = set(np.linspace(0, count - 1, min(6, count)).round().astype(int).tolist())
    tiles = []
    colour, rim = np.array([20, 255, 57], np.float32), np.array([220, 255, 200], np.float32)
    rate = Fraction(fps)
    ff = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{full_w}x{full_h}",
         "-r", fps, "-i", "-", "-ss", f"{float(a.start / rate):.4f}", "-t", f"{float(count / rate):.4f}",
         "-i", str(video), "-map", "0:v", "-map", "1:a?", "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2",
         "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", str(work / "preview.mp4")],
        stdin=subprocess.PIPE)
    for i, img in enumerate(itertools.islice(source(), count)):
        f = a.start + i
        m = soft(work / "masks" / f"{f:05d}.png", 5)
        solid = (m > 0.5).astype(np.uint8)
        if not solid.any(): empty.append(f)
        edge = cv2.morphologyEx(solid, cv2.MORPH_GRADIENT, np.ones((7, 7), np.uint8)).astype(np.float32)[..., None]
        m = m[..., None]
        out = img.astype(np.float32) * (1 - m * 0.35) + colour * m * 0.35
        out = np.clip(out * (1 - edge) + rim * edge, 0, 255).astype(np.uint8)
        ff.stdin.write(out.tobytes())
        if i in picks:
            tile = cv2.resize(out, (480, int(full_h * 480 / full_w)))
            cv2.putText(tile, f"frame {f}", (8, 24), 0, 0.7, (255, 255, 255), 2)
            tiles.append(tile)
    ff.stdin.close()
    if ff.wait(): die("ffmpeg failed while writing the preview (see above)")
    while len(tiles) % 3 and len(tiles) > 3: tiles.append(np.zeros_like(tiles[0]))
    rows = [np.hstack(tiles[i:i + 3]) for i in range(0, len(tiles), 3)]
    cv2.imwrite(str(work / "check.jpg"), np.vstack(rows))

    (work / "job.json").write_text(json.dumps({
        "video": str(video), "start": a.start, "end": a.start + count - 1, "fps": fps,
        "width": full_w, "height": full_h, "on": a.on, "off": a.off or []}, indent=2))
    print(f"done: frames {a.start}-{a.start + count - 1}")
    print(f"  {work / 'preview.mp4'}\n  {work / 'check.jpg'}\n  {work / 'masks'}/")
    if empty: print(f"WARNING: no subject on {len(empty)} frames, starting at frame {empty[0]}")


# ---------------------------------------------------------------- cutout

def cutout(a):
    work = Path(a.work)
    if not (work / "job.json").is_file(): die(f"no finished preview in {work}. Run preview first.")
    job = json.loads((work / "job.json").read_text())
    if not Path(job["video"]).is_file(): die(f"the source video has moved: {job['video']}")
    import cv2, numpy as np
    folder = work / "cutout"; folder.mkdir(exist_ok=True)
    count = job["end"] - job["start"] + 1
    for i, img in enumerate(itertools.islice(frames(job["video"], job["start"]), count)):
        f = job["start"] + i
        alpha = (soft(work / "masks" / f"{f:05d}.png", 7) * 255).astype(np.uint8)
        cv2.imwrite(str(folder / f"{f:05d}.png"), np.dstack([img, alpha]))
    source = ["-framerate", job["fps"], "-start_number", str(job["start"]), "-i", str(folder / "%05d.png")]
    if a.format == "webm":
        out = work / "cutout.webm"
        ffmpeg([*source, "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "24", str(out)])
    elif a.format == "prores":
        out = work / "cutout.mov"
        ffmpeg([*source, "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", str(out)])
    else:
        out = folder
    print(f"done: {out} ({count} frames, no sound)")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("check").set_defaults(run=check)
    sub.add_parser("download").set_defaults(run=download)
    g = sub.add_parser("grid"); g.set_defaults(run=grid)
    g.add_argument("video"); g.add_argument("--frame", type=int, default=0)
    v = sub.add_parser("preview"); v.set_defaults(run=preview)
    v.add_argument("video")
    v.add_argument("--on", action="append", required=True, metavar="X,Y", help="point on the subject")
    v.add_argument("--off", action="append", metavar="X,Y", help="point on something to leave out")
    v.add_argument("--start", type=int, default=0)
    v.add_argument("--end", type=int)
    c = sub.add_parser("cutout"); c.set_defaults(run=cutout)
    c.add_argument("--format", choices=["png", "webm", "prores"], default="png")
    for s in (g, v, c): s.add_argument("--work", default="work")
    a = p.parse_args()
    try:
        a.run(a)
    except Exception as e:
        if type(e).__name__ != "OutOfMemoryError": raise
        die("the graphics card ran out of memory, usually because another program is using it.\n"
            "  See what is using it with `nvidia-smi`, wait for it to finish or ask the user to close it, "
            "then run the same command again.")


if __name__ == "__main__":
    main()

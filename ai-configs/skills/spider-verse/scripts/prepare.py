"""Turns a clip and its rotoscope masks into what the effects page reads.

Run from the video project folder, with the rotoscope environment:
  ~/.venvs/rotoscope/bin/python prepare.py CLIP.mp4 [--masks work/masks]
Writes assets/frames/*.jpg, assets/matte/*.png (soft-edged cut-outs) and assets/track.json.
"""
import argparse, json, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

ap = argparse.ArgumentParser()
ap.add_argument('clip')
ap.add_argument('--masks', default='work/masks')
args = ap.parse_args()

frames, mattes = Path('assets/frames'), Path('assets/matte')
for folder, ext in ((frames, 'jpg'), (mattes, 'png')):
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob(f'*.{ext}'):
        old.unlink()

probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
    '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'json', args.clip]))['streams'][0]
top_, bottom_ = map(int, probe['r_frame_rate'].split('/'))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', args.clip, '-fps_mode', 'passthrough',
    '-q:v', '2', '-start_number', '0', str(frames / '%03d.jpg')], check=True)

count = len(list(frames.glob('*.jpg')))
masks = sorted(Path(args.masks).glob('*.png'))
if len(masks) != count:
    sys.exit(f'{count} frames but {len(masks)} masks: rotoscope the whole clip first')

k_src = probe['width'] / 560                      # head measurements are tuned on a 560 px wide clip
head = []
for i, path in enumerate(masks):
    m = Image.open(path).convert('L')
    soft = m.filter(ImageFilter.GaussianBlur(.8)).point(lambda v: max(0, min(255, int((v - 70) * 1.6))))
    rgba = Image.new('RGBA', m.size, (255, 255, 255, 0)); rgba.putalpha(soft); rgba.save(mattes / f'{i:03d}.png')
    on = np.array(m) > 127
    ys, xs = np.nonzero(on)
    if not len(ys):                               # subject out of shot: keep the last position
        head.append(head[-1] if head else [m.width / 2, m.height / 4, 100 * k_src]); continue
    top = ys.min()
    cx = float(np.median(xs[ys < top + 30 * k_src]))
    widths = []
    for y in range(int(top + 20 * k_src), min(m.height, int(top + 80 * k_src)), 4):
        row = np.nonzero(on[y])[0]; row = row[np.abs(row - cx) < 140 * k_src]
        if len(row): widths.append(row.max() - row.min())
    head.append([cx, float(top), float(np.percentile(widths, 80)) if widths else 100 * k_src])

h = np.array(head); r = 4                         # smooth so drawn things do not jitter
smooth = [h[max(0, i - r):i + r + 1].mean(0).round(1).tolist() for i in range(len(h))]
json.dump({'width': probe['width'], 'height': probe['height'], 'fps': top_ / bottom_, 'frames': count, 'head': smooth},
          open('assets/track.json', 'w'))
print(f'{count} frames, {probe["width"]}x{probe["height"]} at {top_ / bottom_:g} a second')

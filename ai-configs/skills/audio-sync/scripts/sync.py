#!/usr/bin/env python3
"""Fit a recorded voice to the speech timing of a video by cutting and moving pieces of it.

  sync.py look VIDEO AUDIO [--language en]   transcribe both and list where each one speaks
  sync.py build PLAN.json                    cut and place the recording, put it on the video, report

Needs ffmpeg. The recording is only cut and moved: its speed and pitch are never changed.
"""
import argparse, array, json, math, re, subprocess, sys, tempfile, wave
from pathlib import Path

TRANSCRIBE = Path.home() / '.claude/skills/video-production/scripts/transcribe.py'
FADE = .008      # seconds, enough to stop clicks without softening a word


def run(*cmd):
    done = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if done.returncode:
        sys.exit(f'{cmd[0]} failed:\n{done.stderr.strip()[-1500:]}')
    return done


def length(path):
    return float(run('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path).stdout)


def has_sound(path):
    return bool(run('ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=index', '-of', 'csv=p=0', path).stdout.strip())


def speech_runs(path, noise, gap):
    """Stretches louder than `noise` dB, separated by at least `gap` seconds of quiet."""
    log = run('ffmpeg', '-hide_banner', '-nostdin', '-i', path, '-vn', '-af', f'silencedetect=noise={noise}dB:d={gap}', '-f', 'null', '-').stderr
    total = length(path)
    starts = [float(v) for v in re.findall(r'silence_start: (-?[\d.]+)', log)]
    ends = [float(v) for v in re.findall(r'silence_end: (-?[\d.]+)', log)]
    ends += [total] * (len(starts) - len(ends))
    runs, at = [], 0.0
    for s, e in zip(starts, ends):
        if s - at > .03:
            runs.append((round(at, 3), round(s, 3)))
        at = e
    if total - at > .03:
        runs.append((round(at, 3), round(total, 3)))
    return runs


def listing(title, runs, segments):
    words = [w for s in segments for w in s['words']]
    print(f'\n{title}\n  transcript, by sentence:')
    for s in segments:
        print(f'    {s["start"]:6.2f}  {s["end"]:6.2f}  {s["text"]}')
    print('  heard, measured:\n    start     end   length  words (estimated placing)')
    for a, b in runs:
        near = [w['text'] for w in words if a - .15 <= (w['start'] + w['end']) / 2 < b + .15]
        print(f'    {a:6.2f}  {b:6.2f}  {b - a:6.2f}  {" ".join(near)}')


def look(args):
    work = Path(args.work); work.mkdir(parents=True, exist_ok=True)
    for path in (args.video, args.audio):
        if not Path(path).is_file():
            sys.exit(f'Not found: {path}')
    if not has_sound(args.video):
        sys.exit('The video has no sound, so there are no speech times to match.')
    if not TRANSCRIBE.is_file():
        sys.exit(f'The video-production skill is needed: {TRANSCRIBE} is missing.')
    sound = work / 'video-sound.wav'
    run('ffmpeg', '-v', 'error', '-nostdin', '-y', '-i', args.video, '-vn', '-ac', '1', '-ar', '48000', sound)
    found = {}
    for name, path, noise in (('video', sound, args.video_noise), ('audio', Path(args.audio), args.noise)):
        out = work / f'{name}.json'
        extra = ['--language', args.language] if args.language else []
        run(sys.executable, TRANSCRIBE, path, '--output', out, *extra)
        doc = json.loads(out.read_text())
        found[name] = {'text': doc['text'], 'length': length(path), 'runs': speech_runs(path, noise, args.gap)}
        listing(f'{name.upper()}  {found[name]["length"]:.2f} s', found[name]['runs'], doc['segments'])
    (work / 'runs.json').write_text(json.dumps(found, indent=2))
    print(f'\nSaved in {work}/')


def loudness(samples, rate, at):
    """Level in dB of the 20 ms around a moment."""
    i = int(at * rate); part = samples[max(0, i - rate // 100): i + rate // 100]
    if not part:
        return -120.0
    power = sum(v * v for v in part) / len(part)
    return 10 * math.log10(power / 32768 ** 2) if power else -120.0


def place(audio, pieces, total, wav):
    """Writes a silent track as long as the video and copies each piece of the recording onto it."""
    info = json.loads(run('ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_entries', 'stream=sample_rate,channels',
                          '-of', 'json', audio).stdout)['streams'][0]
    rate, ch = int(info['sample_rate']), int(info['channels'])
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / 'a.raw'
        run('ffmpeg', '-v', 'error', '-nostdin', '-y', '-i', audio, '-f', 's16le', '-c:a', 'pcm_s16le', raw)
        source = array.array('h', raw.read_bytes())
    track = array.array('h', bytes(2 * ch * round(total * rate)))
    for p in pieces:
        first, start = round(p['from'] * rate), round(p['at'] * rate)
        count = min(round(p['to'] * rate) - first, len(source) // ch - first, len(track) // ch - start)
        fade = max(1, min(round(FADE * rate), count // 2))
        for i in range(count):
            gain = min(1.0, i / fade, (count - 1 - i) / fade)
            for c in range(ch):
                track[(start + i) * ch + c] = round(source[(first + i) * ch + c] * gain)
    with wave.open(str(wav), 'wb') as f:
        f.setnchannels(ch); f.setsampwidth(2); f.setframerate(rate); f.writeframes(track.tobytes())


def build(args):
    plan = json.loads(Path(args.plan).read_text())
    video, audio, out = Path(plan['video']), Path(plan['audio']), Path(plan['out'])
    wav = out.with_suffix('.wav')
    for path in (video, audio):
        if not path.is_file():
            sys.exit(f'Not found: {path}')
    for path in (out, wav):
        if path.exists():
            sys.exit(f'{path} already exists. Choose a new name in "out".')
    pieces, total, source = plan['pieces'], length(video), length(audio)
    if not pieces:
        sys.exit('The plan has no pieces.')

    problems, notes = [], []
    for n, p in enumerate(pieces, 1):
        a, b, at = p['from'], p['to'], p['at']
        name = f'piece {n} "{p.get("words", "")}"'
        if not 0 <= a < b <= source + .01:
            problems.append(f'{name}: "from" and "to" must sit inside the recording (0 to {source:.2f})')
        if at < 0 or at + (b - a) > total + .01:
            problems.append(f'{name}: ends at {at + b - a:.2f} s but the video is {total:.2f} s')
        if n > 1:
            q = pieces[n - 2]; before_end = q['at'] + q['to'] - q['from']
            if at < before_end - .001:
                problems.append(f'{name}: starts at {at:.2f} s, before the piece ahead of it ends ({before_end:.2f} s)')
            if a < q['to'] - .001:
                problems.append(f'{name}: reuses or reorders the recording')
    if problems:
        sys.exit('Not built:\n  ' + '\n  '.join(problems))

    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / 'a.raw'
        run('ffmpeg', '-v', 'error', '-nostdin', '-y', '-i', audio, '-ac', '1', '-ar', '16000', '-f', 's16le', raw)
        samples = array.array('h', raw.read_bytes())
    for n, p in enumerate(pieces, 1):
        for edge in ('from', 'to'):
            level = loudness(samples, 16000, p[edge])
            if level > args.noise and 0.02 < p[edge] < source - .02:
                notes.append(f'piece {n}: the cut at "{edge}" {p[edge]:.2f} s is not in a pause ({level:.0f} dB), it may chop a word')

    out.parent.mkdir(parents=True, exist_ok=True)
    place(audio, pieces, total, wav)
    run('ffmpeg', '-v', 'error', '-nostdin', '-i', video, '-i', wav, '-map', '0:v:0', '-map', '1:a:0',
        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', total, out)

    print('  in recording      in video         moved  words')
    for p in pieces:
        end = p['at'] + p['to'] - p['from']
        print(f'  {p["from"]:6.2f}-{p["to"]:<6.2f}  {p["at"]:6.2f}-{end:<6.2f}  {p["at"] - p["from"]:+6.2f}  {p.get("words", "")}')
    if has_sound(video):
        print('\nWhere speech is heard (compare the two):')
        print('  video   ', '  '.join(f'{a:.2f}-{b:.2f}' for a, b in speech_runs(video, args.video_noise, args.gap)))
        print('  synced  ', '  '.join(f'{a:.2f}-{b:.2f}' for a, b in speech_runs(wav, args.noise, args.gap)))
    for note in notes:
        print('CHECK:', note)
    print(f'\nSaved {out} and {wav}')


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sub = ap.add_subparsers(dest='command', required=True)
a = sub.add_parser('look'); a.add_argument('video'); a.add_argument('audio'); a.add_argument('--language'); a.add_argument('--work', default='work/sync')
b = sub.add_parser('build'); b.add_argument('plan')
for p in (a, b):
    p.add_argument('--noise', type=float, default=-35, help='quiet level of the recording, dB')
    p.add_argument('--video-noise', type=float, default=-35, help='quiet level of the video sound, dB')
    p.add_argument('--gap', type=float, default=.1, help='shortest pause to list, seconds')
args = ap.parse_args()
{'look': look, 'build': build}[args.command](args)

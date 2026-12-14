#!/usr/bin/env python3
"""Lay sound effects onto a video at exact times, keeping the original audio and picture.

usage: python sfx_mix.py <video> <cues.json> <out.mp4>

cues.json:
  {"cues": [
    {"file": "C:/.../library/<id>.mp3", "at": 2.0, "gain": -8},
    {"file": "...", "at": 4.5, "gain": -12, "trim": 1.2, "fade": 0.3}
  ]}
  at    = second in the video where the sound starts (put it a few frames BEFORE the visual hit for whooshes)
  gain  = loudness in dB relative to the file (default -8; voice stays on top around -8 to -14)
  trim  = cut the sound to this many seconds (optional)   fade = fade-out length in seconds (default 0.15)

The video stream is copied untouched. A <out>.credits.txt is written with the credit lines that CC BY sounds need.
"""
import json, os, subprocess, sys

src, cue_path, dst = sys.argv[1:4]
cues = json.load(open(cue_path, encoding='utf-8'))['cues']

has_audio = bool(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=index', '-of', 'csv=p=0', src],
                                capture_output=True, text=True).stdout.strip())
args = ['ffmpeg', '-v', 'error', '-y', '-i', src]
for c in cues:
    args += ['-i', c['file']]

parts, labels = [], []
for k, c in enumerate(cues, start=1):
    ms = int(round(float(c['at']) * 1000))
    chain = f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo'
    if c.get('trim'):
        t = float(c['trim']); f = float(c.get('fade', 0.15))
        chain += f',atrim=0:{t},afade=t=out:st={max(0, t - f)}:d={f}'
    chain += f",volume={float(c.get('gain', -8))}dB,adelay={ms}|{ms}[s{k}]"
    parts.append(chain); labels.append(f'[s{k}]')

if has_audio:
    parts.append('[0:a]aresample=48000,aformat=channel_layouts=stereo[v0]')
    mix_in = '[v0]' + ''.join(labels); n = len(cues) + 1
else:
    mix_in = ''.join(labels); n = len(cues)
# normalize=0 keeps the original voice at its own level; the limiter stops clipping when a hit lands on loud speech
parts.append(f'{mix_in}amix=inputs={n}:duration=first:normalize=0:dropout_transition=0,alimiter=limit=0.95[aout]')

args += ['-filter_complex', ';'.join(parts), '-map', '0:v', '-map', '[aout]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
         '-movflags', '+faststart']
if not has_audio:
    args += ['-shortest']
args += [dst]
subprocess.run(args, check=True)

credits = []
for c in cues:
    meta = os.path.splitext(c['file'])[0] + '.json'
    if os.path.exists(meta):
        m = json.load(open(meta, encoding='utf-8'))
        if m.get('license') == 'by' and m.get('attribution') and m['attribution'] not in credits:
            credits.append(m['attribution'])
cred_path = os.path.splitext(dst)[0] + '.credits.txt'
with open(cred_path, 'w', encoding='utf-8') as f:
    f.write('\n'.join(credits) if credits else 'All sounds are CC0 / public domain: no credit needed.')
print('Done:', os.path.abspath(dst))
print('CREDITS_NEEDED' if credits else 'NO_CREDITS_NEEDED', '->', os.path.abspath(cred_path))

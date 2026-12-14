---
name: openverse-sfx
description: Find free, license-safe sound effects on Openverse (whooshes, pops, impacts, clicks, risers, marker scribbles, camera shutters, typing, dings) and mix them into a video so every motion graphic, text pop, transition or zoom lands with a sound. Use whenever the user wants sound effects, SFX, sound design or "make it sound better" on a video, asks for whoosh/pop/swoosh sounds, wants sounds to match on-screen effects or captions, or has just added visual effects (for example with the effects skill) and the video still sounds flat — even if they never say "Openverse".
---

# Openverse sound effects

Find short sounds on Openverse (a free search of Creative Commons audio, mostly from Freesound), download them, and place them on the exact frames where graphics move. The user is usually not technical: keep replies short, do the work, never ask them to run commands.

Scripts live in this skill's `scripts/` folder and use only the Python standard library plus `ffmpeg`, so any Python 3.10+ works (on Windows the user's Python is usually `%LOCALAPPDATA%\Programs\Python\Python312\python.exe`; on Mac `python3`). Downloads are kept in `library/` with a `.json` beside each file holding its title, creator and license, so a sound found once can be reused without searching again.

## 1. Know where the hits are
Sound only feels right when it lands on a visual change, so first make a list of moments, each with a second and what happens:
- If effects were just added in this conversation, read their plan (`*_effects.json` from the effects skill): every effect has a `start`, and that is usually the hit.
- Otherwise look at the video: a contact sheet (`ffmpeg -i in.mp4 -vf "fps=2,scale=200:-2,tile=10x6" sheet.jpg`) shows where titles, step cards, zooms and cuts appear. Existing caption pops and step titles are good hits too.

## 2. Pick a sound for each hit
Match the sound to the motion, not to the topic. Starting points (search words in quotes):

| On screen | Search | Placement |
|---|---|---|
| Text or a card slides/drops in | "whoosh", "swoosh" | start 0.1–0.2 s before the motion so the peak meets the landing |
| Big word slams, stamp, number lands | "impact", "thud", "boom" | exactly on the landing frame |
| Small pop-up, sticker, bubble, caption pop | "pop", "bubble pop" | on the frame it appears |
| Marker / doodle drawing itself | "marker", "pen scribble" | from the first stroke, trim to the draw time |
| Face-tracking brackets, focus, zoom-in | "camera focus", "beep", "shutter" | on the lock |
| Counters, checklists ticking | "tick", "click" | one per tick |
| Success, DONE, final result | "ding", "chime", "success" | on the reveal |
| Build-up before a reveal | "riser", "rise" | ending on the reveal |
| Glitch / break apart | "glitch" | on the break |

Rules of thumb that keep it professional:
- Fewer, well-placed sounds beat a sound on everything. One per real visual beat, and leave quiet gaps.
- Voice must stay clear: start around `gain -8` for whooshes, `-12` to `-16` under speech, `-4` to `-6` only for a hit in a silent moment.
- Keep clips short (`--max-sec 3` for most); trim anything that rings on after the visual ends.
- Vary the sound when the same effect repeats (two different whooshes), or it starts to feel mechanical.

## 3. Search and download
```
python scripts/sfx_search.py "whoosh" --max-sec 3
python scripts/sfx_search.py --get <id> <id>
```
The search prints `id  seconds  LICENSE  source  title`. Prefer CC0 (no credit needed) when choices are similar. `--get` prints each file's local path. Check `library/` first: reuse what is there before searching again, because anonymous use is limited to about 20 searches a minute and 200 a day (`RATE_LIMIT` means wait a minute).

Only CC0, Public Domain and CC BY are allowed by default, because the user posts videos for a business. Leave out NC (non-commercial), ND and SA sounds even if they sound better.

## 4. Mix
Write the cues next to the video as `<video-name>_sfx.json`:
```json
{"cues": [
  {"file": "<full path from --get>", "at": 1.85, "gain": -8},
  {"file": "<full path>", "at": 4.5, "gain": -12, "trim": 1.5}
]}
```
Then `python scripts/sfx_mix.py <video> <video-name>_sfx.json <video-name>_sfx.mp4`. The picture is copied untouched (fast), the original audio stays, and a limiter stops loud hits from clipping.

## 5. Check and hand over
- Listen-check by numbers: `ffmpeg -ss <at-0.5> -t 2 -i out.mp4 -af volumedetect -f null -` around each cue; `max_volume` near 0 dB means too loud, lower that cue's gain.
- The mix prints `CREDITS_NEEDED` when a CC BY sound was used: tell the user to paste the lines from `<out>.credits.txt` into the post caption or description. `NO_CREDITS_NEEDED` means everything was CC0.
- Never write over the user's original video. Give them the new file's path and a one-line list of which sound plays when, and remind them to watch it before posting.

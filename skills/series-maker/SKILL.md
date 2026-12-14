---
name: series-maker
description: Make a multi-part TikTok story/motivation video series (5 parts, 60–90 s, 9:16 HD) with the user's saved style. Use whenever the user says "we need a series", "make a series", "new series", "do a series about…", or asks for more parts of a video story.
---

# Series maker (the user's saved recipe)

The user makes story-driven motivational series for **TikTok**. When they say "we need a series", follow this recipe. Don't re-ask anything it already answers. Ask only for the **story idea** (and the number of parts if they want something other than 5).

## The user's standards (from their feedback, 2026-11-15)
They rated v1 7/10 and asked for all of these. Treat them as requirements:
1. **Realistic voice:** ElevenLabs (model `eleven_v3`, deep emotional narrator, stability ~0.5). Key in `toolkit/.env` as `ELEVENLABS_API_KEY` (starts with `sk_`). Never ask them to paste it in chat. If the key is missing, open the always-on-top paste box (WinForms, TopMost) that writes it into `.env`, then test it with `GET https://api.elevenlabs.io/v1/user/subscription`. The free Microsoft edge-tts "en-US-ChristopherNeural" is only a temporary stand-in.
2. **Detailed characters:** not stick figures. Proper anatomy, hair, clothes, rim light, and real poses (kneel, sit, run, punch, hug, fall).
3. **A lot of movement + ACTION:** every scene moves (walking, running, punching, throwing, falling, rising). Add action beats: impact frames, speed lines, slow-mo, camera shake, smash cuts, motion blur.
4. **Strong hook (cold open):** the first 2–3 s of each part flash-forward to the most dramatic moment, with a hit.
5. **Copyright-free music:** real tracks from Pixabay Music (Pixabay Content License, free for commercial use, no attribution needed). Confirm the download with the user first. Fall back to the code-generated score.
6. Low-volume **SFX** for everything that happens (thunder, glass, heartbreak, coins, footsteps, knocks, phone buzz, punches, whooshes…).
7. Motion graphics: zoom punches between scenes, shockwave rings, light leaks, kinetic word-by-word captions with gold keywords.
8. Each part ends on a cliffhanger card "PART N+1 · TITLE · FOLLOW…", and the last part ends with "THE END".
9. Deliver HD 1080×1920 30 fps H.264, −14 LUFS, < 30 MB per file (make `_phone` copies if bigger), sent with SendUserFile.

## Engine (reuse it, don't rebuild)
`Documents\<Series Name>\engine\` (your own engine folder; the engine code is not part of this repo yet). Python is `..\toolkit\.venv\Scripts\python.exe` (PIL, numpy, imageio-ffmpeg, edge-tts).
- `parts.py`: per-part title, next card, hit lines, gold keywords, lines `(scene type, text, ElevenLabs tag, pause)`, and scene→music mood.
- `gen_vo.py N [eleven]` → `partN/build/vo.wav, words.json, lines.json`
- `music.py N` (code score) and/or a downloaded track · `sfx.py N` (synth SFX on scene timing)
- `figure.py`: detailed characters + pose library (stand, walk, run, punch, fight, kneel, scream, victory, jump, throw, stagger, sit_chair, sit_floor, reach_down, hug_arm). Use `fig(im, x, ground_y, height, pose, ...)` in scenes.
- `scenes_v2.py`: the action scene code, already spliced into `build.py` (the old version is `build_v1_backup.py`). `action_events()` feeds `sfx.py`. Scene type `cold` = cold-open flash-forward from `SPEC["cold"]`, followed by a VHS rewind.
- Music: `assets/music/partN.mp3` (Pixabay, credits in `assets/music/CREDITS.md`), auto-ducked under the voice in `music.py`. The code score fills any gap.
- `build.py N` renders (`build.py N sheet a b step` gives a contact-sheet preview: check it before full renders)
For a new series: copy `engine/` to a new folder `Documents\<Series Name>\engine`, rewrite `parts.py` (new story, scene types), and add any new scene types to `build.py`/`sfx.py`.

## Workflow
1. Story → 5-part outline table (title, beats, cliffhanger) → paste-ready scripts (~150 words each, hook line first).
2. Voice → music → SFX → contact-sheet preview → fix → full render all parts → verify with ffprobe → send.
3. Work autonomously when the user says they're leaving. Report what's done and what's not verified.

## Gotchas on this PC
- Antivirus blocks some installs into AppData; set `UV_PYTHON_INSTALL_DIR=%LOCALAPPDATA%\uv-python`. ffmpeg comes from `imageio-ffmpeg`.
- Documents may be under OneDrive or have a localised (non-Latin) name. Use `[Environment]::GetFolderPath('MyDocuments')`.
- The user writes casually. Keep replies short, simple and in plain English.

## Interactive "choose your path" format (SIREN, 2026-11-16)
The user likes POV survival series where **every part ends with an A/B question and the voice says "Comment below"**,
and the next part opens with "Most of you chose…". Engine copy: `Documents\SIREN Series\engine` (scene type `choice`
renders the A/B card from `SPEC["q"]`, `SPEC["a"]`, `SPEC["b"]`, `SPEC["nxt"]`; `siren_scenes.py` holds the action scenes:
alert phone, red-strobe hallway, stairs run, nuke flash + mushroom cloud, bunker, banging steel door, radio, Geiger,
collapsing stairwell, knock, flashlight stranger, ruined city run, helicopter convoy). The voice is intense
(`VOICE` in `parts.py`, edge-tts en-US-GuyNeural +6% as a free stand-in). SFX are louder for action series (mix volume 0.8).

## Premium voice is SET UP (2026-11-16) — use it, never free voices
- ElevenLabs was connected with `npx.cmd -y @elevenlabs/cli@latest onboard init` (use `npx.cmd`: PowerShell blocks npx.ps1).
  Key lives in the series folder's `.env.local`. Never open/print it; verify with
  `npx.cmd -y @elevenlabs/cli@latest onboard check --answered --env-path .env.local`.
- Latest engine: `Documents\FRAMED Series\engine` (FX v3 + ElevenLabs SDK). `gen_vo.py N eleven` uses `eleven_v4`,
  `convert_with_timestamps` for word timings, per-line speakers (5th tuple element) mapped in `parts.VOICES_EL`
  roles → premade voices cached in `engine/voices_el.json` (George narrator, Sarah female, Liam young male).
  Free plan: premade voices only (Voice Library voices return 402). Free plan ≈10k chars/month; an 8-part series ≈5k.
- FX v3 (in build.py): TikTok captions with red active-word box + pop, teal/orange grade, bloom, chroma, handheld cam,
  whip-pan transitions, top progress bar, trailer BRAAM on hits, studio voice chain in the mix.
- The user rejected every free edge-tts voice; don't offer them.

## v5 REAL-FOOTAGE ENGINE (2026-11-16) — the new default
User said the drawn/cartoon look felt "cheap, not animated, slow fps". Approved switching to REAL stock footage at 60 fps.
- Engine: `Documents\HEIST Series\engine` (first used for "HEIST OF THE CENTURY", the true 2003 Antwerp diamond heist).
  - `fetch_footage.py [keys]`: downloads Pexels clips via `https://www.pexels.com/download/video/<id>/` (Pexels license,
    free commercial use, no credit) and converts them to 1080x1920 30fps silent ≤12 s clips in `../footage/<key>.mp4`.
    Find ids by running fetch('/search/videos/<q>/?orientation=portrait') in the built-in browser on pexels.com and
    regex `/video/<slug>-<id>/`. Always preview the clips with a thumbnail grid: some are black, off-topic or show hands only.
  - `parts.py`: PARTS (narration lines, hits, keys, nxt) + SHOTS[n][line] = (clip keys, typewriter stamp, big punch text).
  - `gen_vo.py N eleven` + `music.py N` (same as FRAMED); `render.py N [sheet]` = OpenCV compositor at 60 fps:
    eased push-in/pull-out + handheld, cut punch-zoom + whip blur, teal/orange LUT, bloom, vignette, grain, glitch and
    shake on hits, TRUE STORY header, red progress bar, TikTok captions with a red active-word box and gold keywords,
    gold Impact numbers, end card. Render ≈5 min per 38 s part; ~85 MB master + a `_phone` copy (crf 25) to send.
  - The OpenCV imwrite can't handle the Cyrillic path: use `cv2.imencode(...)[1].tofile(path)`.
- User preferences (2026-11-16): NO end-of-part question; each part ends on a cliffhanger plus "Part N. Tomorrow."
  Prefer TRUE crime stories (state facts carefully and hedge disputed claims) or original stories in a Netflix style;
  never copy a specific movie or show.

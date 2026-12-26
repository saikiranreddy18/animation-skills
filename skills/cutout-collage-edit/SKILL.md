---
name: cutout-collage-edit
description: 'Make collage-motion Reels and Shorts from photos plus a voice-over or script - cut-out people and objects on paper or studio walls, layered shapes, big-and-small type on each spoken word, whip-pans, focus pulls, zoom-throughs and phone swaps with real motion blur. Four looks: wall, paper, sage, poster. Use when the user asks for a collage, cut-out, editorial, magazine, mixed-media or Swiss-poster style video, a faceless reel made from photos, a person, brand or product story, a documentary-style intro, or names one of the looks, even if they only say "make my photos move like these". Not for editing footage of someone talking (use stacked-type-edit), cartoon or AI-generated video, or plain slideshows.'
---

# Cut-out collage edit

Turns a few photos and a voice into a moving magazine. Built from a frame-by-frame study of four reels, see [references/breakdown.md](references/breakdown.md).

**The one idea:** every sentence is a finished poster, and the edit is a camera flying from one poster to the next. If a paused frame would not work as a poster, the motion will not save it.

| File | Read it |
|---|---|
| [references/looks.md](references/looks.md) | Every time. Pick a look, copy its recipe |
| [references/spec.md](references/spec.md) | Before writing the spec. Every option |
| [references/breakdown.md](references/breakdown.md) | When pacing or layout feels wrong, or the user asks why the references work |

## Workflow

1. **Get the voice first.** Everything lands on it. `python3 scripts/talk.py words voice.m4a words.json --lang en` gives word times, and `talk.py fix words.json script.txt` puts the script's own spelling on them. Only a script: write it as short spoken lines, 2 to 5 words of screen text per beat, and mark times as estimates until there is a voice. Silent video: allow 0.3 s per word.
2. **One picture per thought.** Write a list: line, what we see, which photo. Prefer a thing that stands for the idea over a literal illustration. Use the user's photos first, then licensed or public-domain ones. If an image generator is connected, ask before spending credits. Never swap in a different real person.
3. **Cut out the subjects.** `python3 scripts/cutout.py photo.jpg cut.png`. Look at the result on a coloured background. Hair and glass are the usual problems. `--engine grab --box` when it picks the wrong thing. Wants photos of 1000 px or more.
4. **Pick the look** from the table below. One look per reel. Say which and why in a line, and carry on.
5. **Lay out each poster still, then time it, then choose how the camera gets there.** In that order.
6. **Check on stills.** `--check`, then `--stills` at each settled scene and 0.03 s after each cut. Look at the pictures yourself and fix.
7. **Render, look at a `--sheet` of the finished edit, deliver** the MP4 with one line on the look and where the pictures came from. Over about 45 s, render in the background.

## Which look

| Story | Look |
|---|---|
| A person, a craft, history, sport, a calm serious story | `wall` |
| Tech, tools, creators, startups, how-to | `paper` |
| Beauty, fashion, food, wellness, a portrait or profile | `sage` |
| Opinion, design, music, manifesto, strong statements | `poster` |

Change the accent with `palette`. Take it from the subject: the jacket, the product, the brand.

## Build the poster

**Order from back to front, and give each layer a depth:** room (still) → shapes and grids (`z` 0.6 to 0.8) → side pictures (`z` 1) → hero cut-out (`z` 1.15 to 1.2) → type (`z` 1) → one foreground piece, such as torn paper or a giant blurred word (`z` 1.3 to 1.8). The room never moves. That is what makes the rest feel like it is floating.

**One hero, big.** 65 to 95% of the frame width, running off the bottom edge, or a single object hanging in the middle with a soft shadow. Small timid cut-outs look like clip art.

**One accent, three places.** In the picture, in the key word, and in one shape. Everything else goes grey: `cutout.py --mono --keep 215` keeps one hue (0 red, 30 orange, 120 green, 215 blue) and drops the rest.

**Type goes in the empty third.** Small line in one typeface, key word 1.4 to 2.5 times bigger in another, and at most one word in an accent style (italic, script or colour). Lines nearly touch.

**Two to four pieces of small print** at the edges: a date, a place, a name, a credit, an issue number, a barcode. Size 0.024 to 0.035. It is texture, but it still has to be true. No invented quotes, awards, logos or press names.

## Move the camera

Choose the transition by what the sentence does, not for variety:

| The next line… | Move |
|---|---|
| is the next point or item | `whip-left` (keep the direction for a whole list) |
| starts a new chapter | `whip-up` |
| says something new about the same subject | Stay in the scene, one `moves` entry: push in 1.3 to 1.45 and slide the subject to a third, new words in the space it leaves |
| shows one object, quietly | `focus` |
| goes deeper, or is the punch line | `push` through a letter of the last word |
| shows the same phone or object with new content | `swing`, with `"hold": true` on the phone in both shots |
| needs a breath before it | A `"room": "black"` scene with type only |

**Timing.** Scenes last 1.2 to 3.5 s. Words start once the blur has cleared, 2 to 10 frames after the cut, never during the whip. The last word stays at least 0.4 s before the next move. Two whips in a row are a rhythm, four are a headache.

**Nothing is ever frozen.** Leave the default drift on, or set `drift` to 0.01 to 0.03 per second, up to 0.08 on scale for a deliberate push. Drift in the direction of the coming whip, so the whip feels like the same movement speeding up.

## Before you deliver

- Pause on any scene: it reads as a finished poster, with one clear thing to look at first.
- No halo or background colour around cut-outs, and shadows all fall the same way.
- No letter covers a face. Nothing important sits below 0.82, the app covers it.
- Screen words match the voice. Names, dates and numbers come from the user.
- Every cut piece starts and ends on a whole word. Run `talk.py words` on the finished video and compare the last word. A word can hold a short silence inside it ("lis-ting"), and a cut made in that gap loses its ending.
- Clips delivered together are equally loud, about -14 LUFS.
- Real people are shown as they are: no changed faces or bodies, no invented scenes or words.
- Neighbouring scenes differ in layout, not only in picture.

No sound effects or music are added. The studied clips had no audio track, so there is nothing measured to copy. Add sound only if the user asks: a short whoosh peaking on the cut frame, a soft tick on key words, voice always on top.

## Learn a new look from a reference

`python3 scripts/study.py ref.mp4 notes/` prints cuts, pace, zooms and colours, and writes frame sheets to look at. If the `rea-video` command is installed, `rea-video decompose ref.mp4 -o notes/rea --lang en --no-asr` adds a second opinion on cuts and captions. Then add an entry to `scripts/looks.json`: copy the closest look, change typefaces, sizes, colours and room, and test it with `--stills`. Copy how it moves. Do not copy its pictures, wording, logos or characters.

## Setup

Needs Python, ffmpeg and a Chromium browser. Check first, install only what is missing:

```bash
pip install playwright opencv-python numpy pillow rembg onnxruntime
python -m playwright install chromium     # skip if Chrome is already installed
pip install faster-whisper mediapipe      # word times from a voice, and the lighter people cut-out
```

In a sandbox add `--break-system-packages`. The first cut-out downloads a 170 MB model. Work in a fresh folder, never on the user's original files.

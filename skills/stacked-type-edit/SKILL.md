---
name: stacked-type-edit
description: 'Edit talking-head, face-cam or podcast clips into fast, premium Reels and Shorts - stacked small-and-big captions that land on each spoken word, punch-ins, full-screen type rooms, colour flips, B-roll changing under one held sentence, and a panel that slides in behind the speaker. Five looks: neon, lilac, rust, studio, burgundy. Use when the user gives footage of someone talking and asks for stacked, kinetic, bold or premium captions, a podcast-clip edit, "edit it like these reels", or names one of the looks, even if they do not name the style. Not for clean screen-recording tutorials, cartoon or AI-generated video, faceless reels made from photos (use cutout-collage-edit), or type that flows around the body (use barsol-edit).'
---

# Stacked type edit

Turns someone talking into an edit people keep watching. Built from a frame-by-frame study of five reels, see [references/breakdown.md](references/breakdown.md).

**The one idea:** each breath becomes one small block of type with a single loud word, and something in the frame changes about once a second. The type is not a subtitle. It is the edit.

| File | Read it |
|---|---|
| [references/looks.md](references/looks.md) | Every time. Pick a look, copy its recipe |
| [references/spec.md](references/spec.md) | Before writing the spec. Every option |
| [references/breakdown.md](references/breakdown.md) | When pacing feels wrong, or the user asks why the references work |

## Workflow

1. **Look at the clip.** Pull frames across its length. Note where the eyes, mouth and hands are, what is on the chest (type sits there), and which side is empty. Light shirt or wall: plan a `tint`, or put type over something dark. If captions are already burned in, ask for the clean export, because new type on top of old type looks like a mistake. Without one, crop them out with `card` or `phone`, or cover them with a `tint`.
2. **Lock the cut before any design,** because every word time depends on it.
   `python3 scripts/talk.py cut raw.mp4 work/ --lang en` removes dead air and writes `cut.mp4` and `words.json`. Pass `--hint "names, terms"` when there are any. Read the printed text as a viewer would. Rerun with `--drop` and the printed `raw` times to remove repeated or failed takes, then fix misheard names and numbers in `words.json`. If the user has a written script, `talk.py fix work/words.json script.txt` uses its spelling and keeps the measured times. No speech model available: `talk.py srt`.
3. **Pick the look** from the table below. One look per reel. Say which and why in a line, and carry on.
4. **Draft, then direct.** `python3 scripts/talk.py draft work/words.json work/reel.json --look neon` gives timed blocks and nothing else. It guesses the loud word by length. Your job is the rest of this page.
5. **Check on stills.** `--check` first, then `--stills` at each hero word and 0.03 s after each cut. Look at the picture yourself and fix. Stills take seconds, a render takes minutes.
6. **Render, then look at a `--sheet` of the finished edit.** Over about 45 s of video, run the render in the background. Deliver the MP4 with one line on the look and anything you approximated.

Ask the user only what you cannot see: which take is right, or how a name is spelled.

## Which look

| Material | Look |
|---|---|
| Creator tip, tools, tech, dark room | `neon` |
| Podcast, ideas, psychology, soft and smart | `lilac` |
| Interview or topic with lots of B-roll, health, food, documentary | `rust` |
| Bright room, business advice, chat or message moments | `studio` |
| Opinion, rant, strong claims, fast speaker | `burgundy` |

Change the accent to the user's brand, or sample it from their clothes or background, with `palette`. A look is a rhythm and a type system. The colour is theirs.

## How to direct it

**Choose the loud word by meaning.** It is the word you would shout across a room: the claim, the number, the surprise. Never "the", rarely a verb like "is". One per block. If a block has none, leave it small. Blocks without a loud word are what make the others loud.

**Build the block as a diagonal.** Small line pushed left, big word, tail pushed right (`dx` around 0.1 each way). Lines touch or slightly overlap, so the eye takes them as one object.

**Land on the voice.** Each word appears on its own start time. Do not anticipate, except pictures, which may lead the voice by up to 0.2 s. When a thought ends, clear the block with `out` and leave 2 or 3 empty frames. The gap is what makes the next word hit.

**Place it on the chest,** centre height 0.58 to 0.66. Never over eyes or mouth. When the speaker is off to one side, move the block into the empty side instead. Keep everything above 0.82, the app covers the rest.

**Change something every 0.4 to 1.5 s, and escalate.** In rising order of force: new small word, loud word, punch-in, reframe, room, flip. Do not use the same one twice in a row.

| The speaker… | Do this |
|---|---|
| makes a point | Punch in on the loud word: `moves` to `s` 1.2, `origin` on the eyes |
| starts a new claim | `pull` or `settle` |
| names a number, object, place or idea | Leave the face for a `room` for 1.2 to 3 s: the thing itself plus the words |
| lists or explains | Hold one growing caption in `track` and cut B-roll under it every 0.7 to 1 s |
| says something emotional or admits something | Stay on the face, small type only |
| lands the punch line | One-word room with `invert` for 9 to 12 frames, exactly on the word |

**Come back to the face.** After any room or B-roll, return with `settle`. People follow a person, not graphics.

**Rest.** Every 6 to 8 s leave one beat almost bare. If everything shouts, nothing does.

## Before you deliver

- Captions say exactly what was said. Never add a claim, number or name that is not in the audio.
- Every loud word is readable for at least 0.3 s, and no letter covers eyes or mouth.
- Every cut piece starts and ends on a whole word. Run `talk.py words` on the finished video and compare the last word. A word can hold a short silence inside it ("lis-ting"), and a cut made in that gap loses its ending.
- Clips delivered together are equally loud, about -14 LUFS.
- The first second has a loud word or a strong picture. No slow start.
- Neighbouring shots differ in size or place. A cut between two near-identical frames looks like a mistake.
- Chat bubbles, phones and app frames are illustration. Do not present an invented message or screen as real.
- Use the user's own pictures, licensed ones, or simple shapes. Ask before spending credits on generated B-roll.

No sound effects or music are added. The studied clips had no audio track, so there is nothing measured to copy. Add sound only if the user asks: soft hits on the loud words, a short whoosh peaking on the cut frame, voice always on top.

## Learn a new look from a reference

`python3 scripts/study.py ref.mp4 notes/` prints cuts, pace, zooms and colours, and writes frame sheets to look at. If the `rea-video` command is installed, `rea-video decompose ref.mp4 -o notes/rea --lang en --no-asr` adds a second opinion on cuts and captions. Then add an entry to `scripts/looks.json`: copy the closest look, change typefaces, sizes, colours and room, and test it with `--stills`. Copy how it moves. Do not copy its pictures, wording, logos or characters.

## Setup

Needs Python, ffmpeg and a Chromium browser. Check first, install only what is missing:

```bash
pip install playwright opencv-python numpy pillow faster-whisper mediapipe
python -m playwright install chromium     # skip if Chrome is already installed
pip install rembg onnxruntime             # only for cutting out objects or photos
```

In a sandbox add `--break-system-packages`. Work in a fresh folder, never on the user's original file.

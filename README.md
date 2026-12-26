# Animation Skills for Claude

Two skills that let Claude edit Reels and Shorts for you. Nine looks inside.

![The nine looks, playing side by side](media/nine-looks.gif)

| Skill | You give it | You get | Looks |
|---|---|---|---|
| [**stacked-type-edit**](skills/stacked-type-edit) | A clip of someone talking | Small and big captions on every word, punch-ins, colour flips, B-roll | neon, lilac, rust, studio, burgundy |
| [**cutout-collage-edit**](skills/cutout-collage-edit) | Photos plus a voice-over or script | Cut-out people and objects on paper or studio walls, whip-pans, focus pulls | wall, paper, sage, poster |

## Watch the demos

- [Stacked type demo, 16 seconds](media/demo-stacked-type-edit.mp4)
- [Cut-out collage demo, 15 seconds](media/demo-cutout-collage-edit.mp4)

## Install

**In the Claude app.** Download both files, then upload each one where you manage your skills:

- [stacked-type-edit.skill](downloads/stacked-type-edit.skill?raw=1)
- [cutout-collage-edit.skill](downloads/cutout-collage-edit.skill?raw=1)

**In Claude Code.** Two commands add both:

```
/plugin marketplace add saikiranreddy18/animation-skills
/plugin install animation-skills@animation-skills
```

## Use it

Attach your video or photos and say what you want in plain words:

- "Edit this clip in the neon look"
- "Make a collage reel from these photos in the sage look"
- "Which look suits this video? Show me 5 seconds of each"

## Which look to pick

| Your video | Look |
|---|---|
| Creator tip, tools, tech, dark room | neon |
| Podcast, ideas, psychology | lilac |
| Interview with lots of B-roll, health, food | rust |
| Bright room, business advice, chat moments | studio |
| Opinion, strong claims, fast speaker | burgundy |
| A person, a craft, history, sport | wall |
| Startups, tools, how-to, from photos | paper |
| Beauty, fashion, food, wellness | sage |
| Design, music, strong statements | poster |

## How the nine edits are cut

Each row is one edit, second by second: where it cuts, and how it gets to the next shot.

![Timeline of the nine edits](media/edit-breakdown.png)

## What it needs

Python, ffmpeg and a Chromium browser. Claude checks for them and installs what is missing.

## Credits

- Made by Sai Kiran (Tech With Saikiran) with Claude.
- The looks were studied from nine Instagram reels. The stills in the timeline picture belong to their creators. No footage from those reels is inside the skills or the demos.
- Demo objects: Khronos glTF Sample Assets, CC0. Demo voice: Piper, LJSpeech.
- Fonts: SIL Open Font License 1.1. People cut-out model: Google MediaPipe, Apache 2.0.

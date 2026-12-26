# Spec reference

A reel is one JSON file. `render.py` draws it. Positions are shares of the frame: `x` and all sizes (`w`, `size`, `dx`, `over`) are shares of the **width**, `y` and `h` are shares of the **height**. All times are seconds from the start of the reel.

Contents: [Top level](#top-level) · [Shots](#shots) · [Enter](#enter-how-a-shot-begins) · [Type](#type-lockups) · [Layers](#layers) · [Commands](#commands)

## Top level

| Key | Meaning |
|---|---|
| `look` | One look per reel. Names are in `scripts/looks.json` |
| `shots` | List of shots with no gaps: each `t` equals the `end` before it |
| `track` | `{ "type": [...], "layers": [...] }` that stays on screen **across cuts** (held captions, name tag, label) |
| `audio` | Voice file, or the locked cut itself. Muxed from 0 |
| `palette` | Overrides: `accent`, `hero` (list of gradient colours), `ink`, `glow`, `room` as a CSS background for `"room": "..."` |
| `size`, `fps` | Default `[1080, 1920]` and `30`. `[1080, 1350]` and `[1920, 1080]` also work |

## Shots

| Key | Meaning |
|---|---|
| `t`, `end` | Start and end |
| `kind` | `"footage"` (full picture) or `"room"` (designed background) |
| `enter` | See below. Default `cut` |
| `moves` | Camera moves inside the shot: `[{ "t": 3.2, "s": 1.2, "x": 0, "y": 0, "d": 0.5 }]`. Values are where the camera ends up, not steps. To begin a shot already zoomed in, give that first move a negative time, `{ "t": -1, "s": 1.4, "d": 0.01 }`, or the jump smears the first frame. Soft on footage, snappy in rooms. `"ease": "soft"` softens a room move |
| `drift` | Slow constant movement per second `[x, y, scale]`. Default is a slight push |
| `origin` | Point that zooms aim at, `[x, y]`. Put it on the eyes for footage |
| `type`, `layers`, `ink` | Lockups, layers, and the text colour for this shot |

Footage only: `src` (video or picture), `in` (start second inside `src`, default equals `t`, so a locked cut stays in sync by itself), `frame` (`full`, `card`, `phone`), `focus` `[x, y]` (which part survives cropping), `grade: "mono"`, `tint` (`"accent"` or any colour, rises from the bottom), `shade` (share of the height that a dark panel drops **behind** the speaker, with `shadeAt` seconds after the shot starts), `subject`: `"object"` cuts out a thing instead of a person (about a second per frame), and a box `[left, top, right, bottom]` in shares of the source picture finds someone who is small in a wide shot.

Rooms only: `room` (`solid`, `black`, `dark`, `white`, `rust`, `lilac`, `wall`, `paper`, `sage`, `poster`, or any CSS background), `invert` (list of `[from, to]` windows where the room turns white and the type takes the accent).

## Enter: how a shot begins

| Value | What happens | Use |
|---|---|---|
| `cut` | Hard cut | Default |
| `settle` | Arrives 19% too close, eases out over 0.5 s | Back to the face |
| `pull` | Arrives 42% too close and out of focus, snaps sharp in 5 frames, settles over 0.6 s | Energy, a new claim. Footage |
| `focus` | Defocused, sharp after 6 frames | New object, quiet change |
| `bloom` | White flash that fades over 0.35 s | Into a white room |
| `whip-left`, `-right`, `-up`, `-down` | Both shots move: the old one accelerates out, swap at top speed, the new one lands over 0.45 s | Next item. Rooms only, footage would show its edge |
| `push` | The old shot zooms through its own type, then cut | Going deeper, a punch line. Set the old shot's `origin` on a letter |
| `swing` | Type and loose layers rotate away around the centre while layers with `"hold": true` stay | Same phone or object, new content |

Fast moves get real motion blur automatically.

## Type lockups

```json
{ "at": [0.5, 0.62], "out": 1.2, "lines": [
  { "role": "small", "dx": -0.1, "words": [["This", 0.05], ["is", 0.18], ["the", 0.32]] },
  { "role": "hero", "words": [["slickest", 0.48]] },
  { "role": "tail", "dx": 0.1, "words": [["edit", 0.88]] } ] }
```

Lockup: `at` (centre, or the left or right edge with `align`), `align`, `out` (time it clears, gone in 2 frames), `rot`, `behind: true` (behind the speaker, full-frame footage only), `z` (depth), `max` (widest line, default 0.9).

Line: `role`, `words`, `dx` (sideways offset), `over` (how far it overlaps the line above, negative for a gap), `size`, `color`, `land` (lands oversized and settles, try 1.1), and:

- `reveal`: `fade` (soft, default), `wipe` (left to right), `letters` (letters drop in one by one), `slide`
- `fx`: `pill`, `bar` (block grows before the word), `select` (design-tool box with handles), `split` (outlined up to `split`% then solid), `scribble` (hand-drawn stroke)

Word: `["friend", 3.0]`, or with its own style `["friend", 3.0, "accent"]`, or `["VERGE OF", 2.8, { "role": "pill", "size": 0.07 }]`. Several words can share one entry when they land together.

Lines that would leave the frame shrink by themselves. The bundled fonts cover English and other Latin scripts, with ₹, € and other currency signs.

## Layers

Common keys: `kind`, `x`, `y` (centre), `w`, `h`, `rot`, `color`, `opacity`, `blur`, `z` (depth: under 1 is far, over 1 is near and moves more), `t` (appear), `out` (leave), `pop: true` (springs up at `t`), `spin` (degrees per second), `swing` (lands swinging, degrees), `vx`, `vy` (own drift per second), `hold` (stays put in a `swing`).

| `kind` | Extra keys |
|---|---|
| `img` (default) | `src` picture, cut-out, SVG or **video** (`in` = start second), `mono`, `r` corner radius, `h` to crop, `shadow: false` |
| `polaroid`, `phone` | `src`, `mono` for polaroids. A phone can play a video |
| `block`, `circle`, `ring`, `frame`, `grid`, `dots`, `barcode`, `star`, `strokes`, `torn` | Shapes and paper. `solid`, `handles: false` for frames, `n` and `seed` for amounts |
| `mark` | `shape`: `bang`, `arrow`, `circle`, `underline`, `triangle`. Draws itself on at `t` |
| `text` | `text` (use `\n`), `size`, `weight`, `font`, `italic`, `align`, `track`, `lead`. With `t`, lines appear one after another |
| `tag` | Name tag: `text`, `sub` |
| `bubble`, `chathead` | Chat message (`words` like type) and its header (`text`, `sub`, `src`) |
| `orb` | Glowing disc with an SVG icon in `src` |

## Commands

```bash
python3 scripts/render.py reel.json --check                          # layout and timing warnings, seconds
python3 scripts/render.py reel.json look.png --stills 0.4,1.2,2.03   # exact moments, include one just after each cut
python3 scripts/render.py reel.json sheet.png --sheet 20             # even spread
python3 scripts/render.py reel.json out.mp4                          # full render, roughly 4 to 11 s per second of video on 2 cores
python3 scripts/cutout.py photo.jpg cut.png [--mono] [--keep 215]    # transparent subject, optional one-colour-only
python3 scripts/talk.py -h                                           # transcribe, cut pauses, subtitles, first draft
```

Relative paths in a spec are read from the folder the spec is in. Extracted frames are cached there in `.frames`, safe to delete.

# The four looks

Each recipe is a working fragment: put the shots in a spec with `"look"` set, swap in the real words, times and files. Roles in brackets are the ones that look defines.

Contents: [wall](#wall) · [paper](#paper) · [sage](#sage) · [poster](#poster) · [Change the colours](#change-the-colours)

## wall

A cool grey studio wall with soft window light. Black-and-white subject, one blue. Calm, serious, documentary.
Roles: `small` (serif), `hero`, `mid`, `accent` (blue italic, for the emotional word), `cap` (small serif).

- Signature: one scene holds two thoughts. The camera pushes in and slides the subject to the edge, and the second line builds in the space it leaves.
- The blue italic is for the word with feeling in it: scared, friend, alone. One per scene.
- `select` puts a design-tool box around the key word. Once per reel, usually in the first scene.
- Objects arrive with `focus` and hang in the middle. Photos sit as wide cards (`img` with `r` 0.02) with a credit under them.
- Type that appears after a camera move is placed by where it lands. New x = 0.5 + (x − 0.5) × scale + move x. Check with a still.

```json
{ "t": 0, "end": 3.7, "kind": "room", "drift": [-0.012, 0.003, 0], "moves": [{ "t": 2.12, "x": -0.56, "s": 1.3 }],
  "layers": [{ "src": "subject.png", "x": 0.5, "y": 0.68, "w": 0.78 }],
  "type": [
    { "at": [0.5, 0.19], "out": 2.14, "lines": [
      { "role": "small", "words": [["Every", 0], ["object", 0.34], ["has a", 0.82]] },
      { "role": "hero", "fx": "select", "over": -0.012, "words": [["story", 1.54]] }] },
    { "at": [1.08, 0.47], "lines": [
      { "role": "small", "size": 0.052, "words": [["The quiet ones", 2.3]] },
      { "role": "mid", "size": 0.066, "words": [["hit", 2.8], ["hardest", 3.02, "accent"]] }] }] },
{ "t": 3.7, "end": 5.6, "kind": "room", "enter": "focus", "layers": [{ "src": "object.png", "x": 0.5, "y": 0.52, "w": 0.7 }],
  "type": [{ "at": [0.5, 0.2], "lines": [
    { "role": "small", "words": [["It was", 3.95]] },
    { "role": "mid", "words": [["his closest", 4.2], ["friend", 4.6, "accent"]] }] }] }
```

## paper

White cloudy paper, royal blue, a round sans with a handwritten accent. Friendly and techy.
Roles: `small`, `hero` (blue, letters drop in one by one), `script` (handwritten).

- Signature: whip from scene to scene, then a `swing` that swaps what is on the phone while the phone stays put.
- Surreal swaps work well here: an object where a head would be. Build it from two cut-outs, the object in front with a slightly higher `z`.
- `strokes` (marker lines), `torn` paper at the bottom edge, `barcode`, dashed `frame` with handles, `star`. Three of these per scene, not all of them.
- Torn paper hides the cut edge at the bottom of a person.
- Tilt type 4 to 6 degrees after a `swing`, so the swing still shows in the landing.

```json
{ "t": 0, "end": 2.3, "kind": "room", "drift": [0.012, -0.003, 0.012], "layers": [
    { "kind": "barcode", "x": 0.5, "y": 0.085, "w": 0.26, "h": 0.05 },
    { "kind": "frame", "x": 0.66, "y": 0.56, "w": 0.56, "h": 0.3, "z": 0.8, "color": "#39405a" },
    { "src": "subject.png", "x": 0.47, "y": 0.69, "w": 0.86, "z": 1.15 },
    { "kind": "strokes", "x": 0.24, "y": 0.7, "w": 0.42, "h": 0.085, "t": 0.6, "z": 1.2 },
    { "kind": "torn", "x": 0.5, "y": 0.955, "w": 1.3, "h": 0.19, "z": 1.3 }],
  "type": [{ "at": [0.5, 0.215], "lines": [
    { "role": "small", "dx": -0.1, "words": [["this is what", 0.2]] },
    { "role": "hero", "words": [["PRESENCE", 0.6]] },
    { "role": "script", "dx": 0.17, "words": [["feels like", 1.2]] }] }] },
{ "t": 2.3, "end": 3.2, "kind": "room", "enter": "whip-left", "layers": [
    { "kind": "grid", "x": 0.5, "y": 0.45, "w": 0.86, "h": 0.44, "rot": -6, "z": 0.7 },
    { "kind": "phone", "src": "before.mp4", "x": 0.5, "y": 0.44, "w": 0.46, "hold": true },
    { "kind": "star", "x": 0.84, "y": 0.22, "w": 0.1, "z": 1.3 }],
  "type": [{ "at": [0.5, 0.745], "lines": [{ "role": "hero", "reveal": "fade", "words": [["random", 2.5], ["clips", 2.75]] }] }] },
{ "t": 3.2, "end": 4.6, "kind": "room", "enter": "swing", "layers": [
    { "kind": "grid", "x": 0.5, "y": 0.45, "w": 0.86, "h": 0.44, "rot": 4, "z": 0.7 },
    { "kind": "phone", "src": "after.mp4", "x": 0.5, "y": 0.44, "w": 0.46, "hold": true }],
  "type": [{ "at": [0.5, 0.745], "rot": -5, "lines": [
    { "role": "small", "size": 0.085, "words": [["become a", 3.3], ["story", 3.7, { "role": "script", "size": 0.12 }]] }] }] }
```

## sage

Off-white page, pale green dots like watercolour, bold italic serif against a clean sans. Elegant and slow.
Roles: `small` (italic serif), `hero`, `mid`, `sans` (a name inside a serif line).

- Signature: the triptych. Colour cut-out in front, two black-and-white pictures behind it at the same height, a pale block between.
- Second layout: polaroids tilted about 7 degrees each way behind the subject. Third: three crops of the same person at three sizes.
- Pull the green from the clothes or product, then use it for dots and blocks. Another main colour works the same way.
- A short paragraph under the title, `text` with `t`, so its lines come in one after another.
- The gentlest pace of the four: 1.4 to 2.6 s per scene, `whip-left` or `focus` only.

```json
{ "t": 0, "end": 1.9, "kind": "room", "layers": [
    { "kind": "dots", "x": 0.5, "y": 0.5, "w": 1, "h": 1, "n": 10, "seed": 6, "z": 0.6 },
    { "kind": "block", "x": 0.5, "y": 0.56, "w": 0.44, "h": 0.235, "color": "#c9d5ca" },
    { "src": "left.jpg", "x": 0.155, "y": 0.585, "w": 0.27, "h": 0.19, "mono": true, "shadow": false },
    { "src": "right.jpg", "x": 0.845, "y": 0.585, "w": 0.27, "h": 0.19, "mono": true, "shadow": false },
    { "src": "subject.png", "x": 0.5, "y": 0.72, "w": 0.74, "z": 1.15 },
    { "kind": "text", "x": 0.5, "y": 0.295, "w": 0.7, "size": 0.024, "t": 0.9, "text": "One true sentence about the subject,\nsplit over two short lines." }],
  "type": [{ "at": [0.5, 0.21], "lines": [
    { "role": "small", "words": [["Lay it out", 0.1], ["like a", 0.5]] },
    { "role": "hero", "size": 0.11, "over": 0.004, "words": [["magazine", 0.85]] }] }] },
{ "t": 1.9, "end": 4, "kind": "room", "enter": "whip-left", "layers": [
    { "kind": "polaroid", "src": "left.jpg", "mono": true, "x": 0.7, "y": 0.5, "w": 0.36, "rot": 7 },
    { "kind": "polaroid", "src": "right.jpg", "mono": true, "x": 0.25, "y": 0.58, "w": 0.3, "rot": -8 },
    { "src": "subject.png", "x": 0.48, "y": 0.78, "w": 0.75, "z": 1.2 }],
  "type": [{ "at": [0.5, 0.24], "lines": [
    { "role": "small", "words": [["Still a", 2.3], ["beginner,", 2.5], ["Name Here", 2.9, "sans"]] }] }] }
```

## poster

Swiss-poster grey, one electric blue, flat shapes behind black-and-white cut-outs, light type set very tight. Confident and graphic.
Roles: `small` (light), `hero` (regular, very large), `bold`, `cap` (quiet caption).

- Signature: loud, then nothing. A dense blue poster, a black scene with only words, then `push` through a letter into a bright, almost empty frame.
- A giant word cropped by the bottom edge, blurred, `z` 1.8. It repeats the key word and slides faster than everything else.
- Blue goes in one big flat shape behind the subject and one small echo of it somewhere else.
- White type over the picture, dark type over bare grey (`"ink": "#141414"`). Set it per scene.
- Hairline frames and dotted rings with a slow `spin` keep the empty areas alive.

```json
{ "t": 0, "end": 1.2, "kind": "room", "drift": [0.03, 0, 0.03], "layers": [
    { "kind": "circle", "x": 0.46, "y": 0.4, "w": 0.74, "z": 0.8 },
    { "kind": "ring", "x": 0.52, "y": 0.46, "w": 0.92, "z": 0.7, "spin": 8 },
    { "src": "subject.png", "x": 0.52, "y": 0.55, "w": 0.52, "mono": true, "z": 1.1 },
    { "kind": "circle", "x": 0.86, "y": 0.7, "w": 0.1, "z": 1.3 },
    { "kind": "text", "text": "LOUD", "x": 0.5, "y": 0.985, "w": 1.9, "size": 0.56, "weight": 800, "track": -0.05, "color": "#0b0b0c", "blur": 0.011, "z": 1.8 }],
  "type": [{ "at": [0.5, 0.43], "lines": [
    { "role": "small", "dx": -0.2, "words": [["or go", 0.1]] },
    { "role": "hero", "size": 0.24, "over": 0.07, "words": [["loud.", 0.4]] }] }] },
{ "t": 1.2, "end": 2.7, "kind": "room", "room": "black", "enter": "whip-up", "ink": "#ffffff", "origin": [0.53, 0.505],
  "type": [{ "at": [0.5, 0.48], "lines": [
    { "role": "small", "words": [["then say", 1.35]] }, { "role": "bold", "words": [["almost", 1.8], ["nothing", 2.05]] }] }] },
{ "t": 2.7, "end": 5, "kind": "room", "enter": "push", "ink": "#141414", "layers": [
    { "kind": "frame", "x": 0.5, "y": 0.5, "w": 0.88, "h": 0.93, "solid": true, "handles": false, "color": "#7a7272" },
    { "src": "object.png", "x": 0.5, "y": 0.69, "w": 0.34, "mono": true }],
  "type": [{ "at": [0.5, 0.3], "lines": [{ "role": "cap", "size": 0.062, "words": [["and let", 2.85], ["one thing", 3.3], ["speak", 3.8]] }] }] }
```

## Change the colours

```json
"palette": { "accent": "#c2410c", "hero": ["#ea580c", "#9a3412"] }
```

`hero` colours the key word in `paper`. In the other three the key word follows the ink and the accent is for shapes, boxes and the emotional word. For a different background, set `"room"` on the shot to any CSS colour or gradient.

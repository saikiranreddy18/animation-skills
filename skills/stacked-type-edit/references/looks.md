# The five looks

Each recipe is a working fragment: put the shots in a spec with `"look"` set, swap in the real words, times and files. Roles in brackets are the ones that look defines.

Contents: [neon](#neon) · [lilac](#lilac) · [rust](#rust) · [studio](#studio) · [burgundy](#burgundy) · [Change the colours](#change-the-colours)

## neon

Dark room, white small type, teal-to-blue loud word with a glow. Hardly any cuts. The camera breathes instead.
Roles: `small`, `hero`, `tail`, `key` (loud word inside a small line).

- Signature: the camera eases in 20 to 25% on the loud word (0.4 s), then drifts back out over the next two sentences.
- A glowing icon lands a beat before or after the word it stands for. Draw simple SVG icons, white lines on nothing.
- Alternate block shapes: diagonal of three lines, then small plus hero, then one line with a `key` word, then a single word alone.
- Needs dark footage. If the clip is bright, use `studio`, or add `"tint": "#05070c"`.

```json
{ "t": 0, "end": 2.5, "kind": "footage", "src": "cut.mp4", "origin": [0.5, 0.32],
  "moves": [{ "t": 1.66, "s": 1.22 }],
  "layers": [{ "kind": "orb", "src": "icon.svg", "x": 0.5, "y": 0.76, "w": 0.15, "t": 1.95, "pop": true }],
  "type": [
    { "at": [0.5, 0.62], "out": 1.12, "lines": [
      { "role": "small", "dx": -0.12, "words": [["This", 0], ["is", 0.18], ["the", 0.32]] },
      { "role": "hero", "words": [["slickest", 0.48]] },
      { "role": "tail", "dx": 0.2, "words": [["way", 0.88]] }] },
    { "at": [0.5, 0.62], "lines": [
      { "role": "small", "words": [["to edit", 1.2], ["your footage", 1.72, "key"]] }] }] }
```

## lilac

Podcast footage with thin italic and heavy italic type. Leaves the face for pale lilac rooms holding one black-and-white object.
Roles: `small`, `hero`, `tail`, `bold` (white heavy), `key`.

- Signature: contrast of weight, not colour. Very thin next to very heavy, all italic.
- Rooms: one `mono` object, one pink detail (a triangle or a `scribble`), and lots of air. The object arrives 25% too big and shrinks into place while the words come in.
- Two rooms in a row can share the background: first the object, then type alone.
- On a side angle, stack single words in the empty corner, each line a different weight and size.

```json
{ "t": 3.6, "end": 5.1, "kind": "room", "moves": [{ "t": 3.6, "s": 1.3 }, { "t": 3.61, "s": 1, "d": 1.3 }],
  "layers": [{ "src": "object.png", "x": 0.5, "y": 0.68, "w": 0.4, "mono": true },
             { "kind": "mark", "shape": "triangle", "x": 0.5, "y": 0.425, "w": 0.05 }],
  "type": [{ "at": [0.5, 0.245], "lines": [
    { "role": "small", "dx": -0.24, "words": [["like", 3.66]] },
    { "role": "hero", "size": 0.3, "reveal": "wipe", "over": 0.05, "words": [["200", 3.82]] },
    { "role": "hero", "size": 0.11, "fx": "scribble", "words": [["photos", 4.22]] }] }] }
```

## rust

Documentary feel. The speaker sets it up, then B-roll takes over with a warm tint rising from the bottom and one caption that keeps growing.
Roles: `small`, `hero` (thin, coloured), `bar` (condensed capitals on a block), `pill`, `tail`.

- Signature: **the sentence holds while the pictures change.** Put the caption in `track`, left aligned at x 0.08, and cut the B-roll every 0.7 to 1 s under it.
- The tint makes unrelated stock look like one shoot. Black tint on the speaker, `"accent"` tint on B-roll.
- `bar`: the block starts growing a quarter second before the word, so the eye is already there.
- Add a name tag once, early, then never again.
- Pills are drawn a shade lighter than the accent. If the picture is the same colour, still change one of them.

```json
{ "track": { "type": [{ "at": [0.08, 0.64], "align": "left", "lines": [
    { "role": "small", "words": [["WHERE WE'RE", 2.1]] },
    { "role": "tail", "words": [["ON THE", 2.4], ["VERGE OF", 2.8, { "role": "pill", "size": 0.07 }]] },
    { "role": "tail", "words": [["SOMETHING NEW", 3.1]] }] }] },
  "shots": [
    { "t": 0, "end": 2, "kind": "footage", "src": "cut.mp4", "tint": "#000",
      "layers": [{ "kind": "tag", "text": "Name", "sub": "What they do", "x": 0.2, "y": 0.74 }],
      "type": [{ "at": [0.5, 0.62], "lines": [
        { "role": "small", "words": [["is in a", 0.1], ["really", 0.4]] },
        { "role": "bar", "over": -0.005, "words": [["INTERESTING", 0.8]] }] }] },
    { "t": 2, "end": 3, "kind": "footage", "src": "broll1.mp4", "in": 0, "tint": "accent", "enter": "focus" },
    { "t": 3, "end": 4, "kind": "footage", "src": "broll2.jpg", "tint": "accent" }] }
```

## studio

Bright, clean, a little playful. White room, one green, and one trick worth saving for the key line: the wall goes dark behind the speaker.
Roles: `small`, `hero`, `split` (half outline, half solid), `tail`.

- Signature: `shade`. The panel drops from the top behind the speaker in half a second, stops at chest height, and white type then reads on it. Works best on a wide shot with a plain wall.
- `split` type sits across the panel edge, outline on one side and solid on the other.
- Chat room: `bloom` into white, header, bubble that lands swinging, words typing inside it on the voice.
- Hand-drawn `bang` marks beside the head for a reaction. Once per reel.
- White type disappears on a white wall. Until the panel is down, keep type on dark clothing.
- In a wide shot, such as a house tour, give `subject` a box around the speaker. Otherwise the panel covers them.

```json
{ "t": 9.6, "end": 11.36, "kind": "footage", "src": "cut.mp4", "shade": 0.62, "shadeAt": 0.05,
  "moves": [{ "t": 9.62, "s": 1.2, "d": 0.8 }],
  "type": [{ "at": [0.5, 0.56], "lines": [
    { "role": "small", "dx": -0.1, "words": [["the thing", 9.7], ["about", 10.04]] },
    { "role": "split", "split": 50, "words": [["fine-tuning", 10.3]] }] }] },
{ "t": 11.36, "end": 12.8, "kind": "room", "enter": "bloom", "layers": [
    { "kind": "chathead", "text": "Name", "sub": "online", "x": 0.5, "y": 0.14, "w": 0.74 },
    { "kind": "bubble", "x": 0.42, "y": 0.23, "w": 0.52, "swing": 13, "t": 11.42, "words": [["and a", 11.5], ["message", 11.78], ["lands", 12.02]] },
    { "src": "speaker-cut.png", "x": 0.5, "y": 0.72, "w": 0.7 }] }
```

## burgundy

The fastest one. Black-and-white footage, one deep solid colour, huge heavy type that fills three quarters of the frame.
Roles: `small`, `hero` (sizes itself to 77% of the width), `tail`, `bold`.

- Signature: the same shot keeps changing container. Card, full frame, phone, type only, inverted. Each state lasts 0.4 to 1.5 s.
- `invert` flips the room to white for one word, 9 to 12 frames, exactly on its start.
- A word that runs over the edge of the card or phone ties type and picture together.
- `"land": 1.1` on the loud word in a room: it arrives oversized and settles.
- Repetition is the fuel. "I don't want this, I don't want that" is the ideal script for it.

```json
{ "t": 0, "end": 1.3, "kind": "footage", "frame": "card", "src": "cut.mp4", "type": [{ "at": [0.5, 0.68], "lines": [
    { "role": "small", "words": [["and when", 0.1], ["it", 0.4]] }, { "role": "hero", "words": [["MATTERS", 0.6]] }] }] },
{ "t": 1.3, "end": 2.1, "kind": "footage", "src": "cut.mp4", "enter": "pull", "origin": [0.5, 0.32], "type": [{ "at": [0.5, 0.62], "lines": [
    { "role": "small", "reveal": "wipe", "words": [["everything you know", 1.4]] }] }] },
{ "t": 2.1, "end": 3.0, "kind": "room", "invert": [[2.5, 2.83]], "type": [{ "at": [0.5, 0.5], "lines": [
    { "role": "small", "words": [["suddenly", 2.15]] }, { "role": "hero", "land": 1.1, "words": [["flips.", 2.5]] }] }] },
{ "t": 3.0, "end": 3.8, "kind": "footage", "frame": "phone", "src": "cut.mp4", "type": [{ "at": [0.5, 0.55], "lines": [
    { "role": "hero", "words": [["See?", 3.05]] }] }] }
```

## Change the colours

```json
"palette": { "accent": "#0b5d4b", "hero": ["#7ef0c8", "#0fae76"], "glow": "#0fae76" }
```

Keep one accent. Light hero gradients for dark footage, and the reverse for light rooms. For `burgundy`, any deep colour works as the accent: navy, forest, plum. Bright accents make the solid room tiring.

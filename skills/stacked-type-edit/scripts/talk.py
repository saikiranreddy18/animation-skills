"""From a raw talking clip to a locked cut, word times and a first draft of the edit.

  talk.py cut raw.mp4 work/                 find the words, take out dead air, write work/cut.mp4 and work/words.json
  talk.py cut raw.mp4 work/ --hint "names, terms"                  help it spell names and product words
  talk.py cut raw.mp4 work/ --drop 12.4-15.1,33-34.2              also remove bad takes (times in the raw clip)
  talk.py words cut.mp4 work/words.json     word times only, nothing is cut
  talk.py fix work/words.json script.txt    use the spelling of a written script, keep the measured times
  talk.py srt subs.srt work/words.json      no speech model: spread each subtitle line over its words
  talk.py draft work/words.json work/reel.json --look neon --src cut.mp4    first pass of the spec
"""
import argparse, difflib, json, re, subprocess, sys
from pathlib import Path


def run(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode:
        sys.exit('ERROR: ' + r.stderr.strip()[-500:])
    return r.stdout


def length(path):
    return float(run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path]))


def listen(path, lang, model, hint):
    """Word times from faster-whisper. ffmpeg decodes, because whisper's own reader fails on some phone files."""
    try:
        import numpy as np
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit('ERROR: pip install faster-whisper   (or use "talk.py srt" with a subtitle file)')
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
    if len(raw) < 16000:
        sys.exit(f'ERROR: {path} has no usable sound')
    net = WhisperModel(model, device='auto', compute_type='int8')
    segs, info = net.transcribe(np.frombuffer(raw, np.float32), language=lang, word_timestamps=True, vad_filter=True,
                                condition_on_previous_text=False, initial_prompt=hint)
    words = [{'w': w.word.strip(), 's': round(float(w.start), 3), 'e': round(float(w.end), 3), 'p': round(float(w.probability), 2)}
             for s in segs for w in s.words if w.word.strip()]
    if not words:
        sys.exit('ERROR: no words heard')
    print(f'language {info.language}, {len(words)} words')
    return words


def tell(words):
    line = []
    for a, b in zip(words, words[1:] + [None]):
        line.append(a)
        if b is None or a.get('pause', b['s'] - a['e']) > .35 or a['w'][-1] in '.?!':
            raw = f"  raw {line[0]['raw']:.2f}-{a['raw'] + a['e'] - a['s']:.2f}" if 'raw' in a else ''   # ready to paste into --drop
            print(f"  {line[0]['s']:6.2f}{raw}  {' '.join(w['w'] for w in line)}")
            line = []
    low = [w['w'] for w in words if w.get('p', 1) < .5]
    if low:
        print('CHECK these, the model was unsure: ' + ', '.join(low[:25]))


def cut(a):
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    words, dur = listen(a.src, a.lang, a.model, a.hint), length(a.src)
    drops = [tuple(map(float, d.split('-'))) for d in a.drop.split(',')] if a.drop else []
    keep = [w for w in words if not any(x <= (w['s'] + w['e']) / 2 <= y for x, y in drops)]
    spans = []
    for w in keep:                                         # join words into runs, leave a breath around each run
        s, e = max(0, w['s'] - .07), min(dur, w['e'] + .11)
        for x, y in drops:
            s, e = (max(s, y) if s < y < e else s), (min(e, x) if s < x < e else e)
        if spans and s - spans[-1][1] < a.gap and not any(spans[-1][1] <= x and y <= s for x, y in drops):
            spans[-1][1] = max(spans[-1][1], e)
        else:
            spans.append([s, e])
    fps = 30
    spans = [[round(s * fps) / fps, round(e * fps) / fps] for s, e in spans]   # whole frames keep sound and picture together
    n, new, at = len(spans), [], 0
    graph = [f'[0:v]fps={fps},split={n}' + ''.join(f'[b{i}]' for i in range(n))]
    for i, (s, e) in enumerate(spans):
        d = e - s
        graph += [f'[b{i}]trim={s:.4f}:{e:.4f},setpts=PTS-STARTPTS[v{i}]',
                  f'[0:a]atrim={s:.4f}:{e:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={max(0, d - .012):.4f}:d=0.012[a{i}]']
        for w in keep:
            if s - 1e-3 <= (w['s'] + w['e']) / 2 <= e + 1e-3:
                new.append({**w, 's': round(max(0, w['s'] - s) + at, 3), 'e': round(min(w['e'], e) - s + at, 3), 'raw': w['s']})
        at += d
    for x, y in zip(new, new[1:]):                         # the pause that was cut still marks the end of a phrase
        x['pause'] = round(y['raw'] - x['raw'] - (x['e'] - x['s']), 2)
    graph += [''.join(f'[v{i}][a{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=1[v][x]', '[x]loudnorm=I=-15:TP=-1.5:LRA=11[o]']
    tags = json.loads(run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=color_space,color_transfer,color_primaries', '-of', 'json', a.src]))['streams'][0]
    keep_tags = [x for k, o in (('color_space', '-colorspace'), ('color_transfer', '-color_trc'), ('color_primaries', '-color_primaries')) if tags.get(k, 'unknown') != 'unknown' for x in (o, tags[k])]
    run(['ffmpeg', '-v', 'error', '-y', '-i', a.src, '-filter_complex', ';'.join(graph), '-map', '[v]', '-map', '[o]', '-c:v', 'libx264', '-crf', '14',
         '-preset', 'fast', *keep_tags, '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', out / 'cut.mp4'])
    (out / 'words.json').write_text(json.dumps(new, ensure_ascii=False, indent=0), encoding='utf8')
    print(f'{dur:.2f}s down to {at:.2f}s in {n} pieces. Joins at: ' + ', '.join(f'{sum(e - s for s, e in spans[:i]):.2f}' for i in range(1, n)))
    tell(new)


def fix(a):
    """Line the script up with what was heard, letter by letter, so different spacing and spelling do not matter."""
    heard = json.loads(Path(a.src).read_text(encoding='utf8'))
    text = re.sub(r'\[[^\]]*\]|\([^)]*\)', ' ', Path(a.script).read_text(encoding='utf-8-sig'))      # skip [stage notes]
    want = [w for w in text.split() if re.search(r'\w', w)]
    clean = lambda s: re.sub(r'[\W_]', '', s.lower())
    ha, ta, wb, ib = '', [], '', []
    for w in heard:
        c = clean(w['w'])
        ha += c
        ta += [w['s'] + (w['e'] - w['s']) * k / max(1, len(c)) for k in range(len(c))]
    for i, w in enumerate(want):
        wb += clean(w)
        ib += [i] * len(clean(w))
    blocks = difflib.SequenceMatcher(None, ha, wb, autojunk=False).get_matching_blocks()
    known = {b.b + k: ta[b.a + k] for b in blocks for k in range(b.size)}
    share = len(known) / max(1, len(wb))
    if share < .7:
        sys.exit(f'ERROR: only {share:.0%} of the letters match. This script is not what was said')
    keys = sorted(known)
    at = lambda j: known[j] if j in known else (known[keys[0]] if j < keys[0] else known[keys[-1]] if j > keys[-1] else None)
    times = [at(j) for j in range(len(wb))]
    for l, r in zip(keys, keys[1:]):                       # letters without a match sit evenly between their neighbours
        for j in range(l + 1, r):
            times[j] = known[l] + (known[r] - known[l]) * (j - l) / (r - l)
    out = []
    for i, w in enumerate(want):
        js = [j for j, k in enumerate(ib) if k == i]
        if js:
            end = times[js[-1] + 1] if js[-1] + 1 < len(times) else heard[-1]['e']
            near = min(heard, key=lambda h: abs(h['e'] - end))
            stop = near['e'] if near.get('pause', 0) > .3 and abs(near['e'] - end) < .4 else end
            out.append({'w': w, 's': round(times[js[0]], 3), 'e': round(max(stop, times[js[0]] + .05), 3), **({'pause': near['pause']} if stop == near['e'] and stop != end else {})})
    Path(a.src).write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding='utf8')
    print(f'{len(heard)} heard words replaced by {len(out)} script words, {share:.0%} of the letters matched.' + ('' if share > .88 else ' That is low: check that every line was really said.'))
    tell(out)


def srt(a):
    words, sec = [], lambda t: sum(float(x) * k for x, k in zip(t.replace(',', '.').split(':'), (3600, 60, 1)))
    for m in re.finditer(r'(\d+:\d+:\d+[,.]\d+)\s*-->\s*(\d+:\d+:\d+[,.]\d+)[^\n]*\n(.+?)(?:\n\s*\n|\Z)', Path(a.src).read_text(encoding='utf-8-sig').replace('\r', ''), re.S):
        s, e, ws = sec(m[1]), sec(m[2]), re.sub(r'<[^>]+>', '', m[3]).split()
        tot, at = sum(len(w) + 1.5 for w in ws), s
        for w in ws:
            d = (e - s) * (len(w) + 1.5) / tot
            words.append({'w': w, 's': round(at, 3), 'e': round(at + d, 3)})
            at += d
    Path(a.out).write_text(json.dumps(words, ensure_ascii=False, indent=0), encoding='utf8')
    print(f'{len(words)} words. Times inside each line are estimates.')


DULL = set('''a an the and or but so of to in on at for with from by is are was were be been am i you he she it we they me my your our their this that these those
as if then than do does did have has had will would can could should just very really not no yes what which who how when where why there here all any some its it's i'm
you're we're they're that's don't gonna wanna let's about into over up out'''.split())


def phrases(words):
    """Split speech into beats of 2 to 6 words. A beat should end on a word that means something, never on "to" or "the"."""
    dull = lambda w: w['w'].lower().strip('.,?!;:') in DULL
    runs, cur = [], []
    for w, n in zip(words, words[1:] + [None]):
        cur.append(w)
        if n is None or w['w'][-1] in '.?!' or w.get('pause', n['s'] - w['e']) > .3:
            runs.append(cur)
            cur = []
    beats = []
    for r in runs:
        best = [(0, 0)] + [(1e9, 0)] * len(r)              # cheapest way to break the first j words
        for j in range(1, len(r) + 1):
            for i in range(max(0, j - 6), j):
                c = r[i:j]
                cost = (len(c) - 3.8) ** 2 * .6 + max(0, sum(len(x['w']) + 1 for x in c) - 24) * .5
                cost += (4 if j < len(r) and dull(c[-1]) else 0) - (2 if c[-1]['w'][-1] in ',;:' else 0) + (3 if all(map(dull, c)) else 0)
                if best[i][0] + cost < best[j][0]:
                    best[j] = (best[i][0] + cost, i)
        j, got = len(r), []
        while j:
            got.append(r[best[j][1]:j])
            j = best[j][1]
        beats += got[::-1]
    return beats


def draft(a):
    words = json.loads(Path(a.src).read_text(encoding='utf8'))
    clip = Path(a.out).resolve().parent / a.clip
    if clip.is_file():
        end = float(run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=duration', '-of', 'csv=p=0', clip]).strip().strip(','))
    else:
        end = words[-1]['e'] + .5
    end, beats = int(end * 30) / 30, phrases(words)
    looks = json.loads((Path(__file__).resolve().parent / 'looks.json').read_text(encoding='utf8'))
    if a.look not in looks:
        sys.exit(f"ERROR: --look must be one of: {', '.join(looks)}")
    roles, shots = looks[a.look]['roles'], []
    weight = lambda x, j: ((len(re.sub(r'\W', '', x['w'])) * (.15 if x['w'].lower().strip('.,?!') in DULL else 1) + (6 if re.search(r'\d', x['w']) else 0)), j)
    for i, b in enumerate(beats):
        t0 = 0 if i == 0 else round((b[0]['s'] - .07) * 30) / 30
        t1 = end if i == len(beats) - 1 else round((beats[i + 1][0]['s'] - .07) * 30) / 30
        k = max(range(len(b)), key=lambda j: weight(b[j], j))
        word = lambda x: [x['w'].rstrip('.,;'), round(max(t0, x['s']), 2)]
        both = k > 0 and k < len(b) - 1                    # small line to the left, tail to the right: the block reads as a diagonal
        lines = [{'role': 'small', **({'dx': -.09} if both else {}), 'words': [word(x) for x in b[:k]]}] if k else []
        lines.append({'role': 'hero' if 'hero' in roles else list(roles)[1], 'words': [word(b[k])]})
        if b[k + 1:]:
            lines.append({'role': 'tail' if 'tail' in roles else 'small', **({'dx': .09} if both else {}), 'words': [word(x) for x in b[k + 1:]]})
        shots.append({'t': round(t0, 4), 'end': round(t1, 4), 'kind': 'footage', 'src': a.clip, 'type': [{'at': [.5, .62], 'lines': lines}]})
    spec = {'look': a.look, 'size': [1080, 1920], 'fps': 30, 'audio': a.clip, 'shots': shots}
    txt = json.dumps(spec, ensure_ascii=False, indent=1)
    txt = re.sub(r'\[\s+("(?:[^"\\]|\\.)*"|[\d.]+),\s+([\d.]+)\s+\]', r'[\1, \2]', txt)       # keep each word on one line
    Path(a.out).write_text(txt, encoding='utf8')
    print(f'{len(beats)} beats. Only a starting point: choose the real key words, then add rooms, reframes and rests.')
    for b, s in zip(beats, shots):
        big = next(l for l in s['type'][0]['lines'] if l['role'] not in ('small', 'tail'))
        print(f"  {s['t']:6.2f} to {s['end']:6.2f}  {' '.join(w['w'] for w in b)}   [{big['words'][0][0]}]")


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sub = p.add_subparsers(dest='do', required=True)
for name in ('cut', 'words'):
    q = sub.add_parser(name)
    q.add_argument('src')
    q.add_argument('out')
    q.add_argument('--lang')
    q.add_argument('--model', default='small')
    q.add_argument('--hint', help='names and terms the speaker uses, to help spelling')
    if name == 'cut':
        q.add_argument('--gap', type=float, default=.22, help='longest pause to leave in, seconds')
        q.add_argument('--drop')
q = sub.add_parser('srt')
q.add_argument('src')
q.add_argument('out')
q = sub.add_parser('fix')
q.add_argument('src')
q.add_argument('script')
q = sub.add_parser('draft')
q.add_argument('src')
q.add_argument('out')
q.add_argument('--look', required=True)
q.add_argument('--src', dest='clip', default='cut.mp4')
a = p.parse_args()
if a.do == 'words':
    ws = listen(a.src, a.lang, a.model, a.hint)
    Path(a.out).write_text(json.dumps(ws, ensure_ascii=False, indent=0), encoding='utf8')
    tell(ws)
else:
    {'cut': cut, 'fix': fix, 'srt': srt, 'draft': draft}[a.do](a)

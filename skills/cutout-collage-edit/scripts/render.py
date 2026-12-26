"""Render a reel spec to video, or to a sheet of stills.

  render.py reel.json out.mp4                         full render
  render.py reel.json sheet.png --stills 0.4,1.2,2.0  look at exact moments first
  render.py reel.json sheet.png --sheet 20            20 evenly spaced frames
  render.py reel.json --check                         layout and timing warnings only
"""
import argparse, contextlib, hashlib, io, json, os, shutil, subprocess, sys
from pathlib import Path
import cv2, numpy as np

HERE = Path(__file__).resolve().parent
FONTS, MODEL = HERE.parent / 'assets/fonts', HERE.parent / 'assets/models/selfie_segmenter.tflite'
os.environ.update(GLOG_minloglevel='3', TF_CPP_MIN_LOG_LEVEL='3')
STILL = {'.png', '.jpg', '.jpeg', '.webp', '.svg'}


def fail(msg):
    sys.exit('ERROR: ' + msg)


def probe(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                        'stream=width,height,color_space,color_transfer', '-of', 'json', str(path)], capture_output=True, text=True)
    s = (json.loads(r.stdout or '{}').get('streams') or [None])[0]
    return s or fail(f'no video in {path}')


def frames(path, w, h, fps, base):
    """Turn a clip into frames once and reuse them. Handles phone HDR and the BT.709 to JPEG colour change."""
    key = hashlib.md5(f'{path}{path.stat().st_mtime}{w}x{h}@{fps}'.encode()).hexdigest()[:10]
    out = base / '.frames' / key
    if not (out / 'done').exists():
        shutil.rmtree(out, ignore_errors=True)
        out.mkdir(parents=True)
        i = probe(path)
        hdr = i.get('color_transfer') in ('arib-std-b67', 'smpte2084')
        tone = ('zscale=t=linear:npl=203,format=gbrpf32le,tonemap=mobius:desat=0,zscale=p=bt709:t=bt709:m=bt709:r=tv,format=yuv420p,' if hdr else '')
        mat = 'bt709' if hdr or i.get('color_space') == 'bt709' or (i.get('color_space') in (None, 'unknown') and i['height'] >= 720) else 'bt601'
        vf = (f'fps={fps},{tone}scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos:'
              f'in_color_matrix={mat}:out_color_matrix=bt601:out_range=pc,format=yuvj444p')
        q = '4' if i['width'] * h > i['height'] * w * 1.6 else '2'     # wide sources are cropped later, keep the cache small
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-vf', vf, '-q:v', q, str(out / '%06d.jpg')], capture_output=True, text=True)
        if r.returncode:
            fail(f'could not read {path.name}: {r.stderr.strip()[-300:]}')
        (out / 'done').touch()
    return out, len(list(out.glob('*.jpg')))


def smooth_mask(guide, m, r=12, eps=1e-3):
    """Guided filter: pulls a soft mask onto the real edges of the picture."""
    box = lambda x: cv2.boxFilter(x, -1, (r, r))
    g = cv2.cvtColor(guide, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    mg, mm = box(g), box(m)
    a = (box(g * m) - mg * mm) / (box(g * g) - mg * mg + eps)
    return box(a) * g + box(mm - a * mg)


def subject(seq, count, first, last, who=None):
    """Cut the speaker out for the frames that need a panel or type behind them. Falls back to a general model for objects.
    `who` is "object" for a thing, or a box [left, top, right, bottom] around someone who is small in a wide shot."""
    import mediapipe as mp
    from mediapipe.tasks.python import BaseOptions, vision
    thing, zone = who == 'object', who if isinstance(who, list) else None
    out = seq.parent / (seq.name + ('-cut-object' if thing else '-cut-' + '-'.join(f'{v * 100:.0f}' for v in zone) if zone else '-cut'))
    out.mkdir(exist_ok=True)
    todo = [k for k in range(max(0, first), min(count, last + 2)) if not (out / f'{k + 1:06d}.webp').exists()]
    if not todo:
        return out
    o = vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=str(MODEL)), output_confidence_masks=True)
    net, prev, low = vision.ImageSegmenter.create_from_options(o), None, 0

    def person(small):
        rgb = np.ascontiguousarray(small[:, :, ::-1])
        m = np.squeeze(net.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)).confidence_masks[0].numpy_view())
        return cv2.resize(m.astype(np.float32), (small.shape[1], small.shape[0]))

    def closer(small):
        """Look only inside the box, so the person model sees someone near instead of a dot in a room."""
        h, w = small.shape[:2]
        x0, y0, x1, y1 = (int(v * n) for v, n in zip(zone, (w, h, w, h)))
        m = np.zeros((h, w), np.float32)
        m[y0:y1, x0:x1] = person(small[y0:y1, x0:x1])
        return m

    half = lambda k: cv2.resize(cv2.imread(str(seq / f'{k + 1:06d}.jpg')), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
    find = closer if zone else person
    if thing or not zone and (person(half(todo[len(todo) // 2])) > .5).mean() < .03:
        try:
            from rembg import new_session, remove
            ses = new_session('isnet-general-use')
            find = lambda small: np.asarray(remove(small[:, :, ::-1].copy(), session=ses, only_mask=True)).astype(np.float32) / 255
            print('cutting out the main object frame by frame, about a second each')
        except Exception as e:
            print(f'WARNING no person found and no object model available ({e})')
    for k in todo:
        f = cv2.imread(str(seq / f'{k + 1:06d}.jpg'))
        small = cv2.resize(f, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
        m = find(small)
        if find in (person, closer):
            m = np.clip((smooth_mask(small, m) - .35) / .4, 0, 1)
        if prev is not None:                               # steady the edge, but let real movement through
            keep = np.clip(1 - np.abs(m - prev) * 2.5, 0, 1) * .45
            m = m * (1 - keep) + prev * keep
        prev = m
        low += (m > .5).mean() < (.002 if zone else .02)
        a = (cv2.resize(m, (f.shape[1], f.shape[0])) * 255).astype(np.uint8)
        cv2.imwrite(str(out / f'{k + 1:06d}.webp'), np.dstack([f, a]), [cv2.IMWRITE_WEBP_QUALITY, 92])
    net.close()
    if low:
        print(f'WARNING nobody was found in {low} of {len(todo)} frames, so the panel or type covers them there')
    return out


def load(path):
    try:
        s = json.loads(path.read_text(encoding='utf8'))
    except json.JSONDecodeError as e:
        fail(f'{path.name} is not valid JSON: {e}')
    base, looks = path.resolve().parent, json.loads((HERE / 'looks.json').read_text(encoding='utf8'))
    if s.get('look') not in looks:
        fail(f"look must be one of: {', '.join(looks)}")
    s.setdefault('size', [1080, 1920])
    s.setdefault('fps', 30)
    (w, h), fps, roles, end = s['size'], s['fps'], looks[s['look']]['roles'], 0
    if not s.get('shots'):
        fail('the spec has no shots')

    def find(x):
        q = Path(x) if Path(x).is_absolute() else base / x
        return q if q.is_file() else fail(f'file not found: {x}')

    def check_type(items, t0, t1, where):
        for k in items or []:
            for ln in k['lines']:
                used = [ln.get('role', 'small')] + [a if isinstance(a, str) else a.get('role') for *_, a in (x for x in ln['words'] if len(x) > 2)]
                for r in used:
                    if r and r not in roles:
                        fail(f"{where}: role '{r}' is not in {s['look']} (has: {', '.join(roles)})")
                for x in ln['words']:
                    if not t0 - .3 <= x[1] < t1:
                        fail(f'{where}: word "{x[0]}" at {x[1]}s is outside {t0} to {t1}s')

    def check_layers(items):
        for l in items or []:
            if not l.get('src'):
                continue
            q = find(l['src'])
            if q.suffix.lower() in STILL:
                l['src'] = q.as_uri()
            else:
                lw = max(64, round(l.get('w', .3) * w * 1.2 / 2) * 2)
                seq, n = frames(q, lw, max(64, round((l['h'] * h * 1.2 if l.get('h') else lw * 2) / 2) * 2), fps, base)
                l.update(seq=seq.as_uri(), count=n, src=(seq / '000001.jpg').as_uri())

    for i, d in enumerate(s['shots']):
        if abs(d['t'] - end) > 1e-3:
            fail(f"shot {i} starts at {d['t']}s but the one before it ends at {end}s")
        if d['end'] <= d['t']:
            fail(f'shot {i} has no length')
        end = d['end']
        check_type(d.get('type'), d['t'], end, f'shot {i}')
        check_layers(d.get('layers'))
        if d.get('kind') != 'footage':
            continue
        nxt = s['shots'][i + 1].get('enter', '') if i + 1 < len(s['shots']) else ''
        if d.get('frame', 'full') == 'full' and any(x.startswith(('whip', 'swing')) for x in (d.get('enter', 'cut'), nxt)):
            print(f'WARNING shot {i}: a whip or swing on full-frame footage shows the edge of the picture. Use pull, settle or focus')
        q = find(d['src'])
        if q.suffix.lower() in STILL:
            d['still'] = q.as_uri()
            continue
        seq, n = frames(q, w, h, fps, base)
        d['seq'], d['count'] = seq.as_uri(), n
        a = d.get('in', d['t'])
        if (a + end - d['t']) * fps > n + 2:
            print(f'WARNING shot {i}: the clip is only {n / fps:.2f}s long, so its last frame will freeze')
        if d.get('shade') or any(k.get('behind') for k in d.get('type', [])):
            d['cut'] = subject(seq, n, int(a * fps), int((a + end - d['t']) * fps), d.get('subject')).as_uri()
    tr = s.get('track') or {}
    check_type(tr.get('type'), 0, end, 'track')
    check_layers(tr.get('layers'))
    if s.get('audio'):
        s['audio'] = str(find(s['audio']))
    return s, looks, end


def font_css():
    css = ''
    for f in sorted(FONTS.glob('*.woff2')):
        a = f.stem.replace('latin-ext', 'latinext').split('-')       # family-words, script, weight, style
        name = ' '.join(x if x.isdigit() else x.title() for x in a[:-3])
        span = {'latin': 'U+0000-00FF,U+0131,U+0152-0153,U+02C6-02DC,U+2000-206F,U+20AC,U+2122',
                'latinext': 'U+0100-0130,U+0132-0151,U+0154-017F,U+20A0-20AB,U+20AD-20CF'}[a[-3]]
        css += f"@font-face{{font-family:'{name}';font-weight:{a[-2]};font-style:{a[-1]};src:url('{f.as_uri()}');unicode-range:{span}}}"
    return css


class Stage:
    def __init__(self, spec_path, s, looks, dur):
        from playwright.sync_api import sync_playwright
        self.s, self.dur, (w, h) = s, dur, s['size']
        page = spec_path.resolve().parent / f'.stage-{os.getpid()}.html'
        page.write_text((HERE / 'stage.html').read_text(encoding='utf8').replace('<style>', '<style>' + font_css(), 1), encoding='utf8')
        self.pw = sync_playwright().start()
        opt = dict(args=['--allow-file-access-from-files', '--force-color-profile=srgb', '--hide-scrollbars'])
        try:
            self.b = self.pw.chromium.launch(**opt)
        except Exception:
            exe = next(filter(None, map(shutil.which, ('google-chrome', 'chromium', 'chromium-browser', 'chrome'))), None)
            self.b = self.pw.chromium.launch(executable_path=exe, **opt) if exe else fail('no browser found. Run: python -m playwright install chromium')
        self.p = self.b.new_page(viewport=dict(width=w, height=h))
        self.p.goto(page.as_uri())
        try:
            self.notes = self.p.evaluate('([s, l]) => boot(s, l)', [s, looks])
        except Exception as e:
            fail('the stage could not be built: ' + str(e).split('\n')[0])
        finally:
            page.unlink(missing_ok=True)

    def shot(self, t):
        m = self.p.evaluate('t => seek(t)', t)
        return cv2.imdecode(np.frombuffer(self.p.screenshot(type='jpeg', quality=97), np.uint8), 1), m

    def frame(self, t):
        """One frame. Fast moves get a true 180 degree shutter: several moments averaged, gaps smoothed along the travel."""
        im, m = self.shot(t)
        if m['step'] < 5:                                  # pixels moved while the shutter is open
            return im
        n = int(np.clip(m['step'] / 6, 6, 20))
        acc = im.astype(np.float32)
        for k in range(1, n):
            cv2.accumulate(self.shot(min(t + k / n * .5 / self.s['fps'], self.dur - 1e-4))[0], acc)
        im = cv2.convertScaleAbs(acc, alpha=1 / n)
        gx, gy = (abs(v) / n for v in m['vel'])
        return cv2.blur(im, (int(gx) + 1, int(gy) + 1)) if max(gx, gy) > 1.5 else im

    def close(self):
        self.b.close()
        self.pw.stop()


def sheet(st, times, out):
    h, w = st.s['size'][1], st.s['size'][0]
    tw = 360 if h > w else 560
    ims = []
    for t in times:
        im = cv2.resize(st.frame(min(max(t, 0), st.dur - 1e-3)), (tw, round(tw * h / w)), interpolation=cv2.INTER_AREA)
        for c, k in (((0, 0, 0), 5), ((0, 255, 255), 2)):
            cv2.putText(im, f'{t:.2f}', (8, 28), 0, .75, c, k, cv2.LINE_AA)
        ims.append(im)
    n = min(5, len(ims))
    while len(ims) % n:
        ims.append(np.zeros_like(ims[0]))
    cv2.imwrite(str(out), np.vstack([np.hstack(ims[i:i + n]) for i in range(0, len(ims), n)]))


def encoder(s, out, dur, audio=True, fast=False):
    w, h = s['size']
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(s['fps']), '-i', '-']
    if audio and s.get('audio'):
        cmd += ['-i', s['audio'], '-map', '0:v', '-map', '1:a:0?', '-c:a', 'aac', '-b:a', '192k']
    cmd += ['-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264']
    cmd += ['-qp', '6', '-preset', 'ultrafast'] if fast else ['-crf', '17', '-preset', 'medium', '-movflags', '+faststart']
    cmd += ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-t', f'{dur:.3f}', str(out)]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE)


def film(st, enc, a, b, label=''):
    for i in range(a, b):
        enc.stdin.write(cv2.cvtColor(st.frame(i / st.s['fps']), cv2.COLOR_BGR2RGB).tobytes())
        if (i - a) % 90 == 0:
            print(f'{label}{i - a}/{b - a} frames', flush=True)
    enc.stdin.close()
    if enc.wait():
        fail('ffmpeg could not write the video')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('spec', type=Path)
    ap.add_argument('out', nargs='?', type=Path)
    ap.add_argument('--stills')
    ap.add_argument('--sheet', type=int)
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--jobs', type=int, default=min(4, os.cpu_count() or 1), help='parallel browsers')
    ap.add_argument('--part', help=argparse.SUPPRESS)
    a = ap.parse_args()
    with contextlib.redirect_stdout(io.StringIO()) if a.part else contextlib.nullcontext():
        s, looks, dur = load(a.spec)
    n = round(dur * s['fps'])
    if a.part:                                             # worker: one slice, near lossless
        i, k = map(int, a.part.split('/'))
        st = Stage(a.spec, s, looks, dur)
        lo, hi = n * i // k, n * (i + 1) // k
        film(st, encoder(s, a.out, (hi - lo) / s['fps'], audio=False, fast=True), lo, hi, f'part {i + 1}: ')
        return st.close()
    if not a.check and not a.out:
        fail('give an output file')
    st = Stage(a.spec, s, looks, dur)
    for x in st.notes:
        print('WARNING', x)
    if a.check:
        print(f'{len(s["shots"])} shots, {dur:.2f}s, {len(st.notes)} warnings')
        return st.close()
    if a.stills or a.sheet:
        sheet(st, [float(x) for x in a.stills.split(',')] if a.stills else [(i + .5) * dur / a.sheet for i in range(a.sheet)], a.out)
        print('Wrote', a.out)
        return st.close()
    if a.jobs < 2 or n < 120:
        film(st, encoder(s, a.out, dur), 0, n)
        st.close()
    else:
        st.close()
        tmp = a.spec.resolve().parent / f'.parts-{os.getpid()}'
        tmp.mkdir()
        ps = [subprocess.Popen([sys.executable, __file__, str(a.spec), str(tmp / f'{i}.mp4'), '--part', f'{i}/{a.jobs}']) for i in range(a.jobs)]
        if any([p.wait() for p in ps]):
            fail('a render worker stopped')
        (tmp / 'list.txt').write_text(''.join(f"file '{i}.mp4'\n" for i in range(a.jobs)))
        cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(tmp / 'list.txt')]
        cmd += ['-i', s['audio'], '-map', '0:v', '-map', '1:a:0?', '-c:a', 'aac', '-b:a', '192k'] if s.get('audio') else []
        subprocess.run(cmd + ['-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709',
                              '-color_trc', 'bt709', '-t', f'{dur:.3f}', '-movflags', '+faststart', str(a.out)], check=True)
        shutil.rmtree(tmp)
    print(f'Wrote {a.out} ({dur:.2f}s)')


if __name__ == '__main__':
    main()

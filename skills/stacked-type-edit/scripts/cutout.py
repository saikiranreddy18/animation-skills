"""Cut a subject out of a photo.

  cutout.py photo.jpg cut.png                      best model available
  cutout.py photo.jpg cut.png --mono               black and white
  cutout.py photo.jpg cut.png --mono --keep 215    black and white except one hue (0 red, 120 green, 215 blue)
  cutout.py photo.jpg cut.png --engine grab --box .1,.1,.9,.95   when the model picks the wrong thing
"""
import argparse, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageCms, ImageOps

MODEL = Path(__file__).resolve().parents[1] / 'assets/models/selfie_segmenter.tflite'


def read(path):
    """Upright and in sRGB. Phone photos are often sideways and in Display P3."""
    im = ImageOps.exif_transpose(Image.open(path))
    icc = im.info.get('icc_profile')
    im = im.convert('RGB')
    if icc:
        import io
        try:
            im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), ImageCms.createProfile('sRGB'))
        except ImageCms.PyCMSError:
            pass
    im.thumbnail((2600, 2600), Image.LANCZOS)
    return np.asarray(im)[:, :, ::-1].copy()


def by_rembg(im):
    from rembg import new_session, remove
    for name in ('isnet-general-use', 'u2netp'):           # sharp model first, 4 MB model if that download fails
        try:
            m = np.asarray(remove(im[:, :, ::-1].copy(), session=new_session(name), only_mask=True))
        except Exception as e:
            print(f'{name}: {e}')
            continue
        if (m > 128).mean() > .02:
            return m
    raise RuntimeError('no clear subject found')


def by_person(im):
    import mediapipe as mp
    from mediapipe.tasks.python import BaseOptions, vision
    o = vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=str(MODEL)), output_confidence_masks=True)
    with vision.ImageSegmenter.create_from_options(o) as s:
        m = np.squeeze(s.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(im[:, :, ::-1]))).confidence_masks[0].numpy_view())
    m = np.clip((cv2.resize(m.astype(np.float32), (im.shape[1], im.shape[0])) - .35) / .4, 0, 1)
    if not .03 < (m > .5).mean() < .95:
        raise RuntimeError('no person found')
    return (m * 255).astype(np.uint8)


def by_grab(im, box):
    k = min(1, 700 / max(im.shape[:2]))
    s = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    h, w = s.shape[:2]
    x0, y0, x1, y1 = box
    m = np.zeros((h, w), np.uint8)
    cv2.grabCut(s, m, (int(x0 * w), int(y0 * h), int((x1 - x0) * w), int((y1 - y0) * h)), np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_RECT)
    m = np.where((m == 1) | (m == 3), 255, 0).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n > 1:
        m = np.where(lab == 1 + st[1:, 4].argmax(), 255, 0).astype(np.uint8)
    return cv2.GaussianBlur(cv2.resize(m, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_CUBIC), (0, 0), 1.2)


def clean_edges(im, m):
    """Replace background colour bleeding into soft edges with the nearest solid subject colour."""
    solid = (cv2.erode(m, np.ones((3, 3), np.uint8)) > 235).astype(np.float32)
    s = max(2, max(im.shape[:2]) / 260)
    den = cv2.GaussianBlur(solid, (0, 0), s)
    num = cv2.GaussianBlur(im.astype(np.float32) * solid[..., None], (0, 0), s)
    use = (solid < 1) & (den > .02)
    out = im.copy()
    out[use] = np.clip(num[use] / den[use][:, None], 0, 255).astype(np.uint8)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('src')
    ap.add_argument('out')
    ap.add_argument('--engine', default='auto', choices=['auto', 'rembg', 'person', 'grab'])
    ap.add_argument('--box', default='.03,.03,.97,.97')
    ap.add_argument('--mono', action='store_true')
    ap.add_argument('--keep', type=float, help='hue in degrees to keep in colour')
    a = ap.parse_args()
    im = read(a.src)
    box, m, used = [float(v) for v in a.box.split(',')], None, None
    for used in ([a.engine] if a.engine != 'auto' else ['rembg', 'person', 'grab']):
        try:
            m = {'rembg': lambda: by_rembg(im), 'person': lambda: by_person(im), 'grab': lambda: by_grab(im, box)}[used]()
            break
        except Exception as e:
            print(f'{used} not used: {e}')
    if m is None:
        sys.exit('ERROR: nothing could be cut out')
    m = np.asarray(m, np.uint8)
    im = clean_edges(im, m)
    if a.mono or a.keep is not None:
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        g = cv2.cvtColor(cv2.LUT(g, np.clip((np.arange(256) - 128) * 1.12 + 128, 0, 255).astype(np.uint8)), cv2.COLOR_GRAY2BGR)
        if a.keep is not None:
            hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(np.float32)
            d = np.abs((hsv[..., 0] * 2 - a.keep + 180) % 360 - 180)
            k = np.clip((44 - d) / 16, 0, 1) * np.clip((hsv[..., 1] - 45) / 45, 0, 1)
            k = cv2.GaussianBlur(k, (0, 0), 1.5)[..., None]
            g = (im * k + g * (1 - k)).astype(np.uint8)
        im = g
    ys, xs = np.where(m > 16)
    if not len(xs):
        sys.exit('ERROR: empty cut-out. Try --engine grab with a --box around the subject')
    cv2.imwrite(a.out, np.dstack([im, m])[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
    print(f'{used}: kept {(m > 128).mean():.0%} of the photo, {xs.max() - xs.min() + 1}x{ys.max() - ys.min() + 1}px, wrote {a.out}')


if __name__ == '__main__':
    main()

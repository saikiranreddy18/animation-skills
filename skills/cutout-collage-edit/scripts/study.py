"""Study a reference video before copying how it moves.

  study.py ref.mp4 notes/      writes notes/sheet.png  one frame every quarter second
                                      notes/cuts.png   10 frames in a row around each cut
                               and prints cuts, shot lengths, zoom inside each shot and the main colours
"""
import argparse, sys
from pathlib import Path
import cv2, numpy as np

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('video')
ap.add_argument('out', type=Path)
ap.add_argument('--max', type=float, default=90, help='seconds to read')
a = ap.parse_args()
cap = cv2.VideoCapture(a.video)
fps = cap.get(5) or 30
F = []
while len(F) < a.max * fps:
    ok, f = cap.read()
    if not ok:
        break
    k = 480 / max(f.shape[:2])
    F.append(cv2.resize(f, None, fx=k, fy=k, interpolation=cv2.INTER_AREA))
if len(F) < 3:
    sys.exit('ERROR: could not read ' + a.video)
G = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in F]
d = np.array([0] + [float(cv2.absdiff(x, y).mean()) for x, y in zip(G, G[1:])])

# A cut jumps far above the frames on both sides. A fast camera move is high for several frames in a row.
cuts = []
for i in range(2, len(d) - 1):
    near = np.r_[d[max(1, i - 3):i], d[i + 1:i + 4]]
    if d[i] >= 14 and d[i] == d[max(0, i - 3):i + 4].max() and d[i] > 1.5 * np.partition(near, -2)[-2] and (not cuts or i - cuts[-1] > 3):
        cuts.append(i)
edges = [0, *cuts, len(F)]
orb = cv2.ORB_create(1200)


def zoom(x, y):
    k0, d0 = orb.detectAndCompute(cv2.resize(G[x], None, fx=1.6, fy=1.6), None)
    k1, d1 = orb.detectAndCompute(cv2.resize(G[y], None, fx=1.6, fy=1.6), None)
    if d0 is None or d1 is None:
        return None
    m = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(d0, d1)
    if len(m) < 25:
        return None
    M, ok = cv2.estimateAffinePartial2D(np.float32([k0[q.queryIdx].pt for q in m]), np.float32([k1[q.trainIdx].pt for q in m]), ransacReprojThreshold=3)
    return float(np.hypot(M[0, 0], M[1, 0])) if M is not None and ok.sum() > 25 else None


print(f'{len(F) / fps:.2f}s at {fps:.0f} fps, {len(cuts)} cuts, one every {len(F) / fps / (len(cuts) + 1):.2f}s')
for n, (s, e) in enumerate(zip(edges, edges[1:]), 1):
    z = zoom(s + 1, e - 2) if e - s > 8 else None
    q = zoom(s + 1, min(e - 2, s + 16)) if e - s > 24 else None
    say = '' if z is None else ('camera still' if abs(z - 1) < .015 else f'zoom x{z:.2f} over the shot') + (f', x{q:.2f} of it in the first half second' if q and abs(q - 1) > .03 else '')
    print(f'  shot {n:2d}  f{s:<4d} {s / fps:6.2f}s to {e / fps:6.2f}s  {(e - s) / fps:5.2f}s  {say}')
px = np.float32(np.concatenate([f[::9, ::9].reshape(-1, 3) for f in F[::max(1, len(F) // 24)]]))
_, lab, cen = cv2.kmeans(px, 6, None, (3, 30, .5), 3, cv2.KMEANS_PP_CENTERS)
share = np.bincount(lab.ravel(), minlength=6) / len(lab)
print('colours: ' + ', '.join('#%02x%02x%02x %d%%' % (*[int(v) for v in cen[i][::-1]], round(share[i] * 100)) for i in share.argsort()[::-1]))


def grid(idx, cols):
    t = []
    for i in idx:
        f = F[i].copy()
        for c, w in (((0, 0, 0), 4), ((0, 255, 255), 1)):
            cv2.putText(f, f'f{i} {i / fps:.2f}', (5, 18), 0, .5, c, w, cv2.LINE_AA)
        t.append(f)
    while len(t) % cols:
        t.append(np.zeros_like(F[0]))
    return np.vstack([np.hstack(t[r:r + cols]) for r in range(0, len(t), cols)])


a.out.mkdir(parents=True, exist_ok=True)
step = max(1, round(fps / 4))
cv2.imwrite(str(a.out / 'sheet.png'), grid(range(0, min(len(F), step * 48), step), 8 if F[0].shape[0] > F[0].shape[1] else 5))
if cuts:
    cv2.imwrite(str(a.out / 'cuts.png'), np.vstack([grid([min(max(c - 3 + k, 0), len(F) - 1) for k in range(10)], 10) for c in cuts[:10]]))
print(f'wrote {a.out}/sheet.png' + (f' and {a.out}/cuts.png' if cuts else ''))

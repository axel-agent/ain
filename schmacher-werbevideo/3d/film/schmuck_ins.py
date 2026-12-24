# Setzt den Weihnachtsschmuck (schmuck/*.png aus schmuck.cjs) in die Winterabend-Bilder: python3 schmuck_ins.py -> fertig/x_*.jpg  (Gebäude unverändert, Schmuck dazu)
import os, sys, numpy as np, cv2, winter as Wi
HERE = os.path.dirname(os.path.abspath(__file__)); K = Wi.K
def png(n): a = cv2.imread(f'{HERE}/schmuck/{n}.png', -1).astype(np.float32) / 255; a[..., :3] *= a[..., 3:]; return a       # vormultipliziert
def warp(a, M, sh): 
    s = np.sqrt(abs(np.linalg.det(M[:2, :2]))); a = cv2.GaussianBlur(a, (0, 0), .42 / s) if s < .8 else a; return cv2.warpPerspective(a, M, sh[1::-1], flags=cv2.INTER_LINEAR)
def glow(x, l, sh, k=1.):
    g = np.zeros(sh, np.float32)
    for s, v in ((3, 1.3), (12, 1.9), (55, 2.6)): q = 4 if s > 10 else 1; t = cv2.resize(l, (sh[1] // q, sh[0] // q), interpolation=cv2.INTER_AREA); g += cv2.resize(cv2.GaussianBlur(t, (0, 0), s / q), sh[1::-1])[..., None] * np.array([.38, .72, 1.0], np.float32) * v
    return x + g * k
def lamps(a): return ((a[..., :3].min(2) > .985) & (a[..., 3] > .98)).astype(np.float32)
def setz(x, a, M, ton, k=1., boden=None, spiegel=0., sch=.5, ppm=370):
    """a einsetzen; boden=(x,y) Fußpunkt -> Kontaktschatten + Spiegelung"""
    H, W = x.shape[:2]; l = lamps(a); w = warp(a, M, x.shape); lw = warp(l, M, x.shape)
    if boden:
        bx, by = boden; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); e = np.exp(-(((X - bx) / (.52 * ppm)) ** 2 + ((Y - by - .02 * ppm) / (.17 * ppm)) ** 2) * 1.1); x = x * (1 - sch * e)[..., None]
        if spiegel:
            m = np.arange(H, dtype=np.float32); my = np.repeat((2 * (by + .03 * ppm) - m)[:, None], W, 1); mx = X; r = cv2.remap(w, mx, my, cv2.INTER_LINEAR); r = cv2.GaussianBlur(r, (0, 0), sigmaX=9, sigmaY=26); f = (spiegel * np.exp(-(Y - by).clip(0) / (1.5 * ppm)) * (Y > by))[..., None]; x = x * (1 - r[..., 3:] * f) + r[..., :3] * ton * f
    x = x * (1 - w[..., 3:]) + w[..., :3] * ton * (1 - lw[..., None]) + lw[..., None] * np.array([.72, .92, 1.05]); return glow(x, lw, x.shape, k)
def quad(n, d): return cv2.getPerspectiveTransform(np.float32([(112, 130), (1237, 130), (1237, 692), (112, 692)]), np.float32(d))
def girlande(x, P, ton, k=1.):
    for i in range(len(P) - 1):
        (a, t0, b0), (b, t1, b1) = P[i], P[i + 1]; M = quad(0, [(a, t0 + 6), (b, t1 + 6), (b, b1), (a, b0)]); g = png(f'girl{i % 3 + 1}'); s = warp(g, M, x.shape)[..., 3]; s = cv2.GaussianBlur(np.roll(s, (10, 6), (0, 1)), (0, 0), 7); x = x * (1 - .34 * s[..., None]); x = setz(x, g, M, ton, k)
    return x
def stell(x, n, bx, by, ppm, src, fx, fy, ton, **q): f = ppm / src; return setz(x, png(n), np.float32([[f, 0, bx - fx * f], [0, f, by - fy * f], [0, 0, 1]]), ton, boden=(bx, by), ppm=ppm, **q)
WARM = np.array([.70, .88, 1.0], np.float32); B5 = dict(src=739.2, fx=720, fy=2016)
_sn = Wi.schnee; Wi.schnee = lambda n, sh, tracks=(): _sn(n, sh)                                  # unberührter Schnee, keine Reifenspuren
_ab = Wi.abendbild
def abend(): x = _ab(); x = girlande(x, [(809, 1784, 1898), (1004, 1778, 1892), (1202, 1770, 1886), (1417, 1761, 1879)], WARM * .95, .22); return stell(x, 'baum5', 815, 2392, 210, **B5, ton=WARM * 1.0, spiegel=.10, k=.35).astype(np.float32)
Wi.abendbild = abend; N8 = np.array([.52, .46, .46], np.float32)
def kranz(x, cx, cy, ppm): f = ppm / 900; M = np.float32([[f, 0, cx - 300 * f], [0, f, cy - 300 * f], [0, 0, 1]]); s = cv2.GaussianBlur(warp(png('kranz'), M, x.shape)[..., 3], (0, 0), 6); return setz(x * (1 - .4 * s[..., None]), png('kranz'), M, N8 * 1.15, .5)
def laternen(x, bx, by, ppm):
    H, W = x.shape[:2]; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); e = np.exp(-(((X - bx) / (.9 * ppm)) ** 2 + ((Y - by - .12 * ppm) / (.36 * ppm)) ** 2)) * np.clip((Y - by + .28 * ppm) / (.1 * ppm), 0, 1); x = x + x * e[..., None] * np.array([.05, .38, .80])
    return stell(x, 'laterne', bx, by, ppm, 924, 360, 714, np.array([.62, .92, 1.12]), k=2.6, sch=.35)
def save(n, x):
    x = x.astype(np.float32)
    if n == 'tor_w1': x = kranz(x, 357, 2110, 225); x = laternen(x, 1625, 2570, 300); x = laternen(x, 520, 2545, 290)
    if n.startswith('front'): x = kranz(x, 836, 2095, 150); x = laternen(x, 962, 2385, 205)
    if n.startswith('buero'): x = kranz(x, 2072, 1235, 190); x = kranz(x, 2696, 1265, 118)
    cv2.imwrite(Wi.P('x_' + n + '.jpg'), (x.clip(0, 1) * 255).astype(np.uint8), [1, 95]); print('x_' + n, flush=True)
Wi.save = save
def innen(n):
    x = cv2.imread(Wi.P(n + '_n.jpg')).astype(np.float32) / 255
    H, W = x.shape[:2]; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); tx, ty = (455, 1800) if n == 'halle' else (415, 2060)      # Raumlicht gedimmt, warmer Schein um den Baum
    x = x ** 1.12 * (.60 + .34 * np.exp(-(((X - tx) / 900) ** 2 + ((Y - ty) / 1000) ** 2)))[..., None] * np.array([.90, .97, 1.04], np.float32)
    if n == 'halle': x = girlande(x, [(607, 1110, 1332), (925, 1050, 1281), (1318, 933, 1220), (1817, 818, 1140)], WARM * .85, 1.25); x = stell(x, 'baum5', 455, 2250, 372, **B5, ton=WARM * .90, spiegel=.42, k=1.7)
    else: x = girlande(x, [(387, 1213, 1489), (831, 1181, 1471), (1323, 1129, 1447), (1840, 1092, 1416)], WARM * .85, 1.25); x = stell(x, 'baum5', 415, 2512, 372, **B5, ton=WARM * .90, spiegel=.42, k=1.7)
    save(n + '_n', x)
def nah():
    a = png('nah'); t = cv2.imread(f'{HERE}/schmuck/nah_t.png', -1)[..., :3].mean(2).astype(np.float32) / 255; H, W = a.shape[:2]; h = cv2.imread(Wi.P('x_halle_n.jpg')).astype(np.float32) / 255; h = cv2.resize(h[700:2700, 700:1830], (W, H)); bg = cv2.GaussianBlur(h ** 2.2, (0, 0), 34) ** (1 / 2.2) * .62
    r = np.random.default_rng(12); bk = np.zeros((H, W, 3), np.float32)
    for _ in range(26): p = np.zeros((H, W), np.float32); R = int(r.integers(26, 62)); cv2.circle(p, (int(r.integers(int(W * .3), W)), int(r.integers(0, H))), R, 1., -1, cv2.LINE_AA); bk += (cv2.GaussianBlur(p, (0, 0), 2.5) * float(r.uniform(.10, .34)))[..., None] * np.array([.30, .66, 1.0], np.float32)
    x = bg + bk; al = a[..., 3]; near = np.where(al > .5, t, 0); f0 = near[int(H * .55):int(H * .65), int(W * .50):int(W * .60)].max(); print('Fokus', f0); l = lamps(a); c = a.copy(); c[..., :3] += l[..., None] * np.array([.8, 1.6, 2.2], np.float32); c[..., :3] *= np.array([.72, .90, 1.0], np.float32)
    d = cv2.GaussianBlur(np.abs(near - f0), (0, 0), 5); lv = [c] + [cv2.GaussianBlur(c, (0, 0), s) for s in (3, 7, 14)]; z = (d / .13).clip(0, 3); o = sum(v * np.clip(1 - np.abs(z - i), 0, 1)[..., None] for i, v in enumerate(lv)); x = x * (1 - o[..., 3:]) + o[..., :3]; x = glow(x, l, (H, W, 1)[:2] + (3,), .8)
    save('nah', x); q = cv2.GaussianBlur(near, (0, 0), 20); cv2.imwrite(Wi.P('nah_d.png'), (q * 255).astype(np.uint8)[::2, ::2])
if __name__ == '__main__': {'tor': Wi.tor, 'front': Wi.front, 'buero': Wi.buero, 'halle': lambda: (innen('halle'), nah()), 'mitte': lambda: innen('mitte'), 'nah': nah}[sys.argv[1]]()

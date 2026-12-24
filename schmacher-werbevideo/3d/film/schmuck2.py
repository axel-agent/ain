# Festliche Fassung (Rot/Gold): Schnee am Dach, Lichterketten, Girlande ums Tor, Schleifen, Tannen, Sternenhimmel. Nutzt schmuck_ins.py.
# python3 schmuck2.py tor|front|buero|halle|mitte|nah -> fertig/x_*.jpg + funkelnde Lichter fertig/x_*_a.jpg/_b.jpg
import sys, numpy as np, cv2, schmuck_ins as D, winter as Wi
from schmuck_ins import png, warp, WARM, N8, K
LT = {}; BAKE = [False]; _g = {}
def gruppen(l):
    n, lb = cv2.connectedComponents((l > 0).astype(np.uint8)); r = np.random.default_rng(1).random(n) < .5; r = r.astype(np.float32); a = l * r[lb]; return a, l - a
def halo(l, k=1.):
    sh = l.shape; g = np.zeros((*sh, 3), np.float32)
    for s, v in ((3, 1.2), (11, 1.9), (45, 3.0)): q = 1 if s < 5 else 4; t = cv2.resize(l, (sh[1] // q, sh[0] // q), interpolation=cv2.INTER_AREA); g += cv2.resize(cv2.GaussianBlur(t, (0, 0), s / q), sh[::-1])[..., None] * np.array([.30, .66, 1.0], np.float32) * v
    return g * k
def licht(x, a, b, k=1.):
    if BAKE[0]: return x + halo(a + b, k)
    for i, m in enumerate((a, b)): h = halo(m, k); LT[i] = LT.get(i, 0) + h
    return x
def setz(x, n, M, ton, k=1.):
    a = png(n); w = warp(a, M, x.shape); 
    if n not in _g: _g[n] = gruppen(D.lamps(a))
    la, lb = (warp(l, M, x.shape) for l in _g[n]); lw = (la + lb).clip(0, 1)[..., None]
    x = x * (1 - w[..., 3:]) + w[..., :3] * ton * (1 - lw) + lw * np.array([.70, .92, 1.05]); return licht(x, la, lb, k)
def schatten(x, n, M, d, k): s = np.roll(warp(png(n), M, x.shape)[..., 3], d, (0, 1)); return x * (1 - k * cv2.GaussianBlur(s, (0, 0), max(3, d[0] * .8)))[..., None]
def stell(x, n, bx, by, ppm, ton, k=1., spiegel=0., src=739.2, fx=720, fy=1949, sch=.5):
    H, W = x.shape[:2]; f = ppm / src; M = np.float32([[f, 0, bx - fx * f], [0, f, by - fy * f], [0, 0, 1]]); Y, X = np.mgrid[0:H, 0:W].astype(np.float32); x = x * (1 - sch * np.exp(-(((X - bx) / (.62 * ppm)) ** 2 + ((Y - by - .03 * ppm) / (.19 * ppm)) ** 2) * 1.1))[..., None]
    if spiegel: w = warp(png(n), M, x.shape); r = cv2.remap(w, X, 2 * (by + .05 * ppm) - Y, cv2.INTER_LINEAR); r = cv2.GaussianBlur(r, (0, 0), sigmaX=8, sigmaY=24); m = (spiegel * np.exp(-(Y - by).clip(0) / (1.6 * ppm)) * (Y > by))[..., None]; x = x * (1 - r[..., 3:] * m) + r[..., :3] * ton * m * 1.15
    return setz(x, n, M, ton, k)
def streifen(p0, p1, y=180): d = np.subtract(p1, p0).astype(np.float32); f = np.hypot(*d) / 1125; c, s = d / np.hypot(*d) * f; return np.float32([[c, -s, p0[0] - c * 112 + s * y], [s, c, p0[1] - s * 112 - c * y], [0, 0, 1]])
def leiste(x, p0, p1, n, ton, k, v=False):
    for i in range(n): a, b = [np.add(p0, np.subtract(p1, p0) * q) for q in (i / n, (i + 1) / n)]; M = streifen(a, b); m = 'leisteV' if v else f'leiste{i % 3 + 1}'; x = schatten(x, m, M, (8, 5), .4); x = setz(x, m, M, ton, k)
    return x
def schleife(x, cx, cy, ppm, ton): f = ppm / 1100; M = np.float32([[f, 0, cx - 260 * f], [0, f, cy - 168 * f], [0, 0, 1]]); return setz(schatten(x, 'schleife', M, (7, 4), .45), 'schleife', M, ton)
def kranz(x, cx, cy, ppm, ton=N8 * 1.5, k=.7): f = ppm / 900; M = np.float32([[f, 0, cx - 300 * f], [0, f, cy - 300 * f], [0, 0, 1]]); x = setz(schatten(x, 'kranz', M, (6, 3), .45), 'kranz', M, ton, k); return schleife(x, cx, cy - .20 * ppm, ppm * .62, ton * 1.1)
def girlande(x, P, ton, k, sch):
    for i in range(len(P) - 1): (a, t0, b0), (b, t1, b1) = P[i], P[i + 1]; M = D.quad(0, [(a, t0 + 6), (b, t1 + 6), (b, b1), (a, b0)]); x = schatten(x, f'girl{i % 3 + 1}', M, (9, 5), .4); x = setz(x, f'girl{i % 3 + 1}', M, ton, k)
    for i, (a, t, b) in enumerate(P): x = schleife(x, a, t + 14, (b - t) / .75 * sch, ton * 1.05)
    return x
def punkte(x, P, r, k=1.):
    H, W = x.shape[:2]; m = [np.zeros((H, W), np.float32) for _ in 'ab']; g = np.random.default_rng(int(P[0][0] * 7 + len(P)))
    for px, py in P: cv2.circle(m[int(g.random() < .5)], (int(px * 16), int(py * 16)), max(8, int(r * 16)), 1., -1, cv2.LINE_AA, 4)
    lw = (m[0] + m[1]).clip(0, 1)[..., None]; return licht(x * (1 - lw) + lw * np.array([.72, .93, 1.05]), *m, k)
def poly(P, step): P = np.float32(P); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; q = np.arange(0, s[-1], step); return np.c_[np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1])]
def zapfen(x, P, step, dy, r, n=5, k=.55):
    """Eiszapfen-Lichterkette: unterschiedlich lange Strähnen"""
    L = [3, 1, 4, 2, 5, 2, 3, 1, 4, 2]; return punkte(x, [(px, py + j * d) for i, (px, py) in enumerate(poly(P, step)) for d in [dy if np.isscalar(dy) else np.interp(px, *dy)] for j in range(min(n, L[i % 10]))], r, k)
def bogen(x, a, b, sag, step, r, k=.9):
    u = np.linspace(0, 1, 200); C = np.c_[a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + sag * 4 * u * (1 - u)]; m = np.zeros(x.shape[:2], np.uint8); cv2.polylines(m, [np.int32(C * 16)], False, 255, max(1, int(r * .35)), cv2.LINE_AA, 4); m = m[..., None] / 255.; x = x * (1 - m * .85) + m * .03; Q = poly(C, step); Q[:, 1] += r * 1.3; return punkte(x, Q, r, k)
def schneerand(x, P, th, tief=.35):
    """Schneehaube auf einer Kante (Dach, Fensterbank)"""
    H, W = x.shape[:2]; P = np.float32(P); xs = np.arange(int(P[0, 0]), int(P[-1, 0])); y = np.interp(xs, P[:, 0], P[:, 1]); t = th if np.isscalar(th) else np.interp(xs, *th); g = np.random.default_rng(4); n = lambda s: np.interp(xs, np.arange(xs[0], xs[-1] + 2 * s, s), g.random(len(np.arange(xs[0], xs[-1] + 2 * s, s)))); m_ = np.mean(t); u = y - t * (.55 + .5 * n(m_ * 9) + .22 * n(m_ * 3)) * np.clip(np.minimum(xs - xs[0], xs[-1] - xs) / (m_ * 1.5), 0, 1) ** .5; lo = y + t * tief * n(m_ * 2.2); m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.int32(np.r_[np.c_[xs, u], np.c_[xs, lo][::-1]] * 16)], 255, cv2.LINE_AA, 4)
    m = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.1)[..., None]; Y = np.mgrid[0:H, 0:W][0]; yy = np.full(W, 1e4); yy[xs] = u; tt = np.full(W, 9.); tt[xs] = lo - u; v = ((Y - yy[None]) / np.maximum(tt[None], 4)).clip(0, 1)[..., None]; return x * (1 - m) + (np.array([.80, .68, .60]) * (1.06 - .42 * v)) * m
# --- Himmel mit Sternen, unberührter Schnee, geschmückte Halle hinter dem Tor
_h = Wi.himmel
def himmel(sh, y1):
    s = _h(sh, y1) * np.array([.86, .74, .70]); g = np.random.default_rng(8); m = np.zeros(sh[:2], np.float32); q = sh[1] / 1848
    for _ in range(int(210 * q)): r = g.random() ** 3; cv2.circle(m, (int(g.random() * sh[1] * 16), int(g.random() ** 1.3 * y1 * .95 * 16)), int((.9 + 2.1 * r) * 16), float(.25 + .75 * r), -1, cv2.LINE_AA, 4)
    return s + (cv2.GaussianBlur(m, (0, 0), .9) + cv2.GaussianBlur(m, (0, 0), 6) * 1.2)[..., None] * np.array([1., .92, .84]) * .8
Wi.himmel = himmel
def abend():
    BAKE[0] = True; x = D._ab(); T = WARM * .95; x = bogen(x, (600, 1545), (1572, 1490), 62, 36, 4.2, .35); x = bogen(x, (640, 1660), (1500, 1612), 46, 30, 3.4, .3); x = zapfen(x, [(625, 1972), (1395, 1958)], 17, 13, 2.2, 4, .25)
    x = girlande(x, [(809, 1784, 1898), (1004, 1778, 1892), (1202, 1770, 1886), (1417, 1761, 1879)], T, .3, .8); x = stell(x, 'baum5', 1225, 2235, 112, T * .9, .25); x = stell(x, 'baum5', 825, 2385, 206, T, .4, .10); BAKE[0] = False; return x.astype(np.float32)
Wi.abendbild = abend
def laternen(x, bx, by, ppm):
    H, W = x.shape[:2]; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); e = np.exp(-(((X - bx) / (.9 * ppm)) ** 2 + ((Y - by - .12 * ppm) / (.36 * ppm)) ** 2)) * np.clip((Y - by + .28 * ppm) / (.1 * ppm), 0, 1); x = x + x * e[..., None] * np.array([.05, .38, .80]); return stell(x, 'laterne', bx, by, ppm, np.array([.62, .92, 1.12]), 2.2, 0, 924, 360, 714, .3)
def schein(x, bx, by, w, k): H, W = x.shape[:2]; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); return x + x * (np.exp(-(((X - bx) / w) ** 2 + ((Y - by) / (w * .33)) ** 2)) * k * np.clip((Y - by + w * .05) / (w * .16), 0, 1))[..., None] * np.array([.05, .42, .9])
T8 = np.array([.86, .72, .66], np.float32)
def tanne(x, bx, by, ppm, k=.9): return stell(schein(x, bx, by, ppm * 1.7, .55), 'tanne', bx, by, ppm, T8, k)
def deko_tor(x):
    R = [(0, 998), (845, 911), (1848, 795)]; x = schneerand(x, R, 34); x = zapfen(x, [(0, 1062), (845, 977), (1848, 863)], 31, 24, 4.6, 5, .5)
    x = leiste(x, (584, 1452), (1576, 1384), 3, N8 * 1.6, .7); x = leiste(x, (580, 2440), (580, 1470), 3, N8 * 1.6, .7, True); x = leiste(x, (1590, 1400), (1597, 2440), 3, N8 * 1.6, .7, True); x = schneerand(x, [(560, 1436), (1600, 1366)], 13, .1)
    for a, c in ((584, 1455), (1583, 1388), (1080, 1420)): x = schleife(x, a, c, 330, N8 * 1.9)
    x = kranz(x, 357, 2110, 235); x = tanne(x, 486, 2520, 178); x = tanne(x, 1700, 2530, 186); x = laternen(x, 706, 2588, 290); x = laternen(x, 1462, 2592, 290)
    return x
def save(n, x):
    x = x.astype(np.float32); LT.clear(); b = n.split('_')[0]
    if b == 'tor':
        und = x.copy(); x0 = deko_tor(np.zeros_like(x)); LT.clear(); x1 = deko_tor(np.ones_like(x)); LT.clear(); np.savez(Wi.P('tor_ebenen.npz'), und=und[1250:2600, 540:1640].astype(np.float16), c=x0[1250:2600, 540:1640].astype(np.float16), t=(x1 - x0)[1250:2600, 540:1640].astype(np.float16)); x = deko_tor(x)      # Ebenen für das aufgehende Tor
    if b == 'front':
        R = [(0, 1465), (450, 1384), (900, 1303), (1200, 1250), (1800, 1143)]; x = schneerand(x, R, 26); x = zapfen(x, [(a, c + 58) for a, c in R], 25, 20, 3.8, 5, .5)
        x = leiste(x, (1000, 1618), (1742, 1538), 3, N8 * 1.6, .6); x = leiste(x, (1004, 2300), (1000, 1640), 3, N8 * 1.6, .6, True); x = leiste(x, (1748, 1560), (1766, 2310), 3, N8 * 1.6, .6, True); x = schneerand(x, [(985, 1606), (1755, 1524)], 10, .1)
        for a, c in ((1000, 1620), (1745, 1542), (1370, 1580)): x = schleife(x, a, c, 230, N8 * 1.9)
        x = kranz(x, 836, 2110, 165); x = tanne(x, 668, 2350, 142); x = laternen(x, 950, 2392, 205)
    if b == 'buero':
        R = [(1372, 0), (1950, 256), (2330, 424), (2970, 706), (3570, 980)]; tw = ([1372, 3570], [34, 11]); x = schneerand(x, R, tw)
        for i in range(4): p, q = R[i], R[i + 1]; f = 1 - i * .2; x = zapfen(x, [(p[0], p[1] + 46 * f), (q[0], q[1] + 46 * (f - .2 * (i < 3)))], 27 * f, 22 * f, 4.4 * f, 5, .5)
        for a, t in (([(1042, 578), (1868, 756)], 20), ([(1354, 1366), (1846, 1356)], 20), ([(2152, 824), (2580, 916)], 14), ([(2370, 1336), (2582, 1326)], 13), ([(2722, 950), (2960, 1003)], 9), ([(2854, 1318), (2976, 1314)], 8), ([(3052, 1023), (3204, 1056)], 7)): x = schneerand(x, a, t, .25)
        x = kranz(x, 2072, 1250, 200); x = kranz(x, 2696, 1272, 122); x = tanne(x, 1185, 1700, 200); x = tanne(x, 2258, 1556, 122); x = tanne(x, 2800, 1486, 88); x = tanne(x, 3105, 1448, 64)
    D_save(n, b, x)
def D_save(n, b, x):
    wr = lambda s, v: cv2.imwrite(Wi.P(f'x_{s}.jpg'), (v.clip(0, 1) * 255).astype(np.uint8), [1, 95]); wr(n, x + .55 * (LT.get(0, 0) + LT.get(1, 0)))
    for i, s in enumerate('ab'): wr(f'{b}_{s}', LT.get(i, np.zeros_like(x)) * .75)
    print('x_' + n, flush=True)
Wi.save = save
def innen(n):
    LT.clear(); x = cv2.imread(Wi.P(n + '_n.jpg')).astype(np.float32) / 255; H, W = x.shape[:2]; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); h = n == 'halle'; tx, ty = (470, 1800) if h else (430, 2060)
    x = x ** 1.12 * (.52 + .36 * np.exp(-(((X - tx) / 950) ** 2 + ((Y - ty) / 1000) ** 2)))[..., None] * np.array([.86, .95, 1.05], np.float32); T = WARM * .92
    B = [(405, 1507), (1106, 1431), (1765, 1351)] if h else [(250, 1668), (1057, 1657), (1840, 1624)]; x = zapfen(x, B, 30, 25, 4.2, 5, .5)
    for a in ([((0, 800), (1848, 300), 190), ((0, 1120), (1848, 640), 150)] if h else [((0, 720), (1848, 560), 190), ((0, 1010), (1848, 900), 130)]): x = bogen(x, *a, 74, 8.5, .75)
    x = girlande(x, [(607, 1110, 1332), (925, 1050, 1281), (1318, 933, 1220), (1817, 818, 1140)] if h else [(387, 1213, 1489), (831, 1181, 1471), (1323, 1129, 1447), (1840, 1092, 1416)], T, .9, .85)
    yb = np.interp(np.arange(W), *(np.float32(Wi.Z.S[n]['top']).T * K)); d = Y - yb[None]; my = (2 * yb[None] - Y).astype(np.float32)                        # Lichter spiegeln sich im Boden
    for i in (0, 1): r = cv2.remap(LT[i], X, my, cv2.INTER_LINEAR) * (d > 0)[..., None]; r = cv2.GaussianBlur(r, (0, 0), sigmaX=7, sigmaY=42); LT[i] = LT[i] + r * np.clip(d / 60, 0, 1)[..., None] * .55
    x = stell(x, 'baum5', *((1335, 2004, 212) if h else (1135, 2262, 208)), T, 1., .4); x = stell(x, 'baum5', *((465, 2262, 374) if h else (440, 2520, 374)), T * 1.02, 1.5, .45); x = stell(x, 'laterne', *((905, 2300, 390) if h else (880, 2570, 390)), T, 2.2, .35, 924, 360, 714, .4); D_save(n + '_n', n, x)
def nah():
    BAKE[0] = True; D.save = lambda n, x: cv2.imwrite(Wi.P('x_nah.jpg'), (x.clip(0, 1) * 255).astype(np.uint8), [1, 95]); D.nah()
if __name__ == '__main__': {'tor': Wi.tor, 'front': Wi.front, 'buero': Wi.buero, 'halle': lambda: innen('halle'), 'mitte': lambda: innen('mitte'), 'nah': nah}[sys.argv[1]]()

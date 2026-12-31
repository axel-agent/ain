# „Fünf, vier, drei, zwei, eins“ – Silvestergruß 2026 (Schmacher Solutions, keine Werbung): Wunderkerze schreibt den Countdown vor das Tor, um Mitternacht geht es auf, Raketen steigen, das Feuerwerk schreibt 2027 in den Himmel
# python3 film11.py test 1,5 out.jpg | karte out.jpg | audio | all
import sys, os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import film1 as A, film2 as B, film3 as C, film4 as D
from film1 import W, H, FPS, HERE, ROOT
sm = C.sm; OUT = os.path.join(HERE, '..', 'out', 'film11'); os.makedirs(OUT, exist_ok=True); f32 = np.float32; rd = lambda n: D.rd(f'{HERE}/fertig/{n}.jpg')
L = 27.0; T5, MI, S2, S3, S4 = 3.3, 8.3, 10.5, 15.0, 17.0; D.T0, D.T1 = MI, MI + .95      # erste Ziffer, Mitternacht, Schnitte
# (Start, Ende, Bild, Mitte x, y, Breite im Foto  Anfang -> Ende)
SH = [(0, 3.0, 'front0', (924, 1420, 1780), (980, 1480, 1600)), (3.0, S2, 'tor', (1060, 1640, 1500), (1070, 1560, 1640)), (S2, S3, 'front1', (930, 1260, 1700), (924, 1190, 1830)), (S3, S4, 'buero', (2800, 470, 1500), (2900, 430, 1560)), (S4, L + .1, 'front1', (924, 1230, 1836), (924, 1210, 1800))]
GOLD, ORA, ROT, BLAU, GRUEN, WEISS, MAG = [f32(c) for c in ([.30, .72, 1.], [.12, .50, 1.], [.22, .20, 1.], [1., .60, .25], [.45, 1., .35], [.85, .95, 1.], [.75, .30, 1.])]
PAD = 1100; _c = {}
def nacht(x, m, seed):
    """Mitternacht: Himmel dunkel mit Sternen, Gebäude etwas dunkler, warme Lichter bleiben"""
    h, w = x.shape[:2]; warm = np.clip((x[..., 2] - x[..., 0]) * 5 - .3, 0, 1)[..., None]; y = x * (.50 + .24 * warm) * (f32([1.22, 1.02, .90]) * (1 - warm) + f32([1.12, .98, .95]) * warm); x = np.pad(y, ((PAD, 0), (0, 0), (0, 0)), 'edge'); m = np.pad(m, ((PAD, 0), (0, 0)), 'edge'); v = np.arange(h + PAD, dtype=f32)[:, None, None] / (PAD + 1300.); sky = f32([.085, .038, .022]) * (1 - v.clip(0, 1)) + f32([.235, .125, .080]) * v.clip(0, 1); sky = np.broadcast_to(sky, x.shape).copy()
    r = np.random.default_rng(seed); s = np.zeros(m.shape, f32)
    for a, b, c in r.random((int(w * .16), 3)): cv2.circle(s, (int(a * w * 16), int(b * (PAD + 1300) * 16)), int((1.2 + 2.4 * c ** 6) * 16), float(.18 + .7 * c ** 4), -1, cv2.LINE_AA, 4)
    sky += s[..., None] * f32([1., .92, .85]); return x * (1 - m[..., None]) + sky * m[..., None], m
def poly(sh, P): m = np.zeros(sh[:2], np.uint8); cv2.fillPoly(m, [np.int32(P)], 255, cv2.LINE_AA); return cv2.GaussianBlur(m.astype(f32) / 255, (0, 0), 1.2)
def dach(x, y0, y1):
    """Himmelsmaske: je Spalte erste dunkle Zeile, geglättet"""
    l = cv2.GaussianBlur(x, (0, 0), 2)[y0:y1].mean(2); g = np.abs(np.diff(l, axis=0)); k = np.argmax(g > .45 * g.max(0, keepdims=True), 0) + y0; from scipy.ndimage import median_filter; k = cv2.GaussianBlur(median_filter(k.astype(f32), 81)[None], (0, 0), 6)[0]; return cv2.GaussianBlur((np.arange(x.shape[0])[:, None] < k[None] + 1).astype(f32), (0, 0), 1.2)
def pic(n, t=0):
    if n == 'tor':
        if 'tm' not in _c:
            p = rd('tor_w1'); D._c['x', 'tor_w1'] = p; D._c['l', 'tor'] = [np.zeros((4000, 1848, 3), f32)] * 2; D.torbild(MI + .3); D._c['te'][0] = p[1250:2600, 540:1640]; D._c['te'][1] = f32(0); D._c['te'][2] = f32(1); g = D.flick(rd('front_w0')); D._c['gt'] = cv2.warpPerspective(cv2.GaussianBlur(g, (0, 0), .6), cv2.getPerspectiveTransform(f32([(1032, 1634), (1738, 1556), (1762, 2332), (1030, 2322)]), f32([(0, 0), (1000, 0), (1000, 1080), (0, 1080)])), (1000, 1080), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE); _c['tm'] = dach(p, 500, 1150)
        k = min(max(t, MI), MI + 1.) if MI < t < MI + 1. else (0 if t <= MI else 9)
        if k in (0, 9) and ('t', k) in _c: return _c['t', k]
        r = nacht(D.torbild(MI - 1 if k == 0 else MI + 2 if k == 9 else k), _c['tm'], 4)
        if k in (0, 9): _c['t', k] = r
        return r
    if n not in _c:
        if n == 'buero': x = rd('buero_w1'); m = poly(x.shape, [(1372, -5), (1950, 222), (2330, 396), (2970, 684), (3570, 966), (4000, 1160), (4000, -5)]); _c[n] = nacht(x, m, 6)
        else:
            x = D.flick(rd('front_w1' if n[-1] == '1' else 'front_w0')); m = dach(rd('front_w0'), 950, 1600)
            if n[-1] == '1':                                                              # offenes Tor: Blick in die Halle aus dem Torbild
                q = f32([(1032, 1634), (1738, 1556), (1762, 2332), (1030, 2322)]); M = cv2.getPerspectiveTransform(f32([(586, 1439), (1573, 1370), (1584, 2472), (592, 2468)]), q); w = cv2.warpPerspective(cv2.GaussianBlur(rd('tor_w1'), (0, 0), .7), M, x.shape[1::-1], flags=cv2.INTER_AREA); k = poly(x.shape, q)[..., None]; x = x * (1 - k) + w * k; Y, X = np.mgrid[0:4000, 0:1848].astype(f32); d = (Y - 2326).clip(0); g = np.exp(-((X - 1396) / (360 + d * .8)) ** 2) * np.exp(-d / 420) * np.clip(d / 12, 0, 1); x = x + (g * .55)[..., None] * f32([.22, .50, .80])
            _c[n] = nacht(x, m, 5)
    return _c[n]
def cam(i, t):
    a, b, n, P, Q = SH[i]; k = A.ease((t - a) / (b - a)); cx, cy, w = [p + (q - p) * k for p, q in zip(P, Q)]; s = w / W
    return n, s, cx + s * (2.0 * np.sin(t * 1.7) + 1.1 * np.sin(t * 2.9 + 1)) - s * W / 2, cy + s * (1.8 * np.sin(t * 1.3 + 2)) - s * H / 2
class Lay:
    """addierte Lichtpunkte in Bildschirmgröße"""
    def __init__(z, w=W, h=H): z.w, z.h, z.P = w, h, []
    def add(z, x, y, c, k): c = np.broadcast_to(c, (x.size, 3)); z.P.append(np.c_[x.ravel(), y.ravel(), c * k.ravel()[:, None]])
    def bild(z, s=1.15):
        o = np.zeros((z.h, z.w, 3), f32)
        if not z.P: return o
        p = np.concatenate(z.P); p = p[(p[:, 0] > 1) & (p[:, 0] < z.w - 2) & (p[:, 1] > 1) & (p[:, 1] < z.h - 2) & (p[:, 2:].max(1) > .002)]; X, Y = np.floor(p[:, 0]).astype(int), np.floor(p[:, 1]).astype(int); u, v = p[:, 0] - X, p[:, 1] - Y
        for dx, dy, g in ((0, 0, (1 - u) * (1 - v)), (1, 0, u * (1 - v)), (0, 1, (1 - u) * v), (1, 1, u * v)):
            for c in range(3): o[..., c] += np.bincount((Y + dy) * z.w + X + dx, p[:, 2 + c] * g, z.w * z.h).reshape(z.h, z.w).astype(f32)
        return cv2.GaussianBlur(o, (0, 0), s) * (2 * np.pi * s * s) ** .5
def schein(l, k=1.): q = cv2.resize(l, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(q, (0, 0), 4) * 1.1 + cv2.GaussianBlur(q, (0, 0), 18) * 1.6, l.shape[1::-1]) * k
def hdr(l): m = l.max(2, keepdims=True); return l + np.clip(m - .9, 0, 2) * .55                                                    # heiße Kerne werden weiß
def kugel(n, r): v = r.normal(size=(n, 3)); return v / np.linalg.norm(v, axis=1, keepdims=True)
NT = 110
def bombe(lay, a, x, y, R, c, art, seed, f, hell=1.45):
    """eine Feuerwerkskugel, a = Alter; f = Abbildung Foto -> Schirm (x, y, Maß)"""
    dur = {'gold': 3.2, 'weide': 3.6}.get(art, 2.3)
    if not 0 <= a < dur: return 0
    r = np.random.default_rng(seed); n = {'gold': 330, 'weide': 240, 'ring': 130}.get(art, 300); v = kugel(n, r) * r.uniform(.86, 1.05, (n, 1))
    if art == 'ring': w = np.arange(n) / n * 6.283; v = np.stack([np.cos(w), np.sin(w) * .42 + np.cos(w) * .25, 0 * w], 1); c2 = kugel(80, r) * .55; v = np.concatenate([v, c2]); n = len(v)
    le = r.uniform(.72, 1., n) * dur; sch = {'gold': .60, 'weide': .95}.get(art, .34); k = 2.4 if art != 'weide' else 1.9; j = np.arange(NT) / NT; b = (a - j[None] * sch * min(1, a * 2.2)).clip(0) * np.ones((n, 1)); q = 1 - np.exp(-k * b); G = {'gold': 46, 'weide': 92}.get(art, 34) * R / 420
    px = x + v[:, :1] * R * q; py = y + v[:, 1:2] * R * q + G * b ** 2; h = np.clip((le[:, None] - a) / le[:, None], 0, 1) ** 1.1 * (1 - j[None]) ** 1.5 * (.75 + 1.5 * np.exp(-a * 4)); fl = .6 + .4 * np.sin(a * 31 + r.random((n, 1)) * 40) if a > .9 else 1; h = h * fl * (44 / NT) * (.10 + .90 * min(1, a / .42) ** 1.3); sx, sy, s = f(px, py); w0 = np.exp(-a * 3.2); col = c * (1 - .55 * w0) + WEISS * .55 * w0
    if art == 'zwei': col = np.where((np.arange(n) % 2 == 0)[:, None], c, GOLD); col = np.repeat(col, NT, 0)
    lay.add(sx, sy, col, h * hell * (.95 if art in ('gold', 'weide') else 1.15))
    if art in ('gold', 'kugel') and a > 1.: z = (r.random(n) < .5); g = np.clip(np.sin(a * 47 + r.random(n) * 60) * 3 - 2, 0, 1) * np.clip((dur - a) * 1.5, 0, 1); lay.add(sx[z, 0] + 3 * np.sin(a * 90), sy[z, 0], WEISS, g[z] * 3.2)
    return 1.35 * np.exp(-a * 4.2) + .42 * np.clip(1 - a / dur, 0, 1) ** 1.6
def rakete(lay, t, t0, x0, y0, x1, y1, f, seed, d=.85):
    """steigender Schweif bis zum Zündpunkt"""
    q = (t - (t0 - d)) / d
    if not 0 <= q <= 1.35: return
    r = np.random.default_rng(seed); n = 130; b = (q - r.random(n) * .34); ok = (b > 0) & (b < 1); b = b[ok]; e = 1 - (1 - b) ** 1.9; al = (q - b) / .34; px = x0 + (x1 - x0) * e + r.normal(0, 1, len(b)) * (2 + 16 * al); py = y0 + (y1 - y0) * e + al * 34 * r.random(len(b)); sx, sy, s = f(px, py); lay.add(sx, sy, GOLD, (1 - al) ** 1.6 * 1.3)
    if q < 1: e = 1 - (1 - q) ** 1.9; sx, sy, s = f(np.full(6, x0 + (x1 - x0) * e), y0 + (y1 - y0) * e + np.arange(6) * 3.); lay.add(sx, sy, WEISS, np.linspace(3.5, 1, 6))
# Zündungen: Zeit, x, y (Foto), Radius, Farbe, Art, Seed
Z1 = [(9.35, 520, 640, 480, GOLD, 'gold', 41), (9.75, 1480, 520, 460, ROT, 'kugel', 42), (10.1, 900, 380, 500, BLAU, 'zwei', 43)]
Z2 = [(10.6, 1050, 420, 760, GOLD, 'gold', 1), (10.95, 330, 640, 520, ROT, 'kugel', 2), (11.35, 1540, 560, 540, BLAU, 'zwei', 3), (11.8, 760, 260, 620, MAG, 'kugel', 4), (12.2, 1250, 700, 480, GRUEN, 'kugel', 5), (12.55, 380, 330, 600, ORA, 'zwei', 15), (12.95, 1300, 200, 820, GOLD, 'weide', 6), (13.25, 560, 720, 480, BLAU, 'kugel', 7), (13.6, 1600, 600, 480, WEISS, 'kugel', 8), (13.95, 880, 330, 700, ROT, 'zwei', 9), (14.25, 280, 560, 520, GOLD, 'gold', 10), (14.55, 1430, 380, 620, MAG, 'kugel', 16)]
Z3 = [(14.75, 3150, -180, 700, GOLD, 'gold', 11), (15.2, 2480, -330, 560, BLAU, 'kugel', 12), (15.6, 3250, 120, 460, ROT, 'zwei', 13), (15.95, 2750, -380, 640, ORA, 'gold', 14), (16.4, 3200, -260, 560, GRUEN, 'kugel', 17)]
Z4 = [(16.8, 300, 800, 420, ORA, 'kugel', 21), (17.0, 1560, 780, 420, ROT, 'kugel', 20), (20.9, 130, 800, 330, GOLD, 'gold', 22), (21.8, 1730, 760, 330, BLAU, 'kugel', 23), (22.7, 160, 740, 340, ROT, 'zwei', 24), (23.5, 1740, 800, 330, GOLD, 'gold', 25), (24.4, 130, 800, 330, MAG, 'kugel', 26), (25.2, 1720, 760, 330, GRUEN, 'zwei', 27), (25.6, 330, 760, 330, GOLD, 'gold', 28)]
Z0 = [(1.5, 420, 940, 170, GOLD, 'kugel', 31)]
JT, JX, JY = 17.75, 924, 215                                                          # die Jahreszahl
def jahr(lay, t, f, x=JX, y=JY, br=1370, n=2600):
    a = t - JT
    if a < 0: return 0
    if 'jz' not in _c:
        m = Image.new('L', (1400, 520)); ImageDraw.Draw(m).text((700, 260), '2027', font=ImageFont.truetype(A.FD % 'Black', 520), fill=255, anchor='mm'); m = np.asarray(m); e = [c[:, 0].astype(f32) for c in cv2.findContours((m > 127).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)[0]]; e = np.concatenate(e); r = np.random.default_rng(1); inn = np.argwhere(cv2.erode(m, np.ones((17, 17))) > 127)[:, ::-1].astype(f32); w = np.concatenate([e[np.linspace(0, len(e) - 1, int(n * .62)).astype(int)], inn[r.integers(0, len(inn), n - int(n * .62))]]); x0, x1 = e[:, 0].min(), e[:, 0].max(); y0, y1 = e[:, 1].min(), e[:, 1].max(); _c['jz'] = (w - [(x0 + x1) / 2, (y0 + y1) / 2]) / (x1 - x0)
    Z = _c['jz']; r = np.random.default_rng(12); N = len(Z); rr = r.random((N, 4)); j = np.arange(10) / 10; b = (a - j[None] * .22 * np.exp(-a * .9) - rr[:, :1] * .10).clip(0); q = 1 - np.exp(-3.6 * b); w = r.normal(0, 1, (N, 2)) * 60; o = np.exp(-b * 2.2) * np.sin(b * 3.); px = x + Z[:, :1] * br * q + w[:, :1] * o; py = y + Z[:, 1:] * br * q + w[:, 1:] * o + 3 * np.sin(t * 2 + rr[:, 1:2] * 6); fu = .62 + .38 * np.sin(t * (6 + 8 * rr[:, 2:3]) + rr[:, 3:] * 40); h = (1 - j[None]) ** 1.6 * fu * (.62 + 1.6 * np.exp(-a * 3)) * min(1, a * 8); sx, sy, s = f(px, py); rand = (np.arange(N) < int(n * .62))[:, None]; col = np.repeat(np.where(rand, GOLD, ORA * .95 + GOLD * .15), 10, 0); lay.add(sx, sy, col, h * np.where(rand, 2.3, 1.7))
    g = np.random.default_rng(int(t * FPS)); k = g.integers(0, N, 55); sx, sy, s = f(x + Z[k, :1] * br, y + Z[k, 1:] * br); 
    if a > .8:
        for d in range(-9, 10): e = np.full(55, np.exp(-abs(d) / 3.) * 1.1); lay.add(sx[:, 0] + d, sy[:, 0], WEISS, e); lay.add(sx[:, 0], sy[:, 0] + d, WEISS, e)
        p = r.random((240, 4)); al = (t * (.35 + .3 * p[:, 0]) + p[:, 1]) % 1; k = (p[:, 2] * N).astype(int); sx, sy, s = f(x + Z[k, 0] * br + 14 * np.sin(al * 5 + p[:, 3] * 9), y + Z[k, 1] * br + 210 * al ** 1.5); lay.add(sx, sy, GOLD, (1 - al) ** 1.5 * 1.0)      # Funkenregen
    return 1.3 * np.exp(-a * 3.) + .55
ZF = {5: [[(.86, 0), (.20, 0), (.14, .46), (.50, .38), (.82, .50), (.90, .72), (.74, .94), (.44, 1.), (.10, .90)]], 4: [[(.66, 1.), (.66, 0), (.06, .70), (.96, .70)]], 3: [[(.12, .10), (.45, 0), (.80, .10), (.84, .30), (.70, .45), (.40, .48), (.74, .52), (.90, .72), (.76, .93), (.44, 1.), (.08, .90)]], 2: [[(.10, .24), (.24, .05), (.52, 0), (.80, .10), (.86, .32), (.70, .56), (.08, 1.), (.94, 1.)]], 1: [[(.22, .24), (.56, 0), (.56, 1.)]]}
ECK = {5: (1, 2), 4: (1, 2), 3: (5,), 2: (6,), 1: (1,)}
def bahn(z):
    if ('b', z) not in _c:
        from scipy.interpolate import splprep, splev
        P = f32(ZF[z][0]); g = [0, *ECK[z], len(P) - 1]; o = []
        for a, b in zip(g, g[1:]):
            q = P[a:b + 1]
            if len(q) > 2: s = splprep(q.T, s=0, k=min(3, len(q) - 1))[0]; q = np.stack(splev(np.linspace(0, 1, 200), s), 1)
            else: q = q[0] + (q[1] - q[0]) * np.linspace(0, 1, 60)[:, None]
            o.append(q)
        o = np.concatenate(o); s = np.r_[0, np.cumsum(np.hypot(*np.diff(o, axis=0).T))]; w = np.linspace(0, s[-1], 900); _c['b', z] = np.stack([np.interp(w, s, o[:, k]) for k in (0, 1)], 1)
    return _c['b', z]
def kerze(lay, t):
    """Wunderkerze schreibt 5 4 3 2 1, Funken sprühen und fallen"""
    li = 0; cx, cy, hh = 540, 960, 640; r = np.random.default_rng(9)
    for z in (5, 4, 3, 2, 1):
        t0 = T5 + (5 - z); a = t - t0
        if not -.02 <= a < 1.5: continue
        P = bahn(z) * [hh * .68, hh] + [cx - hh * .34, cy - hh / 2]; e = min(1, a / .46); e = e * e * (3 - 2 * e) if a > 0 else 0; n = int(e * 899); fd = np.clip(1.30 - a / 1.0, 0, 1) ** 1.5 if a > .72 else 1; fd = min(1, fd * (1 if a < .78 else np.exp(-(a - .78) * 9)))
        g = np.random.default_rng(int(t * FPS) * 7 + z)
        if n > 2:
            for _ in range(5): q = P[:n] + g.normal(0, 2.6, (n, 2)); lay.add(q[:, 0], q[:, 1], GOLD * .55 + WEISS * .45, np.full(n, .95 * fd) * g.uniform(.5, 1.3, n))
        N = 620; s = r.random((N, 5)); tb = s[:, 0] * .95; b = a - tb; eb = np.clip(tb / .46, 0, 1); eb = eb * eb * (3 - 2 * eb); p = P[(eb * 899).astype(int)]; ok = (b > 0) & (b < .18 + .55 * s[:, 1]) & (tb < .80); w = s[:, 2] * 6.283; v = 120 + 520 * s[:, 3] ** 2; m = np.where(tb < .46, 1, .55)
        for j in range(9): bb = (b - j * .010).clip(0); q = (1 - np.exp(-4 * bb)) / 4 * v * 2.2; lay.add((p[:, 0] + np.cos(w) * q)[ok], (p[:, 1] + np.sin(w) * q + 520 * bb ** 2)[ok], GOLD * .8 + WEISS * .2, ((1 - b / (.18 + .55 * s[:, 1])).clip(0) * (1 - j / 9) * 1.3 * m)[ok])
        if 0 < a < .50:                                                                                  # gleißende Spitze
            q = P[n]; w = g.random(90) * 6.283; le = 25 + 120 * g.random(90) ** 2
            for j in range(16): lay.add(q[0] + np.cos(w) * le * j / 16, q[1] + np.sin(w) * le * j / 16, WEISS, np.full(90, (1 - j / 16) * 1.5))
        li = max(li, fd * min(1, a * 5) * (.8 + .2 * np.sin(t * 40)))
    return li
def torraketen(lay, t, f):
    """aus dem Tor heraus über die Kamera"""
    for i in range(9):
        r = np.random.default_rng(40 + i); t0 = MI + .62 + i * .17; q = (t - t0) / .62
        if not 0 < q < 1.6: continue
        w = r.uniform(-1, 1); n = 1500; b = q - r.random(n) * .5; ok = (b > 0) & (b < 1.0); b = b[ok]; al = ((q - b) / .5); d = 1 / (1 - .93 * b); x = 1080 + w * 260 * d ** .72 + r.normal(0, 1, len(b)) * (4 + 26 * al) * d ** .8; y = 2150 - (60 + 270 * b ** 1.2) * d ** .92 + r.normal(0, 1, len(b)) * (3 + 14 * al) * d ** .8 + 40 * al * d; sx, sy, s = f(x, y); c = [GOLD, ORA, GOLD, WEISS][i % 4]; lay.add(sx, sy, c, (1 - al) ** 1.4 * 2.6)
        for j in range(5): lay.add(sx + r.normal(0, 1, len(b)) * d ** .5, sy + r.normal(0, 1, len(b)) * d ** .5, c, (1 - al) ** 1.4 * .5 * np.clip(d / 4, 0, 2.5))
def licht(x, m, L_, f, amt=1.):
    """Feuerwerk beleuchtet Fassade und Schnee, Himmel glimmt um die Kugel"""
    if not L_: return x
    g = x.mean(2, keepdims=True); add = np.zeros_like(x); Y, X = _c.setdefault('g', np.mgrid[0:H, 0:W].astype(f32))
    for k, px, py, R, c in L_: sx, sy, s = f(f32([px]), f32([py])); d2 = ((X - sx[0]) ** 2 + (Y - sy[0]) ** 2) / (R / s * 1.25) ** 2; add += (m * np.exp(-d2) * .17 * k)[..., None] * c; add += (1 - m)[..., None] * (g * 1.7 + .010) * c * (k * amt * .75) / (1 + (g / .22) ** 2)
    return x + add
def grade(x): l = x.mean(2, keepdims=True); x = l + (x - l) * 1.12; y = x * 1.05; return np.where(y > .8, .8 + .2 * np.tanh((y - .8) / .2 * .8), y) * (.35 + .65 * A.VG)
def szene(i, t):
    n, s, x0, y0 = cam(i, t); im, m = pic(n, t); M = f32([[1 / s, 0, -x0 / s], [0, 1 / s, -(y0 + PAD) / s]]); x = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); m = cv2.warpAffine(m, M, (W, H), borderMode=cv2.BORDER_REPLICATE); f = lambda a, b: ((a - x0) / s, (b - y0) / s, s); return x, m, f
def fw(x, m, f, t, Z, y0, j=False, hell=1.45):
    lay = Lay(); L_ = []
    for q in Z:
        k = bombe(lay, t - q[0], *q[1:7], f, hell); rakete(lay, t, q[0], q[1] + (924 - q[1]) * .15, y0, q[1], q[2], f, q[6])
        if k: L_.append((k, q[1], q[2], q[3], q[4]))
    if j:
        k = jahr(lay, t, f)
        if k: L_.append((k * .9, JX, JY, 800, GOLD))
    l = lay.bild(); x = licht(x, m, L_, f); g = schein(l); return x + (hdr(l) + g * .8) * m[..., None] + g * .10 * (1 - m[..., None])
def roh(i, t):
    x, m, f = szene(i, t)
    if i == 0: x = fw(x, m, f, t, Z0, 1500)
    if i == 1:
        if t > 8.4: x = fw(x, m, f, t, Z1, 1100)
        lay = Lay(); k = kerze(lay, t); torraketen(lay, t, f); l = lay.bild(1.3); Y, X = np.mgrid[0:H, 0:W].astype(f32); g = np.exp(-(((X - 540) / 620) ** 2 + ((Y - 1050) / 720) ** 2)) * k; x = x + (x.mean(2, keepdims=True) * 1.7 + .012) * g[..., None] * f32([.35, .70, 1.0]) * (1 - m[..., None]); x = x + hdr(l) + schein(l, .75)
        fz = max(0, 1 - abs(t - MI - .04) / .22) ** 2 * .5; x = x + fz * f32([.55, .82, 1.0])
        e = sm((t - MI - .6) / .6); x = x * (1 + .12 * e)
    if i == 2: x = fw(x, m, f, t, Z2, 1500)
    if i == 3: x = fw(x, m, f, t, Z3, 900)
    if i == 4: x = fw(x, m, f, t, Z4, 1500, True, 1.1)
    return grade(x)
BL = .22
def frame(t):
    i = next(j for j, s in enumerate(SH) if s[0] <= t < s[1]); x = roh(i, t); a = SH[i][0]
    if i and t < a + BL: k = sm((t - a) / BL); x = x * k + roh(i - 1, a - .001) * (1 - k)
    x = B.flakes(x, t, .55); x = x * sm(.25 + t / .35) * (1 - sm((t - L + .35) / .35)) + np.random.default_rng(int(t * FPS) + 7).standard_normal((H, W, 1)).astype(f32) * .006; im = Image.fromarray((x[..., ::-1].clip(0, 1) * 255).astype(np.uint8)); c = (255, 250, 242); e = sm((t - .25) / .5) * (1 - sm((t - 2.6) / .35))
    if e > 0: im = C.text(im, [(1560, 'Silvester', 150, 500, c)], [e])
    if t > S4: im = C.text(im, [(712, 'Guten Rutsch ins neue Jahr', 78, 500, c), (800, 'wünscht Schmacher Solutions', 50, 450, C.GO)], [sm((t - 19.3) / .8), sm((t - 20.0) / .8)]); im = logo(im, 1640, 320, sm((t - 20.4) / .8))
    ImageDraw.Draw(im, 'RGBA').text((540, 1868), 'Visualisierung auf Basis echter Fotos', font=A.F('Medium', 22), fill=(255, 255, 255, 140), anchor='mm'); return im
def logo(im, y, w, a, col=(244, 246, 250)):
    if a <= 0: return im
    l = C.logo(w); m = np.zeros((im.height, im.width), f32); X0 = (im.width - w) // 2; m[y:y + l.height, X0:X0 + w] = np.asarray(l).astype(f32)[:im.height - y] / 255; x = np.asarray(im).astype(f32); m = (m * a)[..., None]; return Image.fromarray((x * (1 - m) + f32(col) * m).clip(0, 255).astype(np.uint8))
def karte(o):
    """4:5-Karte: Halle mit offenem Tor, 2027 am Himmel"""
    global H; t = 20.6; h = 1350; s = 1848 / 1080; x0, y0 = 0, -40 - 0; im, m = pic('front1'); M = f32([[1 / s, 0, 0], [0, 1 / s, -(y0 + PAD + 60) / s]]); y0 += 60; x = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE); m = cv2.warpAffine(m, M, (W, H), borderMode=cv2.BORDER_REPLICATE); f = lambda a, b: ((a - x0) / s, (b - y0) / s, s); lay = Lay(); L_ = []
    for a, *q in [(.55, 270, 860, 360, ROT, 'kugel', 2), (.6, 1560, 760, 380, BLAU, 'zwei', 3), (.95, 900, 760, 420, GOLD, 'gold', 6)]: k = bombe(lay, a, *q, f); L_.append((k + .25, q[0], q[1], q[2], q[3]))
    jahr(lay, t, f, 924, 345, 1500); L_.append((.55, 924, 345, 800, GOLD)); l = lay.bild(); x = licht(x, m, L_, f); g = schein(l); x = x + (hdr(l) + g * .8) * m[..., None] + g * .1 * (1 - m[..., None]); x = grade(x); x = B.flakes(x, 7.3, .5)[:h]; x = x * (1 - .45 * np.clip((np.arange(h)[:, None, None] - 1010) / 130, 0, 1)); im = Image.fromarray((x[..., ::-1].clip(0, 1) * 255).astype(np.uint8))
    im = C.text(im, [(1190 - 40, 'Guten Rutsch ins neue Jahr', 80, 500, (255, 250, 242)), (1240, 'wünscht Schmacher Solutions', 50, 450, C.GO)], [1, 1]); ImageDraw.Draw(im, 'RGBA').text((540, 1322), 'Visualisierung auf Basis echter Fotos', font=A.F('Medium', 20), fill=(255, 255, 255, 170), anchor='mm'); im.save(o, quality=94)
def one(i):
    f = f'{OUT}/f{i:05d}.jpg'
    if not os.path.exists(f): frame(i / FPS).save(f + '.t', 'JPEG', quality=95, subsampling=0); os.replace(f + '.t', f)
def audio():
    sys.path.insert(0, os.path.join(ROOT, 'audio')); import sound as S
    from sound import add, pad, pluck, bass, reverb, impact, whoosh, riser, shimmer, buf, T, SR
    from scipy.io import wavfile
    AU = os.path.join(ROOT, 'audio'); st = lambda s: s if s.ndim == 2 else np.stack([s, s], 1)
    def el(n, d, trim=True):
        w = f'{OUT}/{n}.wav'; subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', f'{AU}/el/{n}.mp3', '-ar', str(SR), '-ac', '2', '-c:a', 'pcm_f32le', w], check=True); a = wavfile.read(w)[1].astype(np.float64); a /= max(1e-6, np.abs(a).max()); a = a[max(0, int(np.argmax(np.abs(a).max(1) > .15)) - 200) if trim else 0:][:T(d)]; k = min(len(a), T(.4)); a[-k:] *= np.linspace(1, 0, k)[:, None]; return a
    mu = buf(L + 6); q = .34; D_, A7 = (38, [62, 66, 69]), (33, [61, 64, 67])                          # „An der schönen blauen Donau“ (Johann Strauss, gemeinfrei), selbst erzeugt
    for t, m in ((.3, 57), (1.0, 61), (1.7, 64), (2.4, 67)): add(mu, st(pluck(m + 12, 2.4)), t, .34)
    add(mu, pad([57, 61, 64], 3.4, .9), .1, .45)
    for z in range(5): add(mu, pad([45 + z // 2 * 0, 57, 61, 64 + (z > 2) * 3], 1.2, .3), T5 + z, .30 + .06 * z); [add(mu, st(pluck(57 + [0, 4, 7, 10][j] + 12 * (z > 1), .5)), T5 + z + j * .25, .16 + .03 * z) for j in range(4)]
    t0 = MI + .36                                                                                         # Auftakt ab Mitternacht; jede Phrase 4 Takte: Dreiklang hinauf, hohe Antwort zweimal
    for (a, b, c, d), hi1, hi2, ch in (((62, 62, 66, 69), 81, 78, (D_, D_)), ((62, 62, 66, 69), 81, 79, (D_, A7)), ((61, 61, 64, 71), 83, 79, (A7, A7)), ((61, 61, 64, 71), 83, 78, (A7, D_))):
        for m, u in ((a, -1), (b, 0), (c, 1), (d, 2)): add(mu, st(pluck(m + 12, 1.8)), t0 + u * q, .46); add(mu, st(pluck(m, 1.6)), t0 + u * q, .30)
        add(mu, st(pluck(d + 12, 2.4)), t0 + 3 * q, .46); add(mu, pad([d, d + 12], 3 * q + .3, .3), t0 + 3 * q, .20)
        for m, u in ((hi1, 4), (hi1, 5), (hi2, 7), (hi2, 8)): [add(mu, st(pluck(v, .6)), t0 + u * q, .20) for v in (m, m + 12)]
        for k in range(4):
            r, n = ch[k // 2]; tb = t0 + 3 * k * q; add(mu, pad(n, 3 * q + .5, .5), tb, .42); add(mu, st(bass(r + (12 if r < 36 else 0) + (7 if k % 2 and r == 38 else 0), q * 1.5)), tb, .46); [add(mu, st(pluck(v, .5)), tb + u * q, .14, .2 * (u - 1.5)) for u in (1, 2) for v in n]
        t0 += 12 * q
    for j, m in enumerate((62, 66, 69, 74, 78, 81, 86)): add(mu, st(pluck(m, 2.5)), t0 + j * .05, .34)
    add(mu, pad([50, 62, 66, 69, 74], 2.6, .1), t0, .7); add(mu, st(bass(38, 1.6)), t0, .5)
    mu = reverb(mu, 2.6, wet=.26)[:T(L)]; mu[-T(.8):] *= np.linspace(1, 0, T(.8))[:, None]; fx = buf(L + 8); kn, ra, vi, sp, ju, gl = el('fw_knall', 3.4), el('fw_rakete', 1.6, False), el('fw_viele', 9), el('fw_spritz', 5.2), el('fw_jubel', 4), el('fw_glocke', 8)
    add(fx, sp, T5 - .05, .26); add(fx, st(riser(1.6)), MI - 1.6, .22); add(fx, gl, MI, .34); add(fx, reverb(st(impact(.9)), 2.5, wet=.35), MI, .45); add(fx, el('garage', 1.4, False), MI, .20); add(fx, ju, MI + .3, .24)
    for i in range(0, 9, 2): add(fx, ra, MI + .5 + i * .17, .20, (-.4, .3, .1, -.2, .4)[i // 2])
    for g, Z in ((.10, Z0), (.34, Z1), (.50, Z2), (.42, Z3), (.26, Z4)):
        for k, z in enumerate(Z): add(fx, kn[:T(2.2 + .3 * (k % 4))], z[0], g * (.8 + .4 * (z[3] / 520)), (z[1] % 1848 - 924) / 1500); g > .3 and k % 2 == 0 and add(fx, ra[T(.7):], z[0] - .85, .12)
    add(fx, kn, JT, .60); add(fx, st(shimmer(3)), JT + .1, .5); add(fx, vi, 19.0, .10)
    V = f'{AU}/vo/raw_%s.wav'; S.mix(L, mu, fx[:T(L)], [(V % n, t, 1) for n, t in (('xj1', .9), ('xj2', T5 + .08), ('xj3', T5 + 1.08), ('xj4', T5 + 2.08), ('xj5', T5 + 3.08), ('xj6', T5 + 4.08), ('xj7', 11.0), ('xj8', 19.4))], f'{OUT}/a.wav')
if __name__ == '__main__':
    m = sys.argv[1]
    from multiprocessing import Pool
    if m == 'test':
        ts = [float(q) for q in sys.argv[2].split(',')]; s = Image.new('RGB', (405 * 5, 720 * ((len(ts) + 4) // 5)))
        with Pool(3) as p:
            for j, im in enumerate(p.imap(frame, ts)): s.paste(im.resize((405, 720), Image.LANCZOS), (j % 5 * 405, j // 5 * 720))
        s.save(sys.argv[3])
    elif m == 'karte': karte(sys.argv[2])
    elif m == 'audio': audio()
    else:
        with Pool(4) as p: p.map(one, range(round(L * FPS)), chunksize=12)
        audio(); subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-framerate', str(FPS), '-i', f'{OUT}/f%05d.jpg', '-i', f'{OUT}/a.wav', '-c:v', 'libx264', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '18', '-maxrate', '14M', '-bufsize', '28M', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{OUT}/s.mp4'], check=True); print('FILM DONE')

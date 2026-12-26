# „Ho ho ho“ – Weihnachtsfilm 2026 (Schmacher Solutions, keine Werbung): Tor geht auf, Weihnachtsmann fliegt mit den Rentieren heraus. Bilder aus schmuck2.py, Gespann aus schlitten.cjs
# python3 film4.py test 1,5 out.jpg | karte out.jpg | audio | all
import sys, os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw
import film1 as A, film2 as B, film3 as C
from film1 import W, H, FPS, HERE, ROOT, grade
sm = C.sm; OUT = os.path.join(HERE, '..', 'out', 'film4'); os.makedirs(OUT, exist_ok=True); GP = os.path.join(HERE, '..', 'out', 'schlitten', '%s_%04d')
L = 26.4; EN = 19.3; B.ON = 3.5; WL = 10.9; T0, T1, FL = 5.5, 7.4, 7.25; MO = 10.2; FE = 20.2      # T0–T1 Tor geht auf, FL Abflug, MO Flug vor dem Mond, FE ferner Flug
A.SH = SH = [(0, 2.8, 'buero@0', (2560, 850, 1700), (2720, 850, 1640), .05, 25), (2.8, 5.0, 'front@', (830, 1390, 1540), (900, 1370, 1230), .10, 30), (5.0, 10.1, 'tor@', (728, 1350, 1960), (742, 1340, 1720), .03, 0),
      (10.1, 13.9, 'buero@1', (2700, 850, 1700), (2860, 850, 1660), .04, 20), (13.9, 15.7, 'halle_n', (655, 1200, 2040), (645, 1210, 1860), .14, 12), (15.7, 17.3, 'nah', (640, 1160, 2100), (655, 1120, 1960), .16, 45), (17.3, EN, 'mitte_n', (575, 1330, 1880), (560, 1330, 1740), .12, -20), (EN, L + .1, 'tor_w1', (735, 1060, 2060), (742, 1080, 1980), .06, 0)]
_c = A._c; X_ = lambda n: f'{HERE}/fertig/x_{n}.jpg'; rd = lambda p: cv2.imread(p).astype(np.float32) / 255
def stern(x, cx, cy, r, k, rays=True):
    """Polarstern: Kern, Hof, acht feine Strahlen (addiert)"""
    R = int(r * 9); x0, y0 = max(0, int(cx) - R), max(0, int(cy) - R); x1, y1 = min(x.shape[1], int(cx) + R), min(x.shape[0], int(cy) + R)
    if x1 <= x0 or y1 <= y0: return x
    Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); X = (X - cx) / r; Y = (Y - cy) / r; d = np.hypot(X, Y); s = 1.6 * np.exp(-(d / .55) ** 2) + .38 * np.exp(-d / 1.3)
    U, V = (X + Y) * .7071, (X - Y) * .7071
    for a, b, l, g in ((X, Y, 2.6, .9), (Y, X, 3.4, 1.), (U, V, 1.2, .5), (V, U, 1.2, .5)): s += g * np.exp(-np.abs(b) / .085) * np.exp(-np.abs(a) / l * (.8 + .5 * k)) 
    s *= np.clip((9 - d) / 3, 0, 1); x[y0:y1, x0:x1] += (s * k)[..., None] * np.array([1.0, .95, .86], np.float32); return x
def mond(x, cx, cy, r):
    H_, W_ = x.shape[:2]; R = r * 4; x0, y0, x1, y1 = max(0, cx - R), max(0, cy - R), min(W_, cx + R), min(H_, cy + R); Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); d = np.hypot(X - cx, Y - cy); g = np.random.default_rng(31); n = sum(cv2.resize(g.random((k, k)).astype(np.float32), (x1 - x0, y1 - y0), interpolation=cv2.INTER_CUBIC) * a for k, a in ((14, .5), (30, .3), (64, .2))); disc = np.clip(r - d + .5, 0, 1); t = (.92 - .34 * np.clip((n - .50) * 3.2, 0, 1)) * (1 - .22 * (d / r).clip(0, 1) ** 4)
    p = x[y0:y1, x0:x1]; gl = .42 * np.exp(-(d - r).clip(0) / (r * .38)) + .16 * np.exp(-(d - r).clip(0) / (r * 1.3)); gl *= np.clip((R - d) / (r * 1.2), 0, 1); p = p + (gl * (1 - disc))[..., None] * np.array([1., .92, .80]); x[y0:y1, x0:x1] = p * (1 - disc[..., None]) + (t * disc)[..., None] * np.array([.88, .97, 1.02]); return x
def flick(x):
    """dunkler Fleck unten rechts am Torblatt (Retusche im Ausgangsbild) weg"""
    m = np.zeros(x.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32([(1643, 2086), (1752, 2084), (1756, 2322), (1656, 2324)])], 255); m = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 2.5)[..., None]; return x * (1 - m) + np.roll(x, 118, 1) * m
TN = {'tor': [(486, 2520, 178), (1700, 2530, 186)], 'buero': [(1185, 1700, 200), (2258, 1556, 122), (2800, 1486, 88), (3105, 1448, 64)], 'front': [(668, 2350, 142)]}
def tannenlicht(b, l):
    """warme Lichter in den verschneiten Tannen"""
    g = np.random.default_rng(5); lay = [np.zeros(l[0].shape[:2], np.float32) for _ in 'ab']
    for bx, by, p in TN.get(b, []):
        for i in range(46): v = g.random() ** .7; q = g.uniform(-1, 1); cv2.circle(lay[i % 2], (int((bx + q * v * p * .60) * 16), int((by - p * (2.45 - 2.2 * v) + abs(q) * p * .08) * 16)), int(p * .016 * 16), 1., -1, cv2.LINE_AA, 4)
    return [a + ((c * .9 + cv2.GaussianBlur(c, (0, 0), 7) * 2.6)[..., None] * np.array([.35, .72, 1.0], np.float32)) for a, c in zip(l, lay)]
def pic(n):
    if ('x', n) not in _c:
        x = rd(X_(n))
        if n.startswith('buero'): m = rd(X_('buero_w0')); sky = np.zeros(x.shape[:2], np.uint8); cv2.fillPoly(sky, [np.int32([(1400, -5), (1950, 222), (2330, 396), (2970, 684), (3570, 966), (4000, 1100), (4000, -5)])], 255); sky = cv2.GaussianBlur(sky.astype(np.float32) / 255, (0, 0), 2)[..., None]; x = x * (1 - sky) + mond(x.copy(), 2960, 300, 142) * sky
        if n.startswith('front'): x = flick(x)
        _c['x', n] = x
    return _c['x', n]
def lich(b):
    if ('l', b) not in _c: _c['l', b] = tannenlicht(b, [rd(X_(f'{b}_{s}')) for s in 'ab'])
    return _c['l', b]
B.pic = pic; _bs = B.src
POL = {'buero': (2505, 175, 17), 'front': (1115, 860, 15), 'tor': (1490, 330, 21)}
def torbild(t):
    """Sektionaltor fährt hoch; Schmuck (Girlande, Schleifen, Tannen) liegt davor"""
    if 'te' not in _c:
        z = np.load(TE); _c['te'] = [z[k].astype(np.float32) for k in ('und', 'c', 't')]
        g = flick(rd(f'{HERE}/fertig/front_w1.jpg')); _c['gt'] = cv2.warpPerspective(cv2.GaussianBlur(g, (0, 0), .6), cv2.getPerspectiveTransform(np.float32([(1032, 1634), (1738, 1556), (1762, 2332), (1030, 2322)]), np.float32([(0, 0), (1000, 0), (1000, 1080), (0, 1080)])), (1000, 1080), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
        M = cv2.getPerspectiveTransform(np.float32([(586, 1439), (1573, 1370), (1584, 2472), (592, 2468)]), np.float32([(0, 0), (1000, 0), (1000, 1080), (0, 1080)])); Y, X = np.mgrid[1250:2600, 540:1640].astype(np.float32); q = M[2, 0] * X + M[2, 1] * Y + M[2, 2]; _c['uv'] = ((M[0, 0] * X + M[0, 1] * Y + M[0, 2]) / q, (M[1, 0] * X + M[1, 1] * Y + M[1, 2]) / q)
    o = sm((t - T0) / (T1 - T0)); x = pic('tor_w1')
    if o >= 1: return x
    und, c, tr = _c['te']; u, v = [w.astype(np.float32) for w in _c['uv']]; e = o * 1080; ins = (np.clip(u + .5, 0, 1) * np.clip(1000.5 - u, 0, 1) * np.clip(v + .5, 0, 1) * np.clip(1080.5 - v, 0, 1)); blatt = ins * np.clip(1080 - e - v + .5, 0, 1); g = cv2.remap(_c['gt'], u, v + e, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    kante = np.exp(-((1080 - e - v) / 9).clip(0) ** 2)[..., None]; g = g * (1 - .75 * kante); sch = 1 - .45 * np.exp(-(v - (1080 - e)).clip(0) / 60)[..., None] * (v > 1080 - e)[..., None]; w = und * (1 - ins[..., None]) + und * sch * ins[..., None]; w = w * (1 - blatt[..., None]) + g * blatt[..., None]; full = w * tr + c; ll = lich('tor'); y = x.copy()
    y[1250:2600, 540:1640] = full + .73 * (ll[0] + ll[1])[1250:2600, 540:1640]; Yy = np.arange(4000, dtype=np.float32)[:, None]; sn = np.clip((Yy - 2470) / 40, 0, 1) * (1 - o) * .30; y *= (1 - sn)[..., None]; return y
TE = f'{HERE}/fertig/tor_ebenen.npz'
def zug(n, t, sub=1):
    i0 = int(round(t * FPS)) * sub; P = G = None; k = 0
    for j in range(sub):
        f = GP % (n, i0 + j)
        if not os.path.exists(f + '.jpg'): continue
        a = cv2.imread(f + '.png', -1).astype(np.float32) / 255; a[..., :3] *= a[..., 3:]; g = rd(f + '.jpg'); P = a if P is None else P + a; G = g if G is None else G + g; k += 1
    return (None, None) if not k else (P / k, G / k)
def src(n):
    b = n.split('_')[0].split('@')[0]; t = B.T_[0]
    if n == 'nah': return C.src(n)
    if n == 'tor@': d = _bs('tor_w1')[1]; im = torbild(t).copy()
    elif n == 'buero@1': B.T_[0] = t - WL + 26.5; im, d = _bs(n); B.T_[0] = t; im = im.copy()
    else: im, d = _bs(n); im = im.copy()
    if b in ('buero', 'front', 'tor', 'halle', 'mitte'):
        la, lb = lich(b); im += la * (.5 + .5 * np.sin(t * 6.1)) + lb * (.5 + .5 * np.sin(t * 7.3 + 2.1))
    if b in POL: cx, cy, r = POL[b]; stern(im, cx, cy, r, .85 + .35 * np.sin(t * 5.2) + .15 * np.sin(t * 13.7))
    for bx, by, p in TN.get(b, []): stern(im, bx, by - p * 2.63, p * .055, .9 + .3 * np.sin(t * 4.1 + bx))
    if n == 'tor@' and FL <= t < FL + 2.9:
        P, G = zug('tor', t - FL, 10)
        if P is not None:
            P, G = [cv2.resize(q, (1848, 2300), interpolation=cv2.INTER_LINEAR) for q in (P, G)]; z = im[500:2800]; z = z * (1 - P[..., 3:]) + P[..., :3] + G + cv2.GaussianBlur(cv2.resize(G, None, fx=.25, fy=.25), (0, 0), 4).repeat(4, 0).repeat(4, 1)[:2300, :1848] * .6; im[500:2800] = z
    if n == 'tor@' and T0 < t: gl = sm((t - T0) / 1.2) * (1 - sm((t - 9.6) / .5)); staub(im, t, gl)
    return im, d
A.src = src
def staub(im, t, k):
    """goldener Sternenstaub strömt aus dem Tor"""
    r = np.random.default_rng(77); lay = np.zeros((1400, 1848), np.float32)
    for i in range(260):
        a, b, c, d, e = r.random(5); q = ((t - T0) * (.35 + .4 * c) + a) % 1; x = 1083 + (b - .5) * (500 + 1500 * q); y = 1230 + (e - .75) * 520 - q * 420 * (d - .2); z = (np.sin(q * np.pi)) * (.4 + .6 * abs(np.sin(t * 9 + i)))
        if 0 < y < 1400: cv2.circle(lay, (int(x * 16), int(y * 16)), int((1.6 + 4 * d ** 4) * (.7 + q) * 16), float(z), -1, cv2.LINE_AA, 4)
    g = lay + cv2.GaussianBlur(lay, (0, 0), 7) * 1.4; im[1250:2650] += (g * k)[..., None] * np.array([.38, .75, 1.0], np.float32)
def schnuppe(x, t, t0, p0, p1, dur=.95):
    """Sternschnuppe mit Schweif"""
    q = (t - t0) / dur
    if not 0 <= q <= 1.35: return x
    p0, p1 = np.float32(p0), np.float32(p1); k = min(1, q); hd = p0 + (p1 - p0) * k; tl = p0 + (p1 - p0) * max(0, k - .55); lay = np.zeros((H, W), np.float32); f = min(1, q * 6) * (1 - max(0, q - .85) / .5)
    for i in range(48): a, b = [tl + (hd - tl) * w for w in (i / 48, (i + 1) / 48)]; cv2.line(lay, tuple(int(v * 16) for v in a), tuple(int(v * 16) for v in b), float((i / 48) ** 2.2), max(1, int(1 + 4 * i / 48)), cv2.LINE_AA, 4)
    x = x + ((lay + cv2.GaussianBlur(lay, (0, 0), 8) * 2.2) * f)[..., None] * np.array([1., .93, .82], np.float32); return stern(x, *hd, 11, float(f)) if q < 1.1 else x
_ph = cv2.resize(np.random.default_rng(3).random((60, 34)).astype(np.float32) * 6.28, (W // 2, H // 2), interpolation=cv2.INTER_NEAREST); KR = np.exp(-np.abs(np.arange(-30, 31)) / 7.5).astype(np.float32)
def glitzer(x, t, k):
    """Sternfilter: kleine helle Punkte bekommen funkelnde Strahlen"""
    s = cv2.resize(x, (W // 2, H // 2), interpolation=cv2.INTER_AREA); m = s.max(2); p = np.clip(m - cv2.GaussianBlur(m, (0, 0), 7) - .30, 0, .5); p *= np.clip(np.sin(t * 5.5 + _ph) * 1.5 - .45, 0, 1); r = cv2.sepFilter2D(p, -1, KR, np.float32([1])) + cv2.sepFilter2D(p, -1, np.float32([1]), KR); r = r * .62 + cv2.GaussianBlur(p, (0, 0), 5) * 2.2; return x + cv2.resize(r, (W, H))[..., None] * np.array([.62, .88, 1.0], np.float32) * k
def roh(i, t):
    B.T_[0] = t; n = SH[i][2]; x = A.shot(i, t); x = grade(x * (1.16 if i in (4, 6) else 1.10), i)
    if i == 0: x = schnuppe(x, t, .45, (690, 60), (120, 250))
    if i == 3:
        P, G = zug('mond', t - MO)
        if P is not None: x = x * (1 - P[..., 3:]) + P[..., :3] + G * 1.3 + cv2.GaussianBlur(G, (0, 0), 9) * .9
    if i == 7:
        x = schnuppe(x, t, EN + 5.0, (80, 60), (900, 215), .9); P, G = zug('fern', t - FE)
        if P is not None: x = x * (1 - P[..., 3:]) + P[..., :3] + G * 1.3 + cv2.GaussianBlur(G, (0, 0), 7) * .9
    x = glitzer(x, t, .9 if i != 5 else .5); return B.flakes(x, t, 1.) if i in (0, 1, 2, 3, 7) else x
BL = .22
def frame(t):
    i = next(j for j, s in enumerate(SH) if s[0] <= t < s[1]); x = roh(i, t); a = SH[i][0]
    if i and t < a + BL: k = sm((t - a) / BL); x = x * k + roh(i - 1, a - .001) * (1 - k)
    bz = max(0, 1 - abs(t - 10.12) / .28) ** 2 * .75 + max(0, 1 - abs(t - B.ON - .33) / .15) * .08; x = x + bz * np.array([.62, .88, 1.0], np.float32)                                 # goldener Blitz, wenn der Schlitten über die Kamera fegt
    x = C.rahmen(x, t, .22 + .50 * sm((t - EN) / 1.2)); x = x * sm(.25 + t / .35)
    x = x + np.random.default_rng(int(t * FPS) + 7).standard_normal((H, W, 1)).astype(np.float32) * .006; im = Image.fromarray((x[..., ::-1].clip(0, 1) * 255).astype(np.uint8))
    e = sm((t - .3) / .6) * (1 - sm((t - 2.4) / .4)); c = (255, 250, 242)
    if e > 0: im = C.text(im, [(1500, 'Heiliger Abend', 118, 500, c)], [e])
    if t > EN: im = C.text(im, [(318, 'Frohe Weihnachten', 114, 500, c), (412, 'wünscht Schmacher Solutions', 52, 450, C.GO)], [sm((t - EN - .3) / .8), sm((t - EN - 1.1) / .8)]); im = C.logo_ein(im, 1625, 320, sm((t - EN - 1.5) / .8))
    ImageDraw.Draw(im, 'RGBA').text((540, 1868), 'Visualisierung auf Basis echter Fotos', font=A.F('Medium', 22), fill=(255, 255, 255, 130), anchor='mm'); return im
def karte(o):
    """4:5-Weihnachtskarte mit Schlitten am Himmel"""
    h = 1350; B.T_[0] = 21.; im = src('tor_w1')[0]; y0, w, x0 = 290, 1848, 0; c = cv2.resize(im[y0:y0 + int(w * 1.25), x0:x0 + w], (W, h), interpolation=cv2.INTER_AREA); l = c.mean(2, keepdims=True); c = (l + (c - l) * 1.1) * 1.08; c = np.pad(c, ((0, H - h), (0, 0), (0, 0))); P, G = zug('fern', 1.75); m = np.float32([[1.0, 0, 0], [0, 1.0, -52]]); P, G = [cv2.warpAffine(q, m, (W, H)) for q in (P, G)]; c = c * (1 - P[..., 3:]) + P[..., :3] + G * 1.3 + cv2.GaussianBlur(G, (0, 0), 7) * .9
    c = B.flakes(glitzer(c, 1.2, 1.), 7.3, 1.)[:h]; c = C.rahmen(c, 3.0, .8, h, 30); im = Image.fromarray((c[..., ::-1].clip(0, 1) * 255).astype(np.uint8)); im = C.text(im, [(222, 'Frohe Weihnachten', 104, 500, (255, 250, 242)), (301, 'wünscht Schmacher Solutions', 45, 450, C.GO)], [1, 1])
    ImageDraw.Draw(im, 'RGBA').text((540, 1328), 'Visualisierung auf Basis echter Fotos', font=A.F('Medium', 20), fill=(30, 32, 48, 190), anchor='mm'); im.save(o, quality=94)
def one(i):
    f = f'{OUT}/f{i:05d}.jpg'
    if not os.path.exists(f): frame(i / FPS).save(f + '.t', 'JPEG', quality=95, subsampling=0); os.replace(f + '.t', f)
def audio():
    sys.path.insert(0, os.path.join(ROOT, 'audio')); import sound as S
    from sound import add, pad, pluck, bass, kick, reverb, impact, whoosh, riser, shimmer, buf, T, SR, bp, hp, lp, rng
    AU = os.path.join(ROOT, 'audio'); st = lambda s: s if s.ndim == 2 else np.stack([s, s], 1)
    def el(n): w = f'{OUT}/{n}.wav'; subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', f'{AU}/el/{n}.mp3', '-ar', str(SR), '-ac', '2', '-c:a', 'pcm_f32le', w], check=True); from scipy.io import wavfile; a = wavfile.read(w)[1].astype(np.float64); return a / max(1e-6, np.abs(a).max())
    mu = buf(L + 6); e = .27; t = .25                                                               # Spieluhr „Stille Nacht“ (gemeinfrei) …
    for b, ms in enumerate([[(79, 3), (81, 1), (79, 2)], [(76, 6)], [(79, 3), (81, 1), (79, 2)], [(76, 5)]]):
        add(mu, pad([48, 52, 55, 60], e * 6 + 1.4, .6), t, .7)
        for m, d in ms: add(mu, st(pluck(m, 2.6)), t, .46, .1); add(mu, st(pluck(m + 12, 1.8)), t, .12, -.2); t += d * e
    q = .295; bar = q * 4; J0 = FL                                                               # … dann „Jingle Bells“ (gemeinfrei) mit Schwung
    R = [[(76, 1), (76, 1), (76, 2)], [(76, 1), (76, 1), (76, 2)], [(76, 1), (79, 1), (72, 1.5), (74, .5)], [(76, 4)], [(77, 1), (77, 1), (77, 1.5), (77, .5)], [(77, 1), (76, 1), (76, 1.5), (76, .5)], [(76, 1), (74, 1), (74, 1), (76, 1)], [(74, 2), (79, 2)], [(76, 1), (76, 1), (76, 2)], [(76, 1), (76, 1), (76, 2)], [(76, 1), (79, 1), (72, 1.5), (74, .5)], [(76, 4)], [(77, 1), (77, 1), (77, 1.5), (77, .5)], [(77, 1), (76, 1), (76, 1.5), (76, .5)], [(79, 1), (79, 1), (77, 1), (74, 1)], [(72, 4)]]
    CH = 'CCCCFCDGCCCCFCGC'; N = {'C': (36, [60, 64, 67]), 'F': (41, [60, 65, 69]), 'G': (43, [59, 62, 67]), 'D': (38, [60, 62, 66])}
    for b, (ms, c) in enumerate(zip(R, CH)):
        t0 = J0 + b * bar; r, n = N[c]; t = t0
        if t0 > L: break
        for m, d in ms: add(mu, st(pluck(m + 12, 1.5)), t, .46, .1); add(mu, st(pluck(m, 1.6)), t, .30, -.12); add(mu, st(pluck(m + 24, .9)), t, .09, .3); t += d * q
        add(mu, pad(n, bar + .9, .9), t0, .62); add(mu, pad([m - 12 for m in n], bar + .9, .7), t0, .42)
        for j in range(4): add(mu, st(bass(r + (7 if j == 2 else 0) + 12, q * .95)), t0 + j * q, .34 if j % 2 == 0 else 0); (j % 2 == 0) and add(mu, st(kick()), t0 + j * q, .30); (j % 2 == 1) and [add(mu, st(pluck(m, .5)), t0 + j * q, .13) for m in n]
    mu = reverb(mu, 2.4, wet=.26)[:T(L)]; mu[-T(1.0):] *= np.linspace(1, 0, T(1.0))[:, None]
    n = T(L); w = np.stack([bp(rng.standard_normal(n), 180, 620) for _ in 'ab'], 1); fx = w * .035 * np.interp(np.arange(n) / SR, [0, 7, 9, 13.8, 14.2, 19, 19.5, L], [1, 1, .6, .6, .15, .15, .5, .4])[:, None]
    sc = el('schelle'); lead = sc[:T(5.5)] * np.linspace(.04, .55, T(5.5))[:, None]; add(fx, lead, 1.7, .55)
    for t0, g in ((7.2, .62), (14.6, .40), (22.0, .30)): s = sc[:T(min(7.4, L - t0))].copy(); f = T(.35); s[:f] *= np.linspace(0, 1, f)[:, None]; s[-f:] *= np.linspace(1, 0, f)[:, None]; add(fx, s, t0, g)
    ck = hp(rng.standard_normal(T(.05)), 900) * np.exp(-np.arange(T(.05)) / SR * 120); add(fx, reverb(st(ck), 1.6, wet=.4), B.ON - .03, .5); ga = el('garage'); ga[-T(.4):] *= np.linspace(1, 0, T(.4))[:, None]; add(fx, ga[:T(2.6)], T0 - .15, .34); add(fx, st(riser(1.8)), FL - 1.8, .30); add(fx, reverb(st(impact(.8)), 2.4, wet=.4), FL, .5)
    add(fx, whoosh(1.5, .62, 150, 3200), 9.15, .75); add(fx, el('sleigh')[:T(4)] * np.linspace(1, .1, T(4))[:, None], 10.1, .35); fu = el('funkel')
    for t0, g in ((.4, .30), (T0 + .3, .30), (10.05, .5), (15.7, .22), (EN + .3, .40), (EN + 5.0, .25)): add(fx, fu[:T(min(3, L - t0))], t0, g)
    for a, *_ in (SH[4], SH[5], SH[6], SH[7]): add(fx, whoosh(.5, .6, 300, 2600), a - .3, .14)
    V = f'{AU}/vo/raw_%s.wav'; S.mix(L, mu, fx, [(V % n, t, 1) for n, t in [('xc1', .35), ('ho1', 8.0), ('ho2', 10.7), ('xc2', EN + .9)]], f'{OUT}/a.wav')
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'test':
        from multiprocessing import Pool
        ts = [float(q) for q in sys.argv[2].split(',')]; s = Image.new('RGB', (405 * 5, 720 * ((len(ts) + 4) // 5)))
        with Pool(4) as p:
            for j, im in enumerate(p.imap(frame, ts)): s.paste(im.resize((405, 720), Image.LANCZOS), (j % 5 * 405, j // 5 * 720))
        s.save(sys.argv[3])
    elif m == 'karte': karte(sys.argv[2])
    elif m == 'audio': audio()
    else:
        from multiprocessing import Pool
        with Pool(4) as p: p.map(one, range(round(L * FPS)), chunksize=12)
        audio(); subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-framerate', str(FPS), '-i', f'{OUT}/f%05d.jpg', '-i', f'{OUT}/a.wav', '-c:v', 'libx264', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '18', '-maxrate', '14M', '-bufsize', '28M', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{OUT}/s.mp4'], check=True); print('FILM DONE')

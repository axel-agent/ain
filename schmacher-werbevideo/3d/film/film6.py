# „Ein Packerl ist noch übrig“ – Stefanitagsgruß 2026 (Schmacher Solutions, keine Werbung): letztes Geschenk geht auf, goldene Sterne fliegen durchs Tor und werden am Himmel zum Herz
# python3 film6.py test 1,5 out.jpg | karte out.jpg | audio | all
import sys, os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw
import film1 as A, film2 as B, film3 as C, film4 as D, film5 as E
from film1 import W, H, FPS, HERE, ROOT, grade
sm = C.sm; OUT = os.path.join(HERE, '..', 'out', 'film6'); os.makedirs(OUT, exist_ok=True); D.OUT = OUT; ST_ = lambda q: (lambda k: k * k * (3 - 2 * k))(np.clip(q, 0, 1))
L = 25.6; NA, DE, TO, HI, EN = 3.2, 6.55, 8.9, 13.0, 18.6; D.T0, D.T1, D.FL, D.WL = 9.1, 10.5, 99, 14.2; B.ON = -9
A.SH = D.SH = SH = [(0, NA, 'mitte_n', (610, 1430, 1900), (690, 1440, 1560), .10, 14), (NA, TO, 'nah6', (0, 0, 0), (0, 0, 0), 0, 0), (TO, HI, 'tor@', (728, 1350, 1960), (742, 1330, 1800), .03, 0), (HI, EN, 'buero@1', (2720, 850, 1700), (2860, 850, 1660), .04, 20), (EN, L + .1, 'tor_w1', (735, 1060, 2060), (742, 1080, 1980), .06, 0)]
_c = {}; pic = lambda n: _c[n] if n in _c else _c.setdefault(n, D.flick(D.rd(D.X_(n))) if n.startswith('front') else D.rd(D.X_(n))); D.POL = {'tor': (1490, 330, 15)}
def sprite(r, w):
    """fünfzackiger goldener Stern mit Lichthof"""
    r = max(2, int(r)); k = (r, w)
    if k not in _c:
        n = int(r * 3.2) | 1; c = n // 2; m = np.zeros((n * 4, n * 4), np.float32); p = [((c + .5 + np.sin(w * .16 + i * np.pi / 5) * r * (.44 if i % 2 else 1)) * 4, (c + .5 - np.cos(w * .16 + i * np.pi / 5) * r * (.44 if i % 2 else 1)) * 4) for i in range(10)]; cv2.fillPoly(m, [np.int32(p)], 1.); m = cv2.resize(m, (n, n), interpolation=cv2.INTER_AREA)
        Y, X = np.mgrid[0:n, 0:n].astype(np.float32) - c; d = np.hypot(X, Y) / r; g = .42 * np.exp(-(d / .75) ** 2) * np.clip((1.6 - d) * 2, 0, 1); _c[k] = m[..., None] * np.array([.42, .80, 1.08], np.float32) + g[..., None] * np.array([.16, .52, 1.0], np.float32)
    return _c[k]
def setze(lay, P):
    """P: Zeilen x, y, Radius, Helligkeit, Drehung"""
    hh, ww = lay.shape[:2]
    for x, y, r, h, w in P:
        if h <= .02 or r < .8: continue
        s = sprite(min(r, 60), int(w) % 8); n = s.shape[0]; a, b = int(x) - n // 2, int(y) - n // 2; a0, b0, a1, b1 = max(a, 0), max(b, 0), min(a + n, ww), min(b + n, hh)
        if a1 > a0 and b1 > b0: lay[b0:b1, a0:a1] = np.maximum(lay[b0:b1, a0:a1], s[b0 - b:b1 - b, a0 - a:a1 - a] * h)
    return lay
def leuchten(x, lay, k=1.): q = cv2.resize(lay, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); q = cv2.GaussianBlur(q, (0, 0), 6); return x * (1 - .85 * lay.max(2, keepdims=True).clip(0, 1)) + lay * k + cv2.resize(q, x.shape[1::-1]) * .9 * k
def herz(n, seed=4):
    """n Zielpunkte: Rand dicht, innen locker (Einheitsherz, y nach unten)"""
    r = np.random.default_rng(seed); m = int(n * .68); f = lambda u: np.stack([np.sin(u) ** 3, -(13 * np.cos(u) - 5 * np.cos(2 * u) - 2 * np.cos(3 * u) - np.cos(4 * u) + 2.5) / 16], 1); D_ = f(np.linspace(0, 2 * np.pi, 2001)); l = np.r_[0, np.cumsum(np.hypot(*np.diff(D_, axis=0).T))]; q = np.linspace(0, l[-1], m, endpoint=False); rand = np.stack([np.interp(q, l, D_[:, k]) for k in (0, 1)], 1) + r.normal(0, .012, (m, 2)); c = np.float32(D_ * .84); inn = []
    while len(inn) < n - m:
        v = r.uniform(-1, 1, 2)
        if cv2.pointPolygonTest(c.reshape(-1, 1, 2), (float(v[0]), float(v[1])), False) > 0 and all(np.hypot(*(v - w)) > .11 for w in inn[-60:]): inn.append(v)
    return np.concatenate([rand, np.array(inn).reshape(-1, 2)])
R = np.random.default_rng(26).random((900, 8))
def wirbel(t, cx, cy, k=1., n=420, hoch=1250):
    """Sterne schießen aus dem Packerl und drehen sich nach oben"""
    b = R[:n, 0] ** 1.5 * 2.6; a = t - b; q = a / (1.3 + .9 * R[:n, 1]); w = R[:n, 2] * 6.28 + a * (3.2 + 2 * R[:n, 3]); rad = (50 + 520 * np.clip(q, 0, 2) ** .75) * (.35 + .75 * R[:n, 4]); tz = np.sin(w); x = cx + ((R[:n, 5] - .5) * 330 * np.exp(-a.clip(0) * 1.2) + np.cos(w) * rad * np.clip(.25 + a, 0, 1)) * k; y = cy - 40 * R[:n, 6] - hoch * k * ST_(q * .62 + .02) * (1.1 + .5 * R[:n, 5]) + tz * rad * .22 * k; h = (a > 0) * np.clip(a * 1.7 - .2, 0, 1) * np.clip((1.5 - q) * 3, 0, 1) * (.6 + .4 * np.sin(t * 9 + R[:n, 6] * 40)); s = (5 + 13 * R[:n, 7] ** 2) * (1 + .45 * tz) * (.6 + .7 * np.clip(q, 0, 1.3)) * k; return np.stack([x, y, s, h, t * 9 + R[:n, 6] * 9], 1)
def strahl(x, cx, cy, k, br=170):
    """weicher Lichtkegel aus der Schachtel"""
    hh, ww = x.shape[:2]; Y, X = np.mgrid[0:hh, 0:ww].astype(np.float32); d = (cy - Y).clip(0); b = br + d * .42; g = np.exp(-((X - cx) / b) ** 2 * 1.6) * np.exp(-d / (br * 5.2)) * np.clip((cy + br * .1 - Y) / (br * .35), 0, 1) + .55 * np.exp(-(((X - cx) / (br * 1.5)) ** 2 + ((Y - cy) / (br * .8)) ** 2)); return x + (g * k)[..., None] * np.array([.50, .78, 1.0], np.float32)
G_ = os.path.join(HERE, '..', 'out', 'packerl', '%s_%s.png')
def geschenk(n, t): a = cv2.imread(G_ % (n, t if isinstance(t, str) else '%04d' % int(round(t * FPS))), -1).astype(np.float32) / 255; a[..., :3] *= a[..., 3:] * np.array([.86, .94, 1.0], np.float32); return a
def boden(im, P):
    """Packerl mit Schatten und Spiegelung in die Halle stellen (Bild 1848×4000)"""
    P = cv2.resize(P, (1848, 2300), interpolation=cv2.INTER_LINEAR); Y, X = np.mgrid[0:4000, 0:1848].astype(np.float32); im = im * (1 - .62 * np.exp(-(((X - 1235) / 215) ** 2 + ((Y - 2592) / 42) ** 2) * 1.1))[..., None]; r = np.zeros((4000, 1848, 4), np.float32); fy = 2640; r[fy:fy + 1200] = P[fy - 700 - 1200:fy - 700][::-1]; r = cv2.GaussianBlur(r, (0, 0), sigmaX=8, sigmaY=20); q = .34 * np.exp(-(Y - fy).clip(0) / 260)[..., None]; im = im * (1 - r[..., 3:] * q) + r[..., :3] * q; z = im[700:3000]; im[700:3000] = z * (1 - P[..., 3:]) + P[..., :3]; return im
def src(n):
    t = B.T_[0]; D.pic = B.pic = pic; im, d = D.src(n)
    if n == 'mitte_n': im = boden(im, geschenk('ganz', min(t, 3.55)))
    if n == 'buero@1': im = himmelsherz(im, t)
    return im, d
A.src = src
def himmelsherz(im, t):
    """Schwarm kommt über das Dach und formt das Herz"""
    N = 330; H_ = _c.setdefault('hz', herz(N)); Z = H_[np.random.default_rng(3).permutation(N)] * 258 * (1 + .035 * max(0, np.sin((t - 16.2) * 5.2)) * sm((t - 16.2) / .3)) + np.array([2965, 372]); o = np.argsort(R[:N, 0]); b = HI - .35 + R[:N, 0] * 1.5; q = np.clip((t - b) / (1.35 + .5 * R[:N, 1]), 0, 1); e = ST_(q); s0 = np.stack([1980 + 500 * R[:N, 2], 1000 + 420 * R[:N, 3]], 1); m = np.stack([2350 + 500 * R[:N, 4], -250 + 420 * R[:N, 5]], 1); e = e[:, None]; p = s0 * (1 - e) ** 2 + 2 * m * e * (1 - e) + Z * e ** 2
    w = (1 - e[:, 0]) * 30 * np.sin(t * 6 + R[:N, 6] * 40); h = (t > b) * (.62 + .38 * np.sin(t * 6.5 + R[:N, 6] * 40)) * np.clip((t - b) * 6, 0, 1); r = (7.5 + 9 * R[:N, 7] ** 2) * (1 + .7 * np.sin(np.pi * q)); lay = np.zeros((1700, 2100, 3), np.float32); setze(lay, np.stack([p[:, 0] + w - 1900, p[:, 1] + w * .5, r, h, R[:N, 6] * 9 + (1 - q) * t * 9], 1)); im = im.copy(); z = im[:1700, 1900:4000]; Y, X = np.mgrid[0:1700, 0:2100].astype(np.float32); g = np.exp(-(((X - 1065) / 330) ** 2 + ((Y - 372) / 300) ** 2)) * .22 * sm((t - 14.6) / 1.4); im[:1700, 1900:4000] = leuchten(z + g[..., None] * np.array([.25, .62, 1.0], np.float32), lay); return im
def torschwarm(im, t):
    """aus dem Tor heraus, auf die Kamera zu und nach oben weg"""
    N = 760; b = 9.7 + R[:N, 0] * 3.0; a = (t - b) / (1.25 + .7 * R[:N, 1]); q = np.clip(a, 0, 1); g = 1 / (1 - .90 * q ** 1.1); w = R[:N, 2] * 6.28; x = 1075 + (R[:N, 3] - .5) * 330 * g + np.cos(w + t * 3) * 40 * g; y = 2150 - (R[:N, 4] * 210 + 330 * q ** 1.5) * g * .72; h = (a > 0) * (a < 1) * np.clip(a * 9, 0, 1) * np.clip((1 - a) * 5, 0, 1) * (.65 + .35 * np.sin(t * 9 + w * 6)); r = (5.5 + 6.5 * R[:N, 5] ** 2) * g ** .80; lay = np.zeros((2600, 1848, 3), np.float32); setze(lay, np.stack([x, y - 200, r, h, t * 8 + w], 1)); im[200:2800] = leuchten(im[200:2800], lay, 1.15); return im
def nah(t):
    if 'bg' not in _c: x = D.rd(D.X_('mitte_n')) + .5 * sum(D.lich('mitte')); c = cv2.resize(x[1130:1130 + 2240, 330:330 + 1260], (W, H), interpolation=cv2.INTER_AREA); hi = np.clip(c - .72, 0, 1) * 5; ker = np.zeros((49, 49), np.float32); cv2.circle(ker, (24, 24), 21, 1, -1, cv2.LINE_AA); _c['bg'] = cv2.filter2D(np.clip(c, 0, 1) + hi, -1, ker / ker.sum())
    u = t - NA; k = sm(u / 2.6); zz = sm((u - 2.5) / 1.0); z = 1.06 + .05 * k - .08 * zz; M = np.float32([[z, 0, (1 - z) * 540], [0, z, (1 - z) * 960]]); x = cv2.warpAffine(_c['bg'], M, (W, H), borderMode=cv2.BORDER_REFLECT); P = geschenk('nah', min(u, 6.5)); ys = np.where(P[900:, :, 3].max(1) > .5)[0]; fy = 900 + ys[-1]; bx = 560; bw = 430 + 150 * k * (1 - zz)
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32); x = x * (1 - .55 * np.exp(-(((X - bx) / bw) ** 2 + ((Y - fy + 45) / 80) ** 2)))[..., None]; r = np.zeros_like(P); n = min(H - fy, 700); r[fy:fy + n] = P[fy - n:fy][::-1]; r = cv2.GaussianBlur(r, (0, 0), sigmaX=12, sigmaY=26); q = .26 * np.exp(-(Y - fy).clip(0) / 260)[..., None]; x = x * (1 - r[..., 3:] * q) + r[..., :3] * q
    o = sm((t - DE) / .25); cy = 1088
    if o > 0: x = x * (1 - .28 * o) + _c['bg'] * np.array([.06, .09, .11], np.float32) * o; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); dy = (cy - Y); hb = 262 + dy.clip(0) * .30; st = 1 / (1 + np.exp((np.abs(X - 535) - hb) / (22 + dy.clip(0) * .16))) * np.exp(-dy.clip(0) / 430) * np.clip((dy + 40) / 60, 0, 1); x = x + (st * .34 * o)[..., None] * np.array([.62, .86, 1.0], np.float32)      # ruhiger, breiter Lichtschein statt Flamme
    x = x * (1 - P[..., 3:]) + P[..., :3]
    if o > 0: lay = np.zeros((H, W, 3), np.float32); setze(lay, wirbel(t - DE, 540, cy, 1.)); x = leuchten(x, lay)
    fz = max(0, 1 - abs(t - DE - .06) / .22) ** 2 * .45; return x + fz * np.array([.55, .85, 1.0], np.float32)
def roh(i, t):
    B.T_[0] = t
    if i == 1: x = grade(nah(t), i); return E.glitzer(x, t, .3 * (t < DE))
    if i == 2:
        s0 = A.src
        def q(n): im, d = src(n); return torschwarm(im, t), d
        A.src = q; x = grade(A.shot(i, t) * 1.10, i); A.src = s0
    else: x = grade(A.shot(i, t) * (1.14 if i == 0 else 1.10), i)
    if i == 4:                                                                                # kleines Sternenherz über dem Gruß
        N = 74; p = _c.setdefault('h9', herz(N, 9)) * 74 * (1 + .05 * max(0, np.sin((t - 20) * 5.2))) + np.array([540, 168]); lay = np.zeros((420, W, 3), np.float32); e = ST_((t - EN - .1 - R[:N, 0] * .9) / .5); setze(lay, np.stack([p[:, 0], p[:, 1] - 260 * (1 - e), 4 + 3 * R[:N, 7], e * (.7 + .3 * np.sin(t * 6 + R[:N, 6] * 40)), R[:N, 6] * 9], 1)); x = x.copy(); x[:420] = leuchten(x[:420], lay)
    x = D.glitzer(x, t, .85); return B.flakes(x, t, 1.) if i else x
def frame(t):
    i = next(j for j, s in enumerate(SH) if s[0] <= t < s[1]); x = roh(i, t); a = SH[i][0]
    if i and t < a + .24: k = sm((t - a) / .24); x = x * k + roh(i - 1, a - .001) * (1 - k)
    x = C.rahmen(x, t, .18 + .5 * sm((t - EN) / 1.2)); x = x * sm(.3 + t / .3) + np.random.default_rng(int(t * FPS) + 7).standard_normal((H, W, 1)).astype(np.float32) * .006; im = Image.fromarray((x[..., ::-1].clip(0, 1) * 255).astype(np.uint8)); c = (255, 250, 242); e = sm((t - .2) / .5) * (1 - sm((t - 2.7) / .4))
    if e > 0: im = C.text(im, [(1640, 'Stefanitag', 122, 500, c)], [e])
    if t > EN: im = C.text(im, [(318, 'Schönen Stefanitag', 108, 500, c), (412, 'wünscht Schmacher Solutions', 52, 450, C.GO)], [sm((t - EN - .5) / .8), sm((t - EN - 1.2) / .8)]); im = C.logo_ein(im, 1625, 320, sm((t - EN - 1.6) / .8))
    ImageDraw.Draw(im, 'RGBA').text((540, 1868), 'Visualisierung auf Basis echter Fotos', font=A.F('Medium', 22), fill=(255, 255, 255, 150), anchor='mm'); return im
def karte(o):
    """4:5-Karte: offenes Packerl in der geschmückten Halle, Sterne steigen auf und werden zum Herz"""
    h = 1350; B.T_[0] = 2.; D.pic = B.pic = pic; im = boden(D.src('mitte_n')[0], geschenk('ganz', '9.5')); w = 1500; x0, y0 = 330, 1040; c = cv2.resize(im[y0:y0 + int(w * 1.25), x0:x0 + w], (W, h), interpolation=cv2.INTER_AREA); c = np.pad(c * .92, ((0, H - h), (0, 0), (0, 0))); f = W / w; cx, cy = (1216 - x0) * f, (2272 - y0) * f; Y = np.arange(H, dtype=np.float32)[:, None, None]; c = c * (1 - .70 * (1 - ST_((Y - 210) / 260))) * (1 - .35 * ST_((Y - 1080) / 160)); c = D.glitzer(c, 1.2, .6); c = strahl(c, cx, cy, .42, 95)
    N = 46; r = np.random.default_rng(8).random((N, 5)); q = r[:, 0]; y = cy - 25 - q * 190; x = cx + (r[:, 2] - .5) * (230 - 110 * q); lay = np.zeros((H, W, 3), np.float32); setze(lay, np.stack([x, y, 4 + 9 * r[:, 3] ** 2 + 3 * q, .55 + .45 * r[:, 4], r[:, 2] * 9], 1)); p = herz(230, 4) * 172 + np.array([cx, 520]); rr = R[:230]; setze(lay, np.stack([p[:, 0], p[:, 1], 6 + 6 * rr[:, 7] ** 2, .65 + .35 * rr[:, 6], rr[:, 5] * 9], 1)); c = leuchten(c, lay)[:h]
    c = C.rahmen(c, 3.0, .55, h, 30); im = Image.fromarray((c[..., ::-1].clip(0, 1) * 255).astype(np.uint8)); im = C.text(im, [(128, 'Das schönste Geschenk?', 88, 500, (255, 250, 242)), (238, 'Zeit miteinander.', 88, 500, C.GO), (1208, 'Schönen Stefanitag', 78, 500, (255, 250, 242)), (1280, 'wünscht Schmacher Solutions', 42, 450, C.GO)], [1] * 4); ImageDraw.Draw(im, 'RGBA').text((540, 1328), 'Visualisierung auf Basis echter Fotos', font=A.F('Medium', 20), fill=(255, 255, 255, 160), anchor='mm'); im.save(o, quality=94)
def one(i):
    f = f'{OUT}/f{i:05d}.jpg'
    if not os.path.exists(f): frame(i / FPS).save(f + '.t', 'JPEG', quality=95, subsampling=0); os.replace(f + '.t', f)
def audio():
    sys.path.insert(0, os.path.join(ROOT, 'audio')); import sound as S
    from sound import add, pad, pluck, bass, reverb, impact, whoosh, riser, buf, T, SR
    AU = os.path.join(ROOT, 'audio'); st = lambda s: s if s.ndim == 2 else np.stack([s, s], 1)
    def el(n): w = f'{OUT}/{n}.wav'; subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', f'{AU}/el/{n}.mp3', '-ar', str(SR), '-ac', '2', '-c:a', 'pcm_f32le', w], check=True); from scipy.io import wavfile; a = wavfile.read(w)[1].astype(np.float64); return a / max(1e-6, np.abs(a).max())
    A_ = [('C', [(72, .75), (72, .25), (72, 1), (74, 1)]), ('C', [(76, .75), (76, .25), (76, 1.5), (76, .5)]), ('G', [(74, .5), (76, .5), (77, 1), (71, 1)]), ('C', [(74, 1), (72, 1), (67, 1)])]; B_ = [('C', [(79, .5), (76, .5), (81, 1.5), (79, .5)]), ('G', [(79, .5), (77, .5), (77, 1.5), (77, .5)]), ('G', [(77, .5), (74, .5), (79, 1.5), (77, .5)]), ('C', [(77, .5), (76, .5), (76, 1), (67, 1)])]      # „O Tannenbaum“ (gemeinfrei) als Walzer
    N = {'C': (36, [60, 64, 67]), 'G': (43, [59, 62, 65])}; mu = buf(L + 6); q = .41; t0 = .55; add(mu, st(pluck(79, 1.8)), t0 - q, .28)
    for k, (c, ms) in enumerate(A_ + A_ + B_ + A_ + A_):
        if t0 > L - .8: break
        v = 0 if t0 < DE - .6 else 1; r, n = N[c]; t = t0; add(mu, pad(n if v else [m - 12 for m in n], q * 3 + .8, .8), t0, .60 if v else .40)
        for m, d in ms: add(mu, st(pluck(m + 12, 2.)), t, .40 if v else .34, .1); add(mu, st(pluck(m, 2.)), t, .26 if v else .15, -.14); v and add(mu, st(pluck(m + 24, 1.)), t, .09, .3); t += d * q
        if v:
            add(mu, st(bass(r + 12, q * 1.6)), t0, .30)
            for j in (1, 2): [add(mu, st(pluck(m, .7)), t0 + j * q, .11, .2 * (j - 1.5)) for m in n]
        t0 += 3 * q
    mu = reverb(mu, 2.8, wet=.30)[:T(L)]; mu[-T(1.):] *= np.linspace(1, 0, T(1.))[:, None]; fx = buf(L + 6); pk = el('packerl'); se = el('sterne'); fu = el('funkel'); add(fx, pk[:T(1.9)], 1.05, .30); add(fx, pk[:T(.9)], 5.65, .45); add(fx, st(riser(1.0)), DE - 1.0, .20); add(fx, reverb(st(impact(.5)), 2.2, wet=.4), DE, .30); add(fx, se, DE - .05, .55); ga = el('garage'); ga[-T(.4):] *= np.linspace(1, 0, T(.4))[:, None]; add(fx, ga[:T(2.2)], D.T0 - .1, .30); add(fx, se, 9.9, .50); add(fx, whoosh(1.4, .6, 200, 3000), 11.6, .35); add(fx, fu, HI + .4, .35); add(fx, fu, 15.6, .45); add(fx, fu, EN + .2, .35)
    V = f'{AU}/vo/raw_%s.wav'; S.mix(L, mu, fx[:T(L)], [(V % n, t, 1) for n, t in (('xe1', .35), ('xe2', 3.7), ('xe3', 5.2), ('xe4', 13.6), ('xe5', EN + .8))], f'{OUT}/a.wav')
if __name__ == '__main__':
    m = sys.argv[1]
    from multiprocessing import Pool
    if m == 'test':
        ts = [float(q) for q in sys.argv[2].split(',')]; s = Image.new('RGB', (405 * 5, 720 * ((len(ts) + 4) // 5)))
        with Pool(4) as p:
            for j, im in enumerate(p.imap(frame, ts)): s.paste(im.resize((405, 720), Image.LANCZOS), (j % 5 * 405, j // 5 * 720))
        s.save(sys.argv[3])
    elif m == 'karte': karte(sys.argv[2])
    elif m == 'audio': audio()
    else:
        with Pool(4) as p: p.map(one, range(round(L * FPS)), chunksize=12)
        audio(); subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-framerate', str(FPS), '-i', f'{OUT}/f%05d.jpg', '-i', f'{OUT}/a.wav', '-c:v', 'libx264', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '18', '-maxrate', '14M', '-bufsize', '28M', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{OUT}/s.mp4'], check=True); print('FILM DONE')

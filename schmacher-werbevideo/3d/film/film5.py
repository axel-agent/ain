# „Der Langschläfer“ – Christtagsgruß 2026 (Schmacher Solutions, keine Werbung): Weihnachtsmorgen, ein Rentier hat den Abflug verschlafen. Baut auf film4.py auf.
# python3 film5.py test 1,5 out.jpg | karte out.jpg | audio | all
import sys, os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw
import film1 as A, film2 as B, film3 as C, film4 as D
from film1 import W, H, FPS, HERE, ROOT, grade
sm = C.sm; OUT = os.path.join(HERE, '..', 'out', 'film5'); os.makedirs(OUT, exist_ok=True); D.OUT = OUT
L = 25.6; EN = 18.7; SO, JA, NA = 13.6, 16.0, 19.1; D.T0, D.T1, D.FL = 12.1, 13.6, 99; B.ON = -9
A.SH = D.SH = SH = [(0, 3.1, 'buero@0', (2560, 850, 1700), (2700, 850, 1650), .05, 25), (3.1, 5.9, 'front@', (850, 1390, 1500), (930, 1370, 1180), .10, 30), (5.9, 9.4, 'mitte_n', (640, 1420, 1960), (665, 1440, 1780), .10, 14), (9.4, 11.8, 'kopf', (0, 0, 0), (0, 0, 0), 0, 0),
      (11.8, 15.9, 'tor@', (728, 1350, 1960), (742, 1340, 1760), .03, 0), (15.9, EN, 'buero@1', (2700, 850, 1700), (2800, 850, 1670), .04, 20), (EN, L + .1, 'tor_w1', (735, 1060, 2060), (742, 1080, 1980), .06, 0)]
_c = {}; rd = D.rd
DACH = {'tor': [(0, 940), (845, 860), (1848, 750)], 'front': [(0, 1425), (450, 1346), (900, 1266), (1200, 1214), (1800, 1108), (1848, 1050)], 'buero': [(0, -2000), (1372, -40), (1950, 222), (2330, 396), (2970, 684), (3570, 966), (4000, 1130)]}
def himmel(b, hh, ww):
    """Himmel über der Dachkante (weich) und Abstand zur Kante"""
    if ('h', b) not in _c:
        P = DACH[b]; pts = [(0, -5)] + [(p, max(-5, q)) for p, q in P] + ([(1848, -5)] if ww < 3000 else [(4000, -5)]); m = np.zeros((hh, ww), np.uint8); cv2.fillPoly(m, [np.int32(pts)], 255)
        s = D.X_({'tor': 'tor_w1', 'front': 'front_w0', 'buero': 'buero_w0'}[b]); im = rd(s); r = np.interp(np.arange(ww), *np.float32(P).T); Y = np.arange(hh, dtype=np.float32)[:, None]; d = r[None] - Y                                                 # Schneekante genau: unterhalb der Linie entscheidet die Helligkeit
        nah = (np.abs(d) < 46); hell = im.mean(2) > .52; m = m.astype(np.float32) / 255; m = np.where(nah & hell, 0, np.where(nah & (d > -8), 1, m)).astype(np.float32); _c['h', b] = (cv2.GaussianBlur(m, (0, 0), 1.6)[..., None], d.astype(np.float32))
    return _c['h', b]
def morgen(x, b):
    """Winternacht → Sonnenaufgang: Himmel rosa-golden, Schnee und Fassade heller; warmes Licht bleibt"""
    hh, ww = x.shape[:2]; m, d = himmel(b, hh, ww); q = (d / (1500 if ww < 3000 else 1150)).clip(0, 1); Xn = np.arange(ww, dtype=np.float32)[None] / ww
    st = np.float32([0, .10, .28, .55, 1]); K_ = np.float32([[.60, .74, .93], [.64, .70, .88], [.70, .66, .76], [.66, .53, .53], [.50, .35, .29]]); sky = np.stack([np.interp(q, st, K_[:, c]) for c in range(3)], 2).astype(np.float32)
    if 'w' not in _c: r = np.random.default_rng(12); w = sum(cv2.resize(r.random((k, max(2, k // 5))).astype(np.float32), (1400, 1400), interpolation=cv2.INTER_CUBIC) * a for k, a in ((14, .5), (32, .3), (70, .2))); _c['w'] = w
    w = cv2.resize(_c['w'], (ww, hh), interpolation=cv2.INTER_CUBIC); w = (np.clip((w - .50) * 4, 0, 1) * np.exp(-((q - .30) / .26) ** 2))[..., None]; sky = sky * (1 - .55 * w) + np.array([.70, .72, .93], np.float32) * .55 * w      # zarte Wolkenschleier
    gl = np.exp(-((Xn - (.74 if ww > 3000 else .80)) / (.20 if ww > 3000 else .42)) ** 2) * np.exp(-q * 4.2); sky = sky * .93 + (gl * .16)[..., None] * np.array([.30, .55, .62], np.float32)
    kalt = ((x[..., 0] - x[..., 2]) / (x.sum(2) + .03) * 6 + .15).clip(0, 1)[..., None]; l = x.mean(2, keepdims=True); hell = x * np.array([1.18, 1.36, 1.72], np.float32) + .018; hell = hell + np.clip(l - .30, 0, .5) * np.array([.10, .16, .34], np.float32); y = x * (1 - kalt) + hell * kalt
    return y * (1 - m) + sky * m
def sonne(x, cx, cy, r, k):
    hh, ww = x.shape[:2]; m, _ = himmel('buero', hh, ww); Y, X = np.mgrid[0:hh, 0:ww].astype(np.float32); d = np.hypot(X - cx, Y - cy); s = np.clip(r - d + 1, 0, 1) + .75 * np.exp(-(d - r).clip(0) / (r * .55)) + .35 * np.exp(-(d - r).clip(0) / (r * 2.6)); x = x + (s * k)[..., None] * np.array([.45, .82, 1.0], np.float32) * m
    return x + (np.exp(-(d / (r * 2.4)) ** 2) * .32 * k)[..., None] * np.array([.35, .72, 1.0], np.float32)
def pic(n):
    if n not in _c: b = n.split('_')[0]; x = rd(D.X_(n)); _c[n] = morgen(x, b) if b in DACH else x
    return _c[n]
_roh = lambda n: _c.setdefault(('r', n), None) if _c.get(('r', n)) is not None else _c.__setitem__(('r', n), D.flick(rd(D.X_(n))) if n.startswith('front') else rd(D.X_(n))) or _c['r', n]
_bs = D._bs
def tiefe(n): B.pic = lambda q: np.zeros((2, 2, 3), np.float32); return _bs(n)[1]
def gesp(im, y0, h, P, G, w=1848):
    P, G = [cv2.resize(q, (w, h), interpolation=cv2.INTER_LINEAR) for q in (P, G)]; z = im[y0:y0 + h]; g = cv2.GaussianBlur(cv2.resize(G, None, fx=.25, fy=.25), (0, 0), 5); im[y0:y0 + h] = z * (1 - P[..., 3:]) + P[..., :3] + G + cv2.resize(g, (w, h)) * .6; return im
def src(n):
    b = n.split('_')[0].split('@')[0]; t = B.T_[0]; la, lb = D.lich(b); fu = la * (.5 + .5 * np.sin(t * 5.1)) + lb * (.5 + .5 * np.sin(t * 6.3 + 2.1))
    d = tiefe({'tor@': 'tor_w1', 'buero@1': 'buero@0'}.get(n, n))
    if n == 'tor@':
        if t < D.T1: D.pic = _roh; im = morgen(D.torbild(t), 'tor')
        else: im = pic('tor_w1').copy()
    elif n == 'front@':
        if 'fm' not in _c: _c['fm'] = morgen(_roh('front_w1'), 'front')
        im = _c['fm'].copy(); k = (.5 + .5 * np.sin((t - 3.1) * 5.2 - 1.2)) ** 2 * sm((t - 3.5) / .3); Y, X = np.mgrid[1540:2120, 1030:1740].astype(np.float32); cx, cy = 1500 - 40 * (t - 3.5), 1890; r = np.hypot(X - cx, Y - cy); c = im[1540:2120, 1030:1740]; g = np.clip((c[..., 2] - c[..., 0]) * 4 - .25, 0, 1)                             # rotes Leuchten hinter dem Torglas
        c += ((1.1 * np.exp(-(r / 26) ** 2) + .62 * np.exp(-r / 95)) * k * g)[..., None] * np.array([.12, .14, 1.0], np.float32); c[..., :2] *= (1 - .55 * np.exp(-r / 80) * k * g)[..., None]
    elif n == 'buero@0': im = pic('buero_w0').copy()
    elif n == 'buero@1': im = sonne(pic('buero_w1').copy(), 3060, 640, 120, sm((t - 15.6) / .8) * .30)
    else: im = pic(n).copy()
    im += fu * (.8 if b in DACH else 1)
    if n == 'mitte_n':
        P, G = D.zug('steh', t - 5.9)
        if P is not None:                                                                       # Schatten und Spiegelung am Boden, dann das Rentier
            Y, X = np.mgrid[0:4000, 0:1848].astype(np.float32); im *= (1 - .55 * np.exp(-(((X - 1200) / 260) ** 2 + ((Y - 2590) / 55) ** 2)))[..., None]; Pg = cv2.resize(P, (1848, 2300)); r = np.zeros((4000, 1848, 4), np.float32); fy = 2615; hs = min(1200, fy - 700); r[fy:fy + hs] = Pg[fy - 700 - hs:fy - 700][::-1]; r = cv2.GaussianBlur(r, (0, 0), sigmaX=8, sigmaY=22); q = .34 * np.exp(-(Y - fy).clip(0) / 420)[..., None]; im = im * (1 - r[..., 3:] * q) + r[..., :3] * q; gesp(im, 700, 2300, P, G)
    if n == 'tor@' and SO <= t < SO + 2.2:
        P, G = D.zug('solo', t - SO, 10)
        if P is not None: gesp(im, 500, 2300, P, G)
    if n == 'tor@' and D.T0 < t: D.staub(im, t, sm((t - D.T0) / 1.2) * (1 - sm((t - 15.5) / .4)) * .8)
    return im, d
A.src = src
def nahkopf(t):
    """Großaufnahme vor der unscharfen Halle"""
    if 'bg' not in _c: x = rd(D.X_('halle_n')); y = x + .5 * sum(D.lich('halle')); c = y[620:620 + 2400, 380:380 + 1350]; c = cv2.resize(c, (W, H), interpolation=cv2.INTER_AREA); hi = np.clip(c - .72, 0, 1) * 5; ker = np.zeros((61, 61), np.float32); cv2.circle(ker, (30, 30), 27, 1, -1, cv2.LINE_AA); ker /= ker.sum(); _c['bg'] = cv2.filter2D(np.clip(c, 0, 1) + hi, -1, ker)
    k = (t - 9.4) / 2.4; z = 1.0 + .05 * k; M = np.float32([[z, 0, (1 - z) * 540 - 14 * k], [0, z, (1 - z) * 900]]); x = cv2.warpAffine(_c['bg'], M, (W, H), borderMode=cv2.BORDER_REFLECT)
    P, G = D.zug('kopf', t - 9.4); z = 1.0 + .09 * k; M = np.float32([[z, 0, (1 - z) * 500], [0, z, (1 - z) * 1000]]); P, G = [cv2.warpAffine(q, M, (W, H)) for q in (P, G)]; return x * (1 - P[..., 3:]) + P[..., :3] + G + cv2.GaussianBlur(G, (0, 0), 14) * .8
def glitzer(x, t, k):
    """Funkeln wie in film4, aber die rote Nase bleibt rot"""
    m = np.clip((x[..., 2] - x[..., :2].max(2) - .28) * 5, 0, 1); m = np.clip(cv2.GaussianBlur(cv2.dilate(cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA), np.ones((13, 13))), (0, 0), 5) * 1.3, 0, 1); m = cv2.resize(m, (W, H))[..., None]; return x + (D.glitzer(x, t, k) - x) * (1 - m)
def flakes(x, t):
    r = B.flakes(x * 0, t, 1.); return x + (r * (1 - x.clip(0, 1) * .4)) * .9
def luft(x, n, t):
    P, G = D.zug(n, t)
    return x if P is None else x * (1 - P[..., 3:]) + P[..., :3] + G * 1.3 + cv2.GaussianBlur(G, (0, 0), 7) * .9
def roh(i, t):
    B.T_[0] = t
    if i == 3: x = grade(nahkopf(t), i); return glitzer(x, t, .35)
    x = grade(A.shot(i, t) * (1.16 if i == 2 else 1.04), i)
    if i == 5: x = luft(x, 'jagd', t - JA)
    if i == 6: x = luft(x, 'nach', t - NA)
    x = glitzer(x, t, .8 if i == 2 else .55); return x if i == 2 else flakes(x, t)
def frame(t):
    i = next(j for j, s in enumerate(SH) if s[0] <= t < s[1]); x = roh(i, t); a = SH[i][0]
    if i and t < a + .22: k = sm((t - a) / .22); x = x * k + roh(i - 1, a - .001) * (1 - k)
    x = x + max(0, 1 - abs(t - 15.88) / .28) ** 2 * .7 * np.array([.62, .88, 1.0], np.float32); x = C.rahmen(x, t, .18 + .5 * sm((t - EN) / 1.2)); x = x * sm(.25 + t / .35) + np.random.default_rng(int(t * FPS) + 7).standard_normal((H, W, 1)).astype(np.float32) * .006
    im = Image.fromarray((x[..., ::-1].clip(0, 1) * 255).astype(np.uint8)); c = (255, 252, 246); e = sm((t - .3) / .6) * (1 - sm((t - 2.6) / .4))
    if e > 0: im = C.text(im, [(1500, 'Christtag', 128, 500, c)], [e])
    if t > EN: im = C.text(im, [(318, 'Schönen Christtag', 114, 500, c), (412, 'wünscht Schmacher Solutions', 52, 500, c)], [sm((t - EN - .3) / .8), sm((t - EN - 1.0) / .8)]); im = C.logo_ein(im, 1625, 320, sm((t - EN - 1.4) / .8))
    ImageDraw.Draw(im, 'RGBA').text((540, 1868), 'Visualisierung auf Basis echter Fotos', font=A.F('Medium', 22), fill=(255, 255, 255, 170), anchor='mm'); return im
def karte(o):
    """4:5-Karte: Rentier allein in der geschmückten Halle"""
    h = 1350; B.T_[0] = 5.9 + 3.25; im = src('mitte_n')[0]; w = 1560; x0, y0 = 170, 1020; c = cv2.resize(im[y0:y0 + int(w * 1.25), x0:x0 + w], (W, h), interpolation=cv2.INTER_AREA); l = c.mean(2, keepdims=True); c = (l + (c - l) * 1.1) * 1.2; c = np.pad(c, ((0, H - h), (0, 0), (0, 0))); Y = np.arange(H, dtype=np.float32)[:, None, None]; c = c * (1 - .72 * (1 - np.clip((Y - 190) / 260, 0, 1))); c = glitzer(c, 1.2, .8)[:h]
    c = C.rahmen(c, 3.0, .6, h, 30); im = Image.fromarray((c[..., ::-1].clip(0, 1) * 255).astype(np.uint8)); im = C.text(im, [(150, 'Verschlafen?', 118, 500, (255, 250, 242)), (258, 'Heute darf man das.', 62, 450, C.GO), (1220, 'Schönen Christtag', 78, 500, (255, 250, 242)), (1286, 'wünscht Schmacher Solutions', 42, 450, C.GO)], [1] * 4)
    ImageDraw.Draw(im, 'RGBA').text((540, 1328), 'Visualisierung auf Basis echter Fotos', font=A.F('Medium', 20), fill=(255, 255, 255, 160), anchor='mm'); im.save(o, quality=94)
def one(i):
    f = f'{OUT}/f{i:05d}.jpg'
    if not os.path.exists(f): frame(i / FPS).save(f + '.t', 'JPEG', quality=95, subsampling=0); os.replace(f + '.t', f)
def audio():
    sys.path.insert(0, os.path.join(ROOT, 'audio')); import sound as S
    from sound import add, pad, pluck, bass, kick, reverb, impact, whoosh, riser, buf, T, SR
    AU = os.path.join(ROOT, 'audio'); st = lambda s: s if s.ndim == 2 else np.stack([s, s], 1)
    def el(n): w = f'{OUT}/{n}.wav'; subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', f'{AU}/el/{n}.mp3', '-ar', str(SR), '-ac', '2', '-c:a', 'pcm_f32le', w], check=True); from scipy.io import wavfile; a = wavfile.read(w)[1].astype(np.float64); return a / max(1e-6, np.abs(a).max())
    ST = [[(72, 1), (72, .5), (74, .5), (72, .5), (71, .5)], [(69, 1), (69, 1), (69, 1)], [(74, 1), (74, .5), (76, .5), (74, .5), (72, .5)], [(71, 1), (67, 1), (67, 1)], [(76, 1), (76, .5), (77, .5), (76, .5), (74, .5)], [(72, 1), (69, 1), (67, .5), (67, .5)], [(69, 1), (74, 1), (71, 1)], [(72, 3)]]    # „We Wish You a Merry Christmas“ (gemeinfrei)
    RF = [[(72, 1), (72, 1), (72, 1)], [(71, 2), (71, 1)], [(72, 1), (71, 1), (69, 1)], [(67, 2), (74, 1)], [(76, 1), (74, 1), (72, 1)], [(79, 1), (67, 1), (67, .5), (67, .5)], [(69, 1), (74, 1), (71, 1)], [(72, 3)]]; CS, CR = 'CFDGEAGC', 'CGDGCGFC'; N = {'C': (36, [60, 64, 67]), 'F': (41, [60, 65, 69]), 'G': (43, [59, 62, 67]), 'D': (38, [62, 66, 69]), 'E': (40, [59, 64, 68]), 'A': (45, [60, 64, 69])}
    mu = buf(L + 6); q = .40; t0 = .5; add(mu, st(pluck(79, 2.)), t0 - q, .3)                       # leise Spieluhr am Morgen
    for ms, c in zip(ST, CS):
        t = t0; add(mu, pad([m - 12 for m in N[c][1]], q * 3 + .8, .7), t0, .42)
        for m, d in ms: add(mu, st(pluck(m + 12, 2.2)), t, .36, .1); add(mu, st(pluck(m, 2.2)), t, .16, -.15); t += d * q
        t0 += 3 * q
    q = .30; t0 = SO - .9 - .0; add(mu, st(pluck(79, 1.)), t0 - q, .4)                               # Tor auf: volle Fahrt
    for ms, c in list(zip(ST, CS)) + list(zip(RF, CR)):
        if t0 > L - 1.2: break
        r, n = N[c]; t = t0
        for m, d in ms: add(mu, st(pluck(m + 12, 1.4)), t, .44, .1); add(mu, st(pluck(m, 1.5)), t, .28, -.12); add(mu, st(pluck(m + 24, .8)), t, .08, .3); t += d * q
        add(mu, pad(n, q * 3 + .7, .9), t0, .58); add(mu, st(bass(r + 12, q * 1.4)), t0, .36); add(mu, st(kick()), t0, .30)
        for j in (1, 2): [add(mu, st(pluck(m, .5)), t0 + j * q, .13) for m in n]
        t0 += 3 * q
    mu = reverb(mu, 2.4, wet=.26)[:T(L)]; mu[-T(1.):] *= np.linspace(1, 0, T(1.))[:, None]; fx = buf(L + 6); mo = el('morgen')[:T(6.2)].copy(); f = T(.6); mo[-f:] *= np.linspace(1, 0, f)[:, None]; add(fx, mo, 0, .22)
    sn = el('schnauben'); add(fx, sn, 3.5, .16); add(fx, sn, 6.0, .55); add(fx, sn[:T(1.6)], 10.6, .45); ga = el('garage'); ga[-T(.4):] *= np.linspace(1, 0, T(.4))[:, None]; add(fx, ga[:T(2.2)], D.T0 - .1, .34); add(fx, el('galopp'), SO - .2, .62); add(fx, st(riser(1.4)), SO + .6, .22); add(fx, whoosh(1.2, .62, 150, 3200), 15.1, .6)
    sc = el('schelle'); s = sc[:T(6.4)].copy(); f = T(.5); s[:f] *= np.linspace(0, 1, f)[:, None]; s[-f:] *= np.linspace(1, 0, f)[:, None]; add(fx, s, 16.0, .32); fu = el('funkel')
    for a, g in ((.3, .22), (D.T0 + .3, .28), (15.85, .42), (EN + .3, .32)): add(fx, fu, a, g)
    V = f'{AU}/vo/raw_%s.wav'; fern = f'{OUT}/xd4f.wav'; subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', V % 'xd6', '-af', 'highpass=f=160,lowpass=f=6500,aecho=0.9:0.8:140:0.13', '-ar', '44100', '-ac', '1', fern], check=True)       # Weihnachtsmann ruft von draußen
    S.mix(L, mu, fx[:T(L)], [(V % 'xd1', .45, 1), (V % 'xd2', 3.75, 1), (V % 'xd3', 6.75, 1), (fern, 9.5, 1), (V % 'xd5', EN + .7, 1)], f'{OUT}/a.wav')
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

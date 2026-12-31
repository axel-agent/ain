# Werbefilm „In einer Halle brennt noch Licht“ (Heiliger Abend 2026) – Winterabend-Bilder aus winter.py, Kamerafahrten/Look aus film1.py, Schneefall, Spieluhr-„Stille Nacht“ (gemeinfrei). Nur Schmacher.
# python3 film2.py test 1,5,9 out.jpg | audio | all
import sys, os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw
import film1 as A
from film1 import W, H, FPS, F, HERE, ROOT, grade
OUT = os.path.join(HERE, '..', 'out', 'film2'); os.makedirs(OUT, exist_ok=True); A.OUT = OUT
TEND, L = A.TEND, A.L = 32.8, 41.8; ON = 6.35                                              # ON: Licht geht an
A.SH = SH = [(0, 4.7, 'buero@0', (2420, 924, 1700), (2620, 924, 1640), .05, 25), (4.7, 8.8, 'front@', (815, 1390, 1560), (850, 1380, 1440), .10, 35),
      (8.8, 13.4, 'tor_w1', (690, 1310, 2060), (735, 1310, 1620), .22, 0), (13.4, 18.0, 'halle_n', (650, 1190, 2040), (665, 1170, 1940), .16, 10),
      (18.0, 22.2, 'galerie_n', (785, 1330, 1580), (790, 900, 1500), .16, 30), (22.2, 25.8, 'mitte_n', (600, 1290, 1900), (680, 1290, 1900), .10, -50),
      (25.8, TEND, 'buero@1', (1580, 924, 1700), (2680, 924, 1640), .06, 30)]
TX = [(.5, 4.4, 'Heiliger Abend', 'Klagenfurt-Ebenthal'), (13.9, 17.8, 'ca. 150 m²', 'mit Fußbodenheizung'), (18.4, 22.0, 'Oben dein Büro', 'mit WC'), (22.6, 25.6, 'Halle + Lager', 'im Erdgeschoß'), (28.3, TEND, 'Frohe Weihnachten', 'wünscht Schmacher Solutions')]
A.TX = TX; _c = A._c; T_ = [0.]
def pic(n):
    if ('p', n) not in _c: _c['p', n] = cv2.imread(f'{HERE}/fertig/{n}.jpg').astype(np.float32) / 255
    return _c['p', n]
def flick(d):                                                                              # Leuchte: zwei kurze Flackerer, dann an
    for a, b, v in [(0, .07, .6), (.07, .17, .12), (.17, .25, .75), (.25, .33, .4)]:
        if a <= d < b: return v
    return 0. if d < 0 else 1 - .25 * np.exp(-(d - .33) * 4)
def src(n):
    b = n.split('_')[0].split('@')[0]
    if ('d', b) not in _c:
        d = cv2.imread(f'{HERE}/fertig/{b}_d.png', 0).astype(np.float32) / 255; h = {'buero': (1848, 4000)}.get(b, (4000, 1848)); d = cv2.resize(d, h[::-1], interpolation=cv2.INTER_CUBIC); _c['d', b] = cv2.GaussianBlur(cv2.dilate(d, np.ones((45, 45), np.uint8)), (0, 0), 22)
    d = _c['d', b]; t = T_[0]
    if n == 'buero@0': return pic('buero_w0'), d
    if n == 'front@': e = flick(t - ON); a = pic('front_w0'); return (a if e == 0 else pic('front_w1') if e > .999 else a + (pic('front_w1') - a) * e), d
    if n == 'buero@1':                                                                     # Einheit für Einheit geht das Licht an
        x = np.arange(4000); w = np.zeros(4000, np.float32); bd = [0, 1960, 2630, 2990, 3210, 3380, 3490, 4000]; s = lambda q, r: 1 / (1 + np.exp(-(q - r) / max(10, (4000 - r) * .012)))
        for k in range(7): e = np.clip((t - (26.5 + .42 * k)) / .28, 0, 1); w += (e * e * (3 - 2 * e)) * ((1 if k == 0 else s(x, bd[k])) - (0 if k == 6 else s(x, bd[k + 1])))
        a = pic('buero_w0'); return a + (pic('buero_w1') - a) * w[None, :, None], d
    return pic(n), d
A.src = src
def flakes(x, t, lit):
    """Schneefall in drei Tiefen, Bewegungsunschärfe durch leicht gestreckte Flocken"""
    r = np.random.default_rng(24)
    for n, sz, v, al in ((620, 1.5, 190, .42), (170, 3.2, 330, .50), (26, 9, 620, .26)):
        p = r.random((n, 6)); lay = np.zeros((H // 1, W, 1), np.float32); yy = (p[:, 1] * (H + 80) + t * v * (.75 + .5 * p[:, 2])) % (H + 80) - 40; xx = (p[:, 0] * (W + 80) + 26 * np.sin(t * (.5 + p[:, 3]) + p[:, 4] * 6.3) * (sz / 3) ** .5 + t * 22) % (W + 80) - 40
        for a, b, q in zip(xx, yy, p[:, 5]): cv2.ellipse(lay, ((float(a), float(b)), (sz * (1 + q), sz * (1.3 + q) + v / 110), 4), float(.55 + .45 * q), -1, cv2.LINE_AA)
        lay = cv2.GaussianBlur(lay, (0, 0), max(.8, sz * .42))[..., None] * al; x = x * (1 - lay) + np.array([.90, .84, .80], np.float32) * lay * lit
    return x
def endcard(k): return A.endcard('s', k)
def base(t):
    T_[0] = t; i = next(j for j, s in enumerate(SH) if s[0] <= t < s[1]); return i, A.shot(i, t)
_ec = A.endcard
def frame(t):
    if t >= TEND:
        if 'eb' not in _c: _c['eb'] = cv2.GaussianBlur(grade(base(TEND - .01)[1], 6), (0, 0), 16) * .5
        k = (t - TEND) / .5; im = _ec('s', (t - TEND) / (L - TEND)); f = flakes(np.asarray(im)[..., ::-1].astype(np.float32) / 255, t, 1.); m = np.zeros((H, W, 1), np.float32); m[:360] = 1; m[1330:] = 1; m = cv2.GaussianBlur(m, (0, 0), 30)[..., None] * .7
        x = np.asarray(im)[..., ::-1].astype(np.float32) / 255; im = Image.fromarray(((x + (f - x) * m)[..., ::-1].clip(0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im); d.text((540, 318), 'Frohe Weihnachten!', font=F('Bold', 76), fill='white', anchor='mm')
        return im if k >= 1 else Image.blend(frame(TEND - .001), im, k)
    i, x = base(t); x = grade(x * 1.16 * np.array([1.03, 1, 1], np.float32) if i in (3, 4, 5) else x * 1.08, i)
    if i in (0, 1, 2, 6): x = flakes(x, t, 1.)
    s = max((min(1, max(0, (t - a) / .5)) * min(1, max(0, (b - t) / .3 if b < TEND else 1)) for a, b, *_ in TX), default=0); x = x * (1 - A.SC * s)
    x = x + np.random.default_rng(int(t * FPS) + 7).standard_normal((H, W, 1)).astype(np.float32) * .008
    im = A.super_(Image.fromarray((x[..., ::-1].clip(0, 1) * 255).astype(np.uint8)), t); d = ImageDraw.Draw(im, 'RGBA'); s = 'Visualisierung auf Basis echter Fotos'; d.text((541, 1770), s, font=F('Medium', 27), fill=(0, 0, 0, 120), anchor='mm'); d.text((540, 1768), s, font=F('Medium', 27), fill=(255, 255, 255, 190), anchor='mm'); return im
A.TEND = TEND
def one(i): frame(i / FPS).save(f'{OUT}/f{i:05d}.jpg', quality=95, subsampling=0)
def audio():
    sys.path.insert(0, os.path.join(ROOT, 'audio')); import sound as S
    from sound import add, pad, pluck, bass, reverb, impact, riser, shimmer, buf, T, SR, lp, hp, bp, rng
    st = lambda s: s if s.ndim == 2 else np.stack([s, s], 1); mu = buf(L + 5); e = .292; bar = e * 6
    M = [[(79, 3), (81, 1), (79, 2)], [(76, 6)]] * 2 + [[(86, 4), (86, 2)], [(83, 6)], [(84, 4), (84, 2)], [(79, 6)]] + [[(81, 4), (81, 2)], [(84, 3), (83, 1), (81, 2)], [(79, 3), (81, 1), (79, 2)], [(76, 6)]] * 2 + [[(86, 4), (86, 2)], [(89, 3), (86, 1), (83, 2)], [(84, 6)], [(88, 6)], [(84, 3), (79, 1), (76, 2)], [(79, 3), (77, 1), (74, 2)], [(72, 6)]]
    CH = 'CCCCGGCCFFCCFFCCGGCCCGC'; N = {'C': (48, [60, 64, 67]), 'G': (43, [59, 62, 67]), 'F': (41, [60, 65, 69])}
    for b, (ms, c) in enumerate(zip(M, CH)):
        t0 = .35 + b * bar; r, n = N[c]; t = t0
        for m, d in ms: add(mu, st(pluck(m, 2.6)), t, .42, .12); add(mu, st(pluck(m + 12, 1.8)), t, .10, -.2); t += d * e
        if b % 2 == 0 or CH[b - 1] != c: add(mu, pad([m - 12 for m in n], bar * (2 if b + 1 < len(CH) and CH[b + 1] == c else 1) + 1.6, .7), t0, .62)
        add(mu, st(bass(r, bar * .95)), t0, .20 if b < 5 else .30)
        if b >= 5:
            for j, m in enumerate([n[0], n[1], n[2], n[1], n[2], n[1]]): add(mu, st(pluck(m, 1.6)), t0 + j * e, .13, (-.35, .35)[j % 2])
    mu = reverb(mu, 3.0, wet=.34)[:T(L)]; mu[-T(1.4):] *= np.linspace(1, 0, T(1.4))[:, None]
    n = T(L); w = np.stack([bp(rng.standard_normal(n), 180, 620) for _ in 'ab'], 1); q = np.arange(n) / SR; out = np.ones(n) * .35
    for a, b, v in ((0, 13.4, 1), (25.8, L, .8)): out = np.where((q >= a) & (q < b), v, out)
    k = T(.4); out = np.convolve(np.pad(out, k, 'edge'), np.ones(k) / k, 'same')[k:-k]; fx = w * (.055 * (1 + .45 * np.sin(q * .9) * np.sin(q * .37 + 1)) * out)[:, None]
    ck = hp(rng.standard_normal(T(.05)), 900) * np.exp(-np.arange(T(.05)) / SR * 120)
    add(fx, reverb(st(ck), 1.6, wet=.4), ON - .03, .7); add(fx, reverb(st(impact(.4)), 2, wet=.5), ON + .33, .22)
    for j in range(7): add(fx, reverb(st(ck), 1.4, wet=.5), 26.5 + .42 * j, .30 - .03 * j)
    add(fx, st(shimmer(3)), 29.2, .35); add(fx, st(shimmer(3)), TEND, .45)
    V = os.path.join(ROOT, 'audio', 'vo', 'raw_%s.wav')
    return S.mix(L, mu, fx, [(V % n, t, 1) for n, t in [('xa1', .9), ('xa2', 5.05), ('xa3', 9.9), ('xa4', 13.9), ('xa5', 18.5), ('xa6', 22.9), ('xa7', 29.6), ('09', TEND + .7), ('10', TEND + 3.1)]], f'{OUT}/a.wav')
if __name__ == '__main__':
    if sys.argv[1] == 'test':
        from multiprocessing import Pool
        ts = [float(q) for q in sys.argv[2].split(',')]; s = Image.new('RGB', (405 * 5, 720 * ((len(ts) + 4) // 5)))
        with Pool(4) as p:
            for j, im in enumerate(p.imap(frame, ts)): s.paste(im.resize((405, 720), Image.LANCZOS), (j % 5 * 405, j // 5 * 720))
        s.save(sys.argv[3])
    elif sys.argv[1] == 'audio': audio()
    else:
        from multiprocessing import Pool
        with Pool(4) as p: p.map(one, range(round(L * FPS)), chunksize=12)
        audio(); subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-framerate', str(FPS), '-i', f'{OUT}/f%05d.jpg', '-i', f'{OUT}/a.wav', '-c:v', 'libx264', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '17', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{OUT}/s.mp4'], check=True); print('FILM DONE')

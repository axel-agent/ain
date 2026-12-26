# Weihnachtsgruß 2026 von Schmacher Solutions (KEINE Werbung: keine Fakten, keine Nummer) – geschmückte Winterabend-Bilder aus schmuck_ins.py
# python3 film3.py test 1,5 out.jpg | karte out.jpg (4:5) | audio | all
import sys, os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import film1 as A, film2 as B
from film1 import W, H, FPS, HERE, ROOT, grade
OUT = os.path.join(HERE, '..', 'out', 'film3'); os.makedirs(OUT, exist_ok=True); PF = os.path.join(HERE, '..', 'daily', 'fonts', 'PlayfairDisplay.ttf')
L = 40.0; EN = 30.6; B.ON = 6.5; WL = 25.4                                                      # EN: Schlussbild, WL: Fenster gehen an
A.SH = SH = [(0, 4.9, 'buero@0', (2420, 924, 1700), (2620, 924, 1640), .05, 25), (4.9, 9.2, 'front@', (815, 1390, 1560), (845, 1385, 1440), .10, 35),
      (9.2, 13.8, 'tor_w1', (715, 1330, 2060), (745, 1360, 1560), .20, 0), (13.8, 17.8, 'halle_n', (655, 1200, 2040), (640, 1215, 1900), .14, 12),
      (17.8, 21.2, 'nah', (640, 1180, 2160), (660, 1130, 2020), .16, 45), (21.2, 24.8, 'mitte_n', (575, 1330, 1880), (560, 1330, 1780), .12, -20),
      (24.8, EN, 'buero@1', (1580, 924, 1700), (2620, 924, 1640), .06, 30), (EN, L + .1, 'tor_w1', (735, 1060, 2060), (742, 1085, 1960), .10, 0)]
_c = A._c; V = '%s/fertig/x_%s.jpg'
def pic(n):
    if ('x', n) not in _c: _c['x', n] = cv2.imread(V % (HERE, n)).astype(np.float32) / 255
    return _c['x', n]
_bs = B.src; B.pic = pic
def src(n):
    if n == 'nah':
        if 'nd' not in _c: d = cv2.imread(f'{HERE}/fertig/nah_d.png', 0).astype(np.float32) / 255; _c['nd'] = cv2.GaussianBlur(cv2.resize(d, pic('nah').shape[1::-1]), (0, 0), 25)
        return pic('nah'), _c['nd']
    if n == 'buero@1': t = B.T_[0]; B.T_[0] = t - WL + 26.5; r = _bs(n); B.T_[0] = t; return r
    return _bs(n)
A.src = src
def font(s, w=500): f = ImageFont.truetype(PF, s); f.set_variation_by_axes([w]); return f
def kristall(seed, R):
    """feiner sechsstrahliger Schneekristall"""
    r = np.random.default_rng(seed); q = 4; S = int(R * 2.3) * q; im = np.zeros((S, S), np.uint8); c = S / 2; e = lambda p: (int(p[0] * 16), int(p[1] * 16)); w = max(2, int(R * .035 * q)); br = [(f + r.uniform(-.04, .04), r.uniform(.16, .36) * (1.15 - f * .6)) for f in (.30, .48, .66, .84)]
    for k in range(6):
        a = k * np.pi / 3 + np.pi / 6; d = np.array([np.cos(a), np.sin(a)]); cv2.line(im, e((c, c)), e(c + d * R * q), 255, w, cv2.LINE_AA, 4)
        for f, l in br:
            for s in (-1, 1): b = a + s * np.pi / 3; p = c + d * R * q * f; cv2.line(im, e(p), e(p + np.array([np.cos(b), np.sin(b)]) * R * q * l), 255, max(1, int(w * .75)), cv2.LINE_AA, 4)
        for s in (0, 1): b = a + np.pi / 3; cv2.line(im, e(c + d * R * q * .17), e(c + np.array([np.cos(b), np.sin(b)]) * R * q * .17), 255, w, cv2.LINE_AA, 4)
    return cv2.resize(im, None, fx=1 / q, fy=1 / q, interpolation=cv2.INTER_AREA).astype(np.float32) / 255
def rahmen(x, t, k, h=H, n=30, frei=None):
    """Schneekristalle sinken langsam rund um das Bild (Mitte bleibt frei)"""
    r = np.random.default_rng(5); lay = np.zeros((h, W), np.float32)
    for i in range(n):
        R = float(r.choice([14, 18, 24, 32, 44, 58], p=[.24, .24, .2, .16, .10, .06])); side = i % 2; u = r.random() ** 1.7; a0, v, ph, y0, al, un = r.random(), r.uniform(16, 34) * (R / 24) ** .4, r.random() * 6.3, r.random(), r.uniform(.45, .95), r.random()
        x0 = u * 185 + 6 * np.sin(t * .5 + ph) * 2; x0 = x0 if side == 0 else W - x0; y = (y0 * (h + 160) + t * v) % (h + 160) - 80
        if ('k', i) not in _c: g = kristall(i, R); _c['k', i] = cv2.GaussianBlur(g, (0, 0), 1.6 if un < .35 else .5)
        g = _c['k', i]; c = g.shape[0] / 2; M = cv2.getRotationMatrix2D((c, c), a0 * 360 + t * (6 if side else -6), 1); M[:, 2] += (x0 - c, y - c); X0, Y0 = max(0, int(x0 - c - 3)), max(0, int(y - c - 3)); X1, Y1 = min(W, int(x0 + c + 3)), min(h, int(y + c + 3))
        if X1 <= X0 or Y1 <= Y0: continue
        M[:, 2] -= (X0, Y0); w = cv2.warpAffine(g, M, (X1 - X0, Y1 - Y0)) * al; lay[Y0:Y1, X0:X1] = np.maximum(lay[Y0:Y1, X0:X1], w)
    if frei is not None: lay = lay * frei
    gl = cv2.GaussianBlur(lay, (0, 0), 7) * .5; m = np.clip(lay + gl, 0, 1)[..., None] * k; return x * (1 - m) + np.array([1.0, .975, .95], np.float32) * m
def logo(w):
    if 'lg' not in _c:
        l = Image.open(os.path.join(HERE, '..', 'logo.png')).convert('RGBA'); b = Image.new('RGBA', l.size, 'white'); b.alpha_composite(l); a = 255 - np.asarray(b.convert('L')).astype(np.float32); a = (a / max(1, a.max()) * 1.5).clip(0, 1); ys, xs = np.where(a > .2); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; _c['lg'] = Image.fromarray((a * 255).astype(np.uint8))
    l = _c['lg']; return l.resize((w, int(l.height * w / l.width)), Image.LANCZOS)
GO = (240, 208, 150)
def text(im, items, al):
    """items: (y, Text, Größe, Gewicht, Farbe); weicher Schatten für Lesbarkeit"""
    for (y, s, z, w, c), a in zip(items, al):
        if a <= 0: continue
        m = Image.new('L', im.size); ImageDraw.Draw(m).text((im.width / 2, y), s, font=font(z, w), fill=255, anchor='mm'); m = np.asarray(m).astype(np.float32) / 255; sh = cv2.GaussianBlur(m, (0, 0), 12); x = np.asarray(im).astype(np.float32); x = x * (1 - (sh * .75 * a).clip(0, 1))[..., None]; x = x * (1 - m * a)[..., None] + np.array(c, np.float32) * (m * a)[..., None]; im = Image.fromarray(x.clip(0, 255).astype(np.uint8))
    return im
def logo_ein(im, y, w, a):
    if a <= 0: return im
    l = logo(w); m = np.zeros((im.height, im.width), np.float32); X0 = (im.width - w) // 2; m[y:y + l.height, X0:X0 + w] = np.asarray(l).astype(np.float32) / 255; x = np.asarray(im).astype(np.float32); m = (m * a)[..., None]; return Image.fromarray((x * (1 - m) + np.array([24, 32, 46], np.float32) * m).clip(0, 255).astype(np.uint8))      # dunkel auf Schnee
sm = lambda q: (lambda k: k * k * (3 - 2 * k))(min(1, max(0, q)))
def roh(i, t):
    B.T_[0] = t; x = A.shot(i, t); x = grade(x * (1.12 if i in (3, 5) else 1.08), i); return B.flakes(x, t, 1.) if i in (0, 1, 2, 6, 7) else x
BL = .45
def frame(t):
    i = next(j for j, s in enumerate(SH) if s[0] <= t < s[1]); x = roh(i, t); a = SH[i][0]
    if i and t < a + BL: k = sm((t - a) / BL); x = x * k + roh(i - 1, a - .001) * (1 - k)          # weiche Überblendungen
    x = rahmen(x, t, .34 + .46 * sm((t - EN) / 1.5))
    if t < .5: x = x * sm(t / .5)
    if t > L - .8: x = x * (1 - .0 * sm((t - L + .8) / .8))
    x = x + np.random.default_rng(int(t * FPS) + 7).standard_normal((H, W, 1)).astype(np.float32) * .007; im = Image.fromarray((x[..., ::-1].clip(0, 1) * 255).astype(np.uint8))
    e = sm((t - .8) / .9) * (1 - sm((t - 3.9) / .7))
    if e > 0: im = text(im, [(1560, 'Heiliger Abend', 104, 500, (255, 250, 242))], [e])
    if t > EN: im = text(im, [(330, 'Frohe', 148, 500, (255, 250, 242)), (490, 'Weihnachten', 148, 500, (255, 250, 242)), (618, 'wünscht Schmacher Solutions', 58, 450, GO)], [sm((t - EN - .5) / 1.1), sm((t - EN - .8) / 1.1), sm((t - EN - 1.7) / 1.1)]); im = logo_ein(im, 1625, 320, sm((t - EN - 2.4) / 1.1))
    ImageDraw.Draw(im, 'RGBA').text((540, 1868), 'Visualisierung auf Basis echter Fotos', font=A.F('Medium', 22), fill=(255, 255, 255, 135), anchor='mm'); return im
def karte(o):
    """4:5-Weihnachtskarte"""
    h = 1350; im = pic('tor_w1'); y0, w = 700, 1720; x0 = 128; c = cv2.resize(im[y0:y0 + int(w * 1.25), x0:x0 + w], (W, h), interpolation=cv2.INTER_AREA); l = c.mean(2, keepdims=True); c = (l + (c - l) * 1.1) * 1.1; c = B.flakes(np.pad(c, ((0, H - h), (0, 0), (0, 0))), 7.3, 1.)[:h]
    Y = np.arange(h)[:, None, None] / h; c = c * (1 - .22 * np.clip(1 - Y / .3, 0, 1)); c = rahmen(c, 3.0, .85, h, 30); im = Image.fromarray((c[..., ::-1].clip(0, 1) * 255).astype(np.uint8)); im = text(im, [(120, 'Frohe Weihnachten', 102, 500, (255, 250, 242)), (215, 'wünscht Schmacher Solutions', 48, 450, GO)], [1, 1]); im = logo_ein(im, 1155, 240, 1)
    ImageDraw.Draw(im, 'RGBA').text((540, 1326), 'Visualisierung auf Basis echter Fotos', font=A.F('Medium', 20), fill=(255, 255, 255, 140), anchor='mm'); im.save(o, quality=94)
def one(i): frame(i / FPS).save(f'{OUT}/f{i:05d}.jpg', quality=95, subsampling=0)
def audio():
    sys.path.insert(0, os.path.join(ROOT, 'audio')); import sound as S
    from sound import add, pad, pluck, bass, reverb, shimmer, buf, T, SR, hp, bp, rng
    st = lambda s: s if s.ndim == 2 else np.stack([s, s], 1); mu = buf(L + 6); e = .268; bar = e * 6
    M = [[(79, 3), (81, 1), (79, 2)], [(76, 6)]] * 2 + [[(86, 4), (86, 2)], [(83, 6)], [(84, 4), (84, 2)], [(79, 6)]] + [[(81, 4), (81, 2)], [(84, 3), (83, 1), (81, 2)], [(79, 3), (81, 1), (79, 2)], [(76, 6)]] * 2 + [[(86, 4), (86, 2)], [(89, 3), (86, 1), (83, 2)], [(84, 6)], [(88, 6)], [(84, 3), (79, 1), (76, 2)], [(79, 3), (77, 1), (74, 2)], [(72, 6)]]
    CH = 'CCCCGGCCFFCCFFCCGGCCCGC'; N = {'C': (48, [60, 64, 67]), 'G': (43, [59, 62, 67]), 'F': (41, [60, 65, 69])}
    for b, (ms, c) in enumerate(zip(M, CH)):
        t0 = .5 + b * bar; r, n = N[c]; t = t0
        for m, d in ms: add(mu, st(pluck(m, 2.8)), t, .42, .12); add(mu, st(pluck(m + 12, 2.0)), t, .10, -.2); (b >= 8) and add(mu, st(pluck(m - 12, 2.4)), t, .13, -.1); t += d * e
        if b % 2 == 0 or CH[b - 1] != c: add(mu, pad([m - 12 for m in n], bar * (2 if b + 1 < len(CH) and CH[b + 1] == c else 1) + 1.8, .65), t0, .70 if b < 16 else .85)
        if b >= 4: add(mu, st(bass(r, bar * .95)), t0, .20)
        if b >= 8:
            for j, m in enumerate([n[0], n[1], n[2], n[1], n[2], n[1]]): add(mu, st(pluck(m, 1.8)), t0 + j * e, .12, (-.35, .35)[j % 2])
    mu = reverb(mu, 3.4, wet=.38)[:T(L)]; mu[-T(1.6):] *= np.linspace(1, 0, T(1.6))[:, None]
    n = T(L); w = np.stack([bp(rng.standard_normal(n), 180, 620) for _ in 'ab'], 1); q = np.arange(n) / SR; out = np.ones(n) * .25
    for a, b, v in ((0, 13.8, 1), (24.8, L, .8)): out = np.where((q >= a) & (q < b), v, out)
    k = T(.4); out = np.convolve(np.pad(out, k, 'edge'), np.ones(k) / k, 'same')[k:-k]; fx = w * (.045 * (1 + .45 * np.sin(q * .9) * np.sin(q * .37 + 1)) * out)[:, None]
    ck = hp(rng.standard_normal(T(.05)), 900) * np.exp(-np.arange(T(.05)) / SR * 120); add(fx, reverb(st(ck), 1.6, wet=.4), B.ON - .03, .5)
    for t, g in ((9.3, .22), (WL, .30), (EN + .4, .45)): add(fx, st(shimmer(3)), t, g)
    VO = os.path.join(ROOT, 'audio', 'vo', 'raw_%s.wav')
    S.mix(L, mu, fx, [(VO % n, t, 1) for n, t in [('xa1', 1.0), ('xa2', 5.3), ('xb1', 14.2), ('xb2', 25.6), ('xb3', EN + 1.0)]], f'{OUT}/a.wav')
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
        audio(); subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-framerate', str(FPS), '-i', f'{OUT}/f%05d.jpg', '-i', f'{OUT}/a.wav', '-c:v', 'libx264', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '19', '-maxrate', '9M', '-bufsize', '18M', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{OUT}/s.mp4'], check=True); print('FILM DONE')

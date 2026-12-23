# Werbefilm „Die neue Halle“ – Realfilm-Look: retuschierte echte Fotos (fertig.py), Tiefen-Kamerafahrten, Farbkorrektur, Sprecher
import sys, os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); OUT = os.path.join(HERE, '..', 'out', 'film1'); os.makedirs(OUT, exist_ok=True)
W, H, FPS, TEND, L = 1080, 1920, 24, 32.4, 41.0
cv2.setNumThreads(1)
# (Start, Ende, Bild, (cx,cy,Bildhöhe) Anfang, Ende, Tiefe-vor, Tiefe-seitlich)
SH = [(0, 4.4, 'halle', (640, 1190, 2060), (650, 1170, 1960), .16, 10), (4.4, 7.4, 'front', (840, 1390, 1500), (900, 1370, 1420), .10, 45),
      (7.4, 11.8, 'tor', (690, 1330, 2060), (740, 1330, 1640), .22, 0), (11.8, 14.4, 'mitte', (600, 1290, 1900), (680, 1290, 1900), .10, -50),
      (14.4, 18.6, 'innen', (620, 1180, 1960), (600, 1090, 1860), .20, 25), (18.6, 23.0, 'galerie', (785, 1330, 1580), (790, 890, 1500), .16, 30),
      (23.0, 27.6, 'buero', (1350, 890, 1720), (2750, 930, 1640), .06, 30),
      (27.6, TEND, 'abend', (700, 1290, 2060), (735, 1310, 1720), .20, 0)]
TX = [(8.3, 11.6, 'ca. 150 m²', 'Halle + Lager im Erdgeschoß'), (14.9, 18.4, 'Großes Sektionaltor', '+ Fußbodenheizung'), (19.0, 22.8, 'Oben dein Büro', 'mit WC'),
      (23.4, 27.4, '7 Einheiten', 'direkt an der Stadtgrenze von Klagenfurt'), (28.6, TEND, 'Halle + Büro + Lager', 'zu vermieten')]
FD = '/usr/share/fonts/opentype/inter/Inter-%s.otf'
def F(w, s): return ImageFont.truetype(FD % w, s)
_c = {}
def src(n):
    if n not in _c:
        dn = 'tor' if n == 'abend' else n
        im = cv2.imread(f'{HERE}/fertig/{n}.jpg').astype(np.float32) / 255; d = cv2.imread(f'{HERE}/fertig/{dn}_d.png', 0).astype(np.float32) / 255
        d = cv2.resize(d, im.shape[1::-1], interpolation=cv2.INTER_CUBIC); _c[n] = (im, cv2.GaussianBlur(cv2.dilate(d, np.ones((45, 45), np.uint8)), (0, 0), 22))   # Tiefe über Kanten ziehen, sonst wellt die Dachkante
    return _c[n]
Y, X = np.mgrid[0:H, 0:W].astype(np.float32); X -= W / 2 - .5; Y -= H / 2 - .5
VG = 1 - .17 * np.clip((X / 760) ** 2 * .5 + (Y / 1150) ** 2 * .75, 0, 1)[..., None] ** 1.5
SC = (np.clip((Y + H / 2 - 1180) / 420, 0, 1) ** 1.3 * .50)[..., None]
def ease(k): return k * .75 + .25 * k * k * (3 - 2 * k)
def shot(i, t):
    a, b, n, A, B, tz, tx = SH[i]; k = ease((t - a) / (b - a)); im, d = src(n); g = 1 if im.shape[1] > 3000 else im.shape[1] / 1294; cx, cy, h = [(p + (q - p) * k) * g for p, q in zip(A, B)]; tx = tx * g
    s = h / H; cx += s * (2.2 * np.sin(t * 1.7) + 1.3 * np.sin(t * 2.9 + 1)); cy += s * (2.0 * np.sin(t * 1.3 + 2) + 1.2 * np.sin(t * 3.3))    # ganz leichte Handkamera
    mx, my = cx + X * s, cy + Y * s; ux, uy = mx, my
    for _ in range(3):
        dd = cv2.remap(d, ux.astype(np.float32), uy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); z = 1 + tz * (k - .5) * (dd - .35); ux = cx + (mx - cx) / z - tx * (k - .5) * (dd - .35); uy = cy + (my - cy) / z
    return cv2.remap(im, ux.astype(np.float32), uy.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).clip(0, 1)
def grade(x, i):
    bl = cv2.resize(x, (270, 480), interpolation=cv2.INTER_AREA); hi = np.clip(bl - .72, 0, 1); hi = cv2.resize(cv2.GaussianBlur(hi, (0, 0), 14), (W, H), interpolation=cv2.INTER_LINEAR); x = x + hi * .55   # weiche Lichter
    l = x @ np.array([.114, .587, .299], np.float32); l = l[..., None]
    x = l + (x - l) * 1.10; x = x * .94 + .015;
    s = np.clip(x, 0, 1); x = s + .09 * (s * s * (3 - 2 * s) - s) * 2                                                       # Filmkurve
    sh = np.clip(1 - l * 1.7, 0, 1); hl = np.clip(l * 1.5 - .5, 0, 1); x = x + sh * np.array([.018, .004, -.010], np.float32) + hl * np.array([-.022, .004, .016], np.float32)
    return x * VG
def light(x, t):
    """Licht geht an: dunkel, zwei Flackerer, hell (Fenster bleiben hell)"""
    e = .13
    for a, b, v in [(1.05, 1.12, .55), (1.12, 1.22, .2), (1.22, 1.30, .7), (1.30, 1.38, .45)]:
        if a <= t < b: e = v
    if t >= 1.38: e = 1 - .25 * np.exp(-(t - 1.38) * 4)
    w = np.clip((x.min(2, keepdims=True) - .86) / .1, 0, 1); w = cv2.GaussianBlur(w, (0, 0), 3)[..., None]; m = np.maximum(e, w * .85)
    c = np.array([1.25, 1, .82], np.float32) if e < .5 else 1; return x * m * (c * (1 - w) + w)
def super_(im, t):
    for a, b, l1, l2 in TX:
        if not a <= t < b: continue
        e = min(1, (t - a) / .5); e = e * e * (3 - 2 * e); o = min(1, (b - t) / .3) if b < TEND else 1; A = int(255 * e * o); y = 1500 + int(18 * (1 - e)); lay = Image.new('RGBA', im.size); d = ImageDraw.Draw(lay)
        z = 92
        while d.textlength(l1, font=F('Bold', z)) > 900: z -= 2
        z2 = 48
        while d.textlength(l2, font=F('Medium', z2)) > 900: z2 -= 1
        d.rectangle([90, y - 62, 90 + int(84 * e), y - 55], fill=(240, 128, 30, A)); d.text((86, y), l1, font=F('Bold', z), fill=(255, 255, 255, A), anchor='lm'); d.text((90, y + 82), l2, font=F('Medium', z2), fill=(255, 255, 255, A), anchor='lm')
        im = Image.alpha_composite(im.convert('RGBA'), lay).convert('RGB')
    return im
def endcard(brand, k):
    b = _c.setdefault('eb', cv2.GaussianBlur(grade(shot(len(SH) - 1, TEND - .01), len(SH) - 1), (0, 0), 16) * .42); z = 1 + .03 * k; b = cv2.resize(b, None, fx=z, fy=z)[int(H * (z - 1) / 2):, int(W * (z - 1) / 2):][:H, :W]
    im = Image.fromarray((b[..., ::-1].clip(0, 1) * 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im)
    lg = Image.open(os.path.join(HERE, '..', 'logo.png' if brand == 's' else 'russinov_logo.png')).convert('RGBA'); bg = Image.new('RGBA', lg.size, 'white'); bg.alpha_composite(lg); lg = bg.convert('RGB'); r = min(420 / lg.width, 260 / lg.height); lg = lg.resize((int(lg.width * r), int(lg.height * r)), Image.LANCZOS)
    x, y = (W - lg.width) // 2, 440; d.rounded_rectangle([x - 44, y - 34, x + lg.width + 44, y + lg.height + 34], 22, fill='white'); im.paste(lg, (x, y))
    y += lg.height + 150; d.text((540, y), 'Halle + Büro + Lager', font=F('Bold', 88), fill='white', anchor='mm'); d.text((540, y + 104), 'zu vermieten', font=F('Bold', 88), fill=(240, 128, 30), anchor='mm')
    d.text((540, y + 200), 'Klagenfurt-Ebenthal · je ca. 150 m²', font=F('Medium', 42), fill='white', anchor='mm'); d.text((540, y + 258), 'Bezug voraussichtlich Q1/Q2 2027', font=F('Medium', 42), fill=(215, 220, 228), anchor='mm')
    ph, web = ('0664 1200745', 'www.gewerbepark-klagenfurt.at') if brand == 's' else ('0463 203520', 'www.russinov.at')
    d.rounded_rectangle([110, y + 350, 970, y + 530], 26, fill=(240, 128, 30)); d.text((540, y + 440), ph, font=F('ExtraBold', 112), fill='white', anchor='mm'); d.text((540, y + 600), web, font=F('SemiBold', 44), fill='white', anchor='mm')
    return im.convert('RGB')
def frame(t, brand='s'):
    if t >= TEND:
        im = endcard(brand, (t - TEND) / (L - TEND))
        k = (t - TEND) / .5; return im if k >= 1 else Image.blend(frame(TEND - .001), im, k)
    i = next(j for j, s in enumerate(SH) if s[0] <= t < s[1]); x = shot(i, t)
    if i == 0: x = light(x, t)
    x = grade(x, i); s = max((min(1, max(0, (t - a) / .5)) * min(1, max(0, (b - t) / .3 if b < TEND else 1)) for a, b, *_ in TX), default=0); x = x * (1 - SC * s)
    x = x + np.random.default_rng(int(t * FPS) + 7).standard_normal((H, W, 1)).astype(np.float32) * .008                    # Filmkorn
    if t < .35: x = x * (t / .35)
    im = super_(Image.fromarray((x[..., ::-1].clip(0, 1) * 255).astype(np.uint8)), t); d = ImageDraw.Draw(im, 'RGBA'); d.text((541, 1770), 'Visualisierung auf Basis echter Fotos', font=F('Medium', 27), fill=(0, 0, 0, 120), anchor='mm'); d.text((540, 1768), 'Visualisierung auf Basis echter Fotos', font=F('Medium', 27), fill=(255, 255, 255, 190), anchor='mm'); return im
def one(a): i, b = a; frame(i / FPS, b).save(f'{OUT}/{b if i / FPS >= TEND else "f"}{i:05d}.jpg', quality=95, subsampling=0)
def audio(b):
    sys.path.insert(0, os.path.join(ROOT, 'audio')); import sound as S
    from sound import add, pad, pluck, bass, kick, hat, reverb, impact, whoosh, riser, shimmer, buf, T, SR, lp, hp, bp, rng
    st = lambda s: s if s.ndim == 2 else np.stack([s, s], 1); mu = buf(L + 4); bar = 2.8; CH = [(50, [62, 66, 69, 73]), (47, [62, 66, 69, 71]), (43, [59, 62, 67, 71]), (45, [61, 64, 69, 71])]; t0 = 1.38; b_ = 0  # Dmaj7 · Hm · G · A
    while t0 < L - 1:
        r, n = CH[b_ % 4]; q = bar / 8; add(mu, pad([m - 12 for m in n], bar + 1.8, .8), t0, .75)
        for j, m in enumerate([0, 2, 1, 3, 2, 1, 3, 2]):
            if t0 > 4 or j % 2 == 0: add(mu, st(pluck(n[m] + (12 if j == 3 else 0), 2.2)), t0 + j * q, .22 if j % 2 else .30, (-.3, .3)[j % 2])
        if 7 < t0 < TEND - .5:
            for j in (0, 3, 5): add(mu, st(bass(r - 12, q * 1.6)), t0 + j * q, .5)
            for j in (0, 4): add(mu, st(kick()), t0 + j * q, .5)
            for j in range(8): add(mu, st(hat()), t0 + j * q, .10 if j % 2 == 0 else .18)
        else: add(mu, st(bass(r - 12, bar * .9)), t0, .3)
        t0 += bar; b_ += 1
    mu = reverb(mu, 2.6, wet=.28)[:T(L)]; mu[-T(1.6):] *= np.linspace(1, 0, T(1.6))[:, None]
    fx = S.ambience(L, [(0, 4.4, 'interior'), (4.4, 7.6, 'morning'), (11.8, 23, 'interior'), (23, 32.4, 'morning')]) * .5
    ck = hp(rng.standard_normal(T(.05)), 900) * np.exp(-np.arange(T(.05)) / SR * 120); add(fx, reverb(st(ck), 1.6, wet=.4), 1.03, .8); add(fx, reverb(st(impact(.5)), 2, wet=.4), 1.38, .35)
    for a, *_ in SH[1:]: add(fx, whoosh(.7, .6, 200, 2200), a - .42, .18)
    add(fx, st(riser(1.5)), TEND - 1.5, .22); add(fx, reverb(st(impact(.9)), 2.5, wet=.35), TEND, .55); add(fx, st(shimmer(3)), TEND, .6)
    V = os.path.join(ROOT, 'audio', 'vo', 'raw_%s.wav'); p = '' if b == 's' else 'm'
    return S.mix(L, mu, fx, [(V % n, t, s) for n, t, s in [('wf1', .55, 1), ('wf2', 5.1, 1), ('wf3', 7.95, 1), ('wf4', 14.7, 1), ('wf5', 19.0, 1), ('wf6', 23.5, 1), ('wf7', 28.0, 1), (p + '09', TEND + .6, 1), (p + '10', TEND + 3.0, 1)]], f'{OUT}/a_{b}.wav')
if __name__ == '__main__':
    if sys.argv[1] == 'test':
        ts = [float(q) for q in sys.argv[2].split(',')]; s = Image.new('RGB', (405 * 5, 720 * ((len(ts) + 4) // 5)))
        for j, t in enumerate(ts): s.paste(frame(t, 'm' if j % 2 else 's').resize((405, 720), Image.LANCZOS), (j % 5 * 405, j // 5 * 720))
        s.save(sys.argv[3])
    else:
        from multiprocessing import Pool
        N = round(L * FPS); e = int(np.ceil(TEND * FPS)); J = [(i, 's') for i in range(N)] + [(i, 'm') for i in range(e, N)]
        with Pool(4) as p: p.map(one, J, chunksize=12)
        for b in 'sm':
            audio(b)
            for i in range(e, N): l = f'{OUT}/v{b}{i:05d}.jpg'; os.path.lexists(l) and os.remove(l); os.symlink(f'{b}{i:05d}.jpg', l)
            for i in range(e): l = f'{OUT}/v{b}{i:05d}.jpg'; os.path.lexists(l) and os.remove(l); os.symlink(f'f{i:05d}.jpg', l)
        ps = [subprocess.Popen(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-framerate', str(FPS), '-i', f'{OUT}/v{b}%05d.jpg', '-i', f'{OUT}/a_{b}.wav', '-c:v', 'libx264', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '17', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{OUT}/{b}.mp4']) for b in 'sm']
        assert all(q.wait() == 0 for q in ps); print('FILM DONE')

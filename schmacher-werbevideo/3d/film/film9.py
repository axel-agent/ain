# Werbefilm „Papierflieger“ (29.12.2026): ein aus dem Hallenplan gefalteter Flieger fliegt durch die Halle, macht einen Looping, saust durchs aufgehende Tor, die Bürofront entlang und landet am Abend vor dem offenen Tor
# python3 film9.py plan; node film/flieger.cjs k 4 (k=0..3); python3 film9.py all | test 1,2 out.jpg (rechnet Flieger selbst) | audio
import sys, os, json, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import film8 as E
A = E.A; ROOT = A.ROOT; OUT = os.path.join(HERE, '..', 'out', 'film9'); FD = os.path.join(HERE, '..', 'out', 'flieger'); os.makedirs(OUT, exist_ok=True); os.makedirs(FD, exist_ok=True); W, H, FPS = 1080, 1920, 24
TEND, L = 26.4, 35.0; E.TO, E.TE = 9.9, 12.2; sm = E.sm
# (Anfang, Ende, Foto, Ausschnitt Anfang/Ende in 1294er-Einheiten, Szene, Horizont px)
SH = [(0, 4.6, 'galerie', (775, 960, 1560), (770, 1290, 1640), 'galerie', 1800), (4.6, 9.6, 'mitte', (612, 1230, 1900), (640, 1250, 1720), 'mitte', 1939), (9.6, 13.6, 'innen@', (560, 1010, 1960), (520, 990, 1500), 'innen', 1677),
      (13.6, 16.4, 'tor', (690, 1330, 2060), (720, 1330, 1800), 'tor', 2068), (16.4, 21.2, 'buero', (1350, 890, 1720), (2850, 930, 1640), 'buero', 1250), (21.2, TEND, 'abend', (700, 1330, 2060), (745, 1440, 1560), 'abend', 2068)]
TX = [(.8, 4.2, 'Jede gute Idee', 'braucht Platz zum Fliegen.'), (5.2, 9.2, 'ca. 150 m²', 'mit Fußbodenheizung'), (10.3, 13.3, 'Tor auf!', 'Großes Sektionaltor'), (13.9, 16.2, 'Halle + Lager', 'oben dein Büro mit WC'), (17.0, 21.0, '7 Einheiten', 'direkt an der Stadtgrenze von Klagenfurt'), (22.4, TEND, 'Wo landet', 'deine Idee?')]
A.SH = [(*s[:5], 0, 0) for s in SH]; A.TX = TX; A.TEND = TEND; A.L = L; _c = {}
def aus(t):
    i = next(j for j, s in enumerate(SH) if s[0] <= t < s[1]); a, b, n, P, Q, sz, hor = SH[i]; k = A.ease((t - a) / (b - a)); g = 1 if n == 'buero' else 1.428; h = P[2] + (Q[2] - P[2]) * k; s = h * g / H
    cx, cy = [(p + (q - p) * k) * g for p, q in zip(P[:2], Q[:2])]; cx += s * (2.2 * np.sin(t * 1.7) + 1.3 * np.sin(t * 2.9 + 1)); cy += s * (2 * np.sin(t * 1.3 + 2) + 1.2 * np.sin(t * 3.3)); return i, n, sz, t - a, cx, cy, s, hor, 2000 if n == 'buero' else 924
def plan(ts, f): json.dump([[nm] + (list(map(lambda v: v if isinstance(v, str) else float(v), aus(t)[2:])) if t < TEND else ['ende', t - TEND, 540, 960, 1.0, 960, 540]) for nm, t in ts], open(f'{FD}/{f}', 'w'))
def foto(n): return _c.setdefault(n, None) if _c.get(n) is not None else _c.__setitem__(n, cv2.imread(f'{HERE}/fertig/{n}.jpg').astype(np.float32) / 255) or _c[n]
def flieger(x, nm, k=1.):
    f = f'{FD}/{nm}.png'
    if not os.path.exists(f): return x
    a = cv2.imread(f, -1).astype(np.float32) / 255; return x * (1 - a[..., 3:]) + a[..., :3] * a[..., 3:] * k
def base(t, nm):
    i, n, sz, u, cx, cy, s, *_ = aus(t); im = E.bild_innen(t) if n == 'innen@' else foto(n); M = np.float32([[1 / s, 0, W / 2 - cx / s], [0, 1 / s, H / 2 - cy / s]]); x = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA if s > 1.1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).clip(0, 1.3); return i, A.grade(flieger(x, nm, 1.0), i)
def frame(t, nm=None):
    nm = nm or f'p_{round(t * FPS):05d}'
    if t >= TEND:
        if 'eb' not in _c: _c['eb'] = 1; A.shot, _o = (lambda i, q: cv2.resize(foto('abend')[1050:3300, 420:1686], (W, H), interpolation=cv2.INTER_AREA)), A.shot
        im = A.endcard('s', (t - TEND) / (L - TEND)); k = (t - TEND) / .5; im = im if k >= 1 else Image.blend(_c['lz'] if 'lz' in _c else _c.setdefault('lz', frame(TEND - .001, f'p_{round(TEND * FPS) - 1:05d}')), im, k)
        return im if t > TEND + 2.2 else Image.fromarray((flieger(np.asarray(im)[..., ::-1].astype(np.float32) / 255, nm)[..., ::-1].clip(0, 1) * 255).astype(np.uint8))
    i, x = base(t, nm); s = max((min(1, max(0, (t - a) / .5)) * min(1, max(0, (b - t) / .3 if b < TEND else 1)) for a, b, *_ in TX), default=0); x = x * (1 - A.SC * s)
    x = x + np.random.default_rng(int(t * FPS) + 7).standard_normal((H, W, 1)).astype(np.float32) * .008; x = x * min(1, .35 + t / .4)
    im = A.super_(Image.fromarray((x[..., ::-1].clip(0, 1) * 255).astype(np.uint8)), t); d = ImageDraw.Draw(im, 'RGBA'); q = 'Visualisierung auf Basis echter Fotos'
    d.text((541, 1770), q, font=A.F('Medium', 27), fill=(0, 0, 0, 120), anchor='mm'); d.text((540, 1768), q, font=A.F('Medium', 27), fill=(255, 255, 255, 190), anchor='mm'); return im
def one(i):
    f = f'{OUT}/f{i:05d}.jpg'
    if not os.path.exists(f): frame(i / FPS).save(f + '.t', 'JPEG', quality=95, subsampling=0); os.replace(f + '.t', f)
def tst(a): return frame(*a)
def audio():
    sys.path.insert(0, os.path.join(ROOT, 'audio')); import sound as S
    from sound import add, pad, pluck, bass, kick, clap, hat, reverb, impact, whoosh, riser, shimmer, buf, T, SR
    from scipy.io import wavfile
    AU = os.path.join(ROOT, 'audio'); st = lambda s: s if s.ndim == 2 else np.stack([s, s], 1)
    def el(n, d):
        w = f'{OUT}/{n}.wav'; subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', f'{AU}/el/{n}.mp3', '-ar', str(SR), '-ac', '2', '-c:a', 'pcm_f32le', w], check=True); a = wavfile.read(w)[1].astype(np.float64)[:T(d)]; a /= max(1e-6, np.abs(a).max()); k = min(len(a), T(.2)); a[-k:] *= np.linspace(1, 0, k)[:, None]; return a
    mu = buf(L + 6); q = .3125; bar = 8 * q; CH = [(43, [62, 67, 71, 74]), (38, [62, 66, 69, 74]), (40, [64, 67, 71, 76]), (36, [64, 67, 72, 76])]; k = 0; t0 = 4.6 - bar * 2 + .4; ME = [[86, 0, 83, 0, 79, 0, 81, 83], [81, 0, 0, 78, 0, 0, 74, 0], [79, 0, 83, 0, 88, 0, 86, 83], [84, 0, 0, 83, 0, 79, 0, 0]]   # G · D · Em · C, 96/min
    add(mu, pad([55, 62, 67], 2.4, .6), 0, .4)
    while t0 < L - .5:
        r, n = CH[k % 4]; v = 4.5 < t0 < TEND - 1.2; add(mu, pad([m - 12 for m in n], bar + 1., .9), max(0, t0), .55)
        for j, m in enumerate([0, 1, 2, 3, 2, 1, 2, 3]): t0 + j * q > 0 and add(mu, st(pluck(n[m], 1.6)), t0 + j * q, .24 if j % 2 == 0 else .17, (-.3, .3)[j % 2])
        for j, m in enumerate(ME[k % 4]): m and t0 + j * q > 0 and add(mu, st(pluck(m, 2.2)), t0 + j * q, .26, .1)
        if v:
            for j in (0, 3, 4, 6): add(mu, st(bass(r - (12 if r > 44 else 0), q * 1.3)), t0 + j * q, .38)
            for j in (0, 4): add(mu, st(kick()), t0 + j * q, .42)
            for j in (2, 6): add(mu, st(clap()), t0 + j * q, .13)
            for j in range(8): add(mu, st(hat()), t0 + j * q, .13 if j % 2 else .07)
        elif t0 > 0: add(mu, st(bass(r - (12 if r > 44 else 0), bar * .9)), t0, .25)
        t0 += bar; k += 1
    mu = reverb(mu, 2.6, wet=.28)[:T(L)]; mu[-T(1.6):] *= np.linspace(1, 0, T(1.6))[:, None]; fx = buf(L + 6); pf = el('papierflug', 1.4); g = int(np.abs(pf).max(1).argmax()) / SR
    for t, v, p in ((.5, .16, -.3), (4.5, .5, -.4), (5.0, .35, .3), (6.7, .30, 0), (10.9, .45, .4), (15.9, .5, -.5), (17.0, .35, -.4), (22.0, .25, -.4), (TEND + .8, .4, 0)): add(fx, pf, max(0, t - g), v, p)
    add(fx, whoosh(1.3, .5, 200, 1800), 6.1, .22); add(fx, el('garage', 2.5), E.TO, .28); add(fx, st(shimmer(3)), 12.4, .3); add(fx, el('papierland', .9), 23.75, .30)
    add(fx, st(riser(1.5)), TEND - 1.5, .16); add(fx, reverb(st(impact(.8)), 2.5, wet=.35), TEND, .42); add(fx, st(shimmer(3)), TEND, .5)
    V = f'{AU}/vo/raw_%s.wav'; S.mix(L, mu, fx[:T(L)], [(V % n, t, 1) for n, t in (('xh1', .8), ('xh2', 5.2), ('xh3', 10.2), ('xh4', 13.8), ('xh5', 17.1), ('xh6', 22.6), ('09', TEND + .6), ('10', TEND + 3.0))], f'{OUT}/a.wav')
if __name__ == '__main__':
    m = sys.argv[1]
    from multiprocessing import Pool
    if m == 'plan': plan([(f'p_{i:05d}', i / FPS) for i in range(round((TEND + 2.2) * FPS))], 'plan.json')
    elif m == 'test':
        ts = [float(q) for q in sys.argv[2].split(',')]; J = [(t, f't_{t}') for t in ts]; plan([(n, t) for t, n in J], 'plan_test.json'); subprocess.run(['node', f'{HERE}/flieger.cjs', 'test'], check=True); s = Image.new('RGB', (405 * 5, 720 * ((len(ts) + 4) // 5)))
        with Pool(4) as p:
            for j, im in enumerate(p.imap(tst, J)): s.paste(im.resize((405, 720), Image.LANCZOS), (j % 5 * 405, j // 5 * 720))
        s.save(sys.argv[3])
    elif m == 'audio': audio()
    else:
        with Pool(4) as p: p.map(one, range(round(L * FPS)), chunksize=12)
        audio(); subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-framerate', str(FPS), '-i', f'{OUT}/f%05d.jpg', '-i', f'{OUT}/a.wav', '-c:v', 'libx264', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '17', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{OUT}/s.mp4'], check=True); print('FILM DONE')

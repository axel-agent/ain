# Werbefilm „Zunehmen erlaubt“ (30.12.2026): riesige Personenwaage in der echten Halle, der Betrieb nimmt zu, die Anzeige steigt bis ca. 150 m²; danach „+ Büro“, „+ Tor“, „7 Einheiten“
# erst: node film/waage.cjs k 4 .95 (k=0..3); dann python3 film/film10.py all | test 1,2 out.jpg | audio
import sys, os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import film8 as E
from scipy.interpolate import PchipInterpolator
A = E.A; ROOT = A.ROOT; OUT = os.path.join(HERE, '..', 'out', 'film10'); E.BD = os.path.join(HERE, '..', 'out', 'waage'); os.makedirs(OUT, exist_ok=True); W, H, FPS = 1080, 1920, 24
Z = [3.6, 4.5, 5.4, 6.3, 7.2, 8.7]; TEND, L = 28.6, 37.2; E.TO, E.TE = 15.7, 18.3; sm = E.sm                                                        # Aufschläge auf der Waage; Tor fährt auf
SH = [(0, 12.2, 'waage', (0, 0, 0), (0, 0, 0), 0, 0), (12.2, 15.2, 'galerie', (785, 1330, 1580), (790, 900, 1500), .16, 30), (15.2, 19.0, 'innen@', (560, 1010, 1960), (520, 990, 1500), 0, 0), (19.0, 23.8, 'buero', (1350, 890, 1720), (2750, 930, 1640), .06, 30), (23.8, TEND, 'abend', (700, 1290, 2060), (735, 1310, 1620), .20, 0)]
TX = [(.5, 3.1, 'Vorsatz 2027:', 'abnehmen?'), (10.0, 12.0, 'Zunehmen erlaubt!', 'An Platz: ca. 150 m²'), (12.6, 15.0, '+ Büro', 'oben, mit WC'), (15.6, 18.8, '+ Großes Sektionaltor', 'und Fußbodenheizung'), (19.5, 23.6, '7 Einheiten', 'direkt an der Stadtgrenze von Klagenfurt'), (24.4, TEND, 'Vorsatz 2027:', 'mehr Platz.')]
A.SH, A.TX, A.TEND, A.L = SH, TX, TEND, L; _g = A.grade; _l = E.lies; _r = (np.clip((2640 - np.arange(2760, dtype=np.float32)) / 700, 0, 1) ** 1.2)[:, None, None]
def lies(f): a = _l(f); return a * _r if f.endswith('_s.png') else a                # Spiegelung läuft nach vorne weich aus
E.lies = lies
KA = PchipInterpolator([0, 2.6, 4.0, 6.5, 8.6, 9.6, 12.3], np.float32([[560, 1745, 1060], [562, 1740, 1010], [590, 1620, 1420], [604, 1500, 1780], [604, 1490, 1800], [606, 1530, 1660], [606, 1535, 1600]]))
def base(t):
    i = next(j for j, s in enumerate(SH) if s[0] <= t < s[1])
    if i == 0: d = min([t - z for z in Z[:5] if t >= z], default=9); cx, cy, h = KA(t); x, _ = E.crop(E.domino(min(299, round(t * FPS))), cx, cy + 6 * np.exp(-d * 9) * np.sin(d * 60), h, t)
    elif i == 2: a, b, _, P, Q, *_ = SH[2]; k = A.ease((t - a) / (b - a)); x, _ = E.crop(E.bild_innen(t), *[p + (q - p) * k for p, q in zip(P, Q)], t)
    else: x = A.shot(i, t)
    return i, _g(x, i)
def frame(t):
    if t >= TEND: im = A.endcard('s', (t - TEND) / (L - TEND)); k = (t - TEND) / .5; return im if k >= 1 else Image.blend(frame(TEND - .001), im, k)
    i, x = base(t); s = max((min(1, max(0, (t - a) / .5)) * min(1, max(0, (b - t) / .3 if b < TEND else 1)) for a, b, *_ in TX), default=0); x = x * (1 - A.SC * s)
    x = x + np.random.default_rng(int(t * FPS) + 7).standard_normal((H, W, 1)).astype(np.float32) * .008; x = x * min(1, .35 + t / .4)
    im = A.super_(Image.fromarray((x[..., ::-1].clip(0, 1) * 255).astype(np.uint8)), t); d = ImageDraw.Draw(im, 'RGBA'); q = 'Visualisierung auf Basis echter Fotos' + (' · Einrichtung: Beispiel' if t < 12.2 else '')
    d.text((541, 1770), q, font=A.F('Medium', 27), fill=(0, 0, 0, 120), anchor='mm'); d.text((540, 1768), q, font=A.F('Medium', 27), fill=(255, 255, 255, 190), anchor='mm'); return im
def one(i):
    f = f'{OUT}/f{i:05d}.jpg'
    if not os.path.exists(f): frame(i / FPS).save(f + '.t', 'JPEG', quality=95, subsampling=0); os.replace(f + '.t', f)
def audio():
    sys.path.insert(0, os.path.join(ROOT, 'audio')); import sound as S
    from sound import add, pad, pluck, bass, kick, clap, hat, reverb, impact, whoosh, riser, shimmer, buf, T, SR
    from scipy.io import wavfile
    AU = os.path.join(ROOT, 'audio'); st = lambda s: s if s.ndim == 2 else np.stack([s, s], 1)
    def el(n, d, trim=True):
        w = f'{OUT}/{n}.wav'; subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', f'{AU}/el/{n}.mp3', '-ar', str(SR), '-ac', '2', '-c:a', 'pcm_f32le', w], check=True); a = wavfile.read(w)[1].astype(np.float64); a /= max(1e-6, np.abs(a).max()); a = a[max(0, int(np.argmax(np.abs(a).max(1) > .15)) - 200) if trim else 0:][:T(d)]; k = min(len(a), T(.2)); a[-k:] *= np.linspace(1, 0, k)[:, None]; return a
    mu = buf(L + 6); q = .225; bar = 8 * q; CH = [(41, [60, 65, 69, 72]), (38, [62, 65, 69, 74]), (46, [62, 65, 70, 74]), (36, [60, 64, 67, 72])]; k = 0; t0 = 1.8 - bar        # F · Dm · B · C, 133/min mit Schwung; Aufschläge liegen auf der Zählzeit
    while t0 < L - .5:
        r, n = CH[k % 4]; v = 3.5 < t0 < TEND - .5; add(mu, pad([m - 12 for m in n], bar + .8, .9), max(0, t0), .40)
        for j, m in enumerate([0, None, 2, 3, None, 2, 1, 3]):
            if m is not None and t0 + j * q >= 0: add(mu, st(pluck(n[m] + 12, 1.1)), t0 + j * q + (.03 if j % 2 else 0), .26 if j % 2 == 0 else .20, (-.3, .3)[j % 2])
        for j in (2, 6): t0 + j * q >= 0 and [add(mu, st(pluck(m, .6)), t0 + j * q, .12, .15) for m in n[:3]]
        if v:
            for j in (0, 3, 4, 7): add(mu, st(bass(r - (12 if r > 44 else 0) + (7 if j == 7 else 0), q * 1.4)), t0 + j * q, .42)
            for j in (0, 4): add(mu, st(kick()), t0 + j * q, .50)
            for j in (2, 6): add(mu, st(clap()), t0 + j * q, .20)
            for j in range(8): add(mu, st(hat()), t0 + j * q + (.03 if j % 2 else 0), .15 if j % 2 else .08)
        elif t0 >= 0: add(mu, st(bass(r - (12 if r > 44 else 0), q * 2)), t0, .30)
        t0 += bar; k += 1
    mu = reverb(mu, 1.8, wet=.18)[:T(L)]; mu[-T(1.4):] *= np.linspace(1, 0, T(1.4))[:, None]; fx = buf(L + 6); ka, re, ki, wa = el('karton', .9), el('regal', .9), el('kippe', .7), el('waage', .7)
    add(fx, wa, .5, .22)
    for z, s_, g_ in zip(Z, (ka, re, ka, ka, ka, ki), (.5, .45, .5, .5, .5, .30)): add(fx, whoosh(.5, .8, 200, 1500), z - .42, .14); add(fx, s_, z - .01, g_)
    for z in Z[:5]: add(fx, st(impact(.4)), z, .20)
    add(fx, wa, Z[5] + .9, .5); add(fx, st(shimmer(2.5)), Z[5] + .95, .45); add(fx, reverb(st(impact(.7)), 2, wet=.35), Z[5] + .9, .3)
    add(fx, el('garage', 2.7, False), E.TO, .30)
    for a, *_ in SH[1:]: add(fx, whoosh(.7, .6, 200, 2200), a - .42, .16)
    add(fx, st(riser(1.5)), TEND - 1.5, .2); add(fx, reverb(st(impact(.9)), 2.5, wet=.35), TEND, .5); add(fx, st(shimmer(3)), TEND, .5)
    V = f'{AU}/vo/raw_%s.wav'; S.mix(L, mu, fx[:T(L)], [(V % n, t, 1) for n, t in (('xi1', .5), ('xi2', 3.9), ('xi3', 9.75), ('xi4', 12.8), ('xi5', 15.9), ('xi6', 19.4), ('xi7', 24.4), ('09', TEND + .6), ('10', TEND + 3.0))], f'{OUT}/a.wav')
if __name__ == '__main__':
    m = sys.argv[1]
    from multiprocessing import Pool
    if m == 'test':
        ts = [float(q) for q in sys.argv[2].split(',')]; s = Image.new('RGB', (405 * 5, 720 * ((len(ts) + 4) // 5)))
        with Pool(4) as p:
            for j, im in enumerate(p.imap(frame, ts)): s.paste(im.resize((405, 720), Image.LANCZOS), (j % 5 * 405, j // 5 * 720))
        s.save(sys.argv[3])
    elif m == 'audio': audio()
    else:
        with Pool(4) as p: p.map(one, range(round(L * FPS)), chunksize=12)
        audio(); subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-framerate', str(FPS), '-i', f'{OUT}/f%05d.jpg', '-i', f'{OUT}/a.wav', '-c:v', 'libx264', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '17', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{OUT}/s.mp4'], check=True); print('FILM DONE')

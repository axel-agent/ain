# Werbefilm „Drei Betriebe, eine Halle“ (27.12.2026): in der echten Halle richten sich nacheinander Onlineshop, Elektriker und Installateur ein (betrieb.html/.cjs)
# erst: node film/betrieb.cjs k 4 (k=0..3); dann python3 film/film7.py all | test 1,2 out.jpg | audio | held
import sys, os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import film1 as A
ROOT = A.ROOT; OUT = os.path.join(HERE, '..', 'out', 'film7'); BD = os.path.join(HERE, '..', 'out', 'betrieb'); os.makedirs(OUT, exist_ok=True); W, H, FPS = 1080, 1920, 24; TEND, L = 31.6, 40.2
SH = [(0, 17.4, 'mitte@', (600, 1290, 1900), (612, 1345, 1650), 0, 0), (17.4, 21.0, 'galerie', (785, 1330, 1580), (790, 900, 1500), .16, 30), (21.0, 24.2, 'tor', (690, 1330, 2060), (740, 1330, 1640), .22, 0),
      (24.2, 28.6, 'buero', (1350, 890, 1720), (2750, 930, 1640), .06, 30), (28.6, TEND, 'abend', (700, 1290, 2060), (735, 1310, 1720), .20, 0)]
TX = [(3.3, 7.3, 'Onlineshop', 'Lager und Versand'), (7.9, 11.9, 'Elektriker', 'Material und Werkstatt'), (12.5, 16.6, 'Installateur', 'Rohre, Speicher, Ersatzteile'), (17.9, 20.8, 'Oben dein Büro', 'mit WC'), (21.4, 24.0, 'Großes Sektionaltor', '+ Fußbodenheizung'), (24.7, 28.4, '7 Einheiten', 'je ca. 150 m²'), (29.0, TEND, 'Und dein Betrieb?', 'Platz genug wäre da.')]
A.SH, A.TX, A.TEND, A.L = SH, TX, TEND, L; T_ = [0.]; _s = A.src; _g = A.grade
def lies(f): a = cv2.imread(f, -1).astype(np.float32) / 255; a[..., :3] *= a[..., 3:]; return cv2.resize(a, (1848, 2760), interpolation=cv2.INTER_CUBIC).clip(0, 1)
def einrichten(x, i, d=None):
    """3D-Einrichtung in das Hallenfoto: Spiegelung im Boden, Farben und Licht ans Foto angeglichen"""
    d = d or BD; f = f'{d}/b_{i}' if isinstance(i, str) else f'{d}/b_{i:04d}'
    if not os.path.exists(f + '.png'): return x
    a, b = lies(f + '.png'), lies(f + '_s.png'); y = x.copy(); z = y[480:3240]; b = cv2.GaussianBlur(b, (0, 0), sigmaX=6, sigmaY=20); fa = (1 - np.clip((np.arange(2760, dtype=np.float32) - 1650) / 900, 0, .8))[:, None, None] * .30
    z = z * (1 - b[..., 3:] * fa) + b[..., :3] * fa; c = a[..., :3]; l = (c @ np.array([.114, .587, .299], np.float32))[..., None]; c = l + (c - l) * .80; c = c * np.array([.90, .885, .885], np.float32); c = c - .16 * c * (1 - c / np.maximum(a[..., 3:], 1e-3)); c = cv2.GaussianBlur(c, (0, 0), .9); al = cv2.GaussianBlur(a[..., 3], (0, 0), .9)[..., None]
    y[480:3240] = z * (1 - al) + c; return y
def src(n):
    if n != 'mitte@': return _s(n)
    im, d = _s('mitte'); return einrichten(im, round(T_[0] * FPS)), d
A.src = src
def base(t): T_[0] = t; i = next(j for j, s in enumerate(SH) if s[0] <= t < s[1]); return i, _g(A.shot(i, t), i)
def beben(t): return sum(np.exp(-(t - q) * 16) * np.sin((t - q) * 90) for q in EIN if 0 <= t - q < .3)
EIN = [3 + 4.6 * s + .2875 * k + .26 for s, m in ((0, 8), (1, 7), (2, 7)) for k in range(m)]
def frame(t):
    if t >= TEND:
        T_[0] = TEND - .01; im = A.endcard('s', (t - TEND) / (L - TEND)); k = (t - TEND) / .5; return im if k >= 1 else Image.blend(frame(TEND - .001), im, k)
    i, x = base(t)
    if i == 0 and abs(b := beben(t)) > .02: x = cv2.warpAffine(x, np.float32([[1, 0, 0], [0, 1, 1.6 * b]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    s = max((min(1, max(0, (t - a) / .5)) * min(1, max(0, (b - t) / .3 if b < TEND else 1)) for a, b, *_ in TX), default=0); x = x * (1 - A.SC * s)
    x = x + np.random.default_rng(int(t * FPS) + 7).standard_normal((H, W, 1)).astype(np.float32) * .008; x = x * min(1, .35 + t / .4)
    im = A.super_(Image.fromarray((x[..., ::-1].clip(0, 1) * 255).astype(np.uint8)), t); d = ImageDraw.Draw(im, 'RGBA'); q = 'Visualisierung auf Basis echter Fotos' + (' · Einrichtung: Beispiel' if 3 <= t < 17.4 else '')
    d.text((541, 1770), q, font=A.F('Medium', 27), fill=(0, 0, 0, 120), anchor='mm'); d.text((540, 1768), q, font=A.F('Medium', 27), fill=(255, 255, 255, 190), anchor='mm'); return im
def one(i):
    f = f'{OUT}/f{i:05d}.jpg'
    if not os.path.exists(f): frame(i / FPS).save(f + '.t', 'JPEG', quality=95, subsampling=0); os.replace(f + '.t', f)
def audio():
    sys.path.insert(0, os.path.join(ROOT, 'audio')); import sound as S
    from sound import add, pad, pluck, bass, kick, clap, hat, reverb, impact, whoosh, riser, shimmer, buf, T, SR
    from scipy.io import wavfile
    AU = os.path.join(ROOT, 'audio'); st = lambda s: s if s.ndim == 2 else np.stack([s, s], 1)
    def el(n): w = f'{OUT}/{n}.wav'; subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', f'{AU}/el/{n}.mp3', '-ar', str(SR), '-ac', '2', '-c:a', 'pcm_f32le', w], check=True); a = wavfile.read(w)[1].astype(np.float64); a /= max(1e-6, np.abs(a).max()); s = max(0, int(np.argmax(np.abs(a).max(1) > .15)) - 200); a = a[s:]; k = min(len(a), T(.25)); a[-k:] *= np.linspace(1, 0, k)[:, None]; return a
    mu = buf(L + 6); q = .2875; bar = 8 * q; CH = [(40, [64, 68, 71, 76]), (47, [63, 66, 71, 75]), (49, [64, 68, 73, 76]), (45, [64, 69, 73, 76])]; t0 = 3 - bar; k = 3      # E · H · C#m · A, Viertel = 104/min
    add(mu, pad([52, 59, 64], 3.4, .6), 0, .6)
    while t0 < L - .5:
        r, n = CH[k % 4]; v = 3 <= t0 + .01 < TEND - .2; add(mu, pad([m - 12 for m in n], bar + 1., .8), t0, .5)
        for j, m in enumerate([0, 2, 3, 1, 2, 3, 1, 2]): add(mu, st(pluck(n[m] + (12 if j in (2, 5) else 0), 1.5)), t0 + j * q, .28 if j % 2 == 0 else .19, (-.3, .3)[j % 2])
        if v:
            for j in (0, 3, 4, 6): add(mu, st(bass(r - (12 if r > 44 else 0), q * 1.3)), t0 + j * q, .42)
            for j in (0, 4): add(mu, st(kick()), t0 + j * q, .50)
            for j in (2, 6): add(mu, st(clap()), t0 + j * q, .16)
            for j in range(8): add(mu, st(hat()), t0 + j * q, .16 if j % 2 else .08)
        else: add(mu, st(bass(r - (12 if r > 44 else 0), bar * .9)), t0, .26)
        t0 += bar; k += 1
    mu = reverb(mu, 2.2, wet=.22)[:T(L)]; mu[-T(1.6):] *= np.linspace(1, 0, T(1.6))[:, None]
    fx = buf(L + 6); ka, re = el('karton'), el('regal'); r = np.random.default_rng(3)
    for j, e in enumerate(EIN): s = re if j in (0, 1, 2, 3, 8, 9, 10, 14, 15, 16, 17) else ka; add(fx, s[:T(.8)], e - .01, .20 if s is re else .32, float(r.uniform(-.4, .4)))
    for e in (7.45, 12.05, 16.8): add(fx, whoosh(.7, .5, 250, 3000), e - .1, .30)
    for a, *_ in SH[1:]: add(fx, whoosh(.7, .6, 200, 2200), a - .42, .16)
    add(fx, st(riser(1.4)), 1.6, .16); add(fx, st(riser(1.5)), TEND - 1.5, .2); add(fx, reverb(st(impact(.9)), 2.5, wet=.35), TEND, .5); add(fx, st(shimmer(3)), TEND, .5)
    V = f'{AU}/vo/raw_%s.wav'; S.mix(L, mu, fx[:T(L)], [(V % n, t, 1) for n, t in (('xf1', .45), ('xf2', 3.35), ('xf3', 7.95), ('xf4', 12.6), ('xf5', 17.8), ('xf6', 21.5), ('xf7', 24.6), ('xf8', 29.1), ('09', TEND + .6), ('10', TEND + 3.0))], f'{OUT}/a.wav')
if __name__ == '__main__':
    m = sys.argv[1]
    from multiprocessing import Pool
    if m == 'test':
        ts = [float(q) for q in sys.argv[2].split(',')]; s = Image.new('RGB', (405 * 5, 720 * ((len(ts) + 4) // 5)))
        with Pool(4) as p:
            for j, im in enumerate(p.imap(frame, ts)): s.paste(im.resize((405, 720), Image.LANCZOS), (j % 5 * 405, j // 5 * 720))
        s.save(sys.argv[3])
    elif m == 'held': cv2.imwrite(f'{HERE}/fertig/held_betrieb.jpg', einrichten(_s('mitte')[0], int(sys.argv[2]))[620:3100] * 255, [1, 94])
    elif m == 'audio': audio()
    else:
        with Pool(4) as p: p.map(one, range(round(L * FPS)), chunksize=12)
        audio(); subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-framerate', str(FPS), '-i', f'{OUT}/f%05d.jpg', '-i', f'{OUT}/a.wav', '-c:v', 'libx264', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '17', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{OUT}/s.mp4'], check=True); print('FILM DONE')

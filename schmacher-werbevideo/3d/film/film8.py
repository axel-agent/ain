# Werbefilm „Der kleine Anstoß“ (28.12.2026): ein Handy läutet, der erste Karton kippt, Kettenreaktion ANRUF → TERMIN → HANDSCHLAG → SCHLÜSSEL → EINZUG, dann fährt das Sektionaltor hoch
# erst: node film/domino.cjs k 4 1.3 (k=0..3), python3 film/tor_auf.py; dann python3 film/film8.py all | test 1,2 out.jpg | audio | held
import sys, os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import film1 as A, tor_auf as TA
from scipy.interpolate import PchipInterpolator
ROOT = A.ROOT; OUT = os.path.join(HERE, '..', 'out', 'film8'); BD = os.path.join(HERE, '..', 'out', 'domino'); os.makedirs(OUT, exist_ok=True); W, H, FPS = 1080, 1920, 24
Z = [3, 3.960, 4.883, 5.807, 6.730, 8.229]                                                     # Beginn jedes Kippens, letzter Aufschlag
TO, TE, TEND, L = 10.3, 13.2, 27.2, 35.8                                                        # Tor fährt auf
SH = [(0, 9.7, 'domino', (0, 0, 0), (0, 0, 0), 0, 0), (9.7, 14.4, 'innen@', (560, 1010, 1960), (520, 990, 1500), 0, 0), (14.4, 18.2, 'galerie', (785, 1330, 1580), (790, 900, 1500), .16, 30), (18.2, 22.8, 'buero', (1350, 890, 1720), (2750, 930, 1640), .06, 30), (22.8, TEND, 'abend', (700, 1290, 2060), (735, 1310, 1620), .20, 0)]
TX = [(10.6, 14.2, 'Tor auf!', 'Großes Sektionaltor'), (14.9, 18.0, 'Halle + Büro + Lager', 'je ca. 150 m², mit Fußbodenheizung'), (18.7, 22.6, '7 Einheiten', 'direkt an der Stadtgrenze von Klagenfurt'), (23.4, TEND, 'Ruf an.', 'Der Rest kommt ins Rollen.')]
A.SH, A.TX, A.TEND, A.L = SH, TX, TEND, L; T_ = [0.]; _s = A.src; _g = A.grade; _c = {}; sm = lambda k: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, k)))
KA = PchipInterpolator([0, 2.9, 4.2, 5.6, 7.2, 8.3, 9.8], np.float32([[572, 1795, 920], [574, 1785, 870], [594, 1735, 1020], [600, 1650, 1260], [610, 1560, 1540], [625, 1520, 1660], [630, 1510, 1690]]))
def lies(f): a = cv2.imread(f, -1).astype(np.float32) / 255; a[..., :3] *= a[..., 3:]; return cv2.resize(a, (1848, 2760), interpolation=cv2.INTER_AREA)
def domino(i):
    x = _c.setdefault('m', cv2.imread(f'{HERE}/fertig/mitte.jpg').astype(np.float32) / 255); a, b = lies(f'{BD}/b_{i:04d}.png'), lies(f'{BD}/b_{i:04d}_s.png'); y = x.copy(); z = y[480:3240]; b = cv2.GaussianBlur(b, (0, 0), sigmaX=6, sigmaY=20)
    z = z * (1 - b[..., 3:] * .30) + b[..., :3] * .30; c = a[..., :3]; l = (c @ np.array([.114, .587, .299], np.float32))[..., None]; c = (l + (c - l) * .92) * np.array([.86, .86, .87], np.float32); y[480:3240] = z * (1 - a[..., 3:]) + c; return y
def staub(x, t, M):
    """Staub beim Aufschlag des großen Kartons"""
    d = t - Z[5]
    if not 0 < d < 1.6: return x
    r = np.random.default_rng(4).random((70, 6)); lay = np.zeros((H // 4, W // 4), np.float32); e = 1 - np.exp(-d * 3.2)
    for p in r:
        px = 640 + 720 * p[0] + (p[0] - .5) * 520 * e; py = 2440 - 70 * p[1] - 130 * p[2] * e; q = (np.float32([px, py]) - M[0]) / M[1] / 4 + np.float32([W, H]) / 8; cv2.circle(lay, (int(q[0]), int(q[1])), int((10 + 46 * p[3] * e) / M[1] / 2.2) + 1, float(.10 + .16 * p[4]), -1, cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay.clip(0, .6), (0, 0), 9); lay = cv2.resize(lay, (W, H))[..., None] * min(1, d / .08) * (1 - d / 1.6) ** 1.4; return x * (1 - lay) + np.array([.80, .85, .88], np.float32) * lay
def bild_innen(t):
    """echte Halle von innen: Torblatt fährt nach oben aus dem Bild der Öffnung, Tageslicht fällt herein"""
    if 'i' not in _c:
        _c['i'] = [cv2.imread(f'{HERE}/fertig/{n}').astype(np.float32) / 255 for n in ('innen.jpg', 'innen_aussen.jpg')]; u_ = _c['i'][1]; l = u_.mean(2, keepdims=True); _c['i'][1] = (l + (u_ - l) * .62) * np.array([.97, 1, 1.02], np.float32); _c['t'] = cv2.imread(f'{HERE}/fertig/innen_tor.png', -1).astype(np.float32) / 255
        m = np.zeros((4000, 1848), np.uint8); cv2.fillPoly(m, [np.int32(TA.QT)], 255); _c['im'] = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None].astype(np.float32) / 255
        Y, X = np.mgrid[0:4000:4, 0:1848:4].astype(np.float32); u = (Y - 1725) / 1500; bo = np.where(u > 0, np.exp(-u * 2.2) * (1 / (1 + np.exp((np.abs(X - 640 - 60 * u) - 400 - 460 * u) / (18 + 130 * u.clip(0))))), 0); _c['bo'] = cv2.resize(cv2.GaussianBlur(bo.astype(np.float32), (0, 0), 3), (1848, 4000))[..., None]
    a, au = _c['i']; o = sm((t - TO) / (TE - TO)); o = o * .93; y = a.copy(); tb = np.zeros((TA.GH, TA.GW, 4), np.float32); k = int(round(o * TA.GH)); g = _c['t']; g = g.copy(); g[..., :3] *= g[..., 3:]; tb[:TA.GH - k] = cv2.warpAffine(g, np.float32([[1, 0, 0], [0, 1, -o * TA.GH]]), (TA.GW, TA.GH))[:TA.GH - k]
    if k: tb[max(0, TA.GH - k - 5):TA.GH - k] = [.05, .05, .05, 1]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [TA.GW, 0], [TA.GW, TA.GH], [0, TA.GH]]), TA.QT); T = cv2.warpPerspective(tb, M, (1848, 4000), flags=cv2.INTER_LINEAR); m = _c['im'] * sm((t - TO) / .06); v = (au * (.94 - .02 * o)) * (1 - T[..., 3:]) + T[..., :3]; y = y * (1 - m) + v * m
    y = y * (1 + .10 * o) + _c['bo'] * o * np.array([.075, .10, .12], np.float32); return y
def crop(im, cx, cy, h, t):
    g = 1.428; s = h * g / H; cx, cy = cx * g + s * (2.2 * np.sin(t * 1.7) + 1.3 * np.sin(t * 2.9 + 1)), cy * g + s * (2 * np.sin(t * 1.3 + 2) + 1.2 * np.sin(t * 3.3)); M = np.float32([[1 / s, 0, W / 2 - cx / s], [0, 1 / s, H / 2 - cy / s]]); return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC if s < 1.1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE).clip(0, 1.3), (np.float32([cx, cy]), s)
def base(t):
    i = next(j for j, s in enumerate(SH) if s[0] <= t < s[1])
    if i == 0:
        cx, cy, h = KA(t); d = t - Z[5]; cy += 9 * np.exp(-d * 9) * np.sin(d * 60) if d > 0 else 0; x, M = crop(domino(min(236, round(t * FPS))), cx, cy, h, t); x = staub(x, t, M)
    elif i == 1: a, b, _, P, Q, *_ = SH[1]; k = A.ease((t - a) / (b - a)); x, _ = crop(bild_innen(t), *[p + (q - p) * k for p, q in zip(P, Q)], t); o = sm((t - TO) / (TE - TO)); hi = cv2.GaussianBlur(cv2.resize(np.clip(x - .74, 0, 1), (270, 480)), (0, 0), 22); x = x + cv2.resize(hi, (W, H)) * .42 * o
    else: x = A.shot(i, t)
    return i, _g(x, i)
def frame(t):
    if t >= TEND: im = A.endcard('s', (t - TEND) / (L - TEND)); k = (t - TEND) / .5; return im if k >= 1 else Image.blend(frame(TEND - .001), im, k)
    i, x = base(t); s = max((min(1, max(0, (t - a) / .5)) * min(1, max(0, (b - t) / .3 if b < TEND else 1)) for a, b, *_ in TX), default=0); x = x * (1 - A.SC * s)
    x = x + np.random.default_rng(int(t * FPS) + 7).standard_normal((H, W, 1)).astype(np.float32) * .008; x = x * min(1, .35 + t / .4)
    im = A.super_(Image.fromarray((x[..., ::-1].clip(0, 1) * 255).astype(np.uint8)), t); d = ImageDraw.Draw(im, 'RGBA'); q = 'Visualisierung auf Basis echter Fotos'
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
    mu = buf(L + 6); q = .30; bar = 8 * q; CH = [(38, [62, 66, 69, 74]), (45, [61, 64, 69, 73]), (47, [62, 66, 71, 74]), (43, [62, 67, 71, 74])]; k = 0; t0 = Z[5]            # D · A · Hm · G, 100/min: Einsatz genau beim Aufschlag
    add(mu, pad([50, 57, 62], 5, .5), 0, .45)
    for j, z in enumerate(Z[:5]): add(mu, st(pluck([62, 66, 69, 74, 78][j], 2.4)), z, .42); add(mu, st(pluck([50, 54, 57, 62, 66][j], 2.4)), z, .30)
    for j, z in enumerate(Z[1:5]): add(mu, pad([[50, 57], [50, 57, 62], [54, 57, 62], [57, 62, 66]][j], 1.8, .7), z, .35)
    while t0 < L - .5:
        r, n = CH[k % 4]; v = t0 < TEND - .3; add(mu, pad([m - 12 for m in n], bar + 1., .8), t0, .5)
        for j, m in enumerate([0, 2, 3, 1, 2, 3, 1, 2]): add(mu, st(pluck(n[m] + (12 if j in (2, 5) else 0), 1.5)), t0 + j * q, .28 if j % 2 == 0 else .19, (-.3, .3)[j % 2])
        if v:
            for j in (0, 3, 4, 6): add(mu, st(bass(r - (12 if r > 44 else 0), q * 1.3)), t0 + j * q, .42)
            for j in (0, 4): add(mu, st(kick()), t0 + j * q, .50)
            for j in (2, 6): add(mu, st(clap()), t0 + j * q, .16)
            for j in range(8): add(mu, st(hat()), t0 + j * q, .15 if j % 2 else .08)
        else: add(mu, st(bass(r - (12 if r > 44 else 0), bar * .9)), t0, .26)
        t0 += bar; k += 1
    mu = reverb(mu, 2.4, wet=.24)[:T(L)]; mu[-T(1.6):] *= np.linspace(1, 0, T(1.6))[:, None]; fx = buf(L + 6); ki = el('kippe', .8)
    add(fx, el('klingel', 1.4), 1.5, .30)
    for j, z in enumerate(Z[1:5]): add(fx, ki, z - .01, .30 + .10 * j); add(fx, whoosh(.6, .7, 150, 900), z - .45, .08 + .04 * j)
    add(fx, whoosh(1.3, .85, 100, 1200), Z[5] - 1.1, .35); add(fx, el('wumms', 2.0), Z[5] - .01, .85); add(fx, reverb(st(impact(1.)), 2.6, wet=.4), Z[5], .5)
    ga = el('garage', TE - TO + .2, False); add(fx, ga, TO, .32); add(fx, st(shimmer(3)), TO + 1.0, .3)
    for a, *_ in SH[2:]: add(fx, whoosh(.7, .6, 200, 2200), a - .42, .16)
    add(fx, st(riser(1.5)), TEND - 1.5, .2); add(fx, reverb(st(impact(.9)), 2.5, wet=.35), TEND, .5); add(fx, st(shimmer(3)), TEND, .5)
    V = f'{AU}/vo/raw_%s.wav'; S.mix(L, mu, fx[:T(L)], [(V % n, t, 1) for n, t in (('xg1', .3), ('xg2', 3.05), ('xg3', 4.0), ('xg4', 4.95), ('xg5', 6.95), ('xg7', 10.7), ('xg8', 14.8), ('xg9', 18.7), ('xg10', 23.3), ('09', TEND + .6), ('10', TEND + 3.0))], f'{OUT}/a.wav')
if __name__ == '__main__':
    m = sys.argv[1]
    from multiprocessing import Pool
    if m == 'test':
        ts = [float(q) for q in sys.argv[2].split(',')]; s = Image.new('RGB', (405 * 5, 720 * ((len(ts) + 4) // 5)))
        with Pool(4) as p:
            for j, im in enumerate(p.imap(frame, ts)): s.paste(im.resize((405, 720), Image.LANCZOS), (j % 5 * 405, j // 5 * 720))
        s.save(sys.argv[3])
    elif m == 'held': cv2.imwrite(f'{HERE}/fertig/held_domino.jpg', domino(int(sys.argv[2]))[620:3240] * 255, [1, 94])
    elif m == 'audio': audio()
    else:
        with Pool(4) as p: p.map(one, range(round(L * FPS)), chunksize=12)
        audio(); subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-framerate', str(FPS), '-i', f'{OUT}/f%05d.jpg', '-i', f'{OUT}/a.wav', '-c:v', 'libx264', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '17', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{OUT}/s.mp4'], check=True); print('FILM DONE')

# Werbefilm „Drohnenflug“: Bilder aus drohne_render.cjs -> Bewegungsunschärfe (optischer Fluss), Farblook, Texte, Ton, Abspann
import sys, os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import film1 as F1
SRC = os.path.join(HERE, '..', 'out', 'drohne'); OUT = os.path.join(HERE, '..', 'out', 'drohnef'); os.makedirs(OUT, exist_ok=True)
W, H, FPS, TEND, L = 1080, 1920, 24, 37.6, 46.2
F1.TEND, F1.L, F1.OUT = TEND, L, OUT
F1.TX = [(4.0, 8.2, '7 Einheiten', 'direkt an der Stadtgrenze von Klagenfurt'), (9.0, 12.4, 'Halle + Büro + Lager', 'alles in einer Einheit'), (21.3, 24.0, 'ca. 150 m²', '+ Fußbodenheizung'), (24.2, 26.2, 'Oben dein Büro', 'mit WC'), (33.6, TEND, 'Halle + Büro + Lager', 'zu vermieten')]
NOTE = '3D-Visualisierung · Umgebung symbolisch'
TS, BR = 6.5, ['s']   # bis TS ist das Schild an der Stirnseite im Bild: Russinov-Bilder mit neutralem Schild (OUTD=out/drohne_m QS=&sign=gpe)
def rd(i):
    m = f'{SRC}_m/f{i:05d}.jpg'; return cv2.imread(m if BR[0] == 'm' and os.path.exists(m) else f'{SRC}/f{i:05d}.jpg')
def raw(i):
    a = rd(i); j = i + 1 if os.path.exists(f'{SRC}/f{i + 1:05d}.jpg') else i - 1; b = rd(j); h, w = a.shape[:2]
    if b is not None:   # 180°-Verschluss: entlang der Bewegung mitteln
        g = [cv2.cvtColor(cv2.resize(q, (w // 3, h // 3), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for q in (a, b)]
        fl = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(g[0], g[1], None); fl = cv2.resize(cv2.GaussianBlur(cv2.blur(np.dstack([cv2.medianBlur(fl[..., c], 5) for c in (0, 1)]), (41, 41)), (0, 0), 16), (w, h)) * 3
        y, x = np.mgrid[0:h, 0:w].astype(np.float32); s = np.zeros(a.shape, np.float32); N = 7; am = float(np.interp(i / FPS, [19.8, 20.5, 21.3, 21.9, 26.6, 27.0, 28.0, 28.5], [.18, .02, .02, .18, .18, .03, .03, .18]))   # an der Torkante kaum Unschärfe
        for k in np.linspace(-am, am, N): s += cv2.remap(a, x + fl[..., 0] * np.float32(k), y + fl[..., 1] * np.float32(k), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        a = s / N
    x = cv2.resize(a.astype(np.float32), (W, H), interpolation=cv2.INTER_LANCZOS4) / 255
    return x + .35 * (x - cv2.GaussianBlur(x, (0, 0), 1.1))
def pic(t):
    x = F1.grade(raw(round(t * FPS)).clip(0, 1), 0); s = max(min(1, max(0, (t - a) / .5)) * min(1, max(0, (b - t) / .3 if b < TEND else 1)) for a, b, *_ in F1.TX)
    return x * (1 - F1.SC * s)
def frame(t, b='s'):
    if t >= TEND:
        if 'eb' not in F1._c: F1._c['eb'] = cv2.GaussianBlur(F1.grade(raw(round(TEND * FPS) - 1).clip(0, 1), 0), (0, 0), 14) * .40
        im = F1.endcard(b, (t - TEND) / (L - TEND)); k = (t - TEND) / .5; return im if k >= 1 else Image.blend(frame(TEND - .001 - .5 / FPS), im, k)
    x = pic(t) + np.random.default_rng(int(t * FPS) + 7).standard_normal((H, W, 1)).astype(np.float32) * .009
    im = F1.super_(Image.fromarray((x[..., ::-1].clip(0, 1) * 255).astype(np.uint8)), t); d = ImageDraw.Draw(im, 'RGBA'); f = F1.F('Medium', 27)
    d.text((541, 1770), NOTE, font=f, fill=(0, 0, 0, 120), anchor='mm'); d.text((540, 1768), NOTE, font=f, fill=(255, 255, 255, 190), anchor='mm'); return im
def one(a): i, b = a; BR[0] = b; frame(i / FPS, b).save(f'{OUT}/{b}{i:05d}.jpg', quality=95, subsampling=0)
def audio(b):
    sys.path.insert(0, os.path.join(HERE, '..', '..', 'audio')); import sound as S
    from sound import add, pad, pluck, bass, kick, clap, hat, reverb, impact, whoosh, riser, shimmer, buf, T, SR, lp, bp, rng
    st = lambda s: s if s.ndim == 2 else np.stack([s, s], 1); mu = buf(L + 4); bar = 2.2; CH = [(45, [57, 61, 64, 69]), (42, [57, 61, 66, 69]), (38, [57, 62, 66, 69]), (40, [56, 59, 64, 68])]; t0 = 0; k = 0
    while t0 < L - 1:
        r, n = CH[k % 4]; q = bar / 8; inn = 20.9 < t0 < 26.8; add(mu, pad([m - 12 for m in n], bar + 1.6, .9), t0, .7)
        for j, m in enumerate([0, 2, 3, 1, 2, 3, 1, 2]): add(mu, st(pluck(n[m] + 12 * (j in (2, 5)), 1.9)), t0 + j * q, .28 if j % 2 == 0 else .2, (-.35, .35)[j % 2])
        if 4 < t0 < TEND - .5 and not inn:
            for j in (0, 3, 6): add(mu, st(bass(r - 12, q * 1.7)), t0 + j * q, .5)
            for j in (0, 4): add(mu, st(kick()), t0 + j * q, .55)
            for j in (2, 6): add(mu, reverb(st(clap()), 1.2, wet=.3)[:T(1)], t0 + j * q, .16)
            for j in range(8): add(mu, st(hat()), t0 + j * q, .16 if j % 2 else .08)
        else: add(mu, st(bass(r - 12, bar * .9)), t0, .32)
        t0 += bar; k += 1
    mu = reverb(mu, 2.4, wet=.24)[:T(L)]; mu[-T(1.6):] *= np.linspace(1, 0, T(1.6))[:, None]
    fx = S.ambience(L, [(0, 21, 'morning'), (21, 27.8, 'interior'), (27.8, TEND, 'morning')]) * .45
    n = T(TEND); tt = np.arange(n) / SR   # Fahrtwind, folgt grob dem Tempo; in der Halle fast weg
    wind = bp(rng.standard_normal((n, 2)), 180, 1500) * np.interp(tt, [0, 3, 9, 12, 14.5, 17, 20.4, 21.4, 27, 28, 30.5, 34, TEND], [.05, .075, .06, .08, .085, .06, .06, .012, .012, .05, .085, .05, .03])[:, None]; fx[:n] += wind
    for a, g in [(14.1, .16), (20.6, .30), (24.6, .16), (27.4, .28), (30.2, .22)]: add(fx, whoosh(1.1, .55, 160, 1900), a, g)
    add(fx, st(riser(2.2)), 18.7, .14); add(fx, reverb(st(impact(.7)), 2.4, wet=.4), 20.9, .4); add(fx, st(riser(1.6)), TEND - 1.6, .2); add(fx, reverb(st(impact(.9)), 2.5, wet=.35), TEND, .5); add(fx, st(shimmer(3)), TEND, .55)
    V = os.path.join(HERE, '..', '..', 'audio', 'vo', 'raw_%s.wav'); p = '' if b == 's' else 'm'
    S.mix(L, mu, fx, [(V % i, t, 1) for i, t in [('dr1', .4), ('dr2', 3.1), ('dr3', 8.8), ('dr4', 17.7), ('dr5', 20.95), ('dr6', 26.25), ('dr7', 33.7), (p + '09', TEND + .6), (p + '10', TEND + 3)]], f'{OUT}/a_{b}.wav')
if __name__ == '__main__':
    if sys.argv[1] == 'test':
        ts = [float(q) for q in sys.argv[2].split(',')]; s = Image.new('RGB', (405 * 5, 720 * ((len(ts) + 4) // 5)))
        for j, t in enumerate(ts): BR[0] = 'm' if j % 2 else 's'; s.paste(frame(t, 'm' if j % 2 else 's').resize((405, 720), Image.LANCZOS), (j % 5 * 405, j // 5 * 720))
        s.save(sys.argv[3])
    elif sys.argv[1] == 'audio': [audio(b) for b in 'sm']
    else:
        from multiprocessing import Pool
        N = round(L * FPS); e = int(np.ceil(TEND * FPS)); J = [(i, 's') for i in range(N)] + [(i, 'm') for i in range(N) if i >= e or i < TS * FPS]
        with Pool(4) as p: p.map(one, J, chunksize=8)
        for b in 'sm':
            for i in range(N): l = f'{OUT}/v{b}{i:05d}.jpg'; os.path.lexists(l) and os.remove(l); os.symlink(f'{b if i >= e or i < TS * FPS else "s"}{i:05d}.jpg', l)
        ps = [subprocess.Popen(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-framerate', str(FPS), '-i', f'{OUT}/v{b}%05d.jpg', '-i', f'{OUT}/a_{b}.wav', '-c:v', 'libx264', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '17', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{OUT}/{b}.mp4']) for b in 'sm']
        assert all(q.wait() == 0 for q in ps); print('FILM DONE')

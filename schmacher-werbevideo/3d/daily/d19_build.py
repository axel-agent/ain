# „Akte Ebenthal“ – Krimi/Film noir: Kamerafahrt über die Ermittlerwand, rote Fäden, Enthüllung des Verdächtigen
# python3 d17_build.py [frames|audio|video|all]
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FR3D = os.path.join(HERE, '..', 'out', 'd19'); TT = os.path.join(HERE, 'd19_titles')
OUTF = os.path.join(HERE, '..', 'out', 'd19_comp'); os.makedirs(OUTF, exist_ok=True)
EXP = os.path.join(ROOT, 'export', 'daily', '2026-12-07'); os.makedirs(EXP, exist_ok=True)
PH = os.path.join(ROOT, 'referenz-fotos', 'stand-2026-12', 'aufgehuebscht')
FPS, W, H = 24, 1080, 1920
TEND, L = 46.4, 53.6
N3D = 288



sys.path.insert(0, HERE); from d19_layout import *
from PIL import ImageDraw
_tc = {}
def title(tid):
    if tid not in _tc:
        p = os.path.join(TT, tid + ('.jpg' if tid in ('bA', 'bB') else '.png'))
        _tc[tid] = Image.open(p).convert('RGB' if tid in ('bA', 'bB') else 'RGBA')
    return _tc[tid]
def alpha(t, a):
    if a >= 1: return t
    t = t.copy(); t.putalpha(t.getchannel('A').point(lambda v: int(v * a))); return t
def over(bg, tid, a=1.0):
    if a <= 0: return bg
    b = bg.convert('RGBA'); b.alpha_composite(alpha(title(tid), a)); return b.convert('RGB')
def env(t, a, b, fi=0.3, fo=0.3):
    if t < a or t > b: return 0
    return min(1, (t - a) / fi if fi else 1, (b - t) / fo if fo else 1)
def sm(k): k = min(1, max(0, k)); return k * k * (3 - 2 * k)

# Segmente: (Start, Ende, Item-Index oder None, Kamera Start (cx, cy, vw), Kamera Ende) in Brett-Koordinaten
FULL = (1080, 1920, 2160)
SEG = [(3.0, 6.4, None, FULL, (1080, 1250, 1950)),
       (6.4, 10.4, 0, (540, 1060, 1000), (540, 1040, 920)),
       (10.4, 13.3, 1, (1620, 1040, 1000), (1620, 1020, 920)),
       (13.3, 18.1, 2, (400, 2080, 780), (400, 2060, 700)),
       (18.1, 21.2, 3, (1760, 2080, 780), (1760, 2060, 700)),
       (21.2, 24.7, 4, (430, 3220, 780), (430, 3200, 700)),
       (24.7, 29.5, 5, (1720, 3200, 860), (1730, 3190, 780)),
       (29.5, 32.1, None, (1080, 2600, 1500), FULL),
       (32.1, 35.4, None, (1080, 2110, 1000), (1080, 2100, 860))]
TR = 0.5  # Kamera gleitet zum neuen Ziel
def cam(t):
    for i, (a, b, _, c0, c1) in enumerate(SEG):
        if a <= t < b or i == len(SEG) - 1:
            k = min(1, max(0, (t - a) / (b - a)))
            cur = [c0[j] + (c1[j] - c0[j]) * k for j in range(3)]
            if i and t - a < TR:
                p = SEG[i - 1][4]; e = sm((t - a) / TR)
                cur = [p[j] + (cur[j] - p[j]) * e for j in range(3)]
            return cur
STR_T = {i: a + 1.2 for (a, b, i, _, _) in SEG if i is not None}  # Faden spannt sich
def strings(t):
    return [(pin(ITEMS[i]), min(1, (t - t0) / 0.6)) for i, t0 in STR_T.items() if t >= t0]

_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
SPOT = np.clip(1.15 - 0.85 * (((_xx - W / 2) / (W * 0.62)) ** 2 + ((_yy - H * 0.46) / (H * 0.55)) ** 2), 0.22, 1.1)[..., None]
del _yy, _xx
def noir(im, t, sat=0.45):
    a = np.asarray(im).astype(np.float32) / 255
    l = a.mean(2, keepdims=True); a = l + (a - l) * sat
    a = a * np.array([0.98, 1.0, 1.06])
    a = np.clip((a - 0.5) * 1.18 + 0.47, 0, 1)
    fl = 1 + 0.025 * math.sin(t * 23) + 0.02 * math.sin(t * 37 + 1)
    g = np.random.default_rng(int(t * 24)).normal(0, 0.025, (H // 4, W // 4, 1)).repeat(4, 0).repeat(4, 1)
    a = a * SPOT * fl + g
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8'))

def board_view(t, which):
    cx, cy, vw = cam(t); vh = vw * 16 / 9
    x0 = min(max(0, cx - vw / 2), BW - vw); y0 = min(max(0, cy - vh / 2), BH - vh)
    im = title(which).transform((W, H), Image.EXTENT, (x0, y0, x0 + vw, y0 + vh), Image.BICUBIC)
    sc = W / vw; f = lambda p: ((p[0] - x0) * sc, (p[1] - y0) * sc)
    d = ImageDraw.Draw(im, 'RGBA'); c = f(CENTER)
    for p0, k in strings(t):
        a = f(p0); e = (a[0] + (c[0] - a[0]) * k, a[1] + (c[1] - a[1]) * k)
        sag = 0.06 * math.hypot(e[0] - a[0], e[1] - a[1])
        pts = [(a[0] + (e[0] - a[0]) * u, a[1] + (e[1] - a[1]) * u + sag * 4 * u * (1 - u)) for u in np.linspace(0, 1, 24)]
        w = max(3, int(10 * sc))
        d.line([(x + 3, y + 5) for x, y in pts], fill=(0, 0, 0, 90), width=w)
        d.line(pts, fill=(205, 25, 30, 255), width=w)
    return im

def frame(t):
    if t < 3.0:
        im = Image.new('RGB', (W, H), (8, 9, 12))
        if t < 0.35: im = Image.new('RGB', (W, H), tuple(int(8 + v * (1 - t / 0.35) ** 2) for v in (220, 225, 245)))  # Blitz
        im = noir(over(im, 'hk', min(1, max(0, (t - 0.25) / 0.25))), t, 1.0)
        if t > 2.7: im = Image.blend(im, noir(board_view(3.0, 'bA'), 3.0), (t - 2.7) / 0.3)
        return im
    if t < 35.4:
        rev = t >= 32.9
        im = noir(board_view(t, 'bB' if rev else 'bA'), t, 0.8 if rev else 0.45)
        if rev and t < 33.25: im = ImageEnhance.Brightness(im).enhance(1 + 2.2 * (1 - (t - 32.9) / 0.35) ** 2)
        if rev and t < 33.6:  # Erschütterung
            k = (33.6 - t) / 0.7; im = im.transform(im.size, Image.AFFINE, (1, 0, 14 * k * math.sin(t * 90), 0, 1, 10 * k * math.cos(t * 77)), Image.BICUBIC)
        for (a, b, i, _, _) in SEG:
            if i is not None and a <= t < b: im = over(im, f'c{i + 1}', env(t, a + 0.45, b, 0.25, 0.2))
        return im
    bg = ImageEnhance.Brightness(noir(board_view(35.39, 'bB'), 35.4, 0.6).filter(ImageFilter.GaussianBlur(14))).enhance(0.5)
    if t < 43.2: return over(bg, 'fx', env(t, 35.45, 43.2, 0.3, 0.25))
    return over(ImageEnhance.Brightness(bg).enhance(0.6), 'pq', env(t, 43.25, 99, 0.35, 0))

def frames():
    from multiprocessing import Pool
    n = int(round(TEND * FPS))
    with Pool(int(os.environ.get('NP', '3'))) as pool: pool.map(_one, range(n), chunksize=8)
def _one(i):
    p = os.path.join(OUTF, f'f{i:05d}.jpg')
    if not os.path.exists(p) or os.environ.get('FORCE'): frame(i / FPS).save(p, quality=93)

def audio(brand):
    sys.path.insert(0, os.path.join(ROOT, 'audio')); import sound
    from sound import music, add, whoosh, impact, reverb, mix, beep, T, SR, lp, hp, rng, buf
    sound.CH = [(43, [62, 67, 70, 74]), (39, [63, 67, 70, 75]), (36, [63, 67, 72, 75]), (38, [62, 66, 69, 74])]  # Gm · Eb · Cm · D – Noir
    mu = music(L, t_pulse=3.0, t_drop=32.9, t_break=TEND - 3.0, t_logo=TEND, bar=2.4, t_cta=TEND + 1.0)
    fx = buf(L); S2 = lambda s: np.stack([s, s], 1)
    n = T(TEND + 0.5)
    rain = hp(rng.standard_normal((n, 2)), 1500) * 0.05 + lp(rng.standard_normal((n, 2)), 500) * 0.12
    for _ in range(int(TEND * 9)):
        i = rng.integers(0, n - 2000); m = 600; tt = np.arange(m) / SR
        rain[i:i + m, rng.integers(0, 2)] += np.sin(2 * np.pi * rng.uniform(1800, 4200) * tt) * np.exp(-tt * 140) * 0.04
    tn = np.arange(n) / SR
    e = (np.minimum(1, tn / 0.2) * np.clip((TEND + 0.4 - tn) / 0.6, 0, 1))[:, None]
    add(fx, rain * e, 0, 0.8)
    th = lp(rng.standard_normal(T(3.5)), 180) * np.exp(-np.arange(T(3.5)) / SR * 1.3) * 1.4                 # Donner
    add(fx, S2(th), 0.02, 1.0); x = impact(0.9); x = x if x.ndim > 1 else S2(x); add(fx, reverb(x, 2.5, wet=0.35), 0.02, 0.6)
    def click(t, g=0.5):
        c = hp(rng.standard_normal(T(0.03)), 1800) * np.exp(-np.arange(T(0.03)) / SR * 220); add(fx, S2(c), t, g)
    for j in range(14): click(0.35 + j * 0.085 + rng.uniform(0, 0.03), 0.45)                              # Schreibmaschine
    add(fx, S2(beep(1760, 0.25)), 1.65, 0.5)                                                              # Klingel
    for a, b, i, _, _ in SEG:
        add(fx, whoosh(0.45, 0.3, 200, 3000), max(0, a - 0.05), 0.35)
        if i is not None:
            tk = lp(rng.standard_normal(T(0.06)), 900) * np.exp(-np.arange(T(0.06)) / SR * 90); add(fx, S2(tk), a + 0.5, 0.9)  # Pinnadel
            add(fx, whoosh(0.6, 0.25, 1500, 7000), a + 1.2, 0.25)                                         # Faden spannt
    x = impact(1.0); x = x if x.ndim > 1 else S2(x); add(fx, reverb(x, 2.0, wet=0.3), 32.9, 0.9)       # Enthüllung
    st = lp(rng.standard_normal(T(0.12)), 600) * np.exp(-np.arange(T(0.12)) / SR * 40); add(fx, S2(st), 32.95, 1.2)  # Stempel
    add(fx, whoosh(0.6, 0.4), 35.3, 0.5); add(fx, whoosh(0.6, 0.4), 43.1, 0.5)
    V = os.path.join(ROOT, 'audio', 'vo', 'raw_%s.wav')
    tail = [('09', TEND + 0.5, 1.0), ('10', TEND + 2.8, 1.1)] if brand == 's' else [('m09', TEND + 0.5, 1.0), ('m10', TEND + 2.8, 1.12)]
    vo = [('ak01', 0.3, 1.0), ('ak02', 3.25, 1.0), ('ak03', 6.6, 1.0), ('ak04', 10.6, 1.0), ('ak05', 13.5, 1.05), ('ak06', 18.25, 1.0), ('ak07', 21.3, 1.0),
          ('ak08', 24.8, 1.1), ('ak10', 29.7, 1.0), ('ak11', 32.95, 1.0), ('s04', 35.6, 1.15), ('ak12', 43.6, 1.0)] + tail
    return mix(L, mu, fx, [(V % n, t, sp) for n, t, sp in vo], os.path.join(OUTF, f'audio_{brand}.wav'))

def video(brand):
    name = {'s': 'Schmacher', 'r': 'Russinov'}[brand]
    endimg = os.path.join(TT, f'end_{brand}.png')
    out = os.path.join(EXP, f'{name}_AkteEbenthal_9x16_ohneStartbild.mp4')
    fc = (f"[0:v]tpad=stop_mode=clone:stop_duration={L - TEND + 0.5:.2f}[b];[1:v]format=rgba,fade=t=in:st={TEND:.2f}:d=0.45:alpha=1[e];"
          f"[b][e]overlay=0:0:enable='gte(t,{TEND:.2f})',fade=t=out:st={L - 0.35:.2f}:d=0.35,format=yuv420p[v]")
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-framerate', '24', '-i', os.path.join(OUTF, 'f%05d.jpg'), '-loop', '1', '-t', f'{L + 0.5:.2f}', '-i', endimg,
                    '-i', os.path.join(OUTF, f'audio_{brand}.wav'), '-filter_complex', fc, '-map', '[v]', '-map', '2:a', '-r', '24', '-c:v', 'libx264', '-preset', 'slow',
                    '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-crf', '21', '-maxrate', '8M', '-bufsize', '16M', '-c:a', 'aac', '-b:a', '192k', '-t', f'{L:.2f}', '-movflags', '+faststart', out], check=True)
    return out

if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w == 'test':
        ts = [float(x) for x in sys.argv[2].split(',')]
        ims = [frame(t).resize((270, 480)) for t in ts]; o = Image.new('RGB', (270 * len(ims), 480))
        for i, x in enumerate(ims): o.paste(x, (i * 270, 0))
        o.save(sys.argv[3]); sys.exit()
    if w in ('audio', 'all'): [audio(b) for b in 'sr']
    if w in ('frames', 'all'): frames()
    if w in ('video', 'all'): [video(b) for b in 'sr']
    print('D19 DONE')

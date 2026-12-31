# „Der Adventkalender“ – 1. Advent – Komposition und Endfertigung
# python3 d1_build.py [frames|audio|video|all]
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FR3D = os.path.join(HERE, '..', 'out', 'd11'); TT = os.path.join(HERE, 'd11_titles')
OUTF = os.path.join(HERE, '..', 'out', 'd11_comp'); os.makedirs(OUTF, exist_ok=True)
EXP = os.path.join(ROOT, 'export', 'daily', '2026-11-29'); os.makedirs(EXP, exist_ok=True)
FPS, W, H = 24, 1080, 1920
TEND, L = 42.4, 49.6
P = lambda n: os.path.join(ROOT, n)


def f3d(i):
    p = os.path.join(FR3D, f'f{i:05d}.jpg')
    return Image.open(p).convert('RGB') if os.path.exists(p) else Image.new('RGB', (W, H), (40, 40, 40))
def at(t): return f3d(min(743, int(round(t * FPS))))

_tc = {}
def title(tid):
    if tid not in _tc: _tc[tid] = Image.open(os.path.join(TT, tid + '.png')).convert('RGBA')
    return _tc[tid]
def over(bg, tid, a):
    if a <= 0: return bg
    t = title(tid)
    if a < 1: t = t.copy(); t.putalpha(t.getchannel('A').point(lambda v: int(v * a)))
    b = bg.convert('RGBA'); b.alpha_composite(t); return b.convert('RGB')
def env(t, a, b, fi=0.3, fo=0.3):
    if t < a or t > b: return 0
    return min(1, (t - a) / fi if fi else 1, (b - t) / fo if fo else 1)


_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.35 * np.clip(((_xx - W / 2) / (W * 0.75)) ** 2 + ((_yy - H / 2) / (H * 0.7)) ** 2, 0, 1))[..., None]
del _yy, _xx
def grade(im):
    a = np.asarray(im).astype(np.float32) / 255
    l = a.mean(2, keepdims=True); w = np.clip((l - 0.4) * 1.5, 0, 1)
    a = a + (1 - w) * np.array([-0.015, 0.0, 0.03]) * (1 - l) + w * np.array([0.04, 0.015, -0.03]) * l
    a = np.clip(((a - 0.5) * 1.08 + 0.5) * VIG, 0, 1)
    return Image.fromarray((a * 255).astype('uint8'))
def blur(t, r=14, b=0.55): return ImageEnhance.Brightness(grade(at(t)).filter(ImageFilter.GaussianBlur(r))).enhance(b)
DX, DY, DW, DH = 190, 560, 700, 900   # großes Türchen
def calendar(t):
    """Kalender-Vorderseite mit Loch; Türchen schwingt auf (1.3–2.3 s), danach Flug durchs Loch (2.3–3.2 s)."""
    cal = title('cal').copy(); a = np.asarray(cal).copy(); a[DY:DY + DH, DX:DX + DW, 3] = 0; cal = Image.fromarray(a)
    door = title('door').crop((DX, DY, DX + DW, DY + DH))
    k = min(1, max(0, (t - 1.3) / 1.0)); k = k * k * (3 - 2 * k); ang = k * 1.62
    lay = cal.copy()
    wd = int(DW * math.cos(ang))
    if wd > 6:
        d = door.resize((wd, DH), Image.LANCZOS); d = Image.fromarray(np.dstack([(np.asarray(d)[..., :3] * (1 - 0.45 * k)).astype('uint8'), np.asarray(d)[..., 3]]))
        lay.alpha_composite(d, (DX, DY))
    z = 1.0 + 0.04 * min(t, 2.3) / 2.3
    if t > 2.3: u = min(1, (t - 2.3) / 0.9); z *= 1 + 5.0 * u ** 2.2
    if z != 1:
        cx, cy = DX + DW / 2, DY + DH / 2
        lay = lay.transform((W, H), Image.AFFINE, (1 / z, 0, cx * (1 - 1 / z), 0, 1 / z, cy * (1 - 1 / z)), Image.BICUBIC)
    bg = grade(at(t))
    b = bg.convert('RGBA'); b.alpha_composite(lay); return b.convert('RGB')
CAPS = [('c1', 3.4, 6.9), ('c2', 7.4, 12.4), ('c3', 12.9, 17.9), ('c4', 18.3, 23.4), ('c5', 23.9, 27.0)]
CUTS = [7.0, 12.5, 18.0, 23.5]
def frame(t):
    if t < 3.2: return calendar(t)
    if t < 31.0:
        im = grade(at(t))
        for c in CUTS:
            if c - 0.12 < t < c + 0.25: im = ImageEnhance.Brightness(im).enhance(1 + 0.9 * max(0, 1 - abs(t - c) / 0.2))
        for tid, a, b in CAPS: im = over(im, tid, env(t, a, b, 0.3, 0.25))
        im = over(im, 'badge', env(t, 3.2, 30.8, 0.5, 0.3))
        e = env(t, 27.2, 31.0, 0.6, 0.0)
        if e: im = over(ImageEnhance.Brightness(im).enhance(1 - 0.35 * e), 'c6', e)
        if t > 30.75: im = ImageEnhance.Brightness(im).enhance(max(0.55, (31.0 - t) / 0.25))
        return im
    if t < 38.4: return over(blur(29.6), 'fx', env(t, 31.0, 38.4, 0.35, 0.3))
    return over(blur(30.95, 10, 0.45), 'q', env(t, 38.5, 42.4, 0.35, 0.0))

def frames():
    from multiprocessing import Pool
    n = int(round(TEND * FPS))
    with Pool(int(os.environ.get('NP', '3'))) as pool: pool.map(_one, range(n), chunksize=8)
def _one(i):
    p = os.path.join(OUTF, f'f{i:05d}.jpg')
    if not os.path.exists(p) or os.environ.get('FORCE'): frame(i / FPS).save(p, quality=93)

def audio(brand):
    sys.path.insert(0, os.path.join(ROOT, 'audio')); import sound
    from sound import music, add, whoosh, impact, reverb, mix, lp, bp, T, SR, buf
    sound.CH = [(46, [62, 65, 70, 74]), (43, [62, 67, 70, 74]), (39, [63, 67, 70, 75]), (41, [65, 69, 72, 77])]  # Bb · Gm · Eb · F – weihnachtlich
    BAR = 2.2
    mu = music(L, t_pulse=3.2, t_drop=7.0, t_break=TEND - 4.0, t_logo=TEND, bar=BAR, t_cta=TEND + 1.0)
    rng = np.random.default_rng(11)
    def bell(m, d=2.2):
        f = 440 * 2 ** ((m - 69) / 12); tt = np.arange(T(d)) / SR
        x = sum(g * np.sin(2 * np.pi * f * r * tt) * np.exp(-tt * dk) for r, g, dk in [(1, 1, 2.2), (2.76, 0.45, 4), (5.4, 0.25, 7), (8.9, 0.1, 10)])
        return np.stack([x, x], 1) * 0.5
    def jingle(d=0.16):
        n = T(d); x = np.zeros(n)
        for _ in range(5):
            i = rng.integers(0, T(0.03)); m = n - i; tt = np.arange(m) / SR
            x[i:] += rng.standard_normal(m) * np.exp(-tt * 38)
        x = bp(x, 5500, 12000); return np.stack([x, x * 0.9], 1) * 0.7
    fx = buf(L)
    wind = lp(rng.standard_normal((T(31.2), 2)), 350) * 0.22
    tt = np.arange(len(wind)) / SR; wind *= (0.6 + 0.4 * np.sin(2 * np.pi * tt / 5.3))[:, None]
    wind[:T(0.5)] *= np.linspace(0, 1, T(0.5))[:, None]; wind[-T(0.6):] *= np.linspace(1, 0, T(0.6))[:, None]
    for a, b in [(12.5, 23.5)]: wind[T(a):T(b)] *= 0.35  # innen leiser
    add(fx, wind, 0.0, 1.0)
    for k, m in enumerate([82, 86, 89, 94, 98]): add(fx, reverb(bell(m), 2.5, wet=0.4), 1.3 + k * 0.11, 0.35)  # Türchen geht auf
    add(fx, reverb(bell(70, 3.0), 3, wet=0.4), 0.1, 0.5)
    for c in [2.4] + CUTS + [31.0, 38.4]: add(fx, whoosh(0.7, 0.6), c - 0.35, 0.35)
    t = 7.0
    while t < TEND - 4.0:
        for i in range(4): add(fx, jingle(), t + i * BAR / 4, 0.28 if i % 2 == 0 else 0.18)
        t += BAR
    for k, m in enumerate([77, 82, 86, 89, 94, 89, 86, 82]): add(fx, reverb(bell(m, 1.6), 2.2, wet=0.35), 27.2 + k * 0.14, 0.22)
    V = os.path.join(ROOT, 'audio', 'vo', 'raw_%s.wav')
    tail = [('09', TEND + 0.5, 1.0), ('10', TEND + 2.8, 1.1)] if brand == 's' else [('m09', TEND + 0.5, 1.0), ('m10', TEND + 2.8, 1.12)]
    vo = [('a01', 0.2, 1.0), ('a02', 3.4, 1.0), ('a03', 7.4, 1.0), ('a04', 12.9, 1.0), ('a05', 18.4, 1.0), ('a06', 23.9, 1.0), ('a07', 31.2, 1.0), ('a08', 38.5, 1.0)] + tail
    return mix(L, mu, fx, [(V % n, t, sp) for n, t, sp in vo], os.path.join(OUTF, f'audio_{brand}.wav'))

def video(brand):
    name = {'s': 'Schmacher', 'r': 'Russinov'}[brand]
    endimg = os.path.join(TT, f'end_{brand}.png')
    last = os.path.join(OUTF, f'f{int(round(TEND * FPS)) - 1:05d}.jpg')
    out = os.path.join(EXP, f'{name}_Advent_9x16_ohneStartbild.mp4')
    fc = (f"[0:v]tpad=stop_mode=clone:stop_duration={L - TEND + 0.5:.2f}[b];[1:v]format=rgba,fade=t=in:st={TEND:.2f}:d=0.45:alpha=1[e];"
          f"[b][e]overlay=0:0:enable='gte(t,{TEND:.2f})',fade=t=out:st={L - 0.35:.2f}:d=0.35,format=yuv420p[v]")
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-framerate', '24', '-i', os.path.join(OUTF, 'f%05d.jpg'), '-loop', '1', '-t', f'{L + 0.5:.2f}', '-i', endimg,
                    '-i', os.path.join(OUTF, f'audio_{brand}.wav'), '-filter_complex', fc, '-map', '[v]', '-map', '2:a', '-r', '24', '-c:v', 'libx264', '-preset', 'slow',
                    '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-crf', '21', '-maxrate', '8M', '-bufsize', '16M', '-c:a', 'aac', '-b:a', '192k', '-t', f'{L:.2f}', '-movflags', '+faststart', out], check=True)
    return out

if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('frames', 'all'): frames()
    if w in ('audio', 'all'): [audio(b) for b in 'sr']
    if w in ('video', 'all'): [video(b) for b in 'sr']
    print('D11 DONE')

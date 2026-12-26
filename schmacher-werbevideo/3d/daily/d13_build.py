# „Dein Name hier.“ – Fassadenschild – Komposition und Endfertigung
# python3 d1_build.py [frames|audio|video|all]
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FR3D = os.path.join(HERE, '..', 'out', 'd13'); TT = os.path.join(HERE, 'd13_titles')
OUTF = os.path.join(HERE, '..', 'out', 'd13_comp'); os.makedirs(OUTF, exist_ok=True)
EXP = os.path.join(ROOT, 'export', 'daily', '2026-12-01'); os.makedirs(EXP, exist_ok=True)
FPS, W, H = 24, 1080, 1920
TEND, L = 42.4, 49.6
P = lambda n: os.path.join(ROOT, n)


def f3d(i):
    p = os.path.join(FR3D, f'f{i:05d}.jpg')
    return Image.open(p).convert('RGB') if os.path.exists(p) else Image.new('RGB', (W, H), (40, 40, 40))
def at(t): return f3d(min(767, int(round(t * FPS))))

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

CUTS = [11.5, 16.0, 20.5, 24.0, 27.5]
N = 9; SLOT = [3.0 + 2.6 * (1 - (1 - k / N) ** (1 / 2.2)) for k in range(1, N)]
def zoom(im, z, cx=W / 2, cy=H / 2):
    return im.transform(im.size, Image.AFFINE, (1 / z, 0, cx * (1 - 1 / z), 0, 1 / z, cy * (1 - 1 / z)), Image.BICUBIC)
LAYERS = [('h1', 0.15, 1.3, 0.12, 0.2), ('h2', 5.85, 7.0, 0.15, 0.25), ('loc', 8.4, 11.35, 0.35, 0.2), ('d1', 12.0, 15.85, 0.2, 0.2),
          ('d2', 16.25, 20.35, 0.2, 0.2), ('d3', 24.15, 27.35, 0.2, 0.2), ('h3', 27.75, 29.1, 0.15, 0.25)]
def frame(t):
    if t < 32.0:
        im = grade(at(t))
        if 5.6 <= t < 5.85: u = (t - 5.6) / 0.25; im = zoom(im, 1.0 + 0.06 * (1 - u) ** 2, 540, 760)
        if 5.6 <= t < 5.6 + 2 / 24: im = ImageEnhance.Brightness(im).enhance(1.3)
        for c in CUTS:
            if c <= t < c + 0.2: im = zoom(im, 1.0 + 0.04 * (1 - (t - c) / 0.2) ** 2)
        for tid, a, b, fi, fo in LAYERS:
            e = env(t, a, b, fi, fo)
            if e: im = over(im, tid, e)
        if t > 31.75: im = ImageEnhance.Brightness(im).enhance(max(0.55, (32.0 - t) / 0.25))
        return im
    if t < 39.1: return over(blur(31.9), 'fx', env(t, 32.0, 39.1, 0.3, 0.25))
    return over(blur(31.95, 18, 0.38), 'pq', env(t, 39.15, 99, 0.35, 0))

def frames():
    from multiprocessing import Pool
    n = int(round(TEND * FPS))
    with Pool(int(os.environ.get('NP', '3'))) as pool: pool.map(_one, range(n), chunksize=8)
def _one(i):
    p = os.path.join(OUTF, f'f{i:05d}.jpg')
    if not os.path.exists(p) or os.environ.get('FORCE'): frame(i / FPS).save(p, quality=93)

def audio(brand):
    sys.path.insert(0, os.path.join(ROOT, 'audio')); import sound
    from sound import music, ambience, add, whoosh, impact, reverb, mix, lp, hp, bp, T, SR, gate
    from mix_film2 import engine
    sound.CH = [(41, [65, 69, 72, 77]), (45, [64, 69, 72, 76]), (46, [65, 70, 74, 77]), (48, [64, 67, 72, 76])]  # F · Am · Bb · C – verspielt, hell
    mu = music(L, t_pulse=0.0, t_drop=5.6, t_break=TEND - 4.0, t_logo=TEND, bar=2.4, t_cta=TEND + 1.0)
    rng = np.random.default_rng(13)
    fx = ambience(L, [(0, 11.5, 'morning'), (11.5, 16.0, 'morning'), (16.0, 27.5, 'interior'), (27.5, 32.0, 'morning')])
    def click(g=1.0):  # Schreibmaschinen-Anschlag
        n = T(0.05); x = hp(rng.standard_normal(n), 2500) * np.exp(-np.arange(n) / SR * 160) * 0.5
        b = lp(rng.standard_normal(T(0.04)), 500) * np.exp(-np.arange(T(0.04)) / SR * 120) * 0.6; x[:len(b)] += b
        return np.stack([x, x], 1) * g
    def tick():  # Spielautomat
        n = T(0.035); x = bp(rng.standard_normal(n), 1800, 6000) * np.exp(-np.arange(n) / SR * 220); return np.stack([x, x], 1) * 0.7
    def bell(m, d=1.8):
        f = 440 * 2 ** ((m - 69) / 12); tt = np.arange(T(d)) / SR
        x = sum(g * np.sin(2 * np.pi * f * r * tt) * np.exp(-tt * dk) for r, g, dk in [(1, 1, 2.6), (2.76, 0.4, 5), (5.4, 0.2, 8)])
        return np.stack([x, x], 1) * 0.5
    for i in range(9): add(fx, click(0.55 + 0.2 * rng.random()), 1.3 + i / 9 + 0.01, 1)
    for i in range(10): add(fx, click(0.55 + 0.2 * rng.random()), 27.5 + 1.7 + i / 8 + 0.01, 1)
    add(fx, click(0.4), 2.75, 1)
    for ts in SLOT: add(fx, tick(), ts, 0.8)
    for k, m in enumerate([84, 88, 91, 96]): add(fx, reverb(bell(m), 2.2, wet=0.35), 5.6 + k * 0.07, 0.3)  # Treffer!
    add(fx, reverb(np.stack([impact(0.6)] * 2, 1), 2.0, wet=0.3), 5.6, 0.5)
    for c in [11.5, 16.0, 20.5, 24.0, 27.5]: add(fx, whoosh(0.45, 0.7), c - 0.22, 0.2)
    gate(fx, 11.9, 15.1)
    V = os.path.join(ROOT, 'audio', 'vo', 'raw_%s.wav')
    tail = [('09', TEND + 0.5, 1.0), ('10', TEND + 2.8, 1.1)] if brand == 's' else [('m09', TEND + 0.5, 1.0), ('m10', TEND + 2.8, 1.12)]
    vo = [('c01', 0.25, 1.0), ('c02', 1.45, 1.0), ('c03', 3.0, 1.0), ('c04', 5.85, 1.0), ('c05', 7.3, 1.0), ('c06', 11.8, 1.0), ('c07', 16.2, 1.0),
          ('c08', 20.6, 1.0), ('c09', 24.1, 1.0), ('c10', 27.8, 1.0), ('c11', 32.2, 1.1), ('c12', 39.25, 1.05)] + tail
    return mix(L, mu, fx, [(V % n, t, sp) for n, t, sp in vo], os.path.join(OUTF, f'audio_{brand}.wav'))

def video(brand):
    name = {'s': 'Schmacher', 'r': 'Russinov'}[brand]
    endimg = os.path.join(TT, f'end_{brand}.png')
    last = os.path.join(OUTF, f'f{int(round(TEND * FPS)) - 1:05d}.jpg')
    out = os.path.join(EXP, f'{name}_DeinName_9x16_ohneStartbild.mp4')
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
    print('D13 DONE')

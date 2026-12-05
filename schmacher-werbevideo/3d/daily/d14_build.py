# „Wer wird dein Nachbar?“ – Wimmelbild – Komposition und Endfertigung
# python3 d1_build.py [frames|audio|video|all]
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FR3D = os.path.join(HERE, '..', 'out', 'd14'); TT = os.path.join(HERE, 'd14_titles')
OUTF = os.path.join(HERE, '..', 'out', 'd14_comp'); os.makedirs(OUTF, exist_ok=True)
EXP = os.path.join(ROOT, 'export', 'daily', '2026-12-02'); os.makedirs(EXP, exist_ok=True)
FPS, W, H = 24, 1080, 1920
TEND, L = 44.0, 51.2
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

CUTS = [5.0, 9.0, 13.5, 17.5, 23.5, 27.5]
def zoom(im, z, cx=W / 2, cy=H / 2):
    return im.transform(im.size, Image.AFFINE, (1 / z, 0, cx * (1 - 1 / z), 0, 1 / z, cy * (1 - 1 / z)), Image.BICUBIC)
LAYERS = [('h1', 0.1, 2.5, 0.1, 0.2), ('h2', 2.6, 4.85, 0.2, 0.2), ('bx', 5.1, 27.3, 0.3, 0.3), ('b1', 5.3, 8.85, 0.2, 0.2), ('b2', 9.3, 13.35, 0.2, 0.2),
          ('b3', 13.8, 17.35, 0.2, 0.2), ('b4', 17.8, 23.35, 0.2, 0.2), ('b5', 23.8, 27.35, 0.2, 0.2), ('loc', 28.2, 31.75, 0.35, 0.2)]
def frame(t):
    if t < 32.0:
        im = grade(at(t))
        if t < 0.25: im = ImageEnhance.Brightness(zoom(im, 1.0 + 0.12 * (1 - t / 0.25) ** 2)).enhance(1.0 + 0.6 * (1 - t / 0.25))
        for c in CUTS:
            if c <= t < c + 0.2: im = zoom(im, 1.0 + 0.04 * (1 - (t - c) / 0.2) ** 2)
        for tid, a, b, fi, fo in LAYERS:
            e = env(t, a, b, fi, fo)
            if e: im = over(im, tid, e)
        if t > 31.75: im = ImageEnhance.Brightness(im).enhance(max(0.55, (32.0 - t) / 0.25))
        return im
    if t < 41.2: return over(blur(31.9), 'fx', env(t, 32.0, 41.2, 0.3, 0.25))
    return over(blur(31.95, 18, 0.38), 'pq', env(t, 41.25, 99, 0.35, 0))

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
    sound.CH = [(38, [62, 66, 69, 74]), (47, [62, 66, 71, 74]), (43, [62, 67, 71, 74]), (45, [61, 64, 69, 73])]  # D · Bm · G · A – fröhlich, nachbarschaftlich
    mu = music(L, t_pulse=0.0, t_drop=0.0, t_break=TEND - 4.0, t_logo=TEND, bar=2.2, t_cta=TEND + 1.0)
    fx = ambience(L, [(0, 5.0, 'morning'), (5.0, 23.5, 'interior'), (23.5, 27.5, 'interior'), (27.5, 32.0, 'morning')])
    add(fx, reverb(np.stack([impact(0.6)] * 2, 1), 2.0, wet=0.3), 0.0, 0.5); add(fx, whoosh(0.8, 0.7), 0.0, 0.35)
    for c in CUTS: add(fx, whoosh(0.45, 0.7), c - 0.22, 0.2)
    gate(fx, 17.7, 20.0)
    add(fx, engine(3.2), 17.5, 0.4)
    V = os.path.join(ROOT, 'audio', 'vo', 'raw_%s.wav')
    tail = [('09', TEND + 0.5, 1.0), ('10', TEND + 2.8, 1.1)] if brand == 's' else [('m09', TEND + 0.5, 1.0), ('m10', TEND + 2.8, 1.12)]
    vo = [('n01', 0.25, 1.0), ('n02', 2.6, 1.0), ('n03', 6.85, 1.0), ('n04', 9.4, 1.0), ('n05', 13.75, 1.0), ('n06', 17.65, 1.0), ('n07', 23.8, 1.0),
          ('n08', 28.5, 1.0), ('n09', 32.2, 1.1), ('n10', 42.0, 1.0)] + tail
    return mix(L, mu, fx, [(V % n, t, sp) for n, t, sp in vo], os.path.join(OUTF, f'audio_{brand}.wav'))

def video(brand):
    name = {'s': 'Schmacher', 'r': 'Russinov'}[brand]
    endimg = os.path.join(TT, f'end_{brand}.png')
    last = os.path.join(OUTF, f'f{int(round(TEND * FPS)) - 1:05d}.jpg')
    out = os.path.join(EXP, f'{name}_Nachbar_9x16_ohneStartbild.mp4')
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
    print('D14 DONE')

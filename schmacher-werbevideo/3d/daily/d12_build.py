# „Montag. 7 Uhr. Los geht’s.“ – Beat-Schnitt – Komposition und Endfertigung
# python3 d1_build.py [frames|audio|video|all]
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FR3D = os.path.join(HERE, '..', 'out', 'd12'); TT = os.path.join(HERE, 'd12_titles')
OUTF = os.path.join(HERE, '..', 'out', 'd12_comp'); os.makedirs(OUTF, exist_ok=True)
EXP = os.path.join(ROOT, 'export', 'daily', '2026-11-30'); os.makedirs(EXP, exist_ok=True)
FPS, W, H = 24, 1080, 1920
TEND, L = 41.4, 48.6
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

SHOTS = [0, 1.5, 2.5, 3.5, 4.5, 5.5, 7.5, 8.5, 9.5, 10.5, 11.5, 13.5, 14.5, 15.5, 16.5, 17.5, 19.5, 20.5, 21.5, 22.5, 23.5]
CUTS = SHOTS[1:]
WORDS = [('k01', 1.5, 2.0), ('k02', 2.0, 2.5), ('k03', 2.5, 3.0), ('k04', 3.0, 4.5), ('k20', 4.5, 5.5), ('k05', 5.6, 7.5), ('k06', 7.5, 8.5), ('k07', 8.5, 9.5), ('k08', 9.5, 10.5),
         ('k09', 10.5, 11.5), ('k10', 11.5, 13.5), ('k11', 13.5, 14.5), ('k12', 14.5, 15.5), ('k13', 15.5, 16.5), ('k14', 16.5, 17.5), ('k15', 17.5, 19.5), ('k16', 19.5, 20.5),
         ('k17', 20.5, 21.5), ('k18', 21.5, 22.5), ('k19', 22.5, 23.5)]
def zoom(im, z, cx=W / 2, cy=H / 2):
    return im.transform(im.size, Image.AFFINE, (1 / z, 0, cx * (1 - 1 / z), 0, 1 / z, cy * (1 - 1 / z)), Image.BICUBIC)
def punch(bg, tid, t, a, b):
    """Wort springt herein (Skalierung 1,25 → 1 in 0,12 s), verschwindet hart am Ende."""
    if not (a <= t < b): return bg
    u = min(1, (t - a) / 0.12); z = 1.25 - 0.25 * (1 - (1 - u) ** 2)
    ti = title(tid) if z == 1 else zoom(title(tid), z, W / 2, 860)
    o = bg.convert('RGBA'); o.alpha_composite(ti); return o.convert('RGB')
def frame(t):
    if t < 1.5:
        im = BLACKI
        if t > 0.08: im = punch(im, 'hook', t, 0.08, 1.5)
        return im
    if t < 31.0:
        im = grade(at(t))
        c = max(x for x in SHOTS if x <= t); lt = t - c
        if lt < 0.25: im = zoom(im, 1.0 + 0.07 * (1 - lt / 0.25) ** 2)
        if lt < 2 / 24: im = ImageEnhance.Brightness(im).enhance(1.35)
        for tid, a, b in WORDS: im = punch(im, tid, t, a, b)
        e = env(t, 23.8, 31.0, 0.4, 0.0)
        if e: im = over(ImageEnhance.Brightness(im).enhance(1 - 0.25 * e), 'loc', e)
        if t > 30.75: im = ImageEnhance.Brightness(im).enhance(max(0.55, (31.0 - t) / 0.25))
        return im
    if t < 38.2: return over(blur(30.5), 'fx', env(t, 31.0, 38.2, 0.3, 0.25))
    return punch(blur(30.95, 10, 0.4), 'pq', t, 38.3, 99)
BLACKI = Image.new('RGB', (W, H), (0, 0, 0))

def frames():
    from multiprocessing import Pool
    n = int(round(TEND * FPS))
    with Pool(int(os.environ.get('NP', '3'))) as pool: pool.map(_one, range(n), chunksize=8)
def _one(i):
    p = os.path.join(OUTF, f'f{i:05d}.jpg')
    if not os.path.exists(p) or os.environ.get('FORCE'): frame(i / FPS).save(p, quality=93)

def audio(brand):
    sys.path.insert(0, os.path.join(ROOT, 'audio')); import sound
    from sound import music, ambience, add, whoosh, impact, reverb, mix, riser
    from mix_film2 import engine
    sound.CH = [(36, [60, 63, 67, 72]), (44, [60, 63, 68, 72]), (39, [63, 67, 70, 75]), (46, [62, 65, 70, 74])]  # Cm · Ab · Eb · Bb – treibend
    mu = music(L, t_pulse=0.0, t_drop=1.5, t_break=TEND - 4.0, t_logo=TEND, bar=2.0, t_cta=TEND + 1.0)
    fx = ambience(L, [(1.5, 7.5, 'morning'), (7.5, 16.5, 'interior'), (16.5, 20.5, 'morning'), (20.5, 22.5, 'interior'), (22.5, 31.0, 'morning')])
    hit = reverb(np.stack([impact(0.9)] * 2, 1), 2.2, wet=0.3)
    for t in [0.08, 5.5, 11.5, 17.5, 23.5]: add(fx, hit, t, 0.8)
    for c in CUTS: add(fx, whoosh(0.35, 0.7), c - 0.18, 0.18)
    add(fx, engine(2.0), 17.6, 0.55)
    V = os.path.join(ROOT, 'audio', 'vo', 'raw_%s.wav')
    tail = [('09', TEND + 0.5, 1.0), ('10', TEND + 2.8, 1.1)] if brand == 's' else [('m09', TEND + 0.5, 1.0), ('m10', TEND + 2.8, 1.12)]
    vo = [('b01', 0.15, 1.0), ('b02', 1.6, 1.0), ('b03', 5.7, 1.0), ('b04', 7.6, 1.0), ('b05', 10.6, 1.0), ('b06', 15.5, 1.0), ('b07', 17.6, 1.0), ('b08', 23.9, 1.0), ('b09', 31.2, 1.0), ('b10', 38.4, 1.0)] + tail
    return mix(L, mu, fx, [(V % n, t, sp) for n, t, sp in vo], os.path.join(OUTF, f'audio_{brand}.wav'))

def video(brand):
    name = {'s': 'Schmacher', 'r': 'Russinov'}[brand]
    endimg = os.path.join(TT, f'end_{brand}.png')
    last = os.path.join(OUTF, f'f{int(round(TEND * FPS)) - 1:05d}.jpg')
    out = os.path.join(EXP, f'{name}_Montag_9x16_ohneStartbild.mp4')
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
    print('D12 DONE')

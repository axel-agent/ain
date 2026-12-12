# „Ton an! – So klingt deine Halle“ – ASMR/Sound – Komposition und Endfertigung
# python3 d1_build.py [frames|audio|video|all]
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FR3D = os.path.join(HERE, '..', 'out', 'd15'); TT = os.path.join(HERE, 'd15_titles')
OUTF = os.path.join(HERE, '..', 'out', 'd15_comp'); os.makedirs(OUTF, exist_ok=True)
EXP = os.path.join(ROOT, 'export', 'daily', '2026-12-03'); os.makedirs(EXP, exist_ok=True)
FPS, W, H = 24, 1080, 1920
TEND, L = 45.8, 53.0
P = lambda n: os.path.join(ROOT, n)


def f3d(i):
    p = os.path.join(FR3D, f'f{i:05d}.jpg')
    return Image.open(p).convert('RGB') if os.path.exists(p) else Image.new('RGB', (W, H), (40, 40, 40))
def at(t): return f3d(min(875, int(round(t * FPS))))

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

CUTS = [3.0, 6.5, 10.0, 13.5, 16.5, 19.5, 23.0, 27.5, 30.5]
def zoom(im, z, cx=W / 2, cy=H / 2):
    return im.transform(im.size, Image.AFFINE, (1 / z, 0, cx * (1 - 1 / z), 0, 1 / z, cy * (1 - 1 / z)), Image.BICUBIC)
LAYERS = [('h1', 0.1, 2.85, 0.1, 0.2), ('bx', 3.1, 30.4, 0.3, 0.3), ('s1', 0.9, 2.9, 0.15, 0.15), ('s2', 3.25, 6.35, 0.15, 0.15), ('s3', 6.75, 9.85, 0.15, 0.15),
          ('s4', 10.25, 13.35, 0.15, 0.15), ('s5', 13.75, 16.35, 0.15, 0.15), ('s6', 16.75, 19.35, 0.15, 0.15), ('s7', 19.8, 22.85, 0.25, 0.2),
          ('s8', 23.6, 27.35, 0.15, 0.15), ('s9', 27.75, 30.35, 0.15, 0.15), ('loc', 31.3, 35.25, 0.35, 0.2)]
_au = {}
def spec(t, nb=28):
    """Balken-Höhen 0..1 aus dem Ton (Schmacher-Mix, vor der Endkarte identisch)"""
    if 'x' not in _au:
        from scipy.io import wavfile
        sr, x = wavfile.read(os.path.join(OUTF, 'audio_s.wav'))
        _au['x'] = x.astype(np.float32).mean(1) / 32768; _au['sr'] = sr
    x, sr = _au['x'], _au['sr']; i = int(t * sr); n = 4096
    seg = x[max(0, i - n // 2): i + n // 2]
    if len(seg) < n: seg = np.pad(seg, (0, n - len(seg)))
    f = np.abs(np.fft.rfft(seg * np.hanning(n)))
    edges = np.geomspace(3, len(f) - 1, nb + 1).astype(int)
    v = np.array([f[edges[k]:max(edges[k] + 1, edges[k + 1])].mean() for k in range(nb)])
    v = np.log10(1 + v * 0.6) / 1.6
    return np.clip(v, 0.04, 1)
def bars(im, t, a=1.0):
    from PIL import ImageDraw
    v = spec(t); nb = len(v); bw, gap = 16, 10; tw = nb * (bw + gap) - gap; x0 = (W - tw) // 2; yc = 1790
    o = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    for k, h in enumerate(v):
        hh = int(8 + 90 * h); x = x0 + k * (bw + gap)
        d.rounded_rectangle([x, yc - hh // 2, x + bw, yc + hh // 2], radius=8, fill=(240, 128, 30, int(235 * a)))
    b = im.convert('RGBA'); b.alpha_composite(o); return b.convert('RGB')
def frame(t):
    if t < 35.5:
        im = grade(at(t))
        if t < 0.25: im = ImageEnhance.Brightness(zoom(im, 1.0 + 0.12 * (1 - t / 0.25) ** 2)).enhance(1.0 + 0.6 * (1 - t / 0.25))
        for c in CUTS:
            if c <= t < c + 0.2: im = zoom(im, 1.0 + 0.04 * (1 - (t - c) / 0.2) ** 2)
        for tid, a, b, fi, fo in LAYERS:
            e = env(t, a, b, fi, fo)
            if e: im = over(im, tid, e)
        if t < 30.5: im = bars(im, t, min(1, t / 0.3))
        if t > 35.25: im = ImageEnhance.Brightness(im).enhance(max(0.55, (35.5 - t) / 0.25))
        return im
    if t < 43.7: return over(blur(35.4), 'fx', env(t, 35.5, 43.7, 0.3, 0.25))
    return over(blur(35.45, 18, 0.38), 'pq', env(t, 43.75, 99, 0.35, 0))

def frames():
    from multiprocessing import Pool
    n = int(round(TEND * FPS))
    with Pool(int(os.environ.get('NP', '3'))) as pool: pool.map(_one, range(n), chunksize=8)
def _one(i):
    p = os.path.join(OUTF, f'f{i:05d}.jpg')
    if not os.path.exists(p) or os.environ.get('FORCE'): frame(i / FPS).save(p, quality=93)

def audio(brand):
    sys.path.insert(0, os.path.join(ROOT, 'audio')); import sound
    from sound import music, ambience, add, whoosh, impact, reverb, mix, lp, hp, bp, T, SR, gate, rng
    from mix_film2 import engine, motor, thud, click, chime, grinder, clank
    sound.CH = [(45, [64, 69, 72, 76]), (41, [65, 69, 72, 77]), (36, [64, 67, 72, 76]), (43, [62, 67, 71, 74])]  # Am · F · C · G – ruhig, lo-fi
    mu = music(L, t_pulse=30.5, t_drop=30.5, t_break=TEND - 3.0, t_logo=TEND, bar=2.4, t_cta=TEND + 1.0)
    tt = np.arange(len(mu)) / SR
    g = np.where(tt < 30.5, 0.42, np.minimum(1, 0.42 + (tt - 30.5) / 1.2)); g = np.where((tt > 19.4) & (tt < 23.0), 0.12, g)
    mu *= lp(g, 3, 1)[:, None]
    fx = ambience(L, [(0, 19.5, 'interior'), (23.0, 30.5, 'morning'), (30.5, 35.5, 'night')])
    S2 = lambda s: np.stack([s, s], 1)
    add(fx, reverb(S2(impact(0.6)[:, 0] if impact(0.6).ndim > 1 else impact(0.6)), 2.0, wet=0.3), 0.0, 0.45)
    gate(fx, 0.2, 2.9); add(fx, motor(2.6), 0.2, 0.9)                     # 1 Tor surrt
    add(fx, engine(3.4), 3.0, 0.7)                                          # 2 Transporter
    add(fx, thud(), 7.35, 0.9); add(fx, thud(), 8.9, 0.6); add(fx, clank(620), 9.2, 0.3)  # 3 Karton
    def step(g=1.0):
        n = T(0.18); t = np.arange(n) / SR
        s = np.sin(2 * np.pi * (110 + 60 * np.exp(-t * 40)) * t) * np.exp(-t * 30) + bp(rng.standard_normal(n), 300, 2500) * np.exp(-t * 55) * 0.5
        return S2(s) * 0.45 * g
    for k in range(8): add(fx, reverb(step(1 - 0.05 * k), 0.8, wet=0.25), 10.15 + k * 0.42, 1)   # 4 Stiege
    def key():
        n = T(0.04); t = np.arange(n) / SR; s = bp(rng.standard_normal(n), 1800, 7000) * np.exp(-t * 160) + np.sin(2 * np.pi * 900 * t) * np.exp(-t * 120) * 0.3
        return S2(s) * 0.35
    tk = 13.7
    while tk < 16.3: add(fx, key(), tk, rng.uniform(0.6, 1.0)); tk += rng.uniform(0.07, 0.17) + (0.35 if rng.random() < 0.08 else 0)  # 5 Tastatur
    add(fx, click(), 16.7, 0.6); add(fx, grinder(), 16.9, 1.2)                # 6 Kaffeemaschine
    n = T(1.6); t = np.arange(n) / SR; hiss = bp(rng.standard_normal(n), 2500, 9000) * np.minimum(1, t / 0.2) * np.minimum(1, (1.6 - t) / 0.4) * 0.12
    add(fx, S2(hiss), 17.8, 1); add(fx, chime(), 19.15, 0.5)
    fx[T(19.5):T(23.0)] *= 0.08                                              # 7 Psst – Fußbodenheizung lautlos
    add(fx, engine(3.0), 23.0, 0.45); add(fx, clank(300), 26.6, 0.35); add(fx, click(), 26.65, 0.8)  # 8 Auto + Autotür
    for k in range(3): add(fx, step(0.5), 26.95 + k * 0.45, 1)
    add(fx, click(), 27.75, 0.9); add(fx, chime(), 27.9, 1.0)                # 9 Eingangstür + Ding
    add(fx, whoosh(0.9, 0.6), 30.2, 0.45)
    for c in CUTS: add(fx, whoosh(0.35, 0.6), c - 0.15, 0.08)
    V = os.path.join(ROOT, 'audio', 'vo', 'raw_%s.wav')
    tail = [('09', TEND + 0.5, 1.0), ('10', TEND + 2.8, 1.1)] if brand == 's' else [('m09', TEND + 0.5, 1.0), ('m10', TEND + 2.8, 1.12)]
    vo = [('s01', 0.35, 1.05), ('s02', 19.7, 1.12), ('s03', 31.4, 1.0), ('s04', 35.65, 1.12), ('s05', 44.1, 1.0)] + tail
    return mix(L, mu, fx, [(V % n, t, sp) for n, t, sp in vo], os.path.join(OUTF, f'audio_{brand}.wav'))

def video(brand):
    name = {'s': 'Schmacher', 'r': 'Russinov'}[brand]
    endimg = os.path.join(TT, f'end_{brand}.png')
    last = os.path.join(OUTF, f'f{int(round(TEND * FPS)) - 1:05d}.jpg')
    out = os.path.join(EXP, f'{name}_TonAn_9x16_ohneStartbild.mp4')
    fc = (f"[0:v]tpad=stop_mode=clone:stop_duration={L - TEND + 0.5:.2f}[b];[1:v]format=rgba,fade=t=in:st={TEND:.2f}:d=0.45:alpha=1[e];"
          f"[b][e]overlay=0:0:enable='gte(t,{TEND:.2f})',fade=t=out:st={L - 0.35:.2f}:d=0.35,format=yuv420p[v]")
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-framerate', '24', '-i', os.path.join(OUTF, 'f%05d.jpg'), '-loop', '1', '-t', f'{L + 0.5:.2f}', '-i', endimg,
                    '-i', os.path.join(OUTF, f'audio_{brand}.wav'), '-filter_complex', fc, '-map', '[v]', '-map', '2:a', '-r', '24', '-c:v', 'libx264', '-preset', 'slow',
                    '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-crf', '21', '-maxrate', '8M', '-bufsize', '16M', '-c:a', 'aac', '-b:a', '192k', '-t', f'{L:.2f}', '-movflags', '+faststart', out], check=True)
    return out

if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('audio', 'all'): [audio(b) for b in 'sr']
    if w in ('frames', 'all'): frames()
    if w in ('video', 'all'): [video(b) for b in 'sr']
    print('D15 DONE')

# „Ein Flug. Kein Schnitt.“ – FPV-Plansequenz – Komposition und Endfertigung
# python3 d1_build.py [frames|audio|video|all]
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FR3D = os.path.join(HERE, '..', 'out', 'd16'); TT = os.path.join(HERE, 'd16_titles')
OUTF = os.path.join(HERE, '..', 'out', 'd16_comp'); os.makedirs(OUTF, exist_ok=True)
EXP = os.path.join(ROOT, 'export', 'daily', '2026-12-04'); os.makedirs(EXP, exist_ok=True)
FPS, W, H = 24, 1080, 1920
TEND, L = 46.4, 53.6
P = lambda n: os.path.join(ROOT, n)


def f3d(i):
    p = os.path.join(FR3D, f'f{i:05d}.jpg')
    return Image.open(p).convert('RGB') if os.path.exists(p) else Image.new('RGB', (W, H), (40, 40, 40))
def at(t): return f3d(min(863, int(round(t * FPS))))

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


# Kamerabahn wie in 2026-12-04.js (für HUD: Höhe, Tempo, Querneigung)
X = 20.786 + 4.3; WX = 23.96
KF = [(0.0, (X + 5, 25, 31), (X, 1.5, -5)), (2.5, (X + 3, 13, 19), (X, 2, -2)), (5.0, (X + 1.2, 4.6, 9.5), (X, 2.3, -3)), (7.0, (X - 0.1, 2.5, 3.6), (X - 0.4, 2.3, -6)),
      (9.0, (X - 0.6, 2.2, -1.2), (X - 2.0, 2.4, -8)), (11.2, (X - 2.1, 2.3, -4.6), (21.6, 3.6, -9)), (13.4, (22.5, 3.6, -6.9), (22.9, 4.2, -12)),
      (15.6, (23.0, 4.35, -9.6), (WX - 0.3, 4.5, -15)), (17.8, (WX - 0.1, 4.55, -12.6), (WX, 4.65, -18)), (19.4, (WX, 4.68, -14.6), (WX, 4.6, -22)),
      (20.6, (WX, 5.0, -17.6), (WX + 1.5, 4.2, -26)), (22.6, (WX + 3.5, 6.2, -23.5), (WX + 8, 4.0, -17)), (25.4, (WX + 13, 8.0, -28), (27, 3.0, -13)),
      (29.0, (WX + 15, 12, -37), (25, 2.5, -10)), (36.0, (WX - 6, 22, -50), (24, 2.0, -8))]
def path(t, idx):
    n = len(KF); t = min(KF[-1][0], max(0, t)); i = 0
    while i < n - 2 and t > KF[i + 1][0]: i += 1
    P = lambda j: np.array(KF[max(0, min(n - 1, j))][idx], float); Tm = lambda j: KF[max(0, min(n - 1, j))][0]
    t0, t1 = Tm(i), Tm(i + 1); h = t1 - t0; u = (t - t0) / h
    tan = lambda j: (P(min(n - 1, j + 1)) - P(max(0, j - 1))) / (Tm(min(n - 1, j + 1)) - Tm(max(0, j - 1)))
    return (2*u**3 - 3*u**2 + 1) * P(i) + (u**3 - 2*u**2 + u) * h * tan(i) + (-2*u**3 + 3*u**2) * P(i + 1) + (u**3 - u**2) * h * tan(i + 1)
def speed(t): return float(np.linalg.norm(path(t + 0.05, 1) - path(t - 0.05, 1)) / 0.1)
def yaw(t): d = path(t, 2) - path(t, 1); return math.atan2(d[0], -d[2])
def roll(t):
    dy = (yaw(t + 0.15) - yaw(t - 0.15)); dy = (dy + math.pi) % (2 * math.pi) - math.pi
    return max(-7, min(7, -math.degrees(dy / 0.3) * 0.18))

def zoom(im, z, cx=W / 2, cy=H / 2):
    return im.transform(im.size, Image.AFFINE, (1 / z, 0, cx * (1 - 1 / z), 0, 1 / z, cy * (1 - 1 / z)), Image.BICUBIC)
def fpv(im, t):
    r = sum(roll(t + d) for d in (-0.12, 0, 0.12)) / 3 + 0.35 * math.sin(t * 7.3) + 0.2 * math.sin(t * 12.1 + 1)
    return im.rotate(r, resample=Image.BICUBIC, center=(W / 2, H / 2)).transform(im.size, Image.AFFINE, (1 / 1.09, 0, W / 2 * (1 - 1 / 1.09), 0, 1 / 1.09, H / 2 * (1 - 1 / 1.09)), Image.BICUBIC)

from PIL import ImageDraw, ImageFont
FB = '/usr/share/fonts/opentype/inter/Inter-Black.otf'; FM = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
def hud(im, t, a=1.0):
    o = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o); A = int(255 * a)
    f1 = ImageFont.truetype(FB, 40); f2 = ImageFont.truetype(FM, 30); f3 = ImageFont.truetype(FB, 56)
    # Ecken-Rahmen
    for (x, y, sx, sy) in [(60, 90, 1, 1), (W - 60, 90, -1, 1), (60, H - 150, 1, -1), (W - 60, H - 150, -1, -1)]:
        d.line([(x, y), (x + 70 * sx, y)], fill=(255, 255, 255, int(A * .85)), width=6); d.line([(x, y), (x, y + 70 * sy)], fill=(255, 255, 255, int(A * .85)), width=6)
    if int(t * 2) % 2 == 0: d.ellipse([92, 122, 124, 154], fill=(235, 45, 40, A))
    d.text((138, 116), 'REC', font=f1, fill=(255, 255, 255, A))
    d.text((92, 172), f'00:{int(t):02d}:{int((t % 1) * 24):02d}', font=f2, fill=(255, 255, 255, int(A * .8)))
    # Schnitt-Zähler rechts oben
    d.rounded_rectangle([W - 400, 112, W - 92, 196], radius=18, fill=(17, 23, 33, int(A * .82)), outline=(240, 128, 30, A), width=4)
    d.text((W - 378, 134), 'SCHNITTE', font=f2, fill=(255, 255, 255, A)); d.text((W - 150, 120), '0', font=f3, fill=(240, 128, 30, A))
    # Höhe / Tempo unten
    y = path(t, 1)[1]; v = speed(t) * 3.6
    d.text((92, H - 225), f'H {y:4.1f} m', font=f1, fill=(255, 255, 255, A))
    tw = d.textlength(f'{v:3.0f} km/h', font=f1); d.text((W - 92 - tw, H - 225), f'{v:3.0f} km/h', font=f1, fill=(255, 255, 255, A))
    # Fadenkreuz
    cx, cy = W // 2, H // 2; c = (255, 255, 255, int(A * .55))
    for a0, a1, b0, b1 in [(-50, -18, 0, 0), (18, 50, 0, 0)]: d.line([(cx + a0, cy), (cx + a1, cy)], fill=c, width=4)
    d.line([(cx, cy - 50), (cx, cy - 18)], fill=c, width=4); d.line([(cx, cy + 18), (cx, cy + 50)], fill=c, width=4)
    b = im.convert('RGBA'); b.alpha_composite(o); return b.convert('RGB')

LAYERS = [('hk', 0.05, 2.7, 0.05, 0.25), ('c1', 3.2, 6.6, 0.2, 0.2), ('bx', 7.6, 19.1, 0.3, 0.2), ('c2', 7.8, 11.0, 0.2, 0.2), ('c3', 11.4, 14.6, 0.2, 0.2),
          ('c4', 15.0, 18.5, 0.2, 0.2), ('c5', 18.9, 20.9, 0.08, 0.3), ('c6', 22.4, 26.0, 0.25, 0.2), ('loc', 27.0, 31.2, 0.35, 0.25), ('zero', 31.6, 35.7, 0.25, 0.2)]
def frame(t):
    if t < 36.0:
        im = fpv(grade(at(t)), t)
        if t < 0.25: im = ImageEnhance.Brightness(zoom(im, 1.0 + 0.12 * (1 - t / 0.25) ** 2)).enhance(1.0 + 0.6 * (1 - t / 0.25))
        if 19.25 <= t < 19.85: k = (t - 19.25) / 0.6; im = ImageEnhance.Brightness(zoom(im, 1 + 0.06 * math.sin(math.pi * k))).enhance(1 + 0.45 * math.sin(math.pi * k))
        if t < 35.7: im = hud(im, t, min(1, max(0, (t - 0.4) / 0.4)) * min(1, (35.7 - t) / 0.3))
        for tid, a, b, fi, fo in LAYERS:
            e = env(t, a, b, fi, fo)
            if e:
                if tid == 'c5': im = over(im, tid, e) if e >= 1 or t > 19.5 else over(im, tid, e)
                else: im = over(im, tid, e)
        if t > 35.75: im = ImageEnhance.Brightness(im).enhance(max(0.55, (36.0 - t) / 0.25))
        return im
    if t < 44.2: return over(blur(35.9), 'fx', env(t, 36.0, 44.2, 0.3, 0.25))
    return over(blur(35.95, 18, 0.38), 'pq', env(t, 44.25, 99, 0.35, 0))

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
    from mix_film2 import motor
    sound.CH = [(47, [66, 71, 74, 78]), (43, [67, 71, 74, 79]), (50, [66, 69, 74, 78]), (45, [64, 69, 73, 76])]  # Bm · G · D · A – treibend, Flug
    mu = music(L, t_pulse=2.7, t_drop=19.6, t_break=TEND - 3.0, t_logo=TEND, bar=2.25, t_cta=TEND + 1.0)
    fx = ambience(L, [(0, 7.2, 'morning'), (7.2, 19.6, 'interior'), (19.6, 36.0, 'morning')])
    S2 = lambda s: np.stack([s, s], 1)
    # Drohnen-Surren: Tonhöhe und Lautstärke folgen dem Tempo
    n = T(36.2); tt = np.arange(n) / SR
    v = np.interp(tt, np.arange(0, 36.2, 0.05), [speed(x) for x in np.arange(0, 36.2, 0.05)])
    f0 = 150 + 9 * v; ph = 2 * np.pi * np.cumsum(f0) / SR
    buzz = sum(np.sin(k * ph + 0.3 * k) / k ** 0.9 for k in range(1, 9)) * (1 + 0.15 * np.sin(2 * np.pi * 31 * tt))
    buzz = bp(buzz, 120, 5000) * (0.035 + 0.004 * v)
    wind = bp(rng.standard_normal(n), 400, 4000) * np.clip(v / 12, 0, 1.2) ** 2 * 0.12
    e = np.minimum(1, tt / 0.3) * np.minimum(1, np.maximum(0, (36.0 - tt) / 0.6))
    add(fx, S2((buzz + wind) * e), 0.0, 1.0)
    add(fx, reverb(S2(impact(0.6)[:, 0] if impact(0.6).ndim > 1 else impact(0.6)), 2.0, wet=0.3), 0.0, 0.5)
    gate(fx, 3.2, 6.6); add(fx, motor(3.4), 3.2, 0.8)                     # Tor
    add(fx, whoosh(1.0, 0.6), 6.4, 0.5)                                   # durchs Tor
    add(fx, whoosh(0.8, 0.5), 11.0, 0.3)                                  # Kurve zur Stiege
    add(fx, whoosh(1.2, 0.5, 200, 6000), 18.8, 0.8); add(fx, reverb(S2(impact(0.5)[:, 0] if impact(0.5).ndim > 1 else impact(0.5)), 1.5, wet=0.3), 19.55, 0.35)  # durchs Fenster
    add(fx, whoosh(1.0, 0.6), 35.6, 0.35)
    V = os.path.join(ROOT, 'audio', 'vo', 'raw_%s.wav')
    tail = [('09', TEND + 0.5, 1.0), ('10', TEND + 2.8, 1.1)] if brand == 's' else [('m09', TEND + 0.5, 1.0), ('m10', TEND + 2.8, 1.12)]
    vo = [('fl01', 0.3, 1.0), ('fl02', 7.2, 1.0), ('fl03', 12.6, 1.0), ('fl04', 18.4, 1.0), ('fl05', 27.2, 1.0), ('fl06', 36.15, 1.12), ('fl07', 44.5, 1.0)] + tail
    return mix(L, mu, fx, [(V % n, t, sp) for n, t, sp in vo], os.path.join(OUTF, f'audio_{brand}.wav'))

def video(brand):
    name = {'s': 'Schmacher', 'r': 'Russinov'}[brand]
    endimg = os.path.join(TT, f'end_{brand}.png')
    last = os.path.join(OUTF, f'f{int(round(TEND * FPS)) - 1:05d}.jpg')
    out = os.path.join(EXP, f'{name}_EinFlug_9x16_ohneStartbild.mp4')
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
    print('D16 DONE')

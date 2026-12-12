# „Ziel erreicht“ – Navi-Parodie: Route zur eigenen Halle, Abbiege-Ansagen = Fakten, Zoom von der Karte ins echte Foto
# python3 d21_build.py [frames|audio|video|all|test t1,t2 out.jpg]
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FR3D = os.path.join(HERE, '..', 'out', 'd21'); TT = os.path.join(HERE, 'd21_titles')
OUTF = os.path.join(HERE, '..', 'out', 'd21_comp'); os.makedirs(OUTF, exist_ok=True)
EXP = os.path.join(ROOT, 'export', 'daily', '2026-12-09'); os.makedirs(EXP, exist_ok=True)
PH = os.path.join(ROOT, 'referenz-fotos', 'stand-2026-12', 'aufgehuebscht')
FPS, W, H = 24, 1080, 1920
TEND, L = 46.4, 53.6
N3D = 288



from PIL import ImageDraw, ImageFont
_tc = {}
def title(tid):
    if tid not in _tc: _tc[tid] = Image.open(os.path.join(TT, tid + '.png')).convert('RGBA')
    return _tc[tid]
def alpha(t, a):
    if a >= 1: return t
    t = t.copy(); t.putalpha(t.getchannel('A').point(lambda v: int(v * a))); return t
def layer(base, img, a=1.0):
    b = base.convert('RGBA'); b.alpha_composite(alpha(img, a)); return b.convert('RGB')
def over(bg, tid, a=1.0): return bg if a <= 0 else layer(bg, title(tid), a)
def env(t, a, b, fi=0.3, fo=0.3):
    if t < a or t > b: return 0
    return min(1, (t - a) / fi if fi else 1, (b - t) / fo if fo else 1)
def sm(k): k = min(1, max(0, k)); return k * k * (3 - 2 * k)
def oback(k): k = min(1, max(0, k)); c = 1.7; return 1 + (c + 1) * (k - 1) ** 3 + c * (k - 1) ** 2
def xform(img, s=1.0, rot=0.0, dx=0.0, dy=0.0, cx=W / 2, cy=H / 2):
    if rot: img = img.rotate(rot, resample=Image.BICUBIC, center=(cx, cy))
    if s != 1 or dx or dy: img = img.transform(img.size, Image.AFFINE, (1 / s, 0, cx - (cx + dx) / s, 0, 1 / s, cy - (cy + dy) / s), Image.BICUBIC)
    return img
_em = {}
def emoji(ch, size):
    k = (ch, size)
    if k not in _em:
        f = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)
        im = Image.new('RGBA', (150, 150)); ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
        _em[k] = im.crop(im.getbbox()).resize((size, size), Image.LANCZOS)
    return _em[k]
IMG = os.path.join(HERE, 'd21_img')
_ic = {}
def img(n):
    if n not in _ic:
        im = Image.open(os.path.join(IMG, n)).convert('RGB')
        if n == 'nah.jpg': im = im.crop((424, 0, 1456, 1834)).resize((W, H), Image.LANCZOS)
        _ic[n] = im
    return _ic[n]
MAP2 = None
def mapbase():
    global MAP2
    if MAP2 is None: MAP2 = Image.open(os.path.join(TT, 'map2x.png')).convert('RGB')
    return MAP2
R = [(200, 1500), (200, 1240), (470, 1240), (470, 960), (700, 960), (700, 760), (800, 760)]
SEG = [math.dist(R[i], R[i + 1]) for i in range(len(R) - 1)]; RLEN = sum(SEG)
DEST = (830, 655)
def mapview(z=1.0, cx=540, cy=960, prog=0.0, pins=1.0, car=True):
    w2, h2 = 2160 / z, 3840 / z
    im = mapbase().crop((int(2 * cx - w2 / 2), int(2 * cy - h2 / 2), int(2 * cx + w2 / 2), int(2 * cy + h2 / 2))).resize((W, H), Image.BILINEAR)
    P = lambda p: ((p[0] - cx) * z + 540, (p[1] - cy) * z + 960)
    d = ImageDraw.Draw(im)
    if prog > 0:
        L_ = prog * RLEN; pts = [R[0]]; acc = 0
        for i, sg in enumerate(SEG):
            if acc + sg <= L_: pts.append(R[i + 1]); acc += sg
            else:
                f = (L_ - acc) / sg; pts.append((R[i][0] + (R[i + 1][0] - R[i][0]) * f, R[i][1] + (R[i + 1][1] - R[i][1]) * f)); break
        sp = [P(p) for p in pts]
        for wdt, col in ((int(34 * z), (255, 255, 255)), (int(22 * z), (240, 128, 30))):
            d.line(sp, fill=col, width=wdt)
            for p in sp: d.ellipse([p[0] - wdt / 2, p[1] - wdt / 2, p[0] + wdt / 2, p[1] + wdt / 2], fill=col)
        if car:
            hx, hy = sp[-1]; r = 30 * z
            d.ellipse([hx - r - 6, hy - r - 6, hx + r + 6, hy + r + 6], fill=(255, 255, 255)); d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=(47, 140, 255))
    if pins > 0:
        sx, sy = P(R[0]); r = 22 * z
        d.ellipse([sx - r - 6, sy - r - 6, sx + r + 6, sy + r + 6], fill=(255, 255, 255)); d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(47, 140, 255))
        px, py = P(DEST); r = 30 * z
        d.polygon([(px - r * 0.8, py - r * 0.6), (px + r * 0.8, py - r * 0.6), (px, py + r * 1.4)], fill=(240, 128, 30))
        d.ellipse([px - r, py - 2 * r, px + r, py], fill=(240, 128, 30)); d.ellipse([px - r * 0.4, py - 1.4 * r, px + r * 0.4, py - 0.6 * r], fill=(255, 255, 255))
        if z < 1.05:
            im = layer(im, title('pinS'), pins); im = layer(im, title('pinD'), pins)
    return im
def dark(im, f): return ImageEnhance.Brightness(im).enhance(f)
def slide_in(tid, k, dist=-450):
    return xform(title(tid), 1, 0, 0, dist * (1 - oback(k / 0.45)) if k < 0.45 else 0)

T_M = [8.6, 12.4, 16.2, 20.0]; M_IMG = ['t1.50.jpg', 't2.50.jpg', 't3.50.jpg', 't5.50.jpg']
T_Z, T_A, T_F, T_Q = 23.8, 28.0, 33.0, 43.0
def confetti(im, k):
    d = ImageDraw.Draw(im); r = np.random.default_rng(3)
    cols = [(240, 128, 30), (255, 255, 255), (42, 140, 74), (47, 140, 255), (255, 200, 60)]
    for j in range(110):
        x0 = r.uniform(-50, 1130); v = r.uniform(250, 700); t0 = r.uniform(0, 0.5); kk = k - t0
        if kk <= 0: continue
        y = -60 - r.uniform(0, 400) + v * kk + 180 * kk * kk; x = x0 + 40 * math.sin(kk * r.uniform(2, 5) + j)
        if y > H + 40: continue
        a = kk * r.uniform(3, 8) + j; s1, s2 = r.uniform(10, 18), r.uniform(5, 9); c, sn = math.cos(a), math.sin(a)
        pts = [(x + c * dx - sn * dy, y + sn * dx + c * dy) for dx, dy in ((-s1, -s2), (s1, -s2), (s1, s2), (-s1, s2))]
        d.polygon(pts, fill=cols[j % 5])
    return im

def photo_seg(t, i):
    k = t - T_M[i]
    im = xform(img(M_IMG[i]), 1.0 + 0.09 * k / 3.8)
    im = layer(im, title('tagv')); im = layer(im, title('eta'))
    return layer(im, slide_in(f'm{i + 1}', k - 0.1) if k > 0.1 else alpha(title('eta'), 0))

def frame(t):
    if t < 4.6:
        im = mapview(1.0, pins=sm((t - 2.9) / 0.4))
        dk = 0.45 + 0.55 * sm((t - 2.6) / 0.4); im = dark(im, dk)
        a = env(t, 0.1, 2.75, 0.01, 0.2)
        if a > 0:
            s = max(0.01, oback((t - 0.1) / 0.4)) if t < 0.5 else 1.0
            im = layer(im, xform(title('calc'), s, 0, 0, 0, 540, 900), a)
            d = ImageDraw.Draw(im); ang = t * 400
            if a > 0.5: d.arc([470, 800, 610, 940], ang, ang + 260, fill=(240, 128, 30), width=16)
        if t > 2.6: im = layer(im, slide_in('dest', t - 2.6))
        return im
    if t < T_M[0]:
        k = t - 4.6
        im = mapview(1.0, prog=sm(k / 2.8))
        im = layer(im, title('dest'))
        im = layer(im, xform(title('eta'), 1, 0, 0, 400 * (1 - oback((k - 0.2) / 0.45))) if k < 0.65 else title('eta'), 1 if k > 0.2 else 0)
        if t > T_M[0] - 0.35: im = Image.blend(im, photo_seg(T_M[0] + 0.001, 0), sm((t - T_M[0] + 0.35) / 0.35))
        return im
    if t < T_Z:
        i = max(j for j in range(4) if T_M[j] <= t)
        im = photo_seg(t, i)
        if i < 3 and t > T_M[i + 1] - 0.3: im = Image.blend(im, photo_seg(T_M[i + 1] + 0.001, i + 1), sm((t - T_M[i + 1] + 0.3) / 0.3))
        return im
    if t < T_A:
        if t < 24.2:
            m = layer(mapview(1.0, prog=1.0), title('eta'))
            return Image.blend(photo_seg(T_Z - 0.001, 3), m, sm((t - T_Z) / 0.4))
        if t < 25.6:
            e = ((t - 24.2) / 1.4) ** 2.2; z = 1 + 4 * e
            im = mapview(z, 540 + (DEST[0] - 540) * min(1, e * 1.6), 960 + (DEST[1] - 960) * min(1, e * 1.6), prog=1.0, car=False)
            if t > 25.2:
                td = xform(img('t0.50.jpg'), 1.0 + 0.5 * (t - 25.2), 0, 100, 40, 440, 920)
                im = Image.blend(im, td, sm((t - 25.2) / 0.4))
            return im
        if t < 27.0:
            im = xform(img('t0.50.jpg'), 1.2 + 0.5 * (t - 25.6) / 1.4, 0, 100, 40, 440, 920)
            if t > 26.6: im = Image.blend(im, xform(img('t4.50.jpg'), 1.0 + 0.12 * (t - 26.6)), sm((t - 26.6) / 0.4))
            return im
        im = xform(img('t4.50.jpg'), 1.05 + 0.15 * (t - 27.0))
        if t > 27.6: im = ImageEnhance.Brightness(im).enhance(1 + 3 * sm((t - 27.6) / 0.4))
        return im
    if t < T_F:
        k = t - T_A
        im = xform(img('nah.jpg'), 1.0 + 0.08 * (1 - sm(k / 1.2)) + 0.006 * k)
        if k < 0.3: im = ImageEnhance.Brightness(im).enhance(1 + 3 * (1 - k / 0.3))
        im = confetti(im, k)
        im = layer(im, title('tage')); im = layer(im, title('eta'))
        if k > 0.15: im = layer(im, xform(title('arr'), max(0.01, oback((k - 0.15) / 0.4)) if k < 0.55 else 1, 0, 0, 0, 540, 200))
        if t > T_F - 0.35: im = Image.blend(im, frame(T_F + 0.4), sm((t - T_F + 0.35) / 0.35))
        return im
    if t < T_Q:
        bg = dark(mapview(1.0, prog=1.0, pins=0), 0.55)
        return over(bg, 'fx', env(t, T_F, T_Q, 0.01, 0.25))
    return over(Image.new('RGB', (W, H), (17, 23, 33)), 'pq', env(t, T_Q + 0.05, 99, 0.35, 0))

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
    sound.CH = [(43, [67, 71, 74, 79]), (40, [64, 67, 71, 76]), (36, [64, 67, 72, 76]), (38, [62, 66, 69, 74])]  # G · Em · C · D – Roadtrip, locker
    mu = music(L, t_pulse=4.6, t_drop=T_A, t_break=TEND - 3.0, t_logo=TEND, bar=2.0, t_cta=TEND + 1.0)
    fx = buf(L); S2 = lambda s: np.stack([s, s], 1)
    for j in range(5): add(fx, S2(beep(880, 0.05)), 0.2 + j * 0.45, 0.35)                                  # Rechnen …
    for i, f in enumerate([988, 1319]): add(fx, S2(beep(f, 0.14)), 2.65 + i * 0.13, 0.9)                     # Route gefunden
    add(fx, whoosh(0.6, 0.4), 4.55, 0.4)
    for t0 in T_M:
        for i, f in enumerate([1175, 1568]): add(fx, S2(beep(f, 0.11)), t0 + i * 0.12, 0.8)                  # Navi-Gong
        add(fx, whoosh(0.5, 0.35), t0 - 0.3, 0.45)
    road = lp(rng.standard_normal(T(15.2)), 300) * 0.18; add(fx, S2(road), 8.6, 0.8)                         # Fahrgeräusch
    rise = hp(rng.standard_normal(T(3.8)), 1500) * np.linspace(0, 1, T(3.8)) ** 2 * 0.25; add(fx, S2(rise), 24.2, 1.0)
    x = impact(0.5); x = x if x.ndim > 1 else S2(x); add(fx, reverb(x, 1.6, wet=0.3), T_A, 0.5)
    for i, f in enumerate([1047, 1319, 1568, 2093]): add(fx, S2(beep(f, 0.16)), T_A + 0.05 + i * 0.11, 0.9)  # Ziel erreicht
    add(fx, whoosh(0.6, 0.4), T_F - 0.2, 0.5); add(fx, whoosh(0.6, 0.4), T_Q - 0.1, 0.5)
    V = os.path.join(ROOT, 'audio', 'vo', 'raw_%s.wav')
    tail = [('09', TEND + 0.5, 1.0), ('10', TEND + 2.8, 1.1)] if brand == 's' else [('m09', TEND + 0.5, 1.0), ('m10', TEND + 2.8, 1.12)]
    vo = [('nv01', 0.3, 1.05), ('nv02', 4.7, 1.0), ('nv03', 8.85, 1.0), ('nv04', 12.6, 1.0), ('nv05', 16.45, 1.0), ('nv06', 20.25, 1.0),
          ('nv07', T_A + 0.3, 1.0), ('s04', T_F + 0.4, 1.15), ('nv09', T_Q + 0.9, 1.0)] + tail
    return mix(L, mu, fx, [(V % n, t, sp) for n, t, sp in vo], os.path.join(OUTF, f'audio_{brand}.wav'))

def video(brand):
    name = {'s': 'Schmacher', 'r': 'Russinov'}[brand]
    endimg = os.path.join(TT, f'end_{brand}.png')
    out = os.path.join(EXP, f'{name}_Ziel_9x16_ohneStartbild.mp4')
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
    print('D21 DONE')

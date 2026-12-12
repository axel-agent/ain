# „Das Rezept für deinen Betrieb“ – Kochshow-Parodie: Zutaten in die Schüssel, umrühren, Ofen, Ding! – echte Halle
# python3 d17_build.py [frames|audio|video|all]
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FR3D = os.path.join(HERE, '..', 'out', 'd20'); TT = os.path.join(HERE, 'd20_titles')
OUTF = os.path.join(HERE, '..', 'out', 'd20_comp'); os.makedirs(OUTF, exist_ok=True)
EXP = os.path.join(ROOT, 'export', 'daily', '2026-12-08'); os.makedirs(EXP, exist_ok=True)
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
KIT = None
def kit():
    global KIT
    if KIT is None: KIT = title('kit').convert('RGB')
    return KIT.copy()

T_ING = [6.4 + 3.2 * i for i in range(5)]
BOWL_Y = 1450
def splash(im, t, t0):
    k = t - t0
    if not 0 <= k < 0.6: return im
    d = ImageDraw.Draw(im, 'RGBA'); r = np.random.default_rng(int(t0 * 10))
    for _ in range(22):
        ang = r.uniform(math.pi * 1.1, math.pi * 1.9); v = r.uniform(500, 1100)
        x = 540 + math.cos(ang) * v * k; y = BOWL_Y - 20 + math.sin(ang) * v * k + 1600 * k * k
        rad = r.uniform(8, 20) * (1 - k / 0.6); col = (240, 128, 30) if r.random() < 0.6 else (255, 255, 255)
        d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=col + (230,))
    return im
def bowl_scene(t, wob=0.0):
    im = kit()
    for i, t0 in enumerate(T_ING):
        if t0 <= t < t0 + 3.0:
            k = t - t0
            card = title(f'ig{i + 1}')
            if k < 0.45: img = xform(card, 1.0, -8 * (1 - oback(k / 0.45)), 1100 * (1 - oback(k / 0.45)), 0, 540, 690)
            elif k < 2.4: img = xform(card, 1.0 + 0.01 * math.sin(k * 3), 0, 0, 0, 540, 690)
            else:
                e = (k - 2.4) / 0.6; img = xform(card, 1 - 0.8 * e ** 1.3, 25 * e, 0, (BOWL_Y - 690) * e ** 2, 540, 690)
            im = layer(im, img)
    im = layer(im, xform(title('bowl'), 1.0, wob, 0, 0, 540, 1550))
    for t0 in T_ING: im = splash(im, t, t0 + 2.98)
    return im

def frame(t):
    if t < 3.0:
        k = t - 0.1; s = oback(k / 0.45) if k > 0 else 0.01
        im = layer(kit(), xform(title('hook'), max(0.01, s), 0, 0, 0, 540, 800))
        if t > 2.75: im = layer(im, alpha(title('rec'), 0))
        return im
    if t < 6.4:
        k = t - 3.0
        y = -1400 * (1 - oback(k / 0.5)) if k < 0.5 else (-1500 * sm((t - 6.0) / 0.4) if t > 6.0 else 0)
        im = layer(kit(), xform(title('rec'), 1.0, 0, 0, y, 540, 700))
        return layer(im, title('bowl'), sm((t - 5.6) / 0.5))
    if t < 22.4: return bowl_scene(t)
    if t < 24.4:
        k = t - 22.4
        im = bowl_scene(t, 4 * math.sin(k * 14))
        a = k * 9; sp = emoji('🥄', 260)
        b = im.convert('RGBA'); b.alpha_composite(sp.rotate(30 * math.sin(a), resample=Image.BICUBIC), (int(540 + 170 * math.cos(a) - 130), int(1300 + 40 * math.sin(a) - 130)))
        im = b.convert('RGB')
        d = ImageDraw.Draw(im, 'RGBA')
        for j in range(3):  # Wirbel
            r0 = 120 + j * 70; a0 = a * 1.3 + j
            d.arc([540 - r0, 1500 - r0 * 0.3, 540 + r0, 1500 + r0 * 0.3], math.degrees(a0), math.degrees(a0) + 120, fill=(255, 255, 255, 160), width=8)
        return over(im, 'stir', env(t, 22.5, 24.3, 0.2, 0.15))
    if t < 30.0:
        k = t - 24.4
        ov = title('oven').convert('RGB')
        im = Image.blend(bowl_scene(24.39), ov, sm(k / 0.4)) if k < 0.4 else ov
        if k > 0.4:  # Glut im Fenster pulsiert
            g = 1 + 0.12 * math.sin(k * 6)
            win = im.crop((180, 720, 900, 1700)); im.paste(ImageEnhance.Brightness(win).enhance(g), (180, 720))
        if k > 0.6 and int(k * 2.5) % 2 == 0 and k < 5.0: pass
        if t > 29.6: im = ImageEnhance.Brightness(im).enhance(1 + 2.0 * (t - 29.6) / 0.4)
        return over(im, 'ovcap', env(t, 24.8, 29.8, 0.25, 0.15))
    if t < 35.4:
        k = t - 30.0
        ph = Image.open(os.path.join(HERE, 'd20_img', 'ecke.jpg')).convert('RGB') if '_PHO' not in globals() else globals()['_PHO']
        globals()['_PHO'] = ph
        sc = H / ph.height; pw = int(ph.width * sc)
        z = 0.35 + 0.65 * oback(k / 0.6) if k < 0.6 else 1.0 + 0.012 * (k - 0.6)
        base = title('oven').convert('RGB')
        big = ph.resize((pw, H), Image.LANCZOS) if 'PHB' not in globals() else globals()['PHB']
        globals()['PHB'] = big
        x0 = int(pw * 0.62 - W / 2); full = big.crop((x0, 0, x0 + W, H))
        cy = 1210 + (960 - 1210) * min(1, k / 0.6)
        im = layer(base, xform(full.convert('RGBA'), z, 0, 0, cy - H / 2, W / 2, H / 2))
        if k < 0.2: im = ImageEnhance.Brightness(im).enhance(1 + 2.5 * (1 - k / 0.2))
        b = im.convert('RGBA'); r = np.random.default_rng(11)
        for j in range(14):  # Dampf
            kk = k - j * 0.18
            if kk <= 0: continue
            x = r.uniform(150, 930) + 40 * math.sin(kk * 2 + j); y = 1500 - kk * 380 - r.uniform(0, 300); sz = int(160 + kk * 140)
            if y < -300: continue
            puff = Image.new('RGBA', (sz * 2, sz * 2)); ImageDraw.Draw(puff).ellipse([sz // 2, sz // 2, sz * 3 // 2, sz * 3 // 2], fill=(255, 255, 255, int(110 * max(0, 1 - kk / 3))))
            b.alpha_composite(puff.filter(ImageFilter.GaussianBlur(sz / 6)), (int(x - sz), int(y - sz / 2)))
        for j in range(9):  # Funkeln
            ph_ = (k * 2.2 + j * 0.37) % 1.0; s = int(70 + 60 * math.sin(math.pi * ph_))
            if k > 0.4: b.alpha_composite(alpha(emoji('✨', s), math.sin(math.pi * ph_)), (int(r.uniform(60, 960)), int(r.uniform(320, 1350))))
        im = b.convert('RGB')
        return over(im, 'done', env(t, 30.4, 35.4, 0.25, 0.2))
    if t < 43.2: return over(kit(), 'fx', env(t, 35.45, 43.2, 0.3, 0.25)) if t > 35.75 else Image.blend(frame(35.39), over(kit(), 'fx', env(t, 35.45, 43.2, 0.3, 0.25)), (t - 35.4) / 0.35)
    return over(Image.new('RGB', (W, H), (17, 23, 33)), 'pq', env(t, 43.25, 99, 0.35, 0))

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
    sound.CH = [(41, [65, 69, 72, 77]), (46, [65, 70, 74, 77]), (48, [64, 67, 72, 76]), (41, [65, 69, 72, 77])]  # F · Bb · C · F – fröhlich, Kochshow
    mu = music(L, t_pulse=0.2, t_drop=30.0, t_break=TEND - 3.0, t_logo=TEND, bar=1.9, t_cta=TEND + 1.0)
    fx = buf(L); S2 = lambda s: np.stack([s, s], 1)
    for i, f in enumerate([1047, 1319, 1568]): add(fx, S2(beep(f, 0.15)), 0.1 + i * 0.1, 1.0)            # Jingle
    add(fx, whoosh(0.5, 0.35), 2.95, 0.5); add(fx, whoosh(0.5, 0.35), 6.0, 0.4)
    def plop(t):
        n = T(0.18); tt = np.arange(n) / SR; f = 520 * np.exp(-tt * 12) + 140
        add(fx, S2(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 22) * 0.7), t, 1.0)
    for t0 in T_ING: add(fx, whoosh(0.4, 0.3, 400, 5000), t0, 0.4); add(fx, whoosh(0.5, 0.3, 200, 2500), t0 + 2.45, 0.35); plop(t0 + 2.98)
    stir = lp(rng.standard_normal(T(2.0)), 900) * (0.5 + 0.5 * np.sin(2 * np.pi * 1.4 * np.arange(T(2.0)) / SR)) * 0.35
    add(fx, S2(stir), 22.4, 1.0)
    add(fx, whoosh(0.5, 0.35), 24.3, 0.5)
    for j in range(int(5.0 / 0.5)): add(fx, S2(beep(2400, 0.02)), 24.8 + j * 0.5, 0.5)                    # Ticken der Uhr
    hum = lp(rng.standard_normal(T(5.4)), 200) * 0.25; add(fx, S2(hum), 24.5, 0.8)
    n = T(1.8); tt = np.arange(n) / SR                                                                     # Ding!
    ding = (np.sin(2 * np.pi * 2093 * tt) + 0.5 * np.sin(2 * np.pi * 4186 * tt) + 0.3 * np.sin(2 * np.pi * 5274 * tt)) * np.exp(-tt * 2.2) * 0.35
    add(fx, S2(ding), 29.95, 1.2); x = impact(0.5); x = x if x.ndim > 1 else S2(x); add(fx, reverb(x, 1.6, wet=0.3), 30.0, 0.4)
    steam = hp(rng.standard_normal(T(3.0)), 2500) * np.exp(-np.arange(T(3.0)) / SR * 1.0) * 0.12; add(fx, S2(steam), 30.1, 1.0)
    add(fx, whoosh(0.6, 0.4), 35.3, 0.5); add(fx, whoosh(0.6, 0.4), 43.1, 0.5)
    V = os.path.join(ROOT, 'audio', 'vo', 'raw_%s.wav')
    tail = [('09', TEND + 0.5, 1.0), ('10', TEND + 2.8, 1.1)] if brand == 's' else [('m09', TEND + 0.5, 1.0), ('m10', TEND + 2.8, 1.12)]
    vo = [('rz01', 0.4, 1.0), ('rz02', 3.2, 1.0), ('rz03', 6.55, 1.0), ('rz04', 9.8, 1.0), ('rz05', 13.0, 1.0), ('rz06', 16.2, 1.0), ('rz07', 19.3, 1.0),
          ('rz08', 22.6, 1.0), ('rz09', 24.6, 1.15), ('rz10', 30.15, 1.0), ('s04', 35.6, 1.15), ('rz11', 43.6, 1.0)] + tail
    return mix(L, mu, fx, [(V % n, t, sp) for n, t, sp in vo], os.path.join(OUTF, f'audio_{brand}.wav'))

def video(brand):
    name = {'s': 'Schmacher', 'r': 'Russinov'}[brand]
    endimg = os.path.join(TT, f'end_{brand}.png')
    out = os.path.join(EXP, f'{name}_Rezept_9x16_ohneStartbild.mp4')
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
    print('D20 DONE')

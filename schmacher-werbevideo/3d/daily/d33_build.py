# „Der kürzeste Tag“ (Wintersonnenwende) – Zeitraffer über der echten Front (Stand Dez.): Sonnenaufgang, flacher Wintersonnenbogen, Abendrot, Nacht mit leuchtenden Torfenstern; Finale: die Sonne geht wieder auf
# python3 d33_build.py [frames|audio|video|all|test t1,t2 out.jpg]
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FR3D = os.path.join(HERE, '..', 'out', 'd33'); TT = os.path.join(HERE, 'd33_titles')
OUTF = os.path.join(HERE, '..', 'out', 'd33_comp'); os.makedirs(OUTF, exist_ok=True)
EXP = os.path.join(ROOT, 'export', 'daily', '2026-12-21'); os.makedirs(EXP, exist_ok=True)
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
IMG = os.path.join(HERE, 'd33_img'); OR = (240, 128, 30)
_ic = {}
def img(n):
    if n not in _ic:
        im = Image.open(os.path.join(IMG, n)).convert('RGB')
        if im.size != (W, H):
            cw = int(im.height * 9 / 16); x0 = int((im.width - cw) * 0.5); im = im.crop((x0, 0, x0 + cw, im.height)).resize((W, H), Image.LANCZOS)
        _ic[n] = im
    return _ic[n]
def bgt(tid):
    if ('bg', tid) not in _ic: _ic[('bg', tid)] = title(tid).convert('RGB')
    return _ic[('bg', tid)]




FB = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 30)
FCL = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf', 58)
rg = np.random.default_rng(33)
FR = np.array(ImageEnhance.Color(Image.open(os.path.join(IMG, 'front.jpg'))).enhance(1.15), np.float32) / 255
SKY = np.array(Image.open(os.path.join(IMG, 'sky.png')).filter(ImageFilter.GaussianBlur(1.5)), np.float32)[..., None] / 255
WINR = [(56, 780, 344, 1020, 0), (600, 720, 1008, 1000, 1)]
def _wm():
    m = Image.new('L', (W, H)); d = ImageDraw.Draw(m)
    for x0, y0, x1, y1, _ in WINR: d.rectangle([x0, y0, x1, y1], fill=255)
    return m
WM = [None, None]
for k in range(2):
    m = Image.new('L', (W, H)); x0, y0, x1, y1, _ = WINR[k]; ImageDraw.Draw(m).rectangle([x0, y0, x1, y1], fill=255); WM[k] = np.array(m.filter(ImageFilter.GaussianBlur(2)), np.float32)[..., None] / 255
GLOW = []
for k in range(2):
    m = Image.new('L', (W, H)); x0, y0, x1, y1, _ = WINR[k]; d = ImageDraw.Draw(m); d.rectangle([x0, y0, x1, y1], fill=255)
    d.polygon([(x0, y1 + 160), (x1, y1 + 160), (x1 + 120, y1 + 420), (x0 - 120, y1 + 420)], fill=90)   # Lichtschein am Boden
    GLOW.append(np.array(m.filter(ImageFilter.GaussianBlur(60)), np.float32)[..., None] / 255)
WARM = np.array([1.0, 0.72, 0.38], np.float32)
_lum = FR.mean(2, keepdims=True); LIT = np.clip(np.array([1.0, 0.76, 0.42], np.float32) * (0.35 + 0.75 * _lum ** 1.2), 0, 1)
yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
ST = np.zeros((H, W), np.float32)
for _ in range(260):
    x, y = int(rg.uniform(0, W)), int(rg.uniform(0, 760)); ST[y, x] = rg.uniform(0.4, 1.0)
ST = np.array(Image.fromarray((ST * 255).astype('uint8')).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.8)), np.float32)[..., None] / 255
CL = np.array(Image.fromarray((rg.random((24, 60)) * 255).astype('uint8')).resize((W * 2, 900), Image.BICUBIC).filter(ImageFilter.GaussianBlur(40)), np.float32) / 255
CL = np.clip((CL - 0.55) * 3, 0, 1)
SR_, SS_ = 7.75, 16.33
def hour(t):
    if t < 31.0: return 6.5 + t * 12.5 / 30
    if t < 33.6: k = sm((t - 31.0) / 2.6); return 6.5 + 31.0 * 12.5 / 30 + (31.85 - 19.42) * k
    return 31.85 + (t - 33.6) * 0.35
def elev(h):
    h = h % 24
    if SR_ - 1.5 < h < SS_ + 1.5: return math.sin(math.pi * (h - SR_) / (SS_ - SR_)) if SR_ <= h <= SS_ else -min(abs(h - SR_), abs(h - SS_)) / 1.5 * 0.4
    return -0.4
def sky_at(t):
    h = hour(t); e = elev(h); L = min(1, max(0, (e + 0.12) / 0.4)); tw = math.exp(-(e / 0.16) ** 2) * (1 if -0.4 < e < 0.35 else 0)
    night = np.array([4, 8, 20], np.float32) / 255 * (1 - yy) + np.array([16, 28, 58], np.float32) / 255 * yy
    tws = np.array([40, 46, 100], np.float32) / 255 * (1 - yy) + np.array([255, 128, 60], np.float32) / 255 * np.clip(yy * 2.6, 0, 1)
    day = FR
    sk = night * (1 - L) + day * L; sk = sk * (1 - 0.75 * tw) + tws * 0.75 * tw
    sk = sk + ST * max(0, 1 - L * 4)
    # Wolken ziehen
    off = int((t * 18) % W); cl = np.zeros((H, W), np.float32); cl[:900] = CL[:, off:off + W]
    ccol = np.array([0.95, 0.95, 1.0]) * L + np.array([1.0, 0.55, 0.35]) * tw * 0.8 + np.array([0.12, 0.14, 0.22]) * (1 - L)
    sk = sk * (1 - cl[..., None] * 0.35) + ccol * cl[..., None] * 0.35
    # Sonne
    if -0.3 < e:
        p = (h % 24 - SR_) / (SS_ - SR_); sx = 60 + p * 960; sy = 760 - e * 320
        d = np.sqrt((_xx - sx) ** 2 + (_yy - sy) ** 2); col = np.array([1.0, 0.92, 0.75]) * (1 - tw) + np.array([1.0, 0.6, 0.25]) * tw
        sk = sk + (np.exp(-(d / 40) ** 2) * 1.2 + np.exp(-(d / 260) ** 2) * 0.35)[..., None] * col
    return np.clip(sk, 0, 1.5), L, tw, e
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
def lights(t):
    """wie stark leuchten die Fenster (links, rechts)"""
    out = []
    for k, ton in enumerate([21.9, 22.8]):
        on = sm((t - ton) / 0.4) if t < 31.0 else 1.0
        if t >= 31.0: on = 1 - sm((t - 32.9) / 0.6)
        out.append(on)
    return out
def scene(t):
    sk, L, tw, e = sky_at(t)
    b = 0.16 + 0.84 * L; tint = np.array([0.55, 0.65, 1.0]) * (1 - L) + np.array([1, 1, 1]) * L
    tint = tint * (1 - 0.5 * tw) + np.array([1.25, 0.9, 0.7]) * 0.5 * tw
    bd = FR * b * tint
    for k, on in enumerate(lights(t)):
        if on > 0: bd = bd * (1 - WM[k] * on) + LIT * WM[k] * on; bd = bd + GLOW[k] * WARM * 0.55 * on * (1 - L)
    im = sk * SKY + bd * (1 - SKY)
    return Image.fromarray((np.clip(im, 0, 1) * 255).astype('uint8'))
def clock(im, t):
    h = hour(t) % 24; txt = f'{int(h):02d}:{int((h % 1) * 60):02d}'; d = ImageDraw.Draw(im, 'RGBA')
    d.rounded_rectangle([700, 250, 1030, 340], 22, fill=(17, 23, 33, 210)); d.text((865, 296), '🕗' and txt, font=FCL, fill=(255, 255, 255, 255), anchor='mm'); return im
def tag(im, txt, a=1.0, y=1726):
    if a <= 0: return im
    d = ImageDraw.Draw(im, 'RGBA'); w = d.textlength(txt, font=FB) + 50
    d.rounded_rectangle([540 - w / 2, y, 540 + w / 2, y + 56], 16, fill=(17, 23, 33, int(220 * a))); d.text((540, y + 28), txt, font=FB, fill=(255, 255, 255, int(255 * a)), anchor='mm'); return im
def chip(im, tid, t, a, b_):
    e = env(t, a, b_, 0.01, 0.2)
    if e <= 0: return im
    k = t - a; return layer(im, xform(title(tid), 1 + 0.4 * (1 - oback(k / 0.35)) if k < 0.35 else 1, 0, 0, 0, 540, 130), e)
def card(im, t, a, b_):
    k = sm((t - a) / 0.6) * (1 - sm((t - b_ + 0.5) / 0.5))
    if k <= 0: return im
    if 'card' not in _ic:
        ph = Image.open(os.path.join(IMG, '20261215_142653.jpg')).convert('RGB'); m = min(ph.size); x0 = int((ph.width - ph.height * 1.3) * 0.45)
        ph = ImageEnhance.Color(ph.crop((x0, 0, x0 + int(ph.height * 1.3), ph.height))).enhance(1.25).resize((560, 430), Image.LANCZOS)
        c = Image.new('RGBA', (600, 530), (250, 248, 242, 255)); c.paste(ph, (20, 20)); d = ImageDraw.Draw(c)
        d.text((300, 492), 'Fußbodenheizung · echtes Foto', font=FB, fill=(30, 34, 44, 255), anchor='mm')
        sh = Image.new('RGBA', (680, 610)); ImageDraw.Draw(sh).rectangle([40, 50, 640, 580], fill=(0, 0, 0, 150)); sh = sh.filter(ImageFilter.GaussianBlur(18)); sh.alpha_composite(c, (40, 40))
        _ic['card'] = sh.rotate(-4, resample=Image.BICUBIC, expand=True)
    c = _ic['card']; im = im.convert('RGBA'); x = int(W - c.width + 40 + (1 - k) * 700); im.alpha_composite(c, (x, 1080)); return im.convert('RGB')
def flare(im, t):
    k = env(t, 33.2, 34.6, 0.35, 0.9)
    if k <= 0: return im
    sx, sy = 120, 640; d = np.sqrt((_xx - sx) ** 2 + (_yy - sy) ** 2); ang = np.arctan2(_yy - sy, _xx - sx)
    rays = (0.5 + 0.5 * np.cos(ang * 14)) ** 6 * np.exp(-d / 700)
    a = np.array(im, np.float32) / 255 + ((np.exp(-(d / 120) ** 2) * 1.0 + rays * 0.5 + np.exp(-(d / 900) ** 2) * 0.25) * k)[..., None] * np.array([1.0, 0.85, 0.6])
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8'))
CH_ = [('c0', 0.6, 5.8), ('c1', 6.0, 10.6), ('c2', 10.8, 14.6), ('c3', 14.8, 18.8), ('c4', 19.0, 24.6), ('c5', 24.8, 31.0), ('c6', 33.6, 35.4)]
T_FX, T_Q = 35.4, 43.2
def body(t):
    z = 1.0 + 0.08 * sm(t / 31) if t < 31 else 1.08 - 0.08 * sm((t - 31) / 2.4)
    im = xform(scene(t), z, 0, 0, 0, 540, 900); return flare(im, t)
def frame(t):
    if t < T_FX:
        im = body(t)
        if t < 0.4: im = Image.blend(Image.new('RGB', (W, H)), im, t / 0.4)
        im = card(im, t, 19.2, 24.6); im = clock(im, t)
        im = tag(im, 'ECHTES FOTO · STAND DEZEMBER · TAGESZEIT: EFFEKT', env(t, 1.0, 99, 0.3, 0.1))
        for c, a, b_ in CH_: im = chip(im, c, t, a, b_)
        return im
    if t < T_Q:
        if 'fxbg' not in _ic: _ic['fxbg'] = ImageEnhance.Brightness(body(T_FX - 0.01).filter(ImageFilter.GaussianBlur(12))).enhance(0.55)
        im = over(_ic['fxbg'], 'fx', env(t, T_FX, T_Q, 0.3, 0.25))
        return Image.blend(frame(T_FX - 0.01), im, sm((t - T_FX) / 0.3)) if t < T_FX + 0.3 else im
    pq = title('pq').convert('RGB')
    return pq if t > T_Q + 0.3 else Image.blend(frame(T_Q - 0.01), pq, (t - T_Q) / 0.3)

def frames():
    from multiprocessing import Pool
    n = int(round(TEND * FPS))
    with Pool(int(os.environ.get('NP', '3'))) as pool: pool.map(_one, range(n), chunksize=8)
def _one(i):
    p = os.path.join(OUTF, f'f{i:05d}.jpg')
    if not os.path.exists(p) or os.environ.get('FORCE'): frame(i / FPS).save(p, quality=93)

def audio(brand):
    sys.path.insert(0, os.path.join(ROOT, 'audio')); import sound
    from sound import music, add, whoosh, impact, reverb, mix, beep, T, SR, lp, hp, bp as bpf, rng, buf, shimmer, pluck
    sound.CH = [(36, [64, 67, 72, 76]), (43, [62, 67, 71, 74]), (45, [64, 69, 72, 76]), (41, [65, 69, 72, 77])]  # C · G · Am · F – Tageslauf
    mu = music(L, t_pulse=6.0, t_drop=33.6, t_break=TEND - 3.0, t_logo=TEND, bar=2.0, t_cta=TEND + 1.0)
    fx = buf(L); S2 = lambda s: np.stack([s, s], 1); M = lambda x: x if x.ndim > 1 else S2(x)
    for k in range(0, 31): add(fx, M(beep(1800 if k % 4 else 2400, 0.02)), k * 1.0 + 0.5, 0.05)   # Uhr tickt
    for c, a, b_ in CH_: add(fx, M(pluck(84, 0.7)), a, 0.25); add(fx, M(shimmer(1.0)), a + 0.05, 0.15)
    for ton in (21.9, 22.8): add(fx, M(beep(140, 0.06)), ton, 0.5); add(fx, M(pluck(64, 0.8)), ton + 0.02, 0.2)   # Lichtschalter
    add(fx, M(whoosh(1.2, 0.6, 300, 4000)), 19.1, 0.4)
    add(fx, M(whoosh(2.6, 1.6, 150, 8000)), 31.0, 0.6); x = impact(1.0); add(fx, M(reverb(M(x), 2.0, wet=0.35)), 33.6, 0.65); add(fx, M(shimmer(3.0)), 33.3, 0.55)
    add(fx, M(whoosh(0.6, 0.4)), T_FX - 0.2, 0.45); add(fx, M(whoosh(0.6, 0.4)), T_Q - 0.1, 0.45)
    V = os.path.join(ROOT, 'audio', 'vo', 'raw_%s.wav')
    tail = [('09', TEND + 0.5, 1.0), ('10', TEND + 2.8, 1.1)] if brand == 's' else [('m09', TEND + 0.5, 1.0), ('m10', TEND + 2.8, 1.12)]
    vo = [('s04', T_FX + 0.3, 1.15), ('nv09', T_Q + 1.4, 1.0)] + tail
    return mix(L, mu, fx, [(V % n, t, sp) for n, t, sp in vo], os.path.join(OUTF, f'audio_{brand}.wav'))

def video(brand):
    name = {'s': 'Schmacher', 'r': 'Russinov'}[brand]
    endimg = os.path.join(TT, f'end_{brand}.png')
    out = os.path.join(EXP, f'{name}_kuerzesterTag_9x16_ohneStartbild.mp4')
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
    print('D33 DONE')

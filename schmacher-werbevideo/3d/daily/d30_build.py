# „Die Lupe“ – eine große Lupe wandert über abgedunkelte echte Fotos (Stand Dez.) und zeigt Details scharf und farbig; Szenenwechsel durch die Lupe hindurch
# python3 d30_build.py [frames|audio|video|all|test t1,t2 out.jpg]
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FR3D = os.path.join(HERE, '..', 'out', 'd30'); TT = os.path.join(HERE, 'd30_titles')
OUTF = os.path.join(HERE, '..', 'out', 'd30_comp'); os.makedirs(OUTF, exist_ok=True)
EXP = os.path.join(ROOT, 'export', 'daily', '2026-12-18'); os.makedirs(EXP, exist_ok=True)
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
IMG = os.path.join(HERE, 'd30_img'); OR = (240, 128, 30)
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
SS = 1.5   # Auflösung der scharfen Fassung
def pretty(im):
    im = ImageEnhance.Color(im).enhance(1.25); im = ImageEnhance.Contrast(im).enhance(1.08); return ImageEnhance.Brightness(im).enhance(1.03)
def crop916(n):
    im = Image.open(os.path.join(IMG, n)).convert('RGB'); a = im.width / im.height
    if a > 9 / 16: cw = int(im.height * 9 / 16); x0 = (im.width - cw) // 2; im = im.crop((x0, 0, x0 + cw, im.height))
    else: ch = int(im.width * 16 / 9); y0 = (im.height - ch) // 2; im = im.crop((0, y0, im.width, y0 + ch))
    return pretty(im)
_ph = {}
def ph(n):
    if n not in _ph:
        c = crop916(n); viv = c.resize((int(W * SS), int(H * SS)), Image.LANCZOS)
        dim = c.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3)); dim = ImageEnhance.Color(dim).enhance(0.3); dim = ImageEnhance.Brightness(dim).enhance(0.42)
        _ph[n] = (viv, dim, viv.resize((W, H), Image.LANCZOS))
    return _ph[n]
R0, M0 = 300, 2.0
# Szenen: (Datei, Start, Ende, [(t, x, y)], [(Chip, von, bis)])
SC = [('20261215_142439.jpg', 0.0, 5.6, [(0.0, 900, 1750), (1.3, 560, 900), (2.6, 560, 900), (3.4, 740, 860)], [('c0', 0.5, 2.7), ('c1', 3.1, 5.6)]),
      ('20261215_144400.jpg', 5.6, 12.0, [(5.6, 640, 760), (6.6, 650, 430), (8.6, 650, 430), (9.4, 560, 1150)], [('c2', 6.2, 8.8), ('c3', 9.4, 12.0)]),
      ('20261215_142653.jpg', 12.0, 17.6, [(12.0, 420, 700), (13.0, 600, 1220), (15.5, 700, 1300)], [('c4', 12.6, 17.6)]),
      ('20261124_115036.jpg', 17.6, 23.4, [(17.6, 540, 1300), (18.6, 545, 900), (21.0, 545, 880)], [('c5', 18.2, 23.4)]),
      ('20261215_142522.jpg', 23.4, 29.2, [(23.4, 300, 1100), (24.4, 740, 790), (27.0, 720, 760)], [('c6', 24.0, 29.2)])]
WOW = ('ecke_ganz.jpg', 29.2)
T_GROW, T_FX, T_Q = 30.6, 35.4, 43.2
DIVE = 0.7
def path(kf, t):
    if t <= kf[0][0]: return kf[0][1:]
    for (a, x0, y0), (b, x1, y1) in zip(kf, kf[1:]):
        if t <= b: k = sm((t - a) / (b - a)); return x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
    return kf[-1][1:]
def magview(viv, x, y, m):
    """Vollbild der vergrößerten Ansicht um (x, y)"""
    s = SS; return viv.transform((W, H), Image.AFFINE, (s / m, 0, s * (x - x / m), 0, s / m, s * (y - y / m)), Image.BICUBIC)
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
def lens(bg, viv, x, y, r, m, wob=0.0):
    r = max(1, r); d = np.sqrt((_xx - x) ** 2 + (_yy - y) ** 2)
    if r > 2300: return magview(viv, x, y, m)
    mv = np.array(magview(viv, x, y, m), np.float32)
    vg = np.clip(1 - ((d / r) ** 6) * 0.35, 0.6, 1)[..., None]; mv = mv * vg
    a = np.clip(r - d + 0.5, 0, 1)[..., None]
    # Schatten von Glas und Griff
    sh = Image.new('L', (W, H)); sd = ImageDraw.Draw(sh); ox, oy = 26, 40; rw = r * 1.08
    sd.ellipse([x - rw + ox, y - rw + oy, x + rw + ox, y + rw + oy], fill=120)
    ang = math.radians(45); hx0, hy0 = x + math.cos(ang) * rw, y + math.sin(ang) * rw; L_ = r * 1.15; hw = r * 0.12
    def hpoly(o=(0, 0), w=hw, l0=0, l1=L_):
        c, s_ = math.cos(ang), math.sin(ang); px, py = -s_, c
        p0 = (hx0 + c * l0 + o[0], hy0 + s_ * l0 + o[1]); p1 = (hx0 + c * l1 + o[0], hy0 + s_ * l1 + o[1])
        return [(p0[0] + px * w, p0[1] + py * w), (p1[0] + px * w, p1[1] + py * w), (p1[0] - px * w, p1[1] - py * w), (p0[0] - px * w, p0[1] - py * w)]
    sd.polygon(hpoly((ox, oy)), fill=120); sh = sh.filter(ImageFilter.GaussianBlur(24))
    b = np.array(bg, np.float32) * (1 - np.array(sh, np.float32)[..., None] / 255 * 0.6)
    out = Image.fromarray((b * (1 - a) + mv * a).clip(0, 255).astype('uint8'))
    d_ = ImageDraw.Draw(out, 'RGBA'); rw = r * 1.08; wd = max(4, int(r * 0.09))
    d_.polygon(hpoly(), fill=(32, 35, 44, 255)); d_.polygon(hpoly(w=hw * 0.55, l0=L_ * 0.35, l1=L_ * 0.55), fill=(240, 128, 30, 255))
    d_.polygon(hpoly(l0=-wd * 0.3, l1=r * 0.2, w=hw * 0.75), fill=(70, 74, 86, 255))
    d_.ellipse([x - rw, y - rw, x + rw, y + rw], outline=(38, 42, 52, 255), width=wd)
    d_.ellipse([x - rw + wd * 0.25, y - rw + wd * 0.25, x + rw - wd * 0.25, y + rw - wd * 0.25], outline=(120, 126, 140, 255), width=max(2, wd // 5))
    d_.arc([x - r * 0.86, y - r * 0.86, x + r * 0.86, y + r * 0.86], 200, 250, fill=(255, 255, 255, 110), width=max(3, int(r * 0.05)))
    d_.arc([x - r * 0.78, y - r * 0.78, x + r * 0.78, y + r * 0.78], 205, 225, fill=(255, 255, 255, 70), width=max(2, int(r * 0.025)))
    return out
def tag(im, txt, a=1.0):
    if a <= 0: return im
    d = ImageDraw.Draw(im, 'RGBA'); w = d.textlength(txt, font=FB) + 50
    d.rounded_rectangle([540 - w / 2, 1700, 540 + w / 2, 1756], 16, fill=(17, 23, 33, int(210 * a))); d.text((540, 1728), txt, font=FB, fill=(255, 255, 255, int(255 * a)), anchor='mm'); return im
def chip(im, tid, t, a, b_):
    e = env(t, a, b_, 0.01, 0.2)
    if e <= 0: return im
    k = t - a; return layer(im, xform(title(tid), 1 + 0.4 * (1 - oback(k / 0.35)) if k < 0.35 else 1, 0, 0, 0, 540, 130), e)
def scene_raw(i, t):
    n, a, b_, kf, _ = SC[i]; viv, dim, _v = ph(n); x, y = path(kf, t); r, m = R0, M0
    if i == 0 and t < 1.3: r = R0 * oback((t - 0.1) / 1.0)
    if t > b_ - DIVE: k = ((t - (b_ - DIVE)) / DIVE) ** 2.2; r = R0 + 2600 * k; m = M0 + 1.0 * k
    if i > 0 and t < a + DIVE: k = (1 - (t - a) / DIVE) ** 2.2; r = R0 + 2600 * k; m = M0 + 1.0 * k
    return lens(dim, viv, x, y, r, m)
def wow(t):
    n, a = WOW; viv, dim, v1 = ph(n); x, y = 740, 1240
    if t < a + DIVE: k = (1 - (t - a) / DIVE) ** 2.2; return lens(dim, viv, x, y, R0 + 2600 * k, M0 + k)
    if t < T_GROW: return lens(dim, viv, x, y, R0, M0)
    k = sm((t - T_GROW) / 0.9); m = M0 + (1 - M0) * k; r = R0 + 2400 * k ** 1.6
    im = lens(dim, viv, x, y, r, m)
    fl = env(t, T_GROW + 0.75, T_GROW + 1.3, 0.05, 0.5)
    if fl > 0: im = Image.blend(im, Image.new('RGB', (W, H), (255, 255, 255)), fl * 0.6)
    if t > T_GROW + 0.9: im = xform(v1, 1 + 0.025 * (t - T_GROW - 0.9))
    return im
def frame(t):
    if t < WOW[1]:
        i = max(j for j in range(len(SC)) if SC[j][1] <= t); im = scene_raw(i, t)
        if i > 0 and t < SC[i][1] + 0.12: im = Image.blend(scene_raw(i - 1, SC[i][1] - 0.001), im, (t - SC[i][1]) / 0.12)
        if t < 0.25: im = Image.blend(Image.new('RGB', (W, H)), im, t / 0.25)
        im = tag(im, 'ECHTE FOTOS · STAND DEZEMBER', env(t, 0.8, T_FX, 0.3, 0.3))
        for c, a, b_ in SC[i][4]: im = chip(im, c, t, a, b_ - 0.1)
        return im
    if t < T_FX:
        im = wow(t)
        if t < WOW[1] + 0.12: im = Image.blend(scene_raw(len(SC) - 1, WOW[1] - 0.001), im, (t - WOW[1]) / 0.12)
        im = tag(im, 'ECHTES FOTO · STAND DEZEMBER'); return chip(im, 'c7', t, T_GROW + 0.85, T_FX)
    if t < T_Q:
        if 'fxbg' not in _ic: _ic['fxbg'] = ImageEnhance.Brightness(wow(T_FX - 0.01).filter(ImageFilter.GaussianBlur(12))).enhance(0.55)
        im = over(_ic['fxbg'], 'fx', env(t, T_FX, T_Q, 0.3, 0.25))
        return Image.blend(wow(T_FX - 0.01), im, sm((t - T_FX) / 0.3)) if t < T_FX + 0.3 else im
    pq = title('pq').convert('RGB')
    return pq if t > T_Q + 0.3 else Image.blend(frame(T_Q - 0.01), pq, (t - T_Q) / 0.3)
for _s in SC: ph(_s[0])
ph(WOW[0])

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
    sound.CH = [(45, [64, 69, 72, 76]), (41, [65, 69, 72, 77]), (36, [64, 67, 72, 76]), (43, [62, 67, 71, 74])]  # Am · F · C · G – neugierig → hell
    mu = music(L, t_pulse=SC[1][1], t_drop=T_GROW + 0.8, t_break=TEND - 3.0, t_logo=TEND, bar=2.0, t_cta=TEND + 1.0)
    fx = buf(L); S2 = lambda s: np.stack([s, s], 1); M = lambda x: x if x.ndim > 1 else S2(x)
    def ting(f=2637): return beep(f, 0.05) * 0.6
    for s_ in SC:
        for c, a, b_ in s_[4]: add(fx, M(pluck(88, 0.6)), a, 0.25); add(fx, M(shimmer(0.9)), a + 0.05, 0.18)
    for s_ in SC[1:] + [(None, WOW[1])]:
        t0 = s_[1]; add(fx, M(whoosh(1.2, 0.55, 200, 6000)), t0 - DIVE, 0.6); x = impact(0.35); add(fx, M(reverb(M(x), 1.0, wet=0.3)), t0 - 0.05, 0.3)
    add(fx, M(whoosh(0.8, 0.4, 300, 5000)), 0.1, 0.4)
    add(fx, M(whoosh(1.0, 0.8, 200, 8000)), T_GROW, 0.6); x = impact(1.0); add(fx, M(reverb(M(x), 1.8, wet=0.3)), T_GROW + 0.85, 0.7); add(fx, M(shimmer(2.0)), T_GROW + 0.9, 0.5)
    add(fx, M(whoosh(0.6, 0.4)), T_FX - 0.2, 0.45); add(fx, M(whoosh(0.6, 0.4)), T_Q - 0.1, 0.45)
    V = os.path.join(ROOT, 'audio', 'vo', 'raw_%s.wav')
    tail = [('09', TEND + 0.5, 1.0), ('10', TEND + 2.8, 1.1)] if brand == 's' else [('m09', TEND + 0.5, 1.0), ('m10', TEND + 2.8, 1.12)]
    vo = [('s04', T_FX + 0.3, 1.15), ('nv09', T_Q + 1.4, 1.0)] + tail
    return mix(L, mu, fx, [(V % n, t, sp) for n, t, sp in vo], os.path.join(OUTF, f'audio_{brand}.wav'))

def video(brand):
    name = {'s': 'Schmacher', 'r': 'Russinov'}[brand]
    endimg = os.path.join(TT, f'end_{brand}.png')
    out = os.path.join(EXP, f'{name}_Lupe_9x16_ohneStartbild.mp4')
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
    print('D30 DONE')

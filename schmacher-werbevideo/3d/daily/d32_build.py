# „Die Schneekugel“ (4. Advent) – echte Fotos (Stand Dez.) in einer Schneekugel; nach jedem Schütteln ein neues Bild; Finale: Flug in die Kugel hinein
# python3 d32_build.py [frames|audio|video|all|test t1,t2 out.jpg]
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FR3D = os.path.join(HERE, '..', 'out', 'd32'); TT = os.path.join(HERE, 'd32_titles')
OUTF = os.path.join(HERE, '..', 'out', 'd32_comp'); os.makedirs(OUTF, exist_ok=True)
EXP = os.path.join(ROOT, 'export', 'daily', '2026-12-20'); os.makedirs(EXP, exist_ok=True)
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
IMG = os.path.join(HERE, 'd32_img'); OR = (240, 128, 30)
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
FPL = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf', 34)
rg = np.random.default_rng(32)
def pretty(im):
    im = ImageEnhance.Color(im).enhance(1.25); im = ImageEnhance.Contrast(im).enhance(1.08); return ImageEnhance.Brightness(im).enhance(1.04)
def cropA(n, aw, ah, fx=0.5, fy=0.5):
    im = Image.open(os.path.join(IMG, n)).convert('RGB'); a = aw / ah
    if im.width / im.height > a: cw = int(im.height * a); x0 = int((im.width - cw) * fx); im = im.crop((x0, 0, x0 + cw, im.height))
    else: ch = int(im.width / a); y0 = int((im.height - ch) * fy); im = im.crop((0, y0, im.width, y0 + ch))
    return pretty(im.resize((aw, ah), Image.LANCZOS))
GX, GY, GR = 540, 840, 470
# Szenen: (Start, Foto, fx, fy, [(Chip, von, bis)])
SC = [(0.0, 'ecke_ganz.jpg', 0.6, 0.5, [('c0', 0.6, 3.0), ('c1', 3.1, 5.5)]),
      (5.5, '20261215_142439.jpg', 0.5, 0.42, [('c2', 6.4, 10.5)]),
      (10.5, '20261215_144400.jpg', 0.5, 0.5, [('c3', 11.4, 15.5)]),
      (15.5, '20261124_115036.jpg', 0.5, 0.48, [('c4', 16.4, 20.5)]),
      (20.5, '20261215_142653.jpg', 0.45, 0.5, [('c5', 21.4, 25.5)]),
      (25.5, '20261215_144554.jpg', 0.5, 0.35, [('c6', 26.4, 30.5)])]
T_DIVE, T_FX, T_Q = 30.6, 35.4, 43.2
SHAKES = [1.0] + [s[0] for s in SC[1:]] + [T_DIVE - 0.2]
def agit(t):
    """Unruhe des Schnees: nach jedem Schütteln hoch, klingt ab"""
    a = 0.0
    for s in SHAKES:
        if t >= s: a = max(a, math.exp(-(t - s) / 1.6) * min(1, (t - s) / 0.25))
    return a
def wob(t):
    w = 0.0
    for s in SHAKES:
        k = t - s
        if 0 <= k < 0.9: w += math.sin(k * 2 * math.pi * 3.2) * (1 - k / 0.9) * 7
    return w
_ph = {}
def gphoto(i):
    if i not in _ph: s = SC[i]; _ph[i] = cropA(s[1], 2 * GR, 2 * GR, s[2], s[3])
    return _ph[i]
def inside(t):
    """Bild in der Kugel: Wechsel, wenn der Schnee am dichtesten ist"""
    i = max(j for j in range(len(SC)) if SC[j][0] <= t); im = gphoto(i)
    if i > 0 and t < SC[i][0] + 0.7: im = Image.blend(gphoto(i - 1), im, sm((t - SC[i][0] - 0.15) / 0.5))
    if i == 0 and t < 1.3: im = ImageEnhance.Brightness(im).enhance(0.75 + 0.25 * sm(t / 1.3))
    return im
def bgimg():
    if 'bg' not in _ic:
        yy = np.linspace(0, 1, H)[:, None, None]; b = (np.array([14, 22, 40]) * (1 - yy) + np.array([8, 10, 18]) * yy) * np.ones((H, W, 3))
        im = Image.fromarray(b.astype('uint8')).convert('RGBA'); ov = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(ov)
        for _ in range(38):   # warme Lichterkette, unscharf
            x, y, r = rg.uniform(0, W), rg.uniform(60, 1300), rg.uniform(18, 60); c = [(255, 190, 110), (255, 150, 60), (255, 230, 180), (240, 128, 30)][int(rg.integers(0, 4))]
            d.ellipse([x - r, y - r, x + r, y + r], fill=c + (int(rg.uniform(40, 110)),))
        ov = ov.filter(ImageFilter.GaussianBlur(10)); im.alpha_composite(ov)
        d = ImageDraw.Draw(im); d.rectangle([0, 1480, W, H], fill=(24, 20, 18))   # Tisch
        g = Image.new('RGBA', (W, H)); ImageDraw.Draw(g).ellipse([GX - 520, 1430, GX + 520, 1560], fill=(255, 170, 90, 50)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(30)))
        _ic['bg'] = im.convert('RGB')
    return _ic['bg']
def basepart():
    if 'base' not in _ic:
        im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
        top = GY + int(GR * 0.82)
        d.polygon([(GX - 330, top), (GX + 330, top), (GX + 400, 1500), (GX - 400, 1500)], fill=(70, 40, 22, 255))
        d.rectangle([GX - 400, 1500, GX + 400, 1530], fill=(52, 30, 16, 255))
        for k in range(8): y = top + 20 + k * 22; d.line([(GX - 340 - k * 7, y), (GX + 340 + k * 7, y)], fill=(85, 50, 28, 255), width=2)
        d.rounded_rectangle([GX - 270, 1370, GX + 270, 1450], 14, fill=(240, 128, 30, 255)); d.text((GX, 1410), 'GEWERBEPARK EBENTHAL', font=FPL, fill=(255, 255, 255, 255), anchor='mm')
        _ic['base'] = im
    return _ic['base']
_m = {}
def gmask(r):
    if r not in _m: m = Image.new('L', (2 * r, 2 * r)); ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255); _m[r] = m
    return _m[r]
def glass(r):
    if ('gl', r) not in _ic:
        S = 2 * r + 40; im = Image.new('RGBA', (S, S)); c = S / 2; d = ImageDraw.Draw(im)
        yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); dd = np.sqrt((xx - c) ** 2 + (yy - c) ** 2) / r
        a = np.clip((dd - 0.82) / 0.18, 0, 1) ** 2 * 120 * (dd <= 1.0); edge = np.zeros((S, S, 4), np.uint8); edge[..., :3] = (200, 220, 255); edge[..., 3] = a.astype('uint8')
        im = Image.alpha_composite(im, Image.fromarray(edge)); d = ImageDraw.Draw(im)
        d.ellipse([c - r, c - r, c + r, c + r], outline=(220, 235, 255, 150), width=max(3, r // 90))
        d.arc([c - r * 0.88, c - r * 0.88, c + r * 0.88, c + r * 0.88], 195, 245, fill=(255, 255, 255, 140), width=max(4, r // 28))
        d.arc([c - r * 0.80, c - r * 0.80, c + r * 0.80, c + r * 0.80], 200, 222, fill=(255, 255, 255, 90), width=max(3, r // 50))
        d.arc([c - r * 0.9, c - r * 0.9, c + r * 0.9, c + r * 0.9], 20, 50, fill=(255, 255, 255, 60), width=max(3, r // 40))
        _ic[('gl', r)] = im
    return _ic[('gl', r)]
NF = 420
FL = dict(x=rg.uniform(-1, 1, NF), y=rg.uniform(-1, 1, NF), v=rg.uniform(0.04, 0.12, NF), s=rg.uniform(2.5, 7.5, NF), ph=rg.uniform(0, 6.28, NF), w=rg.uniform(1.5, 3.5, NF), a=rg.uniform(120, 240, NF))
def snow(d, t, cx, cy, R, scale=1.0, clip=True):
    ag = agit(t); xs = FL['x'] + 0.55 * ag * np.sin(FL['w'] * t + FL['ph']) + 0.05 * np.sin(0.7 * t + FL['ph'])
    ys = ((FL['y'] + 1 + FL['v'] * t * (1 - 0.6 * ag) - 0.9 * ag * np.cos(FL['w'] * 0.8 * t + FL['ph'])) % 2) - 1
    for k in range(NF):
        x, y = xs[k], ys[k]
        if clip and x * x + y * y > 0.93: continue
        px, py = cx + x * R, cy + y * R; s = FL['s'][k] * scale
        d.ellipse([px - s, py - s, px + s, py + s], fill=(255, 255, 255, int(FL['a'][k])))
def globe(t):
    im = bgimg().copy().convert('RGBA'); lay = Image.new('RGBA', (W, H))
    ph = inside(t).convert('RGBA'); lay.paste(ph, (GX - GR, GY - GR), gmask(GR))
    sn = Image.new('RGBA', (W, H)); snow(ImageDraw.Draw(sn), t, GX, GY, GR); lay.alpha_composite(sn.filter(ImageFilter.GaussianBlur(0.8)))
    g = glass(GR); lay.alpha_composite(g, (GX - g.width // 2, GY - g.height // 2))
    full = basepart().copy(); full.alpha_composite(lay)
    w = wob(t)
    if abs(w) > 0.05: full = full.rotate(w, resample=Image.BICUBIC, center=(GX, 1520))
    sh = Image.new('RGBA', (W, H)); ImageDraw.Draw(sh).ellipse([GX - 430, 1500, GX + 430, 1560], fill=(0, 0, 0, 140)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    im.alpha_composite(full); return im.convert('RGB')
def full_snow(t):
    if 'wv' not in _ic: _ic['wv'] = cropA('ecke_ganz.jpg', W, H, 0.62, 0.5)
    im = xform(_ic['wv'], 1.06 - 0.04 * sm((t - T_DIVE - 1.2) / 3)).convert('RGBA')
    sn = Image.new('RGBA', (W, H)); snow(ImageDraw.Draw(sn), t, W / 2, H / 2, 1100, 1.6, False); im.alpha_composite(sn.filter(ImageFilter.GaussianBlur(1.2)))
    return im.convert('RGB')
def tag(im, txt, a=1.0, y=1726):
    if a <= 0: return im
    d = ImageDraw.Draw(im, 'RGBA'); w = d.textlength(txt, font=FB) + 50
    d.rounded_rectangle([540 - w / 2, y, 540 + w / 2, y + 56], 16, fill=(17, 23, 33, int(220 * a))); d.text((540, y + 28), txt, font=FB, fill=(255, 255, 255, int(255 * a)), anchor='mm'); return im
def chip(im, tid, t, a, b_):
    e = env(t, a, b_, 0.01, 0.2)
    if e <= 0: return im
    k = t - a; return layer(im, xform(title(tid), 1 + 0.4 * (1 - oback(k / 0.35)) if k < 0.35 else 1, 0, 0, 0, 540, 130), e)
def dive(t):
    k = sm((t - T_DIVE) / 1.2); z = 1 + 2.4 * k ** 1.5
    g = globe(min(t, T_DIVE + 0.01)) if k < 1 else None
    if k < 1:
        g = xform(g, z, 0, 0, 0, GX, GY)
        if k > 0.55: g = Image.blend(g, full_snow(t), sm((k - 0.55) / 0.45))
        return g
    return full_snow(t)
def frame(t):
    if t < T_DIVE:
        im = globe(t)
        if t < 0.4: im = Image.blend(Image.new('RGB', (W, H)), im, t / 0.4)
        im = tag(im, 'ECHTE FOTOS · STAND DEZEMBER · SCHNEE: EFFEKT', env(t, 1.4, T_DIVE, 0.3, 0.1))
        i = max(j for j in range(len(SC)) if SC[j][0] <= t)
        for c, a, b_ in SC[i][4]: im = chip(im, c, t, a, b_ - 0.1)
        return im
    if t < T_FX:
        im = dive(t); im = tag(im, 'ECHTES FOTO · STAND DEZEMBER · SCHNEE: EFFEKT', env(t, T_DIVE + 1.3, 99, 0.3, 0.1))
        return chip(im, 'c7', t, T_DIVE + 1.4, T_FX)
    if t < T_Q:
        if 'fxbg' not in _ic: _ic['fxbg'] = ImageEnhance.Brightness(dive(T_FX - 0.01).filter(ImageFilter.GaussianBlur(12))).enhance(0.55)
        im = over(_ic['fxbg'], 'fx', env(t, T_FX, T_Q, 0.3, 0.25))
        return Image.blend(dive(T_FX - 0.01), im, sm((t - T_FX) / 0.3)) if t < T_FX + 0.3 else im
    pq = title('pq').convert('RGB')
    return pq if t > T_Q + 0.3 else Image.blend(frame(T_Q - 0.01), pq, (t - T_Q) / 0.3)
for _i in range(len(SC)): gphoto(_i)
bgimg(); basepart(); glass(GR)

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
    sound.CH = [(43, [67, 71, 74, 79]), (40, [64, 67, 71, 76]), (36, [64, 67, 72, 76]), (38, [62, 66, 69, 74])]  # G · Em · C · D – weihnachtlich
    mu = music(L, t_pulse=SC[1][0], t_drop=T_DIVE + 1.2, t_break=TEND - 3.0, t_logo=TEND, bar=2.0, t_cta=TEND + 1.0)
    fx = buf(L); S2 = lambda s: np.stack([s, s], 1); M = lambda x: x if x.ndim > 1 else S2(x)
    def shake(d=0.8):   # Wasser/Schnee-Rauschen beim Schütteln
        n = T(d); tt = np.arange(n) / SR; s = bpf(rng.standard_normal(n), 500, 3000) * np.abs(np.sin(2 * np.pi * 3.2 * tt)) * np.exp(-tt / 0.5); return s
    def bell(m, g=1.0): return pluck(m, 2.2) * g
    for s in SHAKES: add(fx, S2(shake()), s, 0.45)
    mel = [83, 79, 76, 79, 83, 86]
    for j, s in enumerate(SC):
        for c, a, b_ in s[4]: add(fx, M(bell(mel[(j + (c == 'c1')) % len(mel)])), a, 0.3); add(fx, M(shimmer(1.2)), a + 0.05, 0.15)
    add(fx, M(whoosh(1.6, 1.0, 200, 7000)), T_DIVE, 0.6); add(fx, M(shimmer(3.0)), T_DIVE + 1.0, 0.5)
    for j, m in enumerate([79, 83, 86, 91]): add(fx, M(bell(m)), T_DIVE + 1.35 + j * 0.12, 0.3)
    x = impact(0.8); add(fx, M(reverb(M(x), 2.0, wet=0.4)), T_DIVE + 1.35, 0.5)
    add(fx, M(whoosh(0.6, 0.4)), T_FX - 0.2, 0.45); add(fx, M(whoosh(0.6, 0.4)), T_Q - 0.1, 0.45)
    V = os.path.join(ROOT, 'audio', 'vo', 'raw_%s.wav')
    tail = [('09', TEND + 0.5, 1.0), ('10', TEND + 2.8, 1.1)] if brand == 's' else [('m09', TEND + 0.5, 1.0), ('m10', TEND + 2.8, 1.12)]
    vo = [('s04', T_FX + 0.3, 1.15), ('nv09', T_Q + 1.4, 1.0)] + tail
    return mix(L, mu, fx, [(V % n, t, sp) for n, t, sp in vo], os.path.join(OUTF, f'audio_{brand}.wav'))

def video(brand):
    name = {'s': 'Schmacher', 'r': 'Russinov'}[brand]
    endimg = os.path.join(TT, f'end_{brand}.png')
    out = os.path.join(EXP, f'{name}_Schneekugel_9x16_ohneStartbild.mp4')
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
    print('D32 DONE')

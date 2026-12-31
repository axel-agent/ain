# „Die Wärmebildkamera“ – echte Fotos (Stand Dez.) im Wärmebild-Look: draußen kalt, drinnen Fußbodenheizung; Scan-Wischer zum echten Foto
# python3 d28_build.py [frames|audio|video|all|test t1,t2 out.jpg]
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FR3D = os.path.join(HERE, '..', 'out', 'd28'); TT = os.path.join(HERE, 'd28_titles')
OUTF = os.path.join(HERE, '..', 'out', 'd28_comp'); os.makedirs(OUTF, exist_ok=True)
EXP = os.path.join(ROOT, 'export', 'daily', '2026-12-16'); os.makedirs(EXP, exist_ok=True)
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
IMG = os.path.join(HERE, 'd28_img'); OR = (240, 128, 30)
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




sys.path.insert(0, HERE); from d28_thermo import thermo
FB = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 30); FK = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf', 34)
def crop916(n, fx=0.5):
    im = Image.open(os.path.join(IMG, n)).convert('RGB'); a = im.width / im.height
    if a > 9 / 16: cw = int(im.height * 9 / 16); x0 = int((im.width - cw) * fx); im = im.crop((x0, 0, x0 + cw, im.height))
    else: ch = int(im.width * 16 / 9); y0 = int((im.height - ch) * 0.5); im = im.crop((0, y0, im.width, y0 + ch))
    return im.resize((int(W * 1.15), int(H * 1.15)), Image.LANCZOS)   # etwas größer für Kamerafahrt
_ph = {}
def pair(n, kind, fx=0.5):
    if n not in _ph:
        r = ImageEnhance.Color(crop916(n, fx)).enhance(1.15); r = ImageEnhance.Contrast(r).enhance(1.06)
        _ph[n] = (r, thermo(r, kind))
    return _ph[n]
def view(im, k, z0=1.0, z1=1.08, dx=0.0):
    """Ausschnitt W×H aus dem 1.15-fach großen Bild, langsamer Zoom/Schwenk"""
    z = z0 + (z1 - z0) * k; cw, ch = W / z * 1.0, H / z
    big = im; sc = big.width / (W * 1.15); cx = big.width / 2 + dx * k * big.width * 0.05; cy = big.height / 2
    w2, h2 = cw * 1.15 / 1.15 * sc / 1.0 * 1.0, ch * sc
    box = (cx - w2 / 2, cy - h2 / 2, cx + w2 / 2, cy + h2 / 2)
    return big.crop(tuple(int(v) for v in box)).resize((W, H), Image.BICUBIC)
def hud(im, t, label='WÄRMEBILD', scale=True, a=1.0):
    if a <= 0: return im
    ov = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(ov); A = int(235 * a); C = (255, 255, 255, A)
    for (x, y, sx, sy) in [(60, 200, 1, 1), (1020, 200, -1, 1), (60, 1660, 1, -1), (1020, 1660, -1, -1)]:
        d.line([(x, y), (x + 90 * sx, y)], fill=C, width=6); d.line([(x, y), (x, y + 90 * sy)], fill=C, width=6)
    cx, cy = 540, 930
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]: d.line([(cx + dx * 22, cy + dy * 22), (cx + dx * 60, cy + dy * 60)], fill=C, width=5)
    if int(t * 2) % 2 == 0: d.ellipse([70, 230, 98, 258], fill=(255, 50, 40, A))
    d.text((112, 226), label, font=FK, fill=C)
    if scale:
        import d28_thermo as th
        bar = th.iron(np.linspace(1, 0, 600)[:, None].repeat(28, 1)).astype('uint8'); bi = Image.fromarray(bar).convert('RGBA'); bi.putalpha(A)
        ov.alpha_composite(bi, (1000, 640)); d.rectangle([998, 638, 1030, 1242], outline=C, width=3)
        d.text((1014, 600), 'warm', font=FB, fill=C, anchor='mm'); d.text((1014, 1282), 'kalt', font=FB, fill=C, anchor='mm')
    im = im.convert('RGBA'); im.alpha_composite(ov); return im.convert('RGB')
def tag(im, txt, a=1.0):
    if a <= 0: return im
    d = ImageDraw.Draw(im, 'RGBA'); w = d.textlength(txt, font=FB) + 50
    d.rounded_rectangle([540 - w / 2, 1700, 540 + w / 2, 1756], 16, fill=(17, 23, 33, int(210 * a))); d.text((540, 1728), txt, font=FB, fill=(255, 255, 255, int(255 * a)), anchor='mm'); return im
def wipe(real, th, k):
    """Scan-Wischer: links echtes Foto, rechts Wärmebild; glühende Linie"""
    if k <= 0: return th
    if k >= 1: return real
    x = int(W * sm(k)); out = th.copy(); out.paste(real.crop((0, 0, x, H)), (0, 0))
    d = ImageDraw.Draw(out, 'RGBA')
    for i, a in enumerate([60, 110, 255]): d.rectangle([x - 14 + i * 5, 0, x + 14 - i * 5, H], fill=(255, 200, 120, a))
    return out
def chip(im, tid, t, a, b_):
    e = env(t, a, b_, 0.01, 0.2)
    if e <= 0: return im
    k = t - a; return layer(im, xform(title(tid), 1 + 0.4 * (1 - oback(k / 0.35)) if k < 0.35 else 1, 0, 0, 0, 540, 130), e)
# Szenen: (Bild, Art, Start, Ende, Wisch-Start, Chip, Ausschnitt-x, Schwenk)
SC = [('ecke_ganz.jpg', 'out', 0.0, 6.0, None, 'c0', 0.62, -1), ('20261215_144400.jpg', 'in', 6.0, 13.0, 10.4, 'c1', 0.5, 0),
      ('20261215_142653.jpg', 'pipes', 13.0, 20.0, 17.2, 'c2', 0.45, 1), ('20261215_144508.jpg', 'in', 20.0, 26.4, 23.4, 'c3', 0.5, 0),
      ('20261215_144554.jpg', 'in', 26.4, 32.0, 29.2, 'c4', 0.5, 0)]
T_GRID, T_FX, T_Q = 32.0, 35.4, 43.2
def scene(t, i):
    n, kind, a, b_, ws, cid, fx_, pan = SC[i]; real, th = pair(n, kind, fx_); k = (t - a) / (b_ - a)
    R = view(real, k, 1.0, 1.08, pan); Th = view(th, k, 1.0, 1.08, pan)
    if i == 0:
        im = Th
        if t < 0.35: im = Image.blend(Image.new('RGB', (W, H)), im, t / 0.35)
        if 5.2 < t:  # Zoom ins Tor, weiß
            z = 1 + 2.5 * sm((t - 5.2) / 0.8); im = xform(im, z, 0, 0, 0, 640, 1050); im = Image.blend(im, Image.new('RGB', (W, H), (255, 236, 200)), sm((t - 5.6) / 0.4))
    else:
        wk = 0 if ws is None else (t - ws) / 0.9; im = wipe(R, Th, wk)
        if t < a + 0.35: im = Image.blend(Image.new('RGB', (W, H), (255, 236, 200)), im, sm((t - a) / 0.35))
    real_on = ws is not None and t > ws + 0.9
    im = hud(im, t, 'WÄRMEBILD', True, 0.0 if real_on else 1.0)
    im = tag(im, 'ECHTES FOTO · STAND DEZEMBER' if real_on else 'WÄRMEBILD-LOOK · DARSTELLUNG')
    return chip(im, cid, t, a + (1.0 if i == 0 else 0.5), b_ - 0.1)
GR = ['20261215_144400.jpg', '20261215_142653.jpg', '20261215_144508.jpg', '20261215_144554.jpg']
def grid(t):
    b = Image.new('RGB', (W, H), (17, 23, 33)); cw, ch = 510, 860
    for j, n in enumerate(GR):
        real, th = _ph[n]; r = real.resize((cw, int(cw * real.height / real.width))).crop((0, 0, cw, ch)); h = th.resize(r.size if False else (cw, int(cw * th.height / th.width))).crop((0, 0, cw, ch))
        k = (t - (T_GRID + 0.9 + 0.35 * j)) / 0.3; x, y = 20 + (j % 2) * 530, 90 + (j // 2) * 880
        if 0 < k < 1:  # Umdrehen
            sx = abs(1 - 2 * k); src = h if k < 0.5 else r; w_ = max(2, int(cw * sx)); b.paste(src.resize((w_, ch)), (x + (cw - w_) // 2, y))
        else: b.paste(r if k >= 1 else h, (x, y))
    im = b; k0 = sm((t - T_GRID) / 0.4)
    if k0 < 1: im = Image.blend(scene(T_GRID - 0.01, 4), im, k0)
    im = tag(im, 'ECHTE FOTOS · STAND DEZEMBER' if t > T_GRID + 2.3 else 'WÄRMEBILD-LOOK · DARSTELLUNG')
    return chip(im, 'c5', t, T_GRID + 2.3, T_FX)
def frame(t):
    if t < T_GRID:
        i = max(j for j in range(len(SC)) if SC[j][2] <= t); return scene(t, i)
    if t < T_FX: return grid(t)
    if t < T_Q:
        if 'fxbg' not in _ic: _ic['fxbg'] = ImageEnhance.Brightness(grid(T_FX - 0.01).filter(ImageFilter.GaussianBlur(12))).enhance(0.55)
        im = over(_ic['fxbg'], 'fx', env(t, T_FX, T_Q, 0.3, 0.25))
        return Image.blend(grid(T_FX - 0.01), im, sm((t - T_FX) / 0.3)) if t < T_FX + 0.3 else im
    pq = title('pq').convert('RGB')
    return pq if t > T_Q + 0.3 else Image.blend(frame(T_Q - 0.01), pq, (t - T_Q) / 0.3)
for _s in SC: pair(_s[0], _s[1], _s[6])

def frames():
    from multiprocessing import Pool
    n = int(round(TEND * FPS))
    with Pool(int(os.environ.get('NP', '3'))) as pool: pool.map(_one, range(n), chunksize=8)
def _one(i):
    p = os.path.join(OUTF, f'f{i:05d}.jpg')
    if not os.path.exists(p) or os.environ.get('FORCE'): frame(i / FPS).save(p, quality=93)

def audio(brand):
    sys.path.insert(0, os.path.join(ROOT, 'audio')); import sound
    from sound import music, add, whoosh, impact, reverb, mix, beep, T, SR, lp, hp, bp as bpf, rng, buf, shimmer
    sound.CH = [(40, [64, 67, 71, 76]), (36, [64, 67, 72, 76]), (43, [62, 67, 71, 74]), (38, [62, 66, 69, 74])]  # Em · C · G · D – kalt → warm
    mu = music(L, t_pulse=SC[1][2], t_drop=T_GRID + 0.9, t_break=TEND - 3.0, t_logo=TEND, bar=2.0, t_cta=TEND + 1.0)
    fx = buf(L); S2 = lambda s: np.stack([s, s], 1); M = lambda x: x if x.ndim > 1 else S2(x)
    for j, f_ in enumerate([880, 1320, 1760]): add(fx, M(beep(f_, 0.07)), 0.05 + j * 0.09, 0.35)                    # Kamera an
    n = T(6.0); tt = np.arange(n) / SR; wind = bpf(rng.standard_normal(n), 300, 1400) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.3 * tt)) * np.minimum(1, tt / 0.5) * np.minimum(1, (6.0 - tt) / 0.6)
    add(fx, S2(wind), 0.0, 0.18)                                                                                      # Winterwind
    n = T(T_GRID); tt = np.arange(n) / SR; hum = (np.sin(2 * np.pi * 120 * tt) * 0.3 + np.sin(2 * np.pi * 240 * tt) * 0.1); add(fx, S2(lp(hum, 600)), 0.3, 0.05)
    add(fx, M(whoosh(1.0, 0.8, 300, 5000)), 5.2, 0.6)
    for k, s_ in enumerate(SC[1:]):
        x = impact(0.4); add(fx, M(reverb(M(x), 1.2, wet=0.3)), s_[2], 0.35)
        if s_[4]: add(fx, M(whoosh(0.9, 0.5, 600, 8000)), s_[4], 0.55); add(fx, M(shimmer(1.4)), s_[4] + 0.6, 0.4)
    for j in range(4): add(fx, M(whoosh(0.3, 0.2, 800, 7000)), T_GRID + 0.9 + 0.35 * j, 0.4)
    x = impact(1.0); add(fx, M(reverb(M(x), 1.8, wet=0.3)), T_GRID + 2.3, 0.7)
    add(fx, M(whoosh(0.6, 0.4)), T_FX - 0.2, 0.45); add(fx, M(whoosh(0.6, 0.4)), T_Q - 0.1, 0.45)
    V = os.path.join(ROOT, 'audio', 'vo', 'raw_%s.wav')
    tail = [('09', TEND + 0.5, 1.0), ('10', TEND + 2.8, 1.1)] if brand == 's' else [('m09', TEND + 0.5, 1.0), ('m10', TEND + 2.8, 1.12)]
    vo = [('s04', T_FX + 0.3, 1.15), ('nv09', T_Q + 1.4, 1.0)] + tail
    return mix(L, mu, fx, [(V % n, t, sp) for n, t, sp in vo], os.path.join(OUTF, f'audio_{brand}.wav'))

def video(brand):
    name = {'s': 'Schmacher', 'r': 'Russinov'}[brand]
    endimg = os.path.join(TT, f'end_{brand}.png')
    out = os.path.join(EXP, f'{name}_Waermebild_9x16_ohneStartbild.mp4')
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
    print('D28 DONE')

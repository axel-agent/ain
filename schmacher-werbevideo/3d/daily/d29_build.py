# „Entwickelt sich prächtig“ – echte Fotos (Stand Dez.) fallen als Sofortbilder auf den Tisch und entwickeln sich; Finale: Fotomosaik der Halle aus allen Fotos
# python3 d29_build.py [frames|audio|video|all|test t1,t2 out.jpg]
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FR3D = os.path.join(HERE, '..', 'out', 'd29'); TT = os.path.join(HERE, 'd29_titles')
OUTF = os.path.join(HERE, '..', 'out', 'd29_comp'); os.makedirs(OUTF, exist_ok=True)
EXP = os.path.join(ROOT, 'export', 'daily', '2026-12-17'); os.makedirs(EXP, exist_ok=True)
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
IMG = os.path.join(HERE, 'd29_img'); OR = (240, 128, 30)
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
FC = ImageFont.truetype(os.path.join(HERE, 'fonts', 'Caveat.ttf'), 84)
ODR = os.path.join(ROOT, 'referenz-fotos', 'stand-2026-12', 'onedrive')
rnd = np.random.default_rng(29)
def pretty(im):
    im = ImageEnhance.Color(im).enhance(1.22); im = ImageEnhance.Contrast(im).enhance(1.07); return ImageEnhance.Brightness(im).enhance(1.03)
def sq(path, fx=0.5, fy=0.5, s=772):
    im = Image.open(path).convert('RGB'); m = min(im.size); x0 = int((im.width - m) * fx); y0 = int((im.height - m) * fy)
    return pretty(im.crop((x0, y0, x0 + m, y0 + m)).resize((s, s), Image.LANCZOS))
# --- Tisch ---
BW, BH = 2800, 4200
def board0():
    if 'b0' not in _ic:
        n = rnd.standard_normal((BH // 4, BW // 4)).astype(np.float32)
        n = np.array(Image.fromarray(((n * 18) + 128).clip(0, 255).astype('uint8')).resize((BW, BH), Image.BICUBIC).filter(ImageFilter.GaussianBlur(2)), np.float32) - 128
        yy, xx = np.mgrid[0:BH, 0:BW].astype(np.float32); r = np.sqrt(((xx - BW * 0.45) / BW) ** 2 + ((yy - BH * 0.35) / BH) ** 2)
        lamp = np.clip(1.25 - r * 1.3, 0.45, 1.25)[..., None]
        base = np.array([30, 36, 48], np.float32) * lamp + n[..., None] * 0.35 + np.array([14, 8, 0], np.float32) * (lamp - 0.45)
        _ic['b0'] = Image.fromarray(base.clip(0, 255).astype('uint8'))
    return _ic['b0']
# Sofortbilder: (Start, Datei, fx, fy, Beschriftung, Chip, Tisch-x, Tisch-y, Drehung)
P = [(0.0, 'ecke_ganz.jpg', 0.55, 0.5, 'Gewerbepark Ebenthal', 'c0', 900, 1000, -5),
     (5.6, '20261215_142439.jpg', 0.5, 0.42, 'Die Front · Dez. 2026', 'c1', 1900, 1080, 5),
     (10.6, '20261124_115036.jpg', 0.5, 0.55, 'Tor auf – Platz!', 'c2', 950, 2100, 4),
     (15.6, '20261215_142653.jpg', 0.45, 0.5, 'warm von unten :)', 'c3', 1880, 2180, -6),
     (20.6, '20261215_144400.jpg', 0.5, 0.42, 'Halle + Galerie', 'c4', 960, 3150, -3),
     (25.2, '20261124_154200.jpg', 0.5, 0.5, 'hier kommt das Büro hin', 'c4', 1870, 3220, 6)]
T_OUT, T_RAIN, T_FLY, T_MOS, T_FX, T_Q = 28.9, 30.1, 31.2, 33.3, 35.4, 43.2
PW, PB, PBOT = 860, 44, 230
_pc = {}
def photo(i):
    if i not in _pc: p = P[i]; _pc[i] = sq(os.path.join(IMG, p[1]), p[2], p[3])
    return _pc[i]
def polaroid(i, dev=1.0, wr=1.0):
    """Sofortbild als RGBA mit Schatten; dev = Entwicklung 0..1, wr = Anteil der Handschrift"""
    k = (i, round(dev, 2), round(wr, 2))
    if k in _pc: return _pc[k]
    ph = photo(i); S = ph.size[0]
    if dev < 1:
        g = ImageEnhance.Color(ph).enhance(dev ** 1.5); g = ImageEnhance.Contrast(g).enhance(0.3 + 0.7 * dev)
        und = Image.new('RGB', ph.size, (58, 66, 60)); ph = Image.blend(und, g, sm(dev) ** 0.8)
    card = Image.new('RGB', (PW, PB + S + PBOT), (246, 244, 238)); card.paste(ph, (PB, PB))
    d = ImageDraw.Draw(card)
    if wr > 0:
        txt = P[i][4]; tw = d.textlength(txt, font=FC); tl = Image.new('L', card.size); ImageDraw.Draw(tl).text((PW / 2, PB + S + PBOT / 2 - 8), txt, font=FC, fill=255, anchor='mm')
        x1 = int(PW / 2 - tw / 2 + tw * wr) + 4; m = Image.new('L', card.size); ImageDraw.Draw(m).rectangle([0, 0, x1, card.size[1]], fill=255)
        from PIL import ImageChops
        card.paste((34, 52, 110), (0, 0), ImageChops.multiply(tl, m))
    pad = 70; out = Image.new('RGBA', (card.width + 2 * pad, card.height + 2 * pad))
    sh = Image.new('L', out.size); ImageDraw.Draw(sh).rectangle([pad + 10, pad + 22, pad + card.width + 10, pad + card.height + 22], fill=150)
    out.putalpha(sh.filter(ImageFilter.GaussianBlur(22))); out = Image.composite(Image.new('RGBA', out.size, (0, 0, 0, 255)), out, out.getchannel('A')) if False else out
    blk = Image.new('RGBA', out.size, (0, 0, 0, 0)); blk.putalpha(sh.filter(ImageFilter.GaussianBlur(22)))
    blk.alpha_composite(card.convert('RGBA'), (pad, pad))
    if dev >= 1 and wr >= 1: _pc[k] = blk
    return blk
def board(k):
    """Tisch mit den ersten k fertig liegenden Sofortbildern"""
    if ('B', k) not in _ic:
        b = (board(k - 1) if k > 0 else board0()).copy().convert('RGBA')
        if k > 0:
            p = P[k - 1]; im = polaroid(k - 1).rotate(p[8], resample=Image.BICUBIC, expand=True)
            b.alpha_composite(im, (int(p[6] - im.width / 2), int(p[7] - im.height / 2)))
        _ic[('B', k)] = b.convert('RGB')
    return _ic[('B', k)]
def cam(t):
    """Kamera (Mitte x, y, Zoom)"""
    def at(i): return np.array([P[i][6], P[i][7] + 60, 1.0])
    if t >= T_OUT:
        k = sm((t - T_OUT) / 1.4); a = at(5); b = np.array([BW / 2, BH / 2, 0.47])
        c = a + (b - a) * k; return c[0], c[1], c[2] * (1 + 0.04 * max(0, t - T_OUT - 1.4) / 4)
    i = max(j for j in range(len(P)) if P[j][0] <= t); a = at(i); prev = at(i - 1) if i > 0 else a + np.array([0, 400, -0.12])
    k = sm((t - P[i][0] + 0.15) / 0.75); c = prev + (a - prev) * k
    nxt = P[i + 1][0] if i + 1 < len(P) else T_OUT
    c[2] = c[2] * (1 + 0.05 * (t - P[i][0]) / (nxt - P[i][0])); return c
def view(b, cx, cy, z):
    return b.transform((W, H), Image.AFFINE, (1 / z, 0, cx - W / 2 / z, 0, 1 / z, cy - H / 2 / z), Image.BICUBIC)
def tag(im, txt, a=1.0):
    if a <= 0: return im
    d = ImageDraw.Draw(im, 'RGBA'); w = d.textlength(txt, font=FB) + 50
    d.rounded_rectangle([540 - w / 2, 1700, 540 + w / 2, 1756], 16, fill=(17, 23, 33, int(210 * a))); d.text((540, 1728), txt, font=FB, fill=(255, 255, 255, int(255 * a)), anchor='mm'); return im
def chip(im, tid, t, a, b_):
    e = env(t, a, b_, 0.01, 0.2)
    if e <= 0: return im
    k = t - a; return layer(im, xform(title(tid), 1 + 0.4 * (1 - oback(k / 0.35)) if k < 0.35 else 1, 0, 0, 0, 540, 130), e)
def table(t):
    cx, cy, z = cam(t); i = max(j for j in range(len(P)) if P[j][0] <= t) if t < T_OUT else len(P)
    if t >= T_OUT: return view(board(len(P)), cx, cy, z)
    im = view(board(i), cx, cy, z).convert('RGBA'); p = P[i]; k = t - p[0]
    dev = sm((k - 0.7) / 2.0); wr = min(1, max(0, (k - 1.6) / 1.0))
    pol = polaroid(i, dev, wr); fall = oback(k / 0.7); rot = p[8] + 18 * (1 - fall)
    pz = z * (1 + 0.5 * (1 - fall)); sx = (p[6] - cx) * z + W / 2; sy = (p[7] - cy) * z + H / 2 + 1500 * (1 - fall)
    pi = pol.resize((int(pol.width * pz), int(pol.height * pz)), Image.BICUBIC).rotate(rot, resample=Image.BICUBIC, expand=True)
    im.alpha_composite(pi, (int(sx - pi.width / 2), int(sy - pi.height / 2)))
    im = im.convert('RGB'); fl = max(0, 1 - k / 0.18) if k >= 0 else 0
    if p[0] > 0 or True:
        if fl > 0: im = Image.blend(im, Image.new('RGB', (W, H), (255, 255, 255)), fl * 0.9)
    if t < 0.1: im = Image.blend(Image.new('RGB', (W, H)), im, t / 0.1)
    return im
# --- Fotomosaik ---
GX, GY, CS = 9, 16, 120
def mosaic_data():
    if 'mos' in _ic: return _ic['mos']
    skip = ('20261123_', '20261215_0840', '20261215_0841', '20261215_144039', 'Screenshot_20261215_064736')
    fs = sorted(f for f in os.listdir(ODR) if f.endswith('.jpg') and not f.startswith(skip))
    tiles = []
    for f in fs:
        im = Image.open(os.path.join(ODR, f)).convert('RGB'); m = min(im.size); x0 = (im.width - m) // 2; y0 = (im.height - m) // 2
        tiles.append(pretty(im.crop((x0, y0, x0 + m, y0 + m)).resize((CS, CS), Image.LANCZOS)))
    tg = Image.open(os.path.join(IMG, '20261215_142439.jpg')).convert('RGB'); ch = int(tg.width * 16 / 9); y0 = (tg.height - ch) // 2
    tg = pretty(tg.crop((0, max(0, y0), tg.width, max(0, y0) + min(ch, tg.height))).resize((W, H), Image.LANCZOS))
    ta = np.array(tg, np.float32); cells = []; order = rnd.permutation(GX * GY)
    for j in range(GX * GY):
        gx, gy = j % GX, j // GX; blk = ta[gy * CS:(gy + 1) * CS, gx * CS:(gx + 1) * CS]
        tl = np.array(tiles[order[j] % len(tiles)], np.float32); tm = tl.mean((0, 1)) + 1
        adj = np.clip(tl * (blk.mean((0, 1)) / tm) ** 0.85, 0, 255); adj = adj * 0.55 + blk * 0.45
        cells.append(Image.fromarray(adj.astype('uint8')))
    # Startlage (verstreut) und Verzögerung je Kachel
    st = [(rnd.uniform(-60, W + 60), rnd.uniform(150, H - 150), rnd.uniform(-35, 35), rnd.uniform(0, 1.0)) for _ in cells]
    dl = [rnd.uniform(0, 1.1) for _ in cells]
    _ic['mos'] = (tg, cells, st, dl); return _ic['mos']
def tile_img(c, bord, s):
    b = int(10 * bord); im = Image.new('RGBA', (CS + 2 * b, CS + 2 * b), (246, 244, 238, 255)); im.paste(c, (b, b))
    if s != 1: im = im.resize((max(2, int(im.width * s)), max(2, int(im.height * s))), Image.BILINEAR)
    return im
def mosaic(t):
    tg, cells, st, dl = mosaic_data()
    bg = table(min(t, T_FLY + 1.5)); dk = sm((t - T_RAIN) / 2.0); bg = ImageEnhance.Brightness(bg).enhance(1 - 0.75 * dk).convert('RGBA')
    for j, c in enumerate(cells):
        x0, y0, r0, d0 = st[j]; gx, gy = j % GX, j // GX; tx, ty = gx * CS + CS / 2, gy * CS + CS / 2
        kr = (t - T_RAIN - d0) / 0.45
        if kr <= 0: continue
        kf = sm((t - T_FLY - dl[j]) / 0.9)
        x = x0 + (tx - x0) * kf; y = y0 + (ty - y0) * kf; r = r0 * (1 - kf); s = (1.25 + 1.2 * (1 - oback(min(1, kr)))) * (1 - kf) + 1.0 * kf
        im = tile_img(c, 1 - kf, s)
        if abs(r) > 0.5: im = im.rotate(r, resample=Image.BILINEAR, expand=True)
        if kr < 1: im.putalpha(im.getchannel('A').point(lambda v: int(v * min(1, kr * 2))))
        bg.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))
    im = bg.convert('RGB')
    if t > T_MOS:
        k = sm((t - T_MOS) / 0.5); im = Image.blend(im, Image.blend(im, tg, 0.4), k)
        fl = max(0, 1 - (t - T_MOS) / 0.25); im = Image.blend(im, Image.new('RGB', (W, H), (255, 255, 255)), fl * 0.7)
        z = 1 + 0.03 * (t - T_MOS); im = xform(im, z)
    return im
def frame(t):
    if t < T_RAIN:
        im = table(t)
        if t < T_OUT:
            i = max(j for j in range(len(P)) if P[j][0] <= t); nxt = P[i + 1][0] if i + 1 < len(P) else T_OUT
            im = tag(im, 'ECHTE FOTOS · STAND DEZEMBER', env(t, 0.8, T_OUT, 0.3, 0.3))
            if P[i][5] != (P[i - 1][5] if i > 0 else None) or i == 0:
                im = chip(im, P[i][5], t, P[i][0] + (0.6 if i == 0 else 0.4), nxt - 0.1)
            else: im = chip(im, P[i][5], t, -1, nxt - 0.1)
        return im
    if t < T_FX:
        im = mosaic(t)
        if t > T_MOS: im = tag(im, 'FOTOMOSAIK AUS ECHTEN FOTOS · STAND DEZEMBER'); im = chip(im, 'c5', t, T_MOS + 0.1, T_FX)
        return im
    if t < T_Q:
        if 'fxbg' not in _ic: _ic['fxbg'] = ImageEnhance.Brightness(mosaic(T_FX - 0.01).filter(ImageFilter.GaussianBlur(12))).enhance(0.55)
        im = over(_ic['fxbg'], 'fx', env(t, T_FX, T_Q, 0.3, 0.25))
        return Image.blend(mosaic(T_FX - 0.01), im, sm((t - T_FX) / 0.3)) if t < T_FX + 0.3 else im
    pq = title('pq').convert('RGB')
    return pq if t > T_Q + 0.3 else Image.blend(frame(T_Q - 0.01), pq, (t - T_Q) / 0.3)
for _k in range(len(P) + 1): board(_k)
mosaic_data()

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
    sound.CH = [(36, [64, 67, 72, 76]), (45, [64, 69, 72, 76]), (41, [65, 69, 72, 77]), (43, [62, 67, 71, 74])]  # C · Am · F · G – warm, Erinnerung
    mu = music(L, t_pulse=P[1][0], t_drop=T_FLY, t_break=TEND - 3.0, t_logo=TEND, bar=2.0, t_cta=TEND + 1.0)
    fx = buf(L); S2 = lambda s: np.stack([s, s], 1); M = lambda x: x if x.ndim > 1 else S2(x)
    def shutter():
        n = T(0.09); e = np.exp(-np.arange(n) / SR * 60); return hp(rng.standard_normal(n), 1500) * e
    def motor(d=0.7):
        n = T(d); tt = np.arange(n) / SR; s = bpf(rng.standard_normal(n), 400, 2200) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 38 * tt))); return s * np.minimum(1, tt / 0.03) * np.minimum(1, (d - tt) / 0.05)
    def scribble(d=1.0):
        n = T(d); tt = np.arange(n) / SR; s = bpf(rng.standard_normal(n), 2500, 7000) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 5.5 * tt)) ** 2); return s * np.minimum(1, tt / 0.05) * np.minimum(1, (d - tt) / 0.1)
    for p in P:
        add(fx, S2(shutter()), p[0], 0.9); add(fx, S2(motor()), p[0] + 0.08, 0.35)
        add(fx, M(whoosh(0.7, 0.4, 400, 6000)), p[0] + 0.05, 0.45); x = impact(0.3); add(fx, M(x), p[0] + 0.62, 0.25)
        add(fx, S2(scribble()), p[0] + 1.6, 0.22); add(fx, M(shimmer(1.2)), p[0] + 1.3, 0.18)
    add(fx, M(whoosh(1.4, 1.0, 200, 4000)), T_OUT, 0.55)
    for j in range(26): add(fx, M(pluck(72 + int(rng.integers(0, 12)), 0.25)), T_RAIN + j * 0.045, 0.12)
    for j in range(28): add(fx, M(beep(2400 + 40 * j, 0.03)), T_FLY + 0.07 * j, 0.06)
    x = impact(1.0); add(fx, M(reverb(M(x), 1.8, wet=0.3)), T_MOS, 0.7); add(fx, M(shimmer(2.0)), T_MOS + 0.05, 0.5)
    add(fx, M(whoosh(0.6, 0.4)), T_FX - 0.2, 0.45); add(fx, M(whoosh(0.6, 0.4)), T_Q - 0.1, 0.45)
    V = os.path.join(ROOT, 'audio', 'vo', 'raw_%s.wav')
    tail = [('09', TEND + 0.5, 1.0), ('10', TEND + 2.8, 1.1)] if brand == 's' else [('m09', TEND + 0.5, 1.0), ('m10', TEND + 2.8, 1.12)]
    vo = [('s04', T_FX + 0.3, 1.15), ('nv09', T_Q + 1.4, 1.0)] + tail
    return mix(L, mu, fx, [(V % n, t, sp) for n, t, sp in vo], os.path.join(OUTF, f'audio_{brand}.wav'))

def video(brand):
    name = {'s': 'Schmacher', 'r': 'Russinov'}[brand]
    endimg = os.path.join(TT, f'end_{brand}.png')
    out = os.path.join(EXP, f'{name}_Sofortbild_9x16_ohneStartbild.mp4')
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
    print('D29 DONE')

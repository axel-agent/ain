# „Das Puzzle“ – 40-Teile-Puzzle vom echten Foto setzt sich zusammen, das fehlende Teil ist „DEIN BETRIEB“, dann Zeitraffer-Puzzles innen
# python3 d25_build.py [frames|audio|video|all|test t1,t2 out.jpg]
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FR3D = os.path.join(HERE, '..', 'out', 'd25'); TT = os.path.join(HERE, 'd25_titles')
OUTF = os.path.join(HERE, '..', 'out', 'd25_comp'); os.makedirs(OUTF, exist_ok=True)
EXP = os.path.join(ROOT, 'export', 'daily', '2026-12-13'); os.makedirs(EXP, exist_ok=True)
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
IMG = os.path.join(HERE, 'd25_img'); OR = (240, 128, 30)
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

def make_pieces(src_im, cols, rows, seed, special=None):
    """Zerschneidet ein Bild in Puzzleteile mit Nasen/Löchern -> dict[(c,r)] = (RGBA, x0, y0)."""
    Wp, Hp = src_im.size; pw, ph = Wp / cols, Hp / rows; R = 0.17 * min(pw, ph); pad = int(R * 2.2); r = np.random.default_rng(seed)
    Hs = r.choice([-1, 1], (rows + 1, cols)); Vs = r.choice([-1, 1], (rows, cols + 1))
    big = Image.new('RGB', (Wp + 2 * pad, Hp + 2 * pad), (40, 30, 20)); big.paste(src_im, (pad, pad))
    out = {}
    for rr in range(rows):
        for cc in range(cols):
            x0, y0 = int(cc * pw), int(rr * ph); w_, h_ = int((cc + 1) * pw) - x0, int((rr + 1) * ph) - y0
            S2 = 2; m = Image.new('L', ((w_ + 2 * pad) * S2, (h_ + 2 * pad) * S2), 0); d = ImageDraw.Draw(m)
            Q = lambda v: v * S2
            d.rectangle([Q(pad), Q(pad), Q(pad + w_) - 1, Q(pad + h_) - 1], fill=255)
            cx, cy, o = pad + w_ / 2, pad + h_ / 2, 0.62 * R; knobs, holes = [], []
            if rr > 0: (holes if Hs[rr][cc] == 1 else knobs).append((cx, pad + (o if Hs[rr][cc] == 1 else -o)))
            if rr < rows - 1: (knobs if Hs[rr + 1][cc] == 1 else holes).append((cx, pad + h_ + (o if Hs[rr + 1][cc] == 1 else -o)))
            if cc > 0: (holes if Vs[rr][cc] == 1 else knobs).append((pad + (o if Vs[rr][cc] == 1 else -o), cy))
            if cc < cols - 1: (knobs if Vs[rr][cc + 1] == 1 else holes).append((pad + w_ + (o if Vs[rr][cc + 1] == 1 else -o), cy))
            for x, y in knobs: d.ellipse([Q(x - R), Q(y - R), Q(x + R), Q(y + R)], fill=255)
            for x, y in holes: d.ellipse([Q(x - R), Q(y - R), Q(x + R), Q(y + R)], fill=0)
            m = m.resize((w_ + 2 * pad, h_ + 2 * pad), Image.LANCZOS)
            if special and (cc, rr) == special[0]: tile = special[1](w_ + 2 * pad, h_ + 2 * pad, pad)
            else: tile = big.crop((x0, y0, x0 + w_ + 2 * pad, y0 + h_ + 2 * pad))
            edge = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(5)))
            tile = Image.composite(ImageEnhance.Brightness(tile).enhance(0.62), tile, edge)
            pc = tile.convert('RGBA'); pc.putalpha(m); out[(cc, rr)] = (pc, x0 - pad, y0 - pad)
    return out
from PIL import ImageChops
BX, BY, BW, BH = 90, 250, 900, 1600; COLS, ROWS = 5, 8; MISS = (3, 4)
def special_tile(w_, h_, pad):
    t = Image.new('RGB', (w_, h_), OR); d = ImageDraw.Draw(t); f = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf', 40)
    d.text((w_ / 2, h_ / 2 - 24), 'DEIN', font=f, fill=(255, 255, 255), anchor='mm'); d.text((w_ / 2, h_ / 2 + 24), 'BETRIEB', font=f, fill=(255, 255, 255), anchor='mm')
    return t
PZ = None; MINI = {}
def pieces():
    global PZ
    if PZ is None: PZ = make_pieces(img('ecke.jpg').resize((BW, BH), Image.LANCZOS), COLS, ROWS, 3, (MISS, special_tile))
    return PZ
def mini(n):
    if n not in MINI: MINI[n] = make_pieces(img(n), 3, 4, 11 + len(MINI))
    return MINI[n]
ORDER = [k for k in sorted(pieces().keys() if False else [(c, r) for r in range(ROWS) for c in range(COLS)], key=lambda k: (0 if k[0] in (0, COLS - 1) or k[1] in (0, ROWS - 1) else 1, k[1], k[0])) if k != MISS]
_rg = np.random.default_rng(21)
OFF = {}
for k in ORDER + [MISS]:
    a = _rg.uniform(0, 2 * math.pi); OFF[k] = (540 + 1500 * math.cos(a), 1000 + 1700 * math.sin(a), _rg.uniform(-200, 200))
T_BURST, T_A0, DT, FLT = 2.9, 3.8, 0.36, 0.5
T_MISS, T_SP, T_FIT, T_ZI, T_MINI, T_BOX2, T_FX, T_Q = 18.2, 20.6, 21.5, 24.0, 25.2, 31.8, 35.4, 43.2
def tray():
    if 'tray' not in _ic:
        b = bgt('table').copy(); d = ImageDraw.Draw(b, 'RGBA')
        d.rounded_rectangle([BX - 22, BY - 22, BX + BW + 22, BY + BH + 22], 18, fill=(52, 36, 22, 255))
        ghost = ImageEnhance.Brightness(img('ecke.jpg').resize((BW, BH))).enhance(0.35).convert('L').convert('RGB')
        b.paste(Image.blend(Image.new('RGB', (BW, BH), (60, 44, 30)), ghost, 0.35), (BX, BY)); _ic['tray'] = b
    return _ic['tray']
def place(b, pc, x, y, rot=0, s=1.0, shadow=0):
    im = pc
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    cx, cy = x, y
    if shadow:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel('A').point(lambda v: int(v * 0.45 * shadow))); sh = sh.filter(ImageFilter.GaussianBlur(10))
        b.alpha_composite(sh, (int(cx - im.width / 2 + 18 * shadow), int(cy - im.height / 2 + 26 * shadow)))
    b.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def center(k):
    pc, x0, y0 = pieces()[k]; return BX + x0 + pc.width / 2, BY + y0 + pc.height / 2
def board(t, with_special=True):
    b = tray().convert('RGBA'); fly = []
    for i, k in enumerate(ORDER):
        st = T_A0 + i * DT; pc = pieces()[k][0]; tx, ty = center(k)
        if t >= st + FLT: place(b, pc, tx, ty)
        elif t >= st: fly.append((t - st, k, pc, tx, ty))
    for k_, k, pc, tx, ty in fly:
        e = 1 - (1 - k_ / FLT) ** 3; ox, oy, orot = OFF[k]
        place(b, pc, ox + (tx - ox) * e, oy + (ty - oy) * e, orot * (1 - e), 1.25 - 0.25 * e, 1 - e)
    if with_special and t >= T_SP:
        pc = pieces()[MISS][0]; tx, ty = center(MISS); k_ = t - T_SP; d_ = T_FIT - T_SP
        if k_ < d_: e = 1 - (1 - k_ / d_) ** 3; place(b, pc, 900 + (tx - 900) * e, 1900 + (ty - 1900) * e, 35 * (1 - e), 2.6 - 1.6 * e, 1 - e)
        else: place(b, pc, tx, ty)
    return b.convert('RGB')
def sparkles(im, k, cx, cy):
    b = im.convert('RGBA')
    for j in range(14):
        a = j / 14 * 2 * math.pi; rr = 80 + 420 * (1 - (1 - min(1, k / 0.8)) ** 2); s_ = int(60 + 40 * math.sin(j))
        b.alpha_composite(alpha(emoji('✨', s_), max(0, 1 - k / 1.2)), (int(cx + rr * math.cos(a) - s_ / 2), int(cy + rr * math.sin(a) - s_ / 2)))
    return b.convert('RGB')
def chip(im, tid, t, a, b_):
    e = env(t, a, b_, 0.01, 0.2)
    if e <= 0: return im
    k = t - a; return layer(im, xform(title(tid), 1 + 0.4 * (1 - oback(k / 0.35)) if k < 0.35 else 1, 0, 0, 0, 540, 130), e)
CH = [('c0', 4.2, 7.0), ('c1', 7.0, 9.8), ('c2', 9.8, 12.6), ('c3', 12.6, 15.4), ('c4', 15.4, 18.2)]
MIN = ['t0.50.jpg', 't1.50.jpg', 't2.50.jpg']
def mini_frame(t, i):
    k = t - (T_MINI + 2.2 * i); P = mini(MIN[i]); keys = sorted(P.keys(), key=lambda q: (q[1], q[0]))
    b = bgt('table').convert('RGBA'); rg = np.random.default_rng(40 + i)
    if k > 1.35: b = img(MIN[i]).convert('RGBA')
    else:
        for j, q in enumerate(keys):
            pc, x0, y0 = P[q]; tx, ty = x0 + pc.width / 2, y0 + pc.height / 2; st = j * 0.08; a = rg.uniform(0, 6.28)
            ox, oy = 540 + 1400 * math.cos(a), 960 + 1600 * math.sin(a); rot = rg.uniform(-90, 90)
            if k < st: continue
            e = min(1, (k - st) / 0.35); e = 1 - (1 - e) ** 3
            place(b, pc, ox + (tx - ox) * e, oy + (ty - oy) * e, rot * (1 - e), 1.2 - 0.2 * e, 1 - e)
    im = b.convert('RGB')
    if 1.2 < k < 1.4: im = ImageEnhance.Brightness(im).enhance(1 + 1.2 * (1 - abs(k - 1.3) / 0.1))
    d = ImageDraw.Draw(im, 'RGBA'); f = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 30)
    d.rounded_rectangle([370, 1690, 710, 1746], 16, fill=(17, 23, 33, 210)); d.text((540, 1718), 'VISUALISIERUNG', font=f, fill=(255, 255, 255), anchor='mm')
    return chip(im, f'm{i}', t, T_MINI + 2.2 * i + 1.0, T_MINI + 2.2 * (i + 1))

def frame(t):
    if t < T_BURST + 0.7:
        b = bgt('table').convert('RGBA')
        if t > T_BURST: b = Image.blend(b.convert('RGB'), tray(), min(1, (t - T_BURST) / 0.4)).convert('RGBA')
        if t < T_BURST + 0.2:
            y = -1500 * (1 - oback(t / 0.5)) if t < 0.5 else 0; rot = 3 * math.sin((t - 2.3) * 40) * max(0, 1 - abs(t - 2.6) * 3) if t > 2.3 else 0
            s = 1 + 1.2 * max(0, t - T_BURST) / 0.2
            bx = xform(title('box'), s, rot, 0, y); b.alpha_composite(alpha(bx, 1 - max(0, t - T_BURST) / 0.2))
        if t >= T_BURST:  # Teile fliegen heraus
            k = min(1, (t - T_BURST) / 0.6); e = 1 - (1 - k) ** 2
            for q in ORDER[::2] + [MISS]:
                pc = pieces()[q][0]; ox, oy, orot = OFF[q]
                place(b, pc, 540 + (ox - 540) * e, 960 + (oy - 960) * e, orot * e, 1.0, 0.6)
        im = b.convert('RGB')
        if T_BURST <= t < T_BURST + 0.1: im = ImageEnhance.Brightness(im).enhance(1.8)
        return im
    if t < T_MISS:
        im = board(t, False)
        for tid, a, b_ in CH: im = chip(im, tid, t, a, b_)
        return im
    hx, hy = center(MISS)
    if t < T_ZI:
        if t < T_FIT: z = 1 + 0.25 * sm((t - T_MISS) / 1.6)
        else: z = 1.25 - 0.25 * sm((t - T_FIT - 0.4) / 1.0)
        im = board(t); im = xform(im, z, 0, (540 - hx) * (z - 1) / 0.25 * 0.0, 0, hx, hy)
        if t >= T_FIT: im = sparkles(im, t - T_FIT, 540 + (hx - 540) * 0, hy)
        if T_FIT <= t < T_FIT + 0.12: im = ImageEnhance.Brightness(im).enhance(1.7)
        im = chip(im, 'miss', t, T_MISS + 0.2, T_FIT - 0.1)
        return chip(im, 'fit', t, T_FIT + 0.1, T_ZI)
    if t < T_MINI:
        z = 1 + 4 * sm((t - T_ZI) / 1.2) ** 2; im = xform(board(T_ZI), z, 0, 0, 0, hx, hy)
        return Image.blend(im, mini_frame(T_MINI, 0), sm((t - (T_MINI - 0.3)) / 0.3)) if t > T_MINI - 0.3 else im
    if t < T_BOX2: return mini_frame(t, min(2, int((t - T_MINI) / 2.2)))
    if t < T_FX:
        k = t - T_BOX2; b = bgt('table').convert('RGBA'); x = 1200 * (1 - oback(k / 0.5)) if k < 0.5 else 0
        b.alpha_composite(xform(title('box2'), 1, -3 * max(0, 1 - k / 0.5), x, 0)); return b.convert('RGB')
    if t < T_Q:
        if 'fxbg' not in _ic: _ic['fxbg'] = ImageEnhance.Brightness(board(T_ZI).filter(ImageFilter.GaussianBlur(12))).enhance(0.55)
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
    from sound import music, add, whoosh, impact, reverb, mix, beep, T, SR, lp, hp, bp, rng, buf, shimmer
    sound.CH = [(48, [64, 67, 72, 76]), (43, [62, 67, 71, 74]), (45, [64, 69, 72, 76]), (41, [65, 69, 72, 77])]  # C · G · Am · F – gemütlich
    mu = music(L, t_pulse=T_A0, t_drop=T_FIT, t_break=TEND - 3.0, t_logo=TEND, bar=2.0, t_cta=TEND + 1.0)
    fx = buf(L); S2 = lambda s: np.stack([s, s], 1)
    def click(t, g=0.5):
        n = T(0.06); tt = np.arange(n) / SR
        x = bp(rng.standard_normal(n), 1800, 5500) * np.exp(-tt * 90) + 0.6 * np.sin(2 * np.pi * 180 * tt) * np.exp(-tt * 60)
        add(fx, S2(x), t, g)
    x = impact(0.5); x = x if x.ndim > 1 else S2(x); add(fx, x, 0.45, 0.5)                                      # Schachtel landet
    for j in range(5): click(2.35 + j * 0.06, 0.3)                                                                 # Rütteln
    add(fx, whoosh(0.8, 0.3, 500, 7000), T_BURST - 0.1, 0.7); x = impact(0.8); x = x if x.ndim > 1 else S2(x); add(fx, reverb(x, 1.4, wet=0.3), T_BURST, 0.6)
    for j in range(40): click(T_BURST + 0.05 + rng.uniform(0, 0.5), 0.15)
    for i in range(len(ORDER)): click(T_A0 + i * DT + FLT, 0.55)
    for _, a, _b in CH: add(fx, whoosh(0.4, 0.3, 800, 6000), a - 0.05, 0.3)
    add(fx, whoosh(1.0, 0.8, 300, 4000), T_SP, 0.6); click(T_FIT, 1.0); x = impact(0.7); x = x if x.ndim > 1 else S2(x); add(fx, reverb(x, 1.6, wet=0.3), T_FIT, 0.5)
    sh = shimmer(2.5); add(fx, sh if sh.ndim > 1 else S2(sh), T_FIT, 1.0)
    add(fx, whoosh(1.2, 0.8), T_ZI, 0.6)
    for i in range(3):
        for j in range(12): click(T_MINI + 2.2 * i + j * 0.08 + 0.35, 0.35)
    add(fx, whoosh(0.6, 0.4), T_BOX2 - 0.1, 0.5); add(fx, whoosh(0.6, 0.4), T_FX - 0.2, 0.45); add(fx, whoosh(0.6, 0.4), T_Q - 0.1, 0.45)
    V = os.path.join(ROOT, 'audio', 'vo', 'raw_%s.wav')
    tail = [('09', TEND + 0.5, 1.0), ('10', TEND + 2.8, 1.1)] if brand == 's' else [('m09', TEND + 0.5, 1.0), ('m10', TEND + 2.8, 1.12)]
    vo = [('s04', T_FX + 0.3, 1.15), ('nv09', T_Q + 1.0, 1.0)] + tail
    return mix(L, mu, fx, [(V % n, t, sp) for n, t, sp in vo], os.path.join(OUTF, f'audio_{brand}.wav'))

def video(brand):
    name = {'s': 'Schmacher', 'r': 'Russinov'}[brand]
    endimg = os.path.join(TT, f'end_{brand}.png')
    out = os.path.join(EXP, f'{name}_Puzzle_9x16_ohneStartbild.mp4')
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
    print('D25 DONE')

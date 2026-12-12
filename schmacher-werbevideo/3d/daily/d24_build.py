# „Der Wunschzettel“ – Brief ans Christkind (Handschrift + Polaroids), dann Schneekugel mit dem Gewerbepark im Schnee
# python3 d24_build.py [frames|audio|video|all|test t1,t2 out.jpg]
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FR3D = os.path.join(HERE, '..', 'out', 'd24'); TT = os.path.join(HERE, 'd24_titles')
OUTF = os.path.join(HERE, '..', 'out', 'd24_comp'); os.makedirs(OUTF, exist_ok=True)
EXP = os.path.join(ROOT, 'export', 'daily', '2026-12-12'); os.makedirs(EXP, exist_ok=True)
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
IMG = os.path.join(HERE, 'd24_img'); INK = (29, 52, 128); RED = (190, 35, 40)
_ic = {}
def img(n):
    if n not in _ic:
        im = Image.open(os.path.join(IMG, n)).convert('RGB')
        if im.size != (W, H):
            cw = int(im.height * 9 / 16); x0 = int((im.width - cw) * (0.42 if n == 'nah.jpg' else 0.5)); im = im.crop((x0, 0, x0 + cw, im.height)).resize((W, H), Image.LANCZOS)
        _ic[n] = im
    return _ic[n]
def bgt(tid):
    if ('bg', tid) not in _ic: _ic[('bg', tid)] = title(tid).convert('RGB')
    return _ic[('bg', tid)]
_fc = {}
def hand(sz):
    if sz not in _fc: f = ImageFont.truetype(os.path.join(HERE, 'fonts', 'Caveat.ttf'), sz); f.set_variation_by_name('Bold'); _fc[sz] = f
    return _fc[sz]
LINES = [(0.2, 1.4, 'Liebes Christkind,', 104, 150, 318), (2.3, 1.8, 'ich wünsche mir für meinen Betrieb:', 74, 150, 418)]
ITEMS = ['eine Halle mit Lager – bis 7 m hoch!', 'ein großes Sektionaltor', 'ein Büro mit WC', 'Fußbodenheizung (warme Füße!)', 'in Klagenfurt-Ebenthal, an der Stadtgrenze']
T_I = [4.6 + 3.3 * i for i in range(5)]
for i, tx in enumerate(ITEMS): LINES.append((T_I[i], 1.3, tx, 70 if i < 4 else 62, 215, 518 + 100 * i))
LINES += [(21.2, 1.5, 'P.S.: Bezug voraussichtlich Q1/Q2 2027 – passt!', 62, 150, 1018), (22.8, 0.7, 'Dein Betrieb', 84, 560, 1128)]
_lc = {}
def line_layer(j):
    if j not in _lc:
        t0, d, tx, sz, x, y = LINES[j]; lay = Image.new('RGBA', (W, H)); dr = ImageDraw.Draw(lay)
        while x + hand(sz).getlength(tx) > 1010: sz -= 2
        dr.text((x, y), tx, font=hand(sz), fill=INK + (255,), anchor='ls'); bb = lay.getbbox(); _lc[j] = (lay, bb)
    return _lc[j]
POLA = [('t1.50.jpg', 'Halle + Lager', 'Visualisierung'), ('nah.jpg', 'Sektionaltor', 'Echtes Foto'), ('t2.50.jpg', 'Büro mit WC', 'Visualisierung'),
        ('t3.50.jpg', 'Fußbodenheizung', 'Visualisierung'), ('t0.50.jpg', 'Klagenfurt-Ebenthal', 'Visualisierung')]
SLOT = [(290, 1500, -8), (560, 1470, 5), (810, 1520, -4), (410, 1650, 7), (700, 1665, -6)]
def pola(i):
    if ('p', i) not in _ic:
        src, cap, lab = POLA[i]; c = Image.new('RGBA', (640, 770), (255, 255, 255, 255)); ph = img(src)
        sq = ph.crop((0, (H - W) // 2 - (200 if src == 't0.50.jpg' else 0), W, (H + W) // 2 - (200 if src == 't0.50.jpg' else 0))).resize((580, 580), Image.LANCZOS); c.paste(sq, (30, 30))
        d = ImageDraw.Draw(c); d.text((320, 700), cap, font=hand(66), fill=INK, anchor='ms')
        d.text((610, 752), lab.upper(), font=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 20), fill=(140, 140, 140), anchor='rs')
        sh = Image.new('RGBA', (700, 830)); ImageDraw.Draw(sh).rectangle([30, 40, 670, 810], fill=(0, 0, 0, 90)); sh = sh.filter(ImageFilter.GaussianBlur(14)); sh.alpha_composite(c, (30, 30))
        _ic[('p', i)] = sh
    return _ic[('p', i)]
def put(base, im, cx, cy, s, rot):
    p = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC).rotate(rot, expand=True, resample=Image.BICUBIC)
    base.alpha_composite(p, (int(cx - p.width / 2), int(cy - p.height / 2)))
def check(d, x, y, k):
    e = min(1, k / 0.25); pts = [(x, y), (x + 18, y + 22), (x + 52, y - 30)]
    if e > 0: d.line(pts[:2] if e < 0.4 else pts, fill=RED, width=9, joint='curve')
def letter(t):
    b = bgt('paper').convert('RGBA'); d = ImageDraw.Draw(b)
    for j, (t0, du, tx, sz, x, y) in enumerate(LINES):
        if t < t0: continue
        lay, bb = line_layer(j); e = min(1, (t - t0) / du); xe = bb[0] + (bb[2] - bb[0]) * e
        if e < 1:
            m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rectangle([0, 0, xe, H], fill=255); l2 = lay.copy(); l2.putalpha(Image.composite(lay.getchannel('A'), m, m))
            b.alpha_composite(l2); b.alpha_composite(emoji('✒️', 90), (int(xe - 10), int(y - 95)))
        else: b.alpha_composite(lay)
    for i in range(5):  # Kästchen + Haken
        y = 518 + 100 * i; 
        if t >= T_I[i]: d.rectangle([150, y - 48, 192, y - 6], outline=INK, width=5)
        if t >= T_I[i] + 2.4: check(d, 152, y - 28, t - T_I[i] - 2.4)
    for i in range(5):  # Polaroids
        k = t - (T_I[i] + 1.2)
        if k < 0: continue
        sx, sy, sr = SLOT[i]
        if k < 0.5: e = oback(k / 0.5); put(b, pola(i), 1500 + (540 - 1500) * e, 1250 + (1000 - 1250) * e, 1.0, 12 + (-3 - 12) * min(1, k / 0.5))
        elif k < 1.3: put(b, pola(i), 540, 1000, 1.0 + 0.02 * (k - 0.5), -3)
        else:
            e = sm((k - 1.3) / 0.5); put(b, pola(i), 540 + (sx - 540) * e, 1000 + (sy - 1000) * e, 1.0 - 0.47 * e, -3 + (sr + 3) * e)
    return b.convert('RGB')

FL = np.random.default_rng(5).random((160, 5))
def snowfall(im, t, n=140, big=1.0):
    d = ImageDraw.Draw(im, 'RGBA')
    for j in range(n):
        a, b_, c, s_, ph = FL[j]; sz = (4 + 10 * s_) * big; v = 120 + 160 * s_
        x = (a * W + 40 * math.sin(t * (0.8 + c) + ph * 6)) % W; y = (b_ * H + v * t) % (H + 40) - 20
        d.ellipse([x - sz / 2, y - sz / 2, x + sz / 2, y + sz / 2], fill=(255, 255, 255, int(150 + 100 * s_)))
    return im
GC, GR = (540, 880), 420
T_FLY, T_G, T_ZM, T_W, T_E, T_FX, T_Q = 23.6, 25.2, 29.4, 31.0, 33.4, 35.4, 43.2
def globe(t, e=0.0):
    bg = bgt('night').copy(); bg = snowfall(bg, t, 60, 0.6)
    k = t - (T_G + 0.2); ang = 8 * math.sin(k * 20) * math.exp(-k * 2.4) if 0 < k < 2 else 0
    R = GR * (1 + 2.6 * e)
    inner = xform(img('t0.50.jpg'), 0.9 + 0.1 * e, 0, 0, -40 * (1 - e), 540, 920)
    inner = inner.convert('RGBA'); dd = ImageDraw.Draw(inner, 'RGBA'); r = np.random.default_rng(9)
    for j in range(120):  # Schneegestöber in der Kugel
        th0, rr, sp, sz = r.uniform(0, 6.28), math.sqrt(r.uniform(0.02, 1)), r.uniform(4, 9), r.uniform(5, 12); bx, by = r.uniform(-0.75, 0.75), r.uniform(0, 1)
        kk = max(0, k); th = th0 + sp * (1 - math.exp(-kk * 1.2)) / 1.2; fall = 140 * kk * (0.4 + rr)
        x = GC[0] + GR * 0.92 * rr * math.cos(th); y = GC[1] + GR * 0.92 * rr * math.sin(th) + fall
        if (x - GC[0]) ** 2 + (y - GC[1]) ** 2 > (GR * 0.92) ** 2: x = GC[0] + bx * GR * math.sqrt(max(0, 1 - 0.55 ** 2)); y = GC[1] + GR * (0.62 + 0.2 * by)
        x = GC[0] + (x - GC[0]) * (1 + 2.6 * e); y = GC[1] + (y - GC[1]) * (1 + 2.6 * e)
        dd.ellipse([x - sz, y - sz, x + sz, y + sz], fill=(255, 255, 255, 220))
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse([GC[0] - R, GC[1] - R, GC[0] + R, GC[1] + R], fill=255)
    lay = Image.new('RGBA', (W, H)); lay.paste(inner, (0, 0), m)
    ov = title('globe') if e == 0 else alpha(xform(title('globe'), 1 + 2.6 * e, 0, 0, 0, GC[0], GC[1]), max(0, 1 - e * 2.2))
    lay.alpha_composite(ov)
    if ang: lay = lay.rotate(ang, resample=Image.BICUBIC, center=(540, 1380))
    out = bg.convert('RGBA'); out.alpha_composite(lay); return out.convert('RGB')

def frame(t):
    if t < T_FLY: return letter(t)
    if t < T_G:
        k = (t - T_FLY) / (T_G - T_FLY); e = sm(k) ** 1.4
        b = bgt('night').copy().convert('RGBA'); lt = letter(T_FLY - 0.01).convert('RGBA')
        put(b, lt, 540 + 380 * e, 960 - 820 * e, 1 - 0.88 * e, 25 * e)
        for j in range(10):  # Funkelspur
            kk = e - j * 0.06
            if kk > 0: b.alpha_composite(alpha(emoji('✨', 70), max(0, 1 - j / 10)), (int(540 + 380 * kk - 35), int(960 - 820 * kk - 35)))
        im = b.convert('RGB')
        return Image.blend(im, globe(T_G), sm((t - (T_G - 0.3)) / 0.3)) if t > T_G - 0.3 else im
    if t < T_W:
        e = sm((t - T_ZM) / (T_W - T_ZM)) ** 1.6 if t > T_ZM else 0
        im = globe(t, e)
        return over(im, 'wish', env(t, T_G + 1.3, T_ZM + 0.6, 0.3, 0.3))
    if t < T_E:
        im = xform(img('t0.50.jpg'), 1.0 + 0.04 * (t - T_W)); im = snowfall(im, t)
        im = over(im, 'vw', env(t, T_W + 0.2, T_E, 0.3, 0.2))
        return Image.blend(im, xform(img('ecke.jpg'), 1.04), sm((t - T_E + 0.3) / 0.3)) if t > T_E - 0.3 else im
    if t < T_FX: return over(xform(img('ecke.jpg'), 1.04 - 0.015 * (t - T_E)), 'echt', env(t, T_E + 0.1, T_FX, 0.3, 0.2))
    if t < T_Q:
        bg = ImageEnhance.Brightness(img('t4.50.jpg').filter(ImageFilter.GaussianBlur(10))).enhance(0.6); bg = snowfall(bg, t, 100)
        im = over(bg, 'fx', env(t, T_FX + 0.1, T_Q, 0.3, 0.25))
        return Image.blend(xform(img('ecke.jpg'), 1.0), im, sm((t - T_FX) / 0.35)) if t < T_FX + 0.35 else im
    im = snowfall(title('pq').convert('RGB'), t, 80, 0.8)
    return im if t > T_Q + 0.3 else Image.blend(frame(T_Q - 0.01), im, (t - T_Q) / 0.3)

def frames():
    from multiprocessing import Pool
    n = int(round(TEND * FPS))
    with Pool(int(os.environ.get('NP', '3'))) as pool: pool.map(_one, range(n), chunksize=8)
def _one(i):
    p = os.path.join(OUTF, f'f{i:05d}.jpg')
    if not os.path.exists(p) or os.environ.get('FORCE'): frame(i / FPS).save(p, quality=93)

def audio(brand):
    sys.path.insert(0, os.path.join(ROOT, 'audio')); import sound
    from sound import music, add, whoosh, impact, reverb, mix, beep, T, SR, lp, hp, bp, rng, buf, pluck, shimmer, hz
    sound.CH = [(41, [65, 69, 72, 77]), (38, [62, 65, 69, 74]), (46, [65, 70, 74, 77]), (48, [64, 67, 72, 76])]  # F · Dm · Bb · C – weihnachtlich
    mu = music(L, t_pulse=T_FLY, t_drop=T_G + 0.2, t_break=TEND - 3.0, t_logo=TEND, bar=2.2, t_cta=TEND + 1.0)
    fx = buf(L); S2 = lambda s: np.stack([s, s], 1)
    def bells(t0, t1, g=0.12):   # Schellen auf den Achteln
        bt = 2.2 / 8; t = t0
        while t < t1:
            n = T(0.12); x = hp(rng.standard_normal(n), 6000, 3) * np.exp(-np.arange(n) / SR * 30); add(fx, S2(x), t, g * (1.0 if int(round((t - t0) / bt)) % 2 else 0.6)); t += bt
    bells(0.0, TEND - 1.0)
    mel = [77, 81, 84, 81, 79, 77, 76, 79, 81, 77, 74, 72, 74, 77, 76, 72]   # eigene Celesta-Melodie
    for j in range(int(T_FLY / 0.55)): add(fx, S2(pluck(mel[j % 16] + 12, 0.9, 2.2)), 0.3 + j * 0.55, 0.32)
    def scratch(t0, d):  # Füller kratzt
        n = T(d); x = bp(rng.standard_normal(n), 2500, 7000) * (0.5 + 0.5 * np.abs(np.sin(np.arange(n) / SR * 2 * np.pi * 7))) * 0.08; add(fx, S2(x), t0, 1.0)
    for t0, du, *_ in LINES: scratch(t0, du)
    for i in range(5):
        add(fx, whoosh(0.5, 0.35, 600, 6000), T_I[i] + 1.15, 0.45); add(fx, S2(beep(1568, 0.08)), T_I[i] + 2.4, 0.4); add(fx, S2(beep(2093, 0.1)), T_I[i] + 2.5, 0.35)
    add(fx, whoosh(1.4, 0.5, 800, 9000), T_FLY, 0.6); sh = shimmer(2.5); add(fx, sh if sh.ndim > 1 else S2(sh), T_FLY + 0.2, 0.8)
    glass = hp(rng.standard_normal(T(1.8)), 3000) * np.exp(-np.arange(T(1.8)) / SR * 2.5) * 0.18; add(fx, S2(glass), T_G + 0.2, 1.0)   # Kugel schütteln
    for j in range(6): add(fx, S2(beep(2637 + 200 * (j % 3), 0.05)), T_G + 0.25 + j * 0.13, 0.25)
    add(fx, whoosh(1.6, 0.8, 300, 5000), T_ZM, 0.7); x = impact(0.7); x = x if x.ndim > 1 else S2(x); add(fx, reverb(x, 1.8, wet=0.3), T_W, 0.5)
    add(fx, whoosh(0.6, 0.4), T_E - 0.2, 0.4); add(fx, whoosh(0.6, 0.4), T_FX - 0.2, 0.45); add(fx, whoosh(0.6, 0.4), T_Q - 0.1, 0.45)
    V = os.path.join(ROOT, 'audio', 'vo', 'raw_%s.wav')
    tail = [('09', TEND + 0.5, 1.0), ('10', TEND + 2.8, 1.1)] if brand == 's' else [('m09', TEND + 0.5, 1.0), ('m10', TEND + 2.8, 1.12)]
    vo = [('s04', T_FX + 0.3, 1.15), ('nv09', T_Q + 1.0, 1.0)] + tail
    return mix(L, mu, fx, [(V % n, t, sp) for n, t, sp in vo], os.path.join(OUTF, f'audio_{brand}.wav'))

def video(brand):
    name = {'s': 'Schmacher', 'r': 'Russinov'}[brand]
    endimg = os.path.join(TT, f'end_{brand}.png')
    out = os.path.join(EXP, f'{name}_Wunschzettel_9x16_ohneStartbild.mp4')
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
    print('D24 DONE')

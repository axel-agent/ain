# „Vom Plan zur Halle“ – Bauplan-Linien zeichnen sich auf Blueprint-Papier, dann fließt Farbe hinein; Finale: echtes Foto
# python3 d27_build.py [frames|audio|video|all|test t1,t2 out.jpg]
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FR3D = os.path.join(HERE, '..', 'out', 'd27'); TT = os.path.join(HERE, 'd27_titles')
OUTF = os.path.join(HERE, '..', 'out', 'd27_comp'); os.makedirs(OUTF, exist_ok=True)
EXP = os.path.join(ROOT, 'export', 'daily', '2026-12-15'); os.makedirs(EXP, exist_ok=True)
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
IMG = os.path.join(HERE, 'd27_img'); OR = (240, 128, 30)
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



sys.path.insert(0, HERE); from d27_bp import BP, paper
def _font(n):
    if ('f', n) not in _ic: _ic[('f', n)] = ImageFont.truetype(os.path.join(HERE, 'fonts', 'Caveat.ttf'), n); _ic[('f', n)].set_variation_by_name('Bold')
    return _ic[('f', n)]
WH = (245, 248, 255)
def cutcomp():
    b = Image.new('RGB', (W, H), (22, 66, 124)); c = Image.open(os.path.join(IMG, 'cut.jpg')).convert('RGB').resize((1040, 749), Image.LANCZOS)
    full = Image.fromarray(np.clip(paper(W, H), 0, 255).astype('uint8')); col = full.copy(); col.paste(c, (20, 560))
    return col
_bp = {}
def bp(n):
    if n not in _bp:
        if n == 'cut': im = cutcomp()
        elif n == 'ecke': im = Image.open(os.path.join(IMG, 'ecke_ganz.jpg')).convert('RGB'); cw = int(im.height * 9 / 16); x0 = int((im.width - cw) * 0.62); im = im.crop((x0, 0, x0 + cw, im.height)).resize((W, H), Image.LANCZOS)
        else: im = img(n)
        b = BP(im, seed=len(_bp) + 1)
        if n == 'cut':
            m = np.zeros((H, W), np.float32); m[560:1309, 20:1060] = 1; b.cmask = m
            b.e = b.e * m  # nur Linien im Schnittbild
        elif n == 'ecke':
            yy = np.mgrid[0:H, 0:W][0]; b.e = b.e * np.clip((1700 - yy) / 200, 0, 1)  # Schotter-Rauschen unten dämpfen
        _bp[n] = b
    return _bp[n]
def bpframe(n, p, cr=0, cx=None, cy=None):
    b = bp(n); im = b.draw(p, cr, cx, cy)
    if hasattr(b, 'cmask') and cr > 0:
        pl = b.draw(p, 0); m = Image.fromarray((b.cmask * 255).astype('uint8')); im = Image.composite(im, pl, m)
    return im
def label(im, t, a, txt, px, py, tx, ty, size=66, fade=1.0):
    """handschriftliche Plan-Beschriftung mit Führungslinie; erscheint ab a"""
    k = (t - a) / 0.45
    if k <= 0 or fade <= 0: return im
    k = min(1, k); d = ImageDraw.Draw(im, 'RGBA'); A = int(255 * fade)
    lx, ly = px + (tx - px) * 1.0, py + (ty - py) * 1.0
    ex, ey = tx + (px - tx) * k, ty + (py - ty) * k
    d.line([(tx, ty), (ex, ey)], fill=WH + (A,), width=4)
    if k >= 1: d.ellipse([px - 11, py - 11, px + 11, py + 11], outline=WH + (A,), width=4)
    f = _font(size); bb = d.textbbox((0, 0), txt, font=f); w = bb[2] - bb[0]
    sub = txt[:max(1, int(len(txt) * min(1, (t - a) / 0.35)))]
    d.text((tx, ty - 8), sub, font=f, fill=WH + (A,), anchor='mb'); return im
def dim(im, t, a, x, y0, y1, txt, fade=1.0):
    k = min(1, max(0, (t - a) / 0.6))
    if k <= 0 or fade <= 0: return im
    d = ImageDraw.Draw(im, 'RGBA'); A = int(255 * fade); ym = (y0 + y1) / 2; h = (y1 - y0) / 2 * k
    d.line([(x, ym - h), (x, ym + h)], fill=WH + (A,), width=5)
    for yy, s_ in ((ym - h, 1), (ym + h, -1)): d.polygon([(x, yy), (x - 16, yy + 30 * s_), (x + 16, yy + 30 * s_)], fill=WH + (A,)); d.line([(x - 40, yy), (x + 40, yy)], fill=WH + (A,), width=4)
    if k >= 1:
        f = _font(78); ti = Image.new('RGBA', (520, 130)); ImageDraw.Draw(ti).text((260, 65), txt, font=f, fill=WH + (A,), anchor='mm'); ti = ti.rotate(90, expand=True)
        im = im.convert('RGBA'); im.alpha_composite(ti, (int(x + 10), int(ym - ti.height / 2))); im = im.convert('RGB')
    return im
def write(im, t, a, txt, x, y, size=92, fade=1.0, col=WH):
    k = (t - a) / max(0.4, len(txt) * 0.045)
    if k <= 0 or fade <= 0: return im
    d = ImageDraw.Draw(im, 'RGBA'); sub = txt[:max(1, int(len(txt) * min(1, k)))]
    d.text((x, y), sub, font=_font(size), fill=col + (int(255 * fade),), anchor='mm'); return im
def titleblock(im, t, a, fade=1.0):
    k = min(1, max(0, (t - a) / 0.4))
    if k <= 0 or fade <= 0: return im
    ov = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(ov); A = int(255 * fade); x0, y0 = 520, 1560 + int(400 * (1 - sm(k)))
    d.rectangle([x0, y0, 1040, y0 + 300], outline=WH + (A,), width=5); f = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 26); fb = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf', 34)
    rows = [('PROJEKT', 'Gewerbepark Ebenthal'), ('INHALT', '7 Hallen mit Büro'), ('ORT', 'Klagenfurt-Ebenthal')]
    for i, (k1, v) in enumerate(rows):
        yy = y0 + i * 100; d.line([(x0, yy), (1040, yy)], fill=WH + (A,), width=3) if i else None
        d.text((x0 + 20, yy + 16), k1, font=f, fill=(170, 200, 235, A)); d.text((x0 + 20, yy + 50), v, font=fb, fill=WH + (A,))
    im = im.convert('RGBA'); im.alpha_composite(ov); return im.convert('RGB')
def chip(im, tid, t, a, b_):
    e = env(t, a, b_, 0.01, 0.2)
    if e <= 0: return im
    k = t - a; return layer(im, xform(title(tid), 1 + 0.4 * (1 - oback(k / 0.35)) if k < 0.35 else 1, 0, 0, 0, 540, 130), e)
def tag(im, txt):
    d = ImageDraw.Draw(im, 'RGBA'); f = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 30); w = d.textlength(txt, font=f) + 50
    d.rounded_rectangle([540 - w / 2, 1690, 540 + w / 2, 1746], 16, fill=(17, 23, 33, 210)); d.text((540, 1718), txt, font=f, fill=(255, 255, 255), anchor='mm'); return im
# Szenen: (Bild, Start, Ende, Zeichnen-Dauer, Farbe ab, Farb-Mittelpunkt)
SC = [('cut', 0.0, 9.0, 3.0, 6.6, (540, 930)), ('t0.50.jpg', 9.0, 15.6, 2.2, 12.0, (510, 1000)), ('t1.50.jpg', 15.6, 22.2, 2.2, 18.6, (540, 1100)),
      ('t2.50.jpg', 22.2, 28.8, 2.2, 25.2, (690, 820)), ('ecke', 28.8, 35.4, 1.8, 31.4, (540, 900))]
T_FX, T_Q = 35.4, 43.2
def scene(t, i):
    n, a, b_, dd, ca, (cx, cy) = SC[i]; lt = t - a
    p = min(1, max(0, (lt - (0.05 if i == 0 else 0.0)) / dd)); cr = 0 if t < ca else sm(min(1, (t - ca) / (1.0 if i < 4 else 0.55)))
    im = bpframe(n, p, cr, cx, cy); lf = 1 - min(1, max(0, (t - ca) / 0.4))
    if i == 0:
        im = write(im, t, 0.15, 'Jede Halle beginnt', 540, 230, 100); im = write(im, t, 0.9, 'mit einem Plan …', 540, 350, 100)
        for j, (tx, px, py, lx, ly) in enumerate([('Büro', 248, 788, 230, 520), ('WC', 474, 695, 470, 500), ('Lager', 786, 777, 840, 520), ('Halle', 539, 1067, 420, 1460), ('Sektionaltor', 992, 880, 830, 1460)]):
            im = label(im, t, 3.9 + 0.5 * j, tx, px, py, lx, ly, fade=lf)
        im = titleblock(im, t, 1.6, fade=1 - min(1, max(0, (t - 3.6) / 0.4)))
        if t >= ca: im = chip(im, 'c0', t, ca + 0.4, b_)
    elif i == 1:
        im = label(im, t, a + 1.6, 'Sektionaltor', 510, 1000, 400, 700, fade=lf); im = label(im, t, a + 2.2, 'Gehtür', 840, 1060, 860, 1400, fade=lf)
        im = chip(im, 'c1', t, ca + 0.4, b_)
    elif i == 2:
        im = dim(im, t, a + 1.4, 130, 420, 1430, 'bis zu 7 m', fade=lf); im = label(im, t, a + 2.2, 'Galerie · Büro', 435, 960, 520, 1250, fade=lf)
        im = chip(im, 'c2', t, ca + 0.4, b_)
    elif i == 3:
        im = label(im, t, a + 1.5, 'Fensterband', 690, 810, 560, 560, fade=lf); im = label(im, t, a + 2.1, 'Büro', 540, 1350, 330, 1650, fade=lf)
        if t >= ca: im = tag(im, 'VISUALISIERUNG')
        im = chip(im, 'c3', t, ca + 0.4, b_)
    else:
        im = write(im, t, a + 0.3, 'Und so sieht’s', 540, 230, 104, fade=1 - min(1, max(0, (t - ca) / 0.3))); im = write(im, t, a + 1.0, 'heute schon aus:', 540, 350, 104, fade=1 - min(1, max(0, (t - ca) / 0.3)))
        if t >= ca:
            z = 1 + 0.05 * (t - ca) / 4; im = xform(im, z)
            if t < ca + 0.12: im = ImageEnhance.Brightness(im).enhance(1.6)
            im = tag(im, 'ECHTES FOTO · STAND DEZEMBER'); im = chip(im, 'c4', t, ca + 0.5, b_)
    if 1 <= i <= 3 and t >= ca + 1.0 and i != 3: im = tag(im, 'VISUALISIERUNG')
    if i == 0 and t >= ca + 1.0: im = tag(im, 'VISUALISIERUNG')
    return im
def frame(t):
    if t < T_FX:
        i = max(j for j in range(len(SC)) if SC[j][1] <= t); im = scene(t, i)
        if i > 0 and t < SC[i][1] + 0.3:   # Blatt wird weggezogen
            k = sm((t - SC[i][1]) / 0.3); prev = scene(SC[i][1] - 0.01, i - 1); b = im.copy(); b.paste(prev, (int(-W * k), 0)); return b
        return im
    if t < T_Q:
        if 'fxbg' not in _ic: _ic['fxbg'] = ImageEnhance.Brightness(frame(T_FX - 0.01).filter(ImageFilter.GaussianBlur(12))).enhance(0.55)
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
    sound.CH = [(46, [62, 65, 70, 74]), (41, [60, 65, 69, 72]), (43, [62, 67, 70, 74]), (39, [63, 67, 70, 75])]  # B · F · Gm · Es – Aufbruch
    mu = music(L, t_pulse=SC[1][1], t_drop=SC[4][4], t_break=TEND - 3.0, t_logo=TEND, bar=2.2, t_cta=TEND + 1.0)
    fx = buf(L); S2 = lambda s: np.stack([s, s], 1); M = lambda x: x if x.ndim > 1 else S2(x)
    def pencil(t, d, g=0.22):
        n = T(d); tt = np.arange(n) / SR; x = bpf(rng.standard_normal(n), 1800, 6500)
        am = np.abs(np.sin(2 * np.pi * (5 + 3 * np.sin(tt * 1.7)) * tt)) ** 0.6 * np.minimum(1, tt / 0.05) * np.minimum(1, (d - tt) / 0.1)
        add(fx, S2(x * am), t, g)
    for k, (n, a, b_, dd, ca, c) in enumerate(SC):
        pencil(a + (0.3 if k == 0 else 0), dd, 0.24)
        add(fx, M(whoosh(0.5, 0.3, 500, 7000)), a - 0.1 if k else 0.0, 0.45 if k else 0.0)
        if k < 4: add(fx, M(whoosh(1.0, 0.6, 300, 5000)), ca - 0.1, 0.45); sh = shimmer(1.6); add(fx, M(sh), ca, 0.45)
    pencil(0.15, 1.5, 0.18)
    for j in range(5): pencil(3.9 + 0.5 * j, 0.35, 0.18)
    x = impact(1.0); add(fx, M(reverb(M(x), 1.8, wet=0.3)), SC[4][4], 0.85); sh = shimmer(2.5); add(fx, M(sh), SC[4][4], 0.9)
    add(fx, M(whoosh(0.6, 0.4)), T_FX - 0.2, 0.45); add(fx, M(whoosh(0.6, 0.4)), T_Q - 0.1, 0.45)
    V = os.path.join(ROOT, 'audio', 'vo', 'raw_%s.wav')
    tail = [('09', TEND + 0.5, 1.0), ('10', TEND + 2.8, 1.1)] if brand == 's' else [('m09', TEND + 0.5, 1.0), ('m10', TEND + 2.8, 1.12)]
    vo = [('s04', T_FX + 0.3, 1.15), ('nv09', T_Q + 1.4, 1.0)] + tail
    return mix(L, mu, fx, [(V % n, t, sp) for n, t, sp in vo], os.path.join(OUTF, f'audio_{brand}.wav'))

def video(brand):
    name = {'s': 'Schmacher', 'r': 'Russinov'}[brand]
    endimg = os.path.join(TT, f'end_{brand}.png')
    out = os.path.join(EXP, f'{name}_Bauplan_9x16_ohneStartbild.mp4')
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
    print('D27 DONE')

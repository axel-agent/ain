# „Auf den Beat“ – Musik-Beat-Schnitt (128 BPM): Wort-Slams im Aufbau, Drop mit Schnitten im Takt, 7er-Streifenwand → echtes Foto
# python3 d23_build.py [frames|audio|video|all|test t1,t2 out.jpg]
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FR3D = os.path.join(HERE, '..', 'out', 'd23'); TT = os.path.join(HERE, 'd23_titles')
OUTF = os.path.join(HERE, '..', 'out', 'd23_comp'); os.makedirs(OUTF, exist_ok=True)
EXP = os.path.join(ROOT, 'export', 'daily', '2026-12-11'); os.makedirs(EXP, exist_ok=True)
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
IMG = os.path.join(HERE, 'd23_img'); BPM = 128; B = 60 / BPM
OR, NV, WH = (240, 128, 30), (17, 23, 33), (255, 255, 255)
_ic = {}
def img(n):
    if n not in _ic:
        im = Image.open(os.path.join(IMG, n)).convert('RGB')
        if im.size != (W, H):
            cw = int(im.height * 9 / 16); x0 = int((im.width - cw) * (0.42 if n == 'nah.jpg' else 0.5)); im = im.crop((x0, 0, x0 + cw, im.height)).resize((W, H), Image.LANCZOS)
        _ic[n] = im
    return _ic[n]
_fc = {}
def font(sz, w='Black'):
    k = (sz, w)
    if k not in _fc: _fc[k] = ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf', sz)
    return _fc[k]
def word_layer(txt, col=WH, maxw=880, maxs=300, y=960, hl=None):
    lines = txt.split('\n'); sz = maxs
    while sz > 40:
        f = font(sz); ws = [f.getbbox(l)[2] - f.getbbox(l)[0] for l in lines]
        if max(ws) <= maxw: break
        sz -= 8
    lay = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(lay); lh = sz * 1.0; y0 = y - lh * len(lines) / 2
    for i, l in enumerate(lines):
        c = hl if (hl and i == len(lines) - 1) else col
        d.text((W / 2 + 8, y0 + i * lh + lh / 2 + 10), l, font=f, fill=(0, 0, 0, 120), anchor='mm')
        d.text((W / 2, y0 + i * lh + lh / 2), l, font=f, fill=c, anchor='mm')
    return lay
def punch(lay, k, s0=1.35, d=0.12):
    s = 1 + (s0 - 1) * (1 - sm(k / d)) if k < d else 1.0
    return xform(lay, s) if s != 1 else lay
def rgbsplit(im, amt):
    if amt < 1: return im
    r, g, b = im.split(); a = int(amt)
    return Image.merge('RGB', (r.transform(im.size, Image.AFFINE, (1, 0, -a, 0, 1, 0)), g, b.transform(im.size, Image.AFFINE, (1, 0, a, 0, 1, 0))))
def shake(im, k, amt=18):
    if k > 0.25: return im
    e = amt * (1 - k / 0.25); r = np.random.default_rng(int(k * 1000))
    return im.transform(im.size, Image.AFFINE, (1, 0, r.uniform(-e, e), 0, 1, r.uniform(-e, e)), Image.BILINEAR)
def tag(im, txt):
    d = ImageDraw.Draw(im, 'RGBA'); f = font(32, 'Bold'); w = f.getbbox(txt)[2] + 40
    d.rounded_rectangle([W / 2 - w / 2, 1690, W / 2 + w / 2, 1750], 18, fill=(17, 23, 33, 210)); d.text((W / 2, 1720), txt.upper(), font=f, fill=WH, anchor='mm')
    return im
def band(im, a=0.55):
    g = np.linspace(0, 1, H)[:, None]; m = np.clip(1 - np.abs(g - 0.5) * 2.6, 0, 1) * a
    arr = np.asarray(im, dtype=np.float32) * (1 - m[..., None] * 0.9) + np.array(NV) * m[..., None] * 0.9
    return Image.fromarray(arr.astype(np.uint8))

VIS = 'Visualisierung'; ECH = 'Echtes Foto · Stand Dezember'
# Aufbau: (Beat, Wort, Hintergrund, Hervorhebung)
BUILD = [(0, 'ZU ENG?', NV, None), (2, 'ZU KLEIN?', OR, None), (4, 'KEIN\nLAGER?', NV, None), (6, 'KEIN\nBÜRO?', OR, None), (8, 'DANN …', NV, None), (10, 'LAUTER\nDREHEN!', OR, None),
         (12, 'ZEIT', NV, None), (13, 'FÜR', NV, None), (14, 'MEHR', NV, None), (15, 'PLATZ.', OR, None),
         (16, 'HALLE', NV, None), (17, '+', NV, None), (18, 'BÜRO', NV, None), (19, '+', NV, None), (20, 'LAGER', NV, None), (21, 'IN', NV, None),
         (22, 'KLAGEN-\nFURT-', NV, None), (23, 'EBEN-\nTHAL', OR, None), (24, '7', NV, None), (25, '7 HALLEN', NV, None), (26, '7 HALLEN\nMIT BÜRO', NV, OR), (27, '7 HALLEN\nMIT BÜRO', OR, NV),
         (28, '3', NV, None), (29, '2', NV, None), (30, '1', NV, None), (31, '', (0, 0, 0), None)]
BG_FLICK = ['t1.50.jpg', 't0.50.jpg', 't3.50.jpg', 't4.50.jpg']
DROP = [(32, 't0.50.jpg', 'BOOM.', VIS), (34, 'nah.jpg', 'SEKTIONAL-\nTOR', ECH), (36, 't3.50.jpg', 'BIS 7 M\nHOCH', VIS), (38, 't5.50.jpg', 'FUSSBODEN-\nHEIZUNG', VIS),
        (40, 't2.50.jpg', 'BÜRO\n+ WC', VIS), (42, 't1.50.jpg', 'NEUBAU', VIS), (44, 't4.50.jpg', 'KLAGENFURT-\nEBENTHAL', VIS), (46, 'ecke.jpg', 'ECHT.', ECH)]
STRIPS = ['t0.50.jpg', 't3.50.jpg', 't5.50.jpg', 't2.50.jpg', 't1.50.jpg', 't4.50.jpg', 'nah.jpg']
FAST = [(56, 't0.50.jpg', 'DEIN'), (57, 't3.50.jpg', 'BETRIEB'), (58, 'nah.jpg', 'HIER.'), (59, 't5.50.jpg', 'WARM.'), (60, 't2.50.jpg', 'HELL.'), (61, 't1.50.jpg', 'NEU.'),
        (62, 'ecke.jpg', 'DEINS?'), (63, 'ecke.jpg', 'DEINS?')]
T_FX = 64 * B; T_B2 = 82 * B; T_Q = 92.6 * B
BEAT2 = [(82, 't1.50.jpg', 'BEZUG', VIS), (84, 'ecke.jpg', 'VORAUS-\nSICHTLICH', ECH), (86, 't0.50.jpg', 'Q1/Q2\n2027', VIS), (88, 'nah.jpg', 'JE CA.\n150 M²', ECH), (90, 't4.50.jpg', '7\nEINHEITEN', VIS)]
def last(lst, b):
    c = [x for x in lst if x[0] <= b]; return c[-1] if c else None
def cut(t, b0, src, word, lab, hl=OR):
    k = t - b0 * B
    im = xform(img(src), 1.12 - 0.12 * sm(k / 0.15) if k < 0.15 else 1.0 + 0.04 * (k - 0.15))
    im = band(im); im = shake(im, k, 14)
    if word: im = layer(im, punch(word_layer(word, WH, maxs=230, hl=hl), k))
    im = rgbsplit(im, 14 * max(0, 1 - k / 0.12))
    if k < 0.05: im = ImageEnhance.Brightness(im).enhance(1.8)
    return tag(im, lab) if lab else im
def strips(t):
    bt = t / B; n = W / 7; base = Image.new('RGB', (W, H))
    for i in range(7):
        fl = 48 + i; x0 = int(i * n); x1 = int((i + 1) * n)
        k = (bt - fl) * B
        src = STRIPS[i] if k < 0.09 else 'ecke.jpg'
        sl = img(src).crop((x0, 0, x1, H)) if src == 'ecke.jpg' else img(src).crop((int(W / 2 - n / 2), 0, int(W / 2 + n / 2), H))
        if 0 <= k < 0.18:
            sx = abs(1 - k / 0.09); w_ = max(1, int((x1 - x0) * sx)); sl = sl.resize((w_, H)); base.paste(sl, (x0 + (x1 - x0 - w_) // 2, 0))
        else: base.paste(sl, (x0, 0))
    d = ImageDraw.Draw(base)
    for i in range(7):
        cx = (i + 0.5) * n; d.ellipse([cx - 44, 170 - 44, cx + 44, 170 + 44], fill=OR); d.text((cx, 170), str(i + 1), font=font(56), fill=WH, anchor='mm')
        if i: d.line([(i * n, 0), (i * n, H)], fill=(17, 23, 33), width=6)
    if bt >= 55:
        k = t - 55 * B; im = band(base, 0.6)
        im = layer(im, punch(word_layer('7 HALLEN\nMIT BÜRO', WH, maxs=200, hl=OR), k)); im = rgbsplit(im, 14 * max(0, 1 - k / 0.12))
        return tag(im, ECH)
    return base

def frame(t):
    bt = t / B
    if bt < 32:
        b0, wd, bg, hl = last(BUILD, bt); k = t - b0 * B
        if b0 >= 16 and b0 < 28:  # Bilder flackern hinten mit
            im = ImageEnhance.Brightness(img(BG_FLICK[int(bt) % 4])).enhance(0.35); im = Image.blend(im, Image.new('RGB', (W, H), bg), 0.55)
        else: im = Image.new('RGB', (W, H), bg)
        if wd: im = layer(im, punch(word_layer(wd, WH if bg != WH else NV, maxs=380 if len(wd) < 3 else 280, hl=hl), k, 1.5 if b0 >= 28 else 1.35))
        im = shake(im, k, 22 if b0 % 2 == 0 else 10); im = rgbsplit(im, 18 * max(0, 1 - k / 0.1))
        if 31 <= bt < 32: im = Image.new('RGB', (W, H), (0, 0, 0))
        return im
    if bt < 48:
        b0, src, wd, lab = last(DROP, bt); return cut(t, b0, src, wd, lab)
    if bt < 56: return strips(t)
    if t < T_FX:
        b0, src, wd = last(FAST, bt); im = cut(t, b0, src, wd, None)
        if bt >= 62 and int(bt * 4) % 2 == 0: im = ImageEnhance.Brightness(im).enhance(1.9)
        return im
    if t < T_B2:
        bg = ImageEnhance.Brightness(xform(img('ecke.jpg'), 1.0 + 0.03 * (t - T_FX) / 8).filter(ImageFilter.GaussianBlur(12))).enhance(0.5)
        k = t - T_FX; im = layer(bg, punch(title('fx'), k, 1.15, 0.2))
        pulse = 1 + 0.05 * math.exp(-((bt % 1) * B) * 9)  # pumpt im Takt
        return ImageEnhance.Brightness(im).enhance(pulse)
    if t < T_Q:
        b0, src, wd, lab = last(BEAT2, bt); return cut(t, b0, src, wd, lab)
    k = t - T_Q; pq = title('pq').convert('RGB')
    return rgbsplit(shake(punch(pq.convert('RGBA'), k, 1.2).convert('RGB'), k, 16), 16 * max(0, 1 - k / 0.12))

def frames():
    from multiprocessing import Pool
    n = int(round(TEND * FPS))
    with Pool(int(os.environ.get('NP', '3'))) as pool: pool.map(_one, range(n), chunksize=8)
def _one(i):
    p = os.path.join(OUTF, f'f{i:05d}.jpg')
    if not os.path.exists(p) or os.environ.get('FORCE'): frame(i / FPS).save(p, quality=93)

def audio(brand):
    sys.path.insert(0, os.path.join(ROOT, 'audio')); import sound
    from sound import add, whoosh, impact, reverb, mix, T, SR, lp, hp, rng, buf, kick, clap, hat, bass, pad, riser, pluck, hz
    mu = buf(L); S2 = lambda s: np.stack([s, s], 1)
    K, C, HH, HO = kick(), clap(), hat(), hat(True)
    prog = [(45, [57, 60, 64, 69]), (41, [57, 60, 65, 69]), (36, [55, 60, 64, 67]), (43, [55, 59, 62, 67])]  # Am F C G
    end = TEND
    nb = int(end / B) + 1
    for b in range(nb):
        t = b * B; bar = b // 4; ch = prog[bar % 4]
        drop = 32 <= b < 64 or 82 <= b < 93; build = b < 32; brk = 64 <= b < 82
        if build:
            if b >= 16 or b % 2 == 0: add(mu, S2(K), t, 0.7 if b >= 16 else 0.9)
            if b >= 24: add(mu, S2(C), t, 0.15 + 0.5 * (b - 24) / 7); add(mu, S2(C), t + B / 2, 0.15 + 0.5 * (b - 24) / 7)   # Snare-Wirbel
            if 28 <= b < 31: add(mu, S2(C), t + B / 4, 0.5); add(mu, S2(C), t + 3 * B / 4, 0.5)
            if b % 4 == 0 and b < 31: add(mu, pad(ch[1], 4 * B, 0.6 + 0.4 * b / 31), t, 0.5)
            for e in range(2):
                if b >= 8: add(mu, S2(pluck(ch[1][(b * 2 + e) % 4] + 12, 0.3, 1.5)), t + e * B / 2, 0.22)
        if drop or brk:
            g = 0.5 if brk else 1.0
            add(mu, S2(K), t, 1.0 * g)
            if b % 2 == 1: add(mu, S2(C), t, 0.7 * g)
            add(mu, S2(HO if drop else HH), t + B / 2, 0.5 * g)
            for e in range(2): add(mu, S2(bass(ch[0] - 12 + (12 if e else 0), B / 2 * 0.9)), t + e * B / 2 + 0.02, 0.8 * g)
            if b % 4 == 0: add(mu, pad([n_ + 12 for n_ in ch[1]], 4 * B, 1.6), t, 0.55 * g)
            for e in range(4):
                if drop: add(mu, S2(pluck(ch[1][(b * 4 + e) % 4] + 12, 0.18, 2.0)), t + e * B / 4, 0.18)
    # Sidechain-Pumpen auf Bass/Pads im Drop
    tt = np.arange(len(mu)) / SR; ph = (tt % B) / B; sc = np.where((tt > 32 * B) & (tt < end), 0.45 + 0.55 * np.minimum(1, ph / 0.35), 1.0)
    mu *= sc[:, None]
    fx = buf(L)
    r = riser(8 * B); add(fx, r if r.ndim > 1 else S2(r), 24 * B, 0.8)
    for bb in (32, 82):
        x = impact(1.0); x = x if x.ndim > 1 else S2(x); add(fx, reverb(x, 1.8, wet=0.3), bb * B, 0.8)
    add(fx, S2(impact(0.6)), 0.0, 0.6)
    for bb in (48, 49, 50, 51, 52, 53, 54): add(fx, whoosh(0.25, 0.4, 1500, 8000), bb * B - 0.05, 0.4)
    add(fx, whoosh(0.6, 0.4), T_FX - 0.2, 0.5); add(fx, whoosh(0.8, 0.6), T_B2 - 0.5, 0.6); add(fx, whoosh(0.6, 0.4), T_Q - 0.1, 0.5)
    V = os.path.join(ROOT, 'audio', 'vo', 'raw_%s.wav')
    tail = [('09', TEND + 0.5, 1.0), ('10', TEND + 2.8, 1.1)] if brand == 's' else [('m09', TEND + 0.5, 1.0), ('m10', TEND + 2.8, 1.12)]
    vo = [('s04', T_FX + 0.4, 1.15), ('nv09', T_Q + 1.0, 1.0)] + tail
    return mix(L, mu * 0.8, fx, [(V % n, t, sp) for n, t, sp in vo], os.path.join(OUTF, f'audio_{brand}.wav'), music_gain=0.6)

def video(brand):
    name = {'s': 'Schmacher', 'r': 'Russinov'}[brand]
    endimg = os.path.join(TT, f'end_{brand}.png')
    out = os.path.join(EXP, f'{name}_Beat_9x16_ohneStartbild.mp4')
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
    print('D23 DONE')

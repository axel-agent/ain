# „Die Bewerbung“ – die Halle bewirbt sich als Firmensitz: Mail, Anschreiben, Lebenslauf mit Marker-Kommentaren, Arbeitsproben, Stempel
# python3 d26_build.py [frames|audio|video|all|test t1,t2 out.jpg]
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FR3D = os.path.join(HERE, '..', 'out', 'd26'); TT = os.path.join(HERE, 'd26_titles')
OUTF = os.path.join(HERE, '..', 'out', 'd26_comp'); os.makedirs(OUTF, exist_ok=True)
EXP = os.path.join(ROOT, 'export', 'daily', '2026-12-14'); os.makedirs(EXP, exist_ok=True)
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
IMG = os.path.join(HERE, 'd26_img'); OR = (240, 128, 30)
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


import json
POS = json.load(open(os.path.join(TT, 'pos.json')))
MK = (226, 85, 27, 235)
def cvpage():
    if 'cv' not in _ic: _ic['cv'] = Image.open(os.path.join(TT, 'cv.png')).convert('RGB')
    return _ic['cv']
CVH = 4302; SMAX = CVH - H
def _font(n):
    if ('f', n) not in _ic: _ic[('f', n)] = ImageFont.truetype(os.path.join(HERE, 'fonts', 'Caveat.ttf'), n); _ic[('f', n)].set_variation_by_name('Bold')
    return _ic[('f', n)]
def prog(t, a, d=0.45): return min(1, max(0, (t - a) / d))
def ell_pts(cx, cy, rx, ry, p, seed=0):
    n = 60; pts = []; r = np.random.default_rng(seed); ph = r.uniform(0, 6.28)
    for i in range(int(n * 1.12 * p) + 1):
        a = ph + i / n * 2 * math.pi; w = 1 + 0.06 * math.sin(i * 0.4 + seed) + 0.05 * i / n
        pts.append((cx + rx * w * math.cos(a), cy + ry * w * math.sin(a)))
    return pts
# Anmerkungen: (Start, Art, Parameter) in Seitenkoordinaten
def _r(k): return POS[k]
ANN = []
def build_ann():
    ANN.clear()
    ANN.append((8.6, 'ell', (795, 372, 215, 262, 1)))
    ANN.append((9.0, 'note', ('Sympathisch!', 330, 625, -6)))
    x, y, w, h = _r('r_ort'); ANN.append((9.9, 'ul', (440, 900, y + 72))); ANN.append((10.3, 'note', ('Top!', 230, y + 100, -8)))
    x, y, w, h = _r('r_gr'); ANN.append((11.2, 'ell', (585, y + 52, 175, 58, 2)))
    x, y, w, h = _r('r_ge'); ANN.append((12.0, 'note', ('= 7 Hallen!', 720, y + 28, -6)))
    for i in range(5):
        x, y, w, h = _r(f'k{i}'); ANN.append((14.0 + 0.8 * i, 'tick', (905, y + h / 2)))
    x, y, w, h = _r('k0'); ANN.append((14.3, 'note', ('Wow, 7 m!', 740, y + 24, -7)))
    x, y, w, h = _r('k2'); ANN.append((15.9, 'note', ('Warme Füße!', 850, y + 18, -6)))
    x, y, w, h = _r('ap'); ANN.append((19.0, 'ell', (540, y + h / 2, 480, 262, 3))); ANN.append((19.3, 'note', ('Zeig her!', 760, y - 70, -6)))
    x, y, w, h = _r('r_eb'); ANN.append((26.3, 'ul', (440, 900, y + 128)))
    x, y, w, h = _r('r_gh'); ANN.append((27.1, 'ell', (630, y + 52, 255, 62, 4)))
    x, y, w, h = _r('sig'); ANN.append((27.9, 'note', ('Passt zu uns!', 790, y + 80, -7)))
build_ann()
def draw_ann(im, t, oy, s=1.0, ox=0.0):
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); P = lambda x, y: (ox + x * s, oy + y * s); lw = max(2, int(9 * s))
    for st, kind, a in ANN:
        if t < st: continue
        if kind == 'ell':
            p = prog(t, st, 0.45); pts = [P(*q) for q in ell_pts(a[0], a[1], a[2], a[3], p, a[4])]
            if len(pts) > 1: d.line(pts, fill=MK, width=lw, joint='curve')
        elif kind == 'ul':
            p = prog(t, st, 0.35); x0, x1, y = a; n = 20; pts = [P(x0 + (x1 - x0) * i / n * p, y + 4 * math.sin(i * 0.9)) for i in range(n + 1)]
            d.line(pts, fill=MK, width=lw, joint='curve')
        elif kind == 'tick':
            p = prog(t, st, 0.3); x, y = a; A, B, C = (x - 26, y), (x - 6, y + 24), (x + 34, y - 34)
            if p < 0.4: e = p / 0.4; d.line([P(*A), P(A[0] + (B[0] - A[0]) * e, A[1] + (B[1] - A[1]) * e)], fill=MK, width=int(lw * 1.4))
            else: e = (p - 0.4) / 0.6; d.line([P(*A), P(*B), P(B[0] + (C[0] - B[0]) * e, B[1] + (C[1] - B[1]) * e)], fill=MK, width=int(lw * 1.4), joint='curve')
    im = im.convert('RGBA'); im.alpha_composite(ov)
    for st, kind, a in ANN:
        if kind != 'note' or t < st: continue
        txt, x, y, rot = a; k = t - st; sc = s * (1 + 0.5 * (1 - oback(k / 0.3)) if k < 0.3 else s)
        fs = max(10, int(84 * sc)); f = _font(fs); bb = f.getbbox(txt); tw, th = bb[2] + 20, bb[3] + 30
        ti = Image.new('RGBA', (tw, th)); ImageDraw.Draw(ti).text((10, 5), txt, font=f, fill=MK); ti = ti.rotate(-rot, expand=True, resample=Image.BICUBIC)
        cx, cy = P(x, y); im.alpha_composite(alpha(ti, min(1, k / 0.12)), (int(cx - ti.width / 2), int(cy - ti.height / 2)))
    return im.convert('RGB')
KEYS = [(7.8, 0), (12.8, 0), (13.6, 1300), (18.0, 1300), (18.8, SMAX)]
def scroll(t):
    if t <= KEYS[0][0]: return 0
    for (a, ya), (b, yb) in zip(KEYS, KEYS[1:]):
        if t <= b: return ya + (yb - ya) * sm((t - a) / (b - a))
    return SMAX
def cvview(t, y=None):
    y = scroll(t) if y is None else y; y0 = int(round(y))
    return draw_ann(cvpage().crop((0, y0, W, y0 + H)), t, -y0)
T_ANS, T_CV, T_FS, T_BK, T_ZO, T_ST, T_OK, T_FX, T_Q = 3.2, 7.4, 19.8, 25.8, 28.8, 30.4, 31.4, 35.4, 43.2
APN = ['t0.50.jpg', 't1.50.jpg', 't2.50.jpg']
def thumb_rect(i):
    x, y, w, h = POS['ap']; cw = (w - 44) / 3; return (x + i * (cw + 22), y - SMAX, cw, h)
def fit_rect(base, im, r):
    x, y, w, h = r; w, h = max(2, int(w)), max(2, int(h)); a = w / h; iw, ih = im.size
    if iw / ih > a: cw = ih * a; c = im.crop((int((iw - cw) / 2), 0, int((iw + cw) / 2), ih))
    else: ch = iw / a; c = im.crop((0, int((ih - ch) / 2), iw, int((ih + ch) / 2)))
    base.paste(c.resize((w, h), Image.BICUBIC), (int(x), int(y)))
def lerp_r(a, b, e): return tuple(a[i] + (b[i] - a[i]) * e for i in range(4))
def tag(im):
    d = ImageDraw.Draw(im, 'RGBA'); f = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 30)
    d.rounded_rectangle([370, 1690, 710, 1746], 16, fill=(17, 23, 33, 210)); d.text((540, 1718), 'VISUALISIERUNG', font=f, fill=(255, 255, 255), anchor='mm'); return im
def fullpage():
    if 'full' not in _ic: _ic['full'] = draw_ann(cvpage(), 99, 0)
    return _ic['full']
ZS = 0.44
def zoomout(k):
    s = 1 + (ZS - 1) * sm(k); oy = -SMAX + (SMAX + (H - CVH * ZS) / 2) * sm(k); ox = (W - W * s) / 2
    b = bgt('desk').copy(); pg = fullpage()
    if s > 0.999: return pg.crop((0, SMAX, W, SMAX + H))
    y0 = max(0, int(-oy / s)); y1 = min(CVH, int((H - oy) / s) + 1)
    part = pg.crop((0, y0, W, y1)).resize((max(1, int(W * s)), max(1, int((y1 - y0) * s))), Image.BICUBIC)
    sh = Image.new('RGBA', b.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([ox + 20, oy + y0 * s + 30, ox + W * s + 20, oy + y1 * s + 30], fill=(0, 0, 0, 110))
    b = b.convert('RGBA'); b.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20))); b = b.convert('RGB')
    b.paste(part, (int(ox), int(oy + y0 * s))); return b
def frame(t):
    if t < T_ANS:
        im = bgt('mail').copy()
        if 1.95 < t < 2.6:
            k = (t - 1.95) / 0.45; d = ImageDraw.Draw(im, 'RGBA'); r_ = 40 + 300 * k; cx, cy = 540, POS['mnew'][1] + POS['mnew'][3] / 2
            d.ellipse([cx - r_, cy - r_, cx + r_, cy + r_], fill=(255, 255, 255, int(90 * (1 - k))))
        if t < 2.05:
            yo = -330 * (1 - oback((t - 0.1) / 0.35)) if t < 0.45 else 0
            if t > 1.7: yo = -330 * sm((t - 1.7) / 0.3)
            im = layer(im, xform(title('note'), 1, 0, 0, yo))
        if 0.15 < t < 0.75: im = xform(im, 1, 0.6 * math.sin(t * 70), 10 * math.sin(t * 95))
        if t > 2.45:
            k = sm((t - 2.45) / 0.75); cy = POS['mnew'][1] + POS['mnew'][3] / 2
            im = xform(im, 1 + 2.2 * k, 0, 0, 0, 540, cy)
            if t > 2.8: im = Image.blend(im, frame_ans(T_ANS + 0.001), sm((t - 2.8) / 0.4))
        return im
    if t < T_CV + 0.4:
        im = frame_ans(t)
        if t >= T_CV:
            k = (t - T_CV) / 0.4; b = im.convert('RGBA'); cvi = cvview(T_CV + 0.4); y = H * (1 - oback(k)) if k < 1 else 0
            b.paste(cvi, (0, int(max(0, y)))); im = b.convert('RGB')
        return im
    if t < T_FS: return cvview(t)
    if t < T_BK + 0.35:
        base = cvview(t).copy() if t < T_BK else cvview(t)
        i = min(2, int((t - T_FS) / 2.0)); full = (0, 0, W, H)
        if i > 0: base = img(APN[i - 1]).copy()
        k = t - (T_FS + 2.0 * i); e = oback(min(1, k / 0.45)) if k < 0.45 else 1
        if t >= T_BK: e = 1 - sm((t - T_BK) / 0.35); i = 2; base = cvview(t).copy()
        src = img(APN[i])
        if e >= 0.999 and t < T_BK:
            z = 1 + 0.05 * (k - 0.45) / 1.55; im = xform(src, z); im = tag(im.copy()); return chip(im, f'a{i}', t, T_FS + 2.0 * i + 0.35, T_FS + 2.0 * (i + 1))
        fit_rect(base, src, lerp_r(thumb_rect(i), full, max(0, min(1.05, e)))); return base
    if t < T_ZO: return cvview(t)
    if t < T_ST: return zoomout((t - T_ZO) / 1.1)
    im = zoomout(1)
    k = t - T_ST; s = 1 + 1.4 * (1 - min(1, k / 0.16)) ** 2
    im = layer(im, xform(title('stamp'), s), min(1, k / 0.08))
    if 0.16 < k < 0.5: im = xform(im, 1, 0, 14 * math.sin(k * 90) * (0.5 - k), 10 * math.cos(k * 80) * (0.5 - k))
    if 0.16 < k < 0.26: im = ImageEnhance.Brightness(im).enhance(1.25)
    if t < T_FX:
        z = 1 + 0.06 * max(0, k - 0.5) / 4.5; im = xform(im, z)
        return chip(im, 'ok', t, T_OK, T_FX)
    if t < T_Q:
        if 'fxbg' not in _ic: _ic['fxbg'] = ImageEnhance.Brightness(frame(T_FX - 0.01).filter(ImageFilter.GaussianBlur(12))).enhance(0.55)
        im = over(_ic['fxbg'], 'fx', env(t, T_FX, T_Q, 0.3, 0.25))
        return Image.blend(frame(T_FX - 0.01), im, sm((t - T_FX) / 0.3)) if t < T_FX + 0.3 else im
    pq = title('pq').convert('RGB')
    return pq if t > T_Q + 0.3 else Image.blend(frame(T_Q - 0.01), pq, (t - T_Q) / 0.3)
def frame_ans(t):
    k = t - T_ANS; y = 1500 * (1 - oback(k / 0.5)) if k < 0.5 else 0; z = 1 + 0.05 * max(0, k - 0.5) / 4.0
    return layer(bgt('desk'), xform(title('ans'), z, 0, 0, y))
def chip(im, tid, t, a, b_):
    e = env(t, a, b_, 0.01, 0.2)
    if e <= 0: return im
    k = t - a; return layer(im, xform(title(tid), 1 + 0.4 * (1 - oback(k / 0.35)) if k < 0.35 else 1, 0, 0, 0, 540, 130), e)

def frames():
    from multiprocessing import Pool
    n = int(round(TEND * FPS))
    with Pool(int(os.environ.get('NP', '3'))) as pool: pool.map(_one, range(n), chunksize=8)
def _one(i):
    p = os.path.join(OUTF, f'f{i:05d}.jpg')
    if not os.path.exists(p) or os.environ.get('FORCE'): frame(i / FPS).save(p, quality=93)

def audio(brand):
    sys.path.insert(0, os.path.join(ROOT, 'audio')); import sound
    from sound import music, add, whoosh, impact, reverb, mix, beep, T, SR, lp, hp, bp, rng, buf, shimmer, pluck
    sound.CH = [(50, [66, 69, 74, 78]), (45, [64, 69, 73, 76]), (47, [66, 71, 74, 78]), (43, [67, 71, 74, 79])]  # D · A · Hm · G – frischer Montag
    mu = music(L, t_pulse=T_ANS, t_drop=T_FS, t_break=TEND - 3.0, t_logo=TEND, bar=2.0, t_cta=TEND + 1.0)
    fx = buf(L); S2 = lambda s: np.stack([s, s], 1); M = lambda x: x if x.ndim > 1 else S2(x)
    for j, f_ in enumerate([1318.5, 1760.0]): add(fx, M(beep(f_, 0.12)), 0.12 + j * 0.13, 0.45)                   # Mail-Ping
    n = T(0.6); tt = np.arange(n) / SR; vib = np.sin(2 * np.pi * 160 * tt) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 9 * tt))) * np.exp(-tt * 1.5)
    add(fx, S2(lp(vib, 400)), 0.15, 0.35)                                                                           # Vibration
    n = T(0.05); tt = np.arange(n) / SR; add(fx, S2(bp(rng.standard_normal(n), 1500, 6000) * np.exp(-tt * 120)), 1.97, 0.5)   # Tippen
    add(fx, M(whoosh(0.8, 0.5, 300, 5000)), 2.5, 0.5); add(fx, M(whoosh(0.6, 0.3, 600, 7000)), T_ANS - 0.05, 0.5)
    add(fx, M(whoosh(0.6, 0.3, 600, 7000)), T_CV - 0.05, 0.55)
    def marker(t, d=0.38, g=0.32):
        n = T(d); tt = np.arange(n) / SR; x = bp(rng.standard_normal(n), 2500, 7000) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * tt)) * np.minimum(1, tt / 0.03) * np.minimum(1, (d - tt) / 0.05)
        add(fx, S2(x), t, g)
    for st, kind, a in ANN:
        if kind == 'note': add(fx, M(pluck(81 + (int(st * 10) % 3) * 2, 0.6)), st, 0.18)
        else: marker(st, 0.3 if kind == 'tick' else 0.42)
    for a_, b_ in zip(KEYS, KEYS[1:]):
        if b_[1] != a_[1]: add(fx, M(whoosh(b_[0] - a_[0] + 0.2, 0.4, 300, 3000)), a_[0], 0.35)
    for i in range(3): add(fx, M(whoosh(0.6, 0.25, 500, 8000)), T_FS + 2.0 * i - 0.1, 0.55)
    x = impact(0.7); add(fx, M(reverb(M(x), 1.2, wet=0.25)), T_FS, 0.35)
    add(fx, M(whoosh(0.5, 0.3)), T_BK - 0.05, 0.4); add(fx, M(whoosh(1.2, 0.8, 200, 2500)), T_ZO, 0.5)
    x = impact(1.0); add(fx, M(reverb(M(x), 1.8, wet=0.3)), T_ST + 0.15, 0.9)                                     # STEMPEL
    n = T(0.08); tt = np.arange(n) / SR; add(fx, S2(lp(rng.standard_normal(n), 900) * np.exp(-tt * 50)), T_ST + 0.15, 1.0)
    sh = shimmer(2.5); add(fx, M(sh), T_ST + 0.2, 0.8)
    add(fx, M(whoosh(0.4, 0.3, 800, 6000)), T_OK - 0.05, 0.3); add(fx, M(whoosh(0.6, 0.4)), T_FX - 0.2, 0.45); add(fx, M(whoosh(0.6, 0.4)), T_Q - 0.1, 0.45)
    V = os.path.join(ROOT, 'audio', 'vo', 'raw_%s.wav')
    tail = [('09', TEND + 0.5, 1.0), ('10', TEND + 2.8, 1.1)] if brand == 's' else [('m09', TEND + 0.5, 1.0), ('m10', TEND + 2.8, 1.12)]
    vo = [('s04', T_FX + 0.3, 1.15), ('nv09', T_Q + 1.0, 1.0)] + tail
    return mix(L, mu, fx, [(V % n, t, sp) for n, t, sp in vo], os.path.join(OUTF, f'audio_{brand}.wav'))

def video(brand):
    name = {'s': 'Schmacher', 'r': 'Russinov'}[brand]
    endimg = os.path.join(TT, f'end_{brand}.png')
    out = os.path.join(EXP, f'{name}_Bewerbung_9x16_ohneStartbild.mp4')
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
    print('D26 DONE')

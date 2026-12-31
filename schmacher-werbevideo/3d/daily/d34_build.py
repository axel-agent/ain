# „Die Postkarte“ – Retro-Postkarte „Grüße aus EBENTHAL“, Buchstaben mit echten Fotos (Stand Dez.) gefüllt; Fotos wachsen aus den Buchstaben; Karte dreht sich, wird beschrieben, Briefmarke + Poststempel
# python3 d34_build.py [frames|audio|video|all|test t1,t2 out.jpg]
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FR3D = os.path.join(HERE, '..', 'out', 'd34'); TT = os.path.join(HERE, 'd34_titles')
OUTF = os.path.join(HERE, '..', 'out', 'd34_comp'); os.makedirs(OUTF, exist_ok=True)
EXP = os.path.join(ROOT, 'export', 'daily', '2026-12-22'); os.makedirs(EXP, exist_ok=True)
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
IMG = os.path.join(HERE, 'd34_img'); OR = (240, 128, 30)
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
FBK = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
FCV = os.path.join(HERE, 'fonts', 'Caveat.ttf')
rg = np.random.default_rng(34)
def pretty(im):
    im = ImageEnhance.Color(im).enhance(1.25); im = ImageEnhance.Contrast(im).enhance(1.08); return ImageEnhance.Brightness(im).enhance(1.04)
def cropA(n, aw, ah, fx=0.5, fy=0.5):
    im = Image.open(os.path.join(IMG, n)).convert('RGB'); a = aw / ah
    if im.width / im.height > a: cw = int(im.height * a); x0 = int((im.width - cw) * fx); im = im.crop((x0, 0, x0 + cw, im.height))
    else: ch = int(im.width / a); y0 = int((im.height - ch) * fy); im = im.crop((0, y0, im.width, y0 + ch))
    return pretty(im.resize((max(1, aw), max(1, ah)), Image.LANCZOS))
CW_, CH_ = 1020, 920; CX, CY = 30, 470          # Karte auf dem Bildschirm (links oben)
WORD = 'EBENTHAL'
LP = [('20261215_142439.jpg', 0.5, 0.42), ('20261215_144400.jpg', 0.5, 0.45), ('20261215_142522.jpg', 0.55, 0.5), ('20261124_115036.jpg', 0.5, 0.5),
      ('20261215_142653.jpg', 0.45, 0.5), ('20261215_144554.jpg', 0.5, 0.35), ('ecke_ganz.jpg', 0.6, 0.5), ('20261124_154200.jpg', 0.5, 0.5)]
def desk():
    if 'desk' not in _ic:
        yy = np.linspace(0, 1, H)[:, None, None]; b = (np.array([22, 30, 44]) * (1 - yy) + np.array([10, 13, 20]) * yy) * np.ones((H, W, 3))
        n = rg.standard_normal((H // 8, W // 8)); n = np.array(Image.fromarray(((n * 10) + 128).clip(0, 255).astype('uint8')).resize((W, H), Image.BICUBIC), np.float32)[..., None] - 128
        im = Image.fromarray((b + n * 0.3).clip(0, 255).astype('uint8')).convert('RGBA'); ov = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(ov)
        for _ in range(26):
            x, y, r = rg.uniform(0, W), rg.uniform(0, 520), rg.uniform(20, 55); c = [(255, 190, 110), (255, 150, 60), (255, 230, 180)][int(rg.integers(0, 3))]
            d.ellipse([x - r, y - r, x + r, y + r], fill=c + (int(rg.uniform(40, 100)),))
        im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(10))); _ic['desk'] = im.convert('RGB')
    return _ic['desk']
def front_base():
    if 'fb' not in _ic:
        yy = np.linspace(0, 1, CH_)[:, None, None]
        g = np.array([24, 92, 132]) * (1 - yy) + np.array([246, 160, 70]) * yy; im = Image.fromarray((g * np.ones((CH_, CW_, 3))).astype('uint8'))
        d = ImageDraw.Draw(im)
        for k in range(0, CW_, 46): d.line([(k, 0), (k - 300, CH_)], fill=(255, 255, 255), width=1)
        im = Image.blend(Image.fromarray((g * np.ones((CH_, CW_, 3))).astype('uint8')), im, 0.08)
        d = ImageDraw.Draw(im); d.rectangle([0, 0, CW_ - 1, CH_ - 1], outline=(250, 246, 236), width=22)
        im = im.convert('RGBA'); t = Image.new('RGBA', (600, 200)); ImageDraw.Draw(t).text((10, 10), 'Grüße aus', font=ImageFont.truetype(FCV, 110), fill=(255, 255, 255, 255))
        t = t.rotate(6, resample=Image.BICUBIC, expand=True); im.alpha_composite(t, (40, 10))
        t = Image.new('RGBA', (700, 160)); ImageDraw.Draw(t).text((10, 10), 'bei Klagenfurt', font=ImageFont.truetype(FCV, 96), fill=(255, 255, 255, 255))
        t = t.rotate(4, resample=Image.BICUBIC, expand=True); im.alpha_composite(t, (CW_ - 620, CH_ - 190))
        _ic['fb'] = im
    return _ic['fb']
def letters():
    """je Buchstabe: (RGBA-Ebene in Kartengröße, Maske, Mittelpunkt)"""
    if 'let' in _ic: return _ic['let']
    out = []; f0 = ImageFont.truetype(FBK, 300); d0 = ImageDraw.Draw(Image.new('L', (10, 10)))
    for row, (wd, y) in enumerate([('EBEN', 190), ('THAL', 455)]):
        ws = [d0.textlength(ch, font=f0) for ch in wd]; sc = min(1.0, 900 / (sum(ws) + 10 * 3)); f = ImageFont.truetype(FBK, int(300 * sc)); ws = [w * sc for w in ws]
        x = (CW_ - (sum(ws) + 10 * 3)) / 2
        for j, ch in enumerate(wd):
            i = row * 4 + j
            m = Image.new('L', (CW_, CH_)); ImageDraw.Draw(m).text((x, y), ch, font=f, fill=255)
            bb = m.getbbox(); ph = cropA(LP[i][0], bb[2] - bb[0], bb[3] - bb[1], LP[i][1], LP[i][2])
            lay = Image.new('RGBA', (CW_, CH_))
            ext = Image.new('RGBA', (CW_, CH_), (60, 28, 12, 255))
            for k in range(16, 0, -2): lay.paste(ext, (k, k), m)
            ol = m.filter(ImageFilter.MaxFilter(9)); lay.paste(Image.new('RGBA', (CW_, CH_), (252, 248, 238, 255)), (0, 0), ol)
            fill = Image.new('RGB', (CW_, CH_)); fill.paste(ph, bb[:2]); lay.paste(fill, (0, 0), m)
            out.append((lay, m, ((bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2))); x += ws[j] + 10
    _ic['let'] = out; return out
def front(t):
    im = front_base().copy()
    for i, (lay, m, c) in enumerate(letters()):
        k = (t - (0.5 + 0.28 * i)) / 0.45
        if k <= 0: continue
        s = 1 + 0.8 * (1 - oback(min(1, k)))
        l2 = xform(lay, s, 0, 0, 0, c[0], c[1]) if s != 1 else lay
        if k < 1: l2 = alpha(l2, min(1, k * 2))
        im.alpha_composite(l2)
    return im
def back(t):
    if 'bk' not in _ic:
        im = Image.new('RGBA', (CW_, CH_), (248, 243, 230, 255)); d = ImageDraw.Draw(im)
        d.text((CW_ / 2, 46), 'P O S T K A R T E', font=ImageFont.truetype(FBK, 28), fill=(120, 110, 95, 255), anchor='mm')
        d.line([(CW_ / 2 + 20, 100), (CW_ / 2 + 20, CH_ - 60)], fill=(170, 160, 140, 255), width=3)
        fa = ImageFont.truetype(FCV, 58)
        for k, (txt) in enumerate(['An:', 'deinen Betrieb', 'Gewerbepark', 'Klagenfurt-Ebenthal']):
            y = 420 + k * 80; d.line([(CW_ / 2 + 60, y + 26), (CW_ - 50, y + 26)], fill=(185, 175, 155, 255), width=2)
            d.text((CW_ / 2 + 70, y - 8), txt, font=fa if k else ImageFont.truetype(FCV, 50), fill=(30, 50, 120, 255), anchor='ls')
        d.rectangle([CW_ - 200, 80, CW_ - 50, 260], outline=(190, 180, 160, 255), width=3)
        _ic['bk'] = im
    im = _ic['bk'].copy(); fl = ImageFont.truetype(FCV, 62)
    lines = ['Hallo aus Ebenthal!', 'Hier wird’s gemütlich:', 'Halle + Büro + Lager,', 'je ca. 150 m², großes', 'Sektionaltor und', 'Fußbodenheizung :)', 'Bezug voraussichtl.', 'Q1/Q2 2027 – ruf an!']
    for k, txt in enumerate(lines):
        w = min(1, max(0, (t - (T_BACK + 0.6 + k * 0.62)) / 0.6))
        if w <= 0: continue
        tl = Image.new('L', (CW_, CH_)); ImageDraw.Draw(tl).text((60, 170 + k * 80), txt, font=fl, fill=255)
        bb = tl.getbbox(); m = Image.new('L', (CW_, CH_)); ImageDraw.Draw(m).rectangle([0, 0, bb[0] + (bb[2] - bb[0]) * w + 3, CH_], fill=255)
        from PIL import ImageChops
        im.paste((30, 50, 120, 255), (0, 0), ImageChops.multiply(tl, m))
    # Briefmarke
    k = (t - T_STAMP) / 0.35
    if k > 0:
        if 'st' not in _ic:
            st = Image.new('RGBA', (170, 200), (255, 255, 255, 255)); ph = cropA('ecke_ganz.jpg', 140, 150, 0.6, 0.5); st.paste(ph, (15, 15))
            ImageDraw.Draw(st).text((85, 182), 'EBENTHAL', font=ImageFont.truetype(FBK, 22), fill=(240, 128, 30, 255), anchor='mm')
            m = Image.new('L', st.size, 255); dm = ImageDraw.Draw(m)
            for x in range(0, 171, 14): dm.ellipse([x - 5, -5, x + 5, 5], fill=0); dm.ellipse([x - 5, 195, x + 5, 205], fill=0)
            for y in range(0, 201, 14): dm.ellipse([-5, y - 5, 5, y + 5], fill=0); dm.ellipse([165, y - 5, 175, y + 5], fill=0)
            st.putalpha(m); _ic['st'] = st.rotate(-4, resample=Image.BICUBIC, expand=True)
        st = _ic['st']; s = 1 + 1.3 * (1 - oback(min(1, k))); s2 = st.resize((int(st.width * s), int(st.height * s)))
        im.alpha_composite(alpha(s2, min(1, k * 3)), (int(CW_ - 125 - s2.width / 2), int(170 - s2.height / 2)))
    k = (t - T_PM) / 0.2
    if k > 0:
        if 'pm' not in _ic:
            pm = Image.new('RGBA', (420, 260)); d = ImageDraw.Draw(pm); c = (40, 45, 110, 210)
            d.ellipse([20, 20, 240, 240], outline=c, width=7); d.ellipse([40, 40, 220, 220], outline=c, width=3)
            d.text((130, 105), 'EBENTHAL', font=ImageFont.truetype(FBK, 30), fill=c, anchor='mm'); d.text((130, 150), '22.12.2026', font=ImageFont.truetype(FBK, 28), fill=c, anchor='mm')
            for j in range(4):
                pts = [(240 + x, 70 + j * 36 + 10 * math.sin(x / 18)) for x in range(0, 170, 6)]; d.line(pts, fill=c, width=6)
            gr = Image.fromarray((rg.random((260, 420)) > 0.18).astype('uint8') * 255); pm.putalpha(Image.fromarray(np.minimum(np.array(pm.getchannel('A')), np.array(gr))))
            _ic['pm'] = pm.rotate(10, resample=Image.BICUBIC, expand=True)
        pm = _ic['pm']; im.alpha_composite(alpha(pm, min(1, k)), (CW_ - 400, 60))
    return im
def card_on_desk(cardimg, t, sx=1.0, shake=0.0):
    im = desk().copy().convert('RGBA'); w = max(2, int(CW_ * sx))
    c = cardimg.resize((w, CH_)) if w != CW_ else cardimg
    sh = Image.new('RGBA', (W, H)); ImageDraw.Draw(sh).rectangle([CX + (CW_ - w) / 2 + 14, CY + 26, CX + (CW_ + w) / 2 + 14, CY + CH_ + 26], fill=(0, 0, 0, 150)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)))
    im.alpha_composite(c, (int(CX + (CW_ - w) / 2 + shake), int(CY)))
    return im.convert('RGB')
# Buchstaben -> Vollbild-Foto
FACTS = [(0, 'c1', 4.6), (1, 'c2', 8.8), (3, 'c3', 13.0), (4, 'c4', 17.2), (5, 'c5', 21.4)]
FD = 4.2; GROW = 0.9
T_FLIP, T_BACK, T_STAMP, T_PM, T_FX, T_Q = 25.8, 26.4, 31.9, 32.6, 35.4, 43.2
_fp = {}
def fullph(i):
    if i not in _fp: _fp[i] = cropA(LP[i][0], W, H, LP[i][1], LP[i][2])
    return _fp[i]
def letter_burst(base, i, s, blend):
    lay, m, c = letters()[i]; ms = Image.new('L', (W, H)); ms.paste(m, (CX, CY))
    ms = xform(ms, s, 0, 0, 0, CX + c[0], CY + c[1]); out = Image.composite(fullph(i), base, ms)
    return Image.blend(out, fullph(i), blend) if blend > 0 else out
def tag(im, txt, a=1.0, y=1726):
    if a <= 0: return im
    d = ImageDraw.Draw(im, 'RGBA'); w = d.textlength(txt, font=FB) + 50
    d.rounded_rectangle([540 - w / 2, y, 540 + w / 2, y + 56], 16, fill=(17, 23, 33, int(220 * a))); d.text((540, y + 28), txt, font=FB, fill=(255, 255, 255, int(255 * a)), anchor='mm'); return im
def chip(im, tid, t, a, b_):
    e = env(t, a, b_, 0.01, 0.2)
    if e <= 0: return im
    k = t - a; return layer(im, xform(title(tid), 1 + 0.4 * (1 - oback(k / 0.35)) if k < 0.35 else 1, 0, 0, 0, 540, 130), e)
def body(t):
    if t < T_FLIP:
        base = card_on_desk(front(t), t)
        for i, cid, a in FACTS:
            if a <= t < a + FD:
                k = t - a
                if k < GROW: p = (k / GROW) ** 2
                elif k > FD - GROW: p = ((FD - k) / GROW) ** 2
                else: p = 1.0
                s = math.exp(math.log(60) * p); bl = max(0, (p - 0.75) / 0.25)
                return letter_burst(base, i, s, min(1, bl)), cid, a, p
        return base, None, 0, 0
    if t < T_BACK:
        k = (t - T_FLIP) / (T_BACK - T_FLIP); c = math.cos(k * math.pi)
        return card_on_desk(front(t) if c > 0 else back(t), t, abs(c)), None, 0, 0
    sh = 0.0
    for tt in (T_STAMP + 0.3, T_PM + 0.15):
        if 0 <= t - tt < 0.3: sh = 12 * math.sin((t - tt) * 60) * (1 - (t - tt) / 0.3)
    im = card_on_desk(back(t), t, 1.0, sh)
    if t > T_PM + 0.5: im = xform(im, 1 + 0.05 * sm((t - T_PM - 0.5) / 2.3), 0, 0, 0, 540, 950)
    return im, None, 0, 0
def frame(t):
    if t < T_FX:
        im, cid, a, p = body(t)
        if t < 0.4: im = Image.blend(Image.new('RGB', (W, H)), im, t / 0.4)
        im = chip(im, 'c0', t, 0.7, 4.5)
        if cid: im = chip(im, cid, t, a + 0.6, a + FD - 0.5); im = tag(im, 'ECHTES FOTO · STAND DEZEMBER', min(1, p * 1.2))
        elif t < T_FLIP: im = tag(im, 'BUCHSTABEN MIT ECHTEN FOTOS · STAND DEZEMBER', env(t, 3.0, T_FLIP, 0.3, 0.3))
        im = chip(im, 'c6', t, T_PM + 0.1, T_FX)
        return im
    if t < T_Q:
        if 'fxbg' not in _ic: _ic['fxbg'] = ImageEnhance.Brightness(body(T_FX - 0.01)[0].filter(ImageFilter.GaussianBlur(12))).enhance(0.55)
        im = over(_ic['fxbg'], 'fx', env(t, T_FX, T_Q, 0.3, 0.25))
        return Image.blend(frame(T_FX - 0.01), im, sm((t - T_FX) / 0.3)) if t < T_FX + 0.3 else im
    pq = title('pq').convert('RGB')
    return pq if t > T_Q + 0.3 else Image.blend(frame(T_Q - 0.01), pq, (t - T_Q) / 0.3)
letters(); front_base(); desk()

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
    sound.CH = [(41, [65, 69, 72, 77]), (36, [64, 67, 72, 76]), (38, [62, 65, 69, 74]), (34, [62, 65, 70, 74])]  # F · C · Dm · B – Grüße
    mu = music(L, t_pulse=FACTS[0][2], t_drop=T_STAMP, t_break=TEND - 3.0, t_logo=TEND, bar=2.0, t_cta=TEND + 1.0)
    fx = buf(L); S2 = lambda s: np.stack([s, s], 1); M = lambda x: x if x.ndim > 1 else S2(x)
    def scribble(d=0.6):
        n = T(d); tt = np.arange(n) / SR; s = bpf(rng.standard_normal(n), 2500, 7000) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 6 * tt)) ** 2); return s * np.minimum(1, tt / 0.05) * np.minimum(1, (d - tt) / 0.1)
    for i in range(len(WORD)): add(fx, M(pluck(72 + [0, 2, 4, 5, 7, 9, 11, 12][i], 0.5)), 0.5 + 0.28 * i + 0.1, 0.3)
    for i, cid, a in FACTS:
        add(fx, M(whoosh(1.0, 0.8, 200, 7000)), a - 0.1, 0.55); add(fx, M(shimmer(1.0)), a + 0.6, 0.2)
        add(fx, M(whoosh(0.9, 0.2, 300, 5000)), a + FD - GROW, 0.35)
    add(fx, M(whoosh(0.7, 0.35, 500, 6000)), T_FLIP, 0.5)
    for k in range(8): add(fx, S2(scribble()), T_BACK + 0.6 + k * 0.62, 0.2)
    x = impact(0.9); add(fx, M(reverb(M(x), 1.4, wet=0.25)), T_STAMP + 0.3, 0.75); x = impact(1.0); add(fx, M(reverb(M(x), 1.6, wet=0.3)), T_PM + 0.15, 0.85)
    add(fx, M(shimmer(2.0)), T_PM + 0.2, 0.45)
    add(fx, M(whoosh(0.6, 0.4)), T_FX - 0.2, 0.45); add(fx, M(whoosh(0.6, 0.4)), T_Q - 0.1, 0.45)
    V = os.path.join(ROOT, 'audio', 'vo', 'raw_%s.wav')
    tail = [('09', TEND + 0.5, 1.0), ('10', TEND + 2.8, 1.1)] if brand == 's' else [('m09', TEND + 0.5, 1.0), ('m10', TEND + 2.8, 1.12)]
    vo = [('s04', T_FX + 0.3, 1.15), ('nv09', T_Q + 1.4, 1.0)] + tail
    return mix(L, mu, fx, [(V % n, t, sp) for n, t, sp in vo], os.path.join(OUTF, f'audio_{brand}.wav'))

def video(brand):
    name = {'s': 'Schmacher', 'r': 'Russinov'}[brand]
    endimg = os.path.join(TT, f'end_{brand}.png')
    out = os.path.join(EXP, f'{name}_Postkarte_9x16_ohneStartbild.mp4')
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
    print('D34 DONE')

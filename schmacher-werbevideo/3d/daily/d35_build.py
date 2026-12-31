# „Der Abreißkalender“ – Wandkalender: Seite für Seite abgerissen, jede mit echtem Foto (Stand Dez.) + Fakt; Finale: Seitenwirbel bis 2027 „Bezug voraussichtl. Q1/Q2 2027“
# python3 d35_build.py [frames|audio|video|all|test t1,t2 out.jpg]
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FR3D = os.path.join(HERE, '..', 'out', 'd35'); TT = os.path.join(HERE, 'd35_titles')
OUTF = os.path.join(HERE, '..', 'out', 'd35_comp'); os.makedirs(OUTF, exist_ok=True)
EXP = os.path.join(ROOT, 'export', 'daily', '2026-12-23'); os.makedirs(EXP, exist_ok=True)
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
IMG = os.path.join(HERE, 'd35_img'); OR = (240, 128, 30)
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
def F(n): return ImageFont.truetype(FBK, n)
rg = np.random.default_rng(35)
def pretty(im):
    im = ImageEnhance.Color(im).enhance(1.25); im = ImageEnhance.Contrast(im).enhance(1.08); return ImageEnhance.Brightness(im).enhance(1.04)
def cropA(n, aw, ah, fx=0.5, fy=0.5):
    im = Image.open(os.path.join(IMG, n)).convert('RGB'); a = aw / ah
    if im.width / im.height > a: cw = int(im.height * a); x0 = int((im.width - cw) * fx); im = im.crop((x0, 0, x0 + cw, im.height))
    else: ch = int(im.width / a); y0 = int((im.height - ch) * fy); im = im.crop((0, y0, im.width, y0 + ch))
    return pretty(im.resize((aw, ah), Image.LANCZOS))
PWD, PHT = 960, 1300; PX, PY = 60, 330
PAPER = (250, 248, 242); DK = (17, 23, 33); OR_ = (240, 128, 30)
def blankpage():
    im = Image.new('RGBA', (PWD, PHT), PAPER + (255,)); d = ImageDraw.Draw(im)
    for k in range(12): x = 60 + k * 76; d.ellipse([x - 9, 14, x + 9, 32], fill=(60, 60, 66, 255))
    return im, d
def photo_page(day, img, fx, fy, l1, l2):
    im, d = blankpage(); d.rectangle([0, 46, PWD, 166], fill=OR_ + (255,))
    d.text((40, 106), 'DEZEMBER 2026', font=F(56), fill=(255, 255, 255, 255), anchor='lm'); d.text((PWD - 40, 106), str(day), font=F(96), fill=(255, 255, 255, 255), anchor='rm')
    im.paste(cropA(img, 900, 760, fx, fy), (30, 190))
    d.text((PWD / 2, 1040), l1, font=F(92), fill=DK + (255,), anchor='mm'); d.text((PWD / 2, 1150), l2, font=F(78), fill=OR_ + (255,), anchor='mm')
    d.text((PWD / 2, 1250), 'ECHTES FOTO · STAND DEZEMBER · KLAGENFURT-EBENTHAL', font=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 24), fill=(130, 130, 140, 255), anchor='mm')
    return im
def day_page():
    im, d = blankpage(); d.rectangle([0, 46, PWD, 166], fill=DK + (255,))
    d.text((PWD / 2, 106), 'MITTWOCH', font=F(60), fill=(255, 255, 255, 255), anchor='mm')
    d.text((PWD / 2, 640), '23', font=F(560), fill=OR_ + (255,), anchor='mm')
    d.text((PWD / 2, 1010), 'DEZEMBER 2026', font=F(88), fill=DK + (255,), anchor='mm')
    d.text((PWD / 2, 1150), 'Gewerbepark Klagenfurt-Ebenthal', font=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 44), fill=(110, 110, 120, 255), anchor='mm')
    return im
def flurry_page(txt, sub):
    im, d = blankpage(); d.rectangle([0, 46, PWD, 166], fill=(OR_ if '2027' in sub else DK) + (255,))
    d.text((PWD / 2, 106), sub, font=F(60), fill=(255, 255, 255, 255), anchor='mm'); d.text((PWD / 2, 700), txt, font=F(300 if len(txt) <= 3 else 170), fill=DK + (255,), anchor='mm')
    return im
def final_page():
    im, d = blankpage(); d.rectangle([0, 46, PWD, 166], fill=OR_ + (255,)); d.text((PWD / 2, 106), '2027', font=F(96), fill=(255, 255, 255, 255), anchor='mm')
    im.paste(cropA('ecke_ganz.jpg', 900, 760, 0.6, 0.5), (30, 190))
    d.text((PWD / 2, 1040), 'BEZUG VORAUSSICHTL.', font=F(76), fill=DK + (255,), anchor='mm'); d.text((PWD / 2, 1150), 'Q1/Q2 2027', font=F(110), fill=OR_ + (255,), anchor='mm')
    d.text((PWD / 2, 1250), 'ECHTES FOTO · STAND DEZEMBER · KLAGENFURT-EBENTHAL', font=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 24), fill=(130, 130, 140, 255), anchor='mm')
    return im
PAGES = [day_page(),
         photo_page(24, '20261215_142439.jpg', 0.5, 0.42, 'HALLE + BÜRO', '+ LAGER'),
         photo_page(25, '20261215_144400.jpg', 0.5, 0.45, 'JE CA. 150 M²', '7 EINHEITEN'),
         photo_page(26, '20261124_115036.jpg', 0.5, 0.5, 'GROSSES', 'SEKTIONALTOR'),
         photo_page(27, '20261215_142653.jpg', 0.45, 0.5, 'FUSSBODEN-', 'HEIZUNG'),
         photo_page(28, '20261215_144554.jpg', 0.5, 0.3, 'OBEN: BÜRO', 'MIT WC')]
FL_ = [('29', 'DEZEMBER'), ('30', 'DEZEMBER'), ('31', 'DEZEMBER'), ('JÄNNER', '2027'), ('FEBRUAR', '2027'), ('MÄRZ', '2027'), ('APRIL', '2027'), ('MAI', '2027')]
PAGES += [flurry_page(a, b) for a, b in FL_] + [final_page()]
TR = [4.6, 9.6, 14.6, 19.6, 24.6]            # Abreißzeitpunkte der Seiten 0..4
T_FL = 29.6; FLD = 0.24
TR += [T_FL + j * FLD for j in range(len(FL_) + 1)]   # Seite 5 + Wirbelseiten
T_FIN = TR[-1]; T_FX, T_Q = 35.4, 43.2
TEAR = 0.75
def wall():
    if 'wall' not in _ic:
        yy = np.linspace(0, 1, H)[:, None, None]; b = (np.array([40, 44, 54]) * (1 - yy) + np.array([20, 22, 30]) * yy) * np.ones((H, W, 3))
        n = rg.standard_normal((H // 6, W // 6)); n = np.array(Image.fromarray(((n * 10) + 128).clip(0, 255).astype('uint8')).resize((W, H), Image.BICUBIC), np.float32)[..., None] - 128
        im = Image.fromarray((b + n * 0.35).clip(0, 255).astype('uint8')).convert('RGBA'); ov = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(ov)
        for _ in range(22):
            x, y, r = rg.uniform(0, W), rg.uniform(0, 260), rg.uniform(18, 50); c = [(255, 190, 110), (255, 150, 60), (255, 230, 180)][int(rg.integers(0, 3))]
            d.ellipse([x - r, y - r, x + r, y + r], fill=c + (int(rg.uniform(40, 100)),))
        im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(10)))
        sh = Image.new('RGBA', (W, H)); ImageDraw.Draw(sh).rectangle([PX + 18, PY + 30, PX + PWD + 18, PY + PHT + 34], fill=(0, 0, 0, 160)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24)))
        d = ImageDraw.Draw(im); d.rectangle([PX - 10, PY - 36, PX + PWD + 10, PY + 30], fill=(30, 32, 38, 255))   # Rückpappe oben
        _ic['wall'] = im
    return _ic['wall']
def rings(im):
    d = ImageDraw.Draw(im)
    for k in range(12):
        x = PX + 60 + k * 76; d.arc([x - 13, PY - 30, x + 13, PY + 32], 180, 360, fill=(190, 192, 200, 255), width=6); d.arc([x - 13, PY - 30, x + 13, PY + 32], 200, 260, fill=(240, 240, 245, 255), width=2)
def stub(im, n):
    """abgerissene Papierreste unter der Bindung"""
    if n <= 0: return
    if 'stub' not in _ic:
        s = Image.new('RGBA', (PWD, 70)); d = ImageDraw.Draw(s); pts = [(0, 0), (PWD, 0)]
        xs = np.linspace(PWD, 0, 60); ys = 40 + rg.uniform(-10, 14, 60); pts += list(zip(xs, ys))
        d.polygon(pts, fill=PAPER + (255,)); _ic['stub'] = s
    im.alpha_composite(_ic['stub'], (PX, PY))
def page_index(t):
    i = 0
    for k, tt in enumerate(TR):
        if t >= tt + TEAR * (0.35 if k >= 5 else 1.0): i = k + 1
    return min(i, len(PAGES) - 1)
def body(t):
    im = wall().copy()
    cur = sum(1 for tt in TR if t >= tt)       # wie viele Abrisse begonnen haben
    base = min(cur, len(PAGES) - 1)
    im.alpha_composite(PAGES[base], (PX, PY)); stub(im, cur)
    # Seiten, die gerade abgerissen werden (bis zu 3 gleichzeitig im Wirbel)
    for k in range(max(0, cur - 4), cur):
        dur = TEAR if k < 5 else 0.55; p = (t - TR[k]) / dur
        if p >= 1 or p < 0: continue
        pg = PAGES[k]; lift = min(1, p / 0.15)
        ang = (-4 * lift - 55 * max(0, p - 0.12) ** 1.4) * (1 if k % 2 else -1)
        dx = (420 * p ** 1.5) * (1 if k % 2 else -1) * (-1); dy = 40 * lift + 1700 * max(0, p - 0.1) ** 2
        r = pg.rotate(ang, resample=Image.BICUBIC, expand=True, center=None)
        if p > 0.7: r = alpha(r, 1 - (p - 0.7) / 0.3)
        im.alpha_composite(r, (int(PX + PWD / 2 - r.width / 2 + dx), int(PY + PHT / 2 - r.height / 2 + dy)))
    rings(im)
    out = im.convert('RGB')
    if t > T_FIN + 0.3: out = xform(out, 1 + 0.06 * sm((t - T_FIN - 0.3) / 3), 0, 0, 0, 540, 1000)
    return out
def tag(im, txt, a=1.0, y=1726):
    if a <= 0: return im
    d = ImageDraw.Draw(im, 'RGBA'); w = d.textlength(txt, font=FB) + 50
    d.rounded_rectangle([540 - w / 2, y, 540 + w / 2, y + 56], 16, fill=(17, 23, 33, int(220 * a))); d.text((540, y + 28), txt, font=FB, fill=(255, 255, 255, int(255 * a)), anchor='mm'); return im
def chip(im, tid, t, a, b_):
    e = env(t, a, b_, 0.01, 0.2)
    if e <= 0: return im
    k = t - a; return layer(im, xform(title(tid), 1 + 0.4 * (1 - oback(k / 0.35)) if k < 0.35 else 1, 0, 0, 0, 540, 130), e)
def frame(t):
    if t < T_FX:
        im = body(t)
        if t < 0.4: im = Image.blend(Image.new('RGB', (W, H)), im, t / 0.4)
        im = chip(im, 'c0', t, 0.7, TR[0] + 0.2); im = chip(im, 'c1', t, T_FIN + 0.5, T_FX)
        if t > TR[0] + 0.4: im = tag(im, 'ECHTE FOTOS · STAND DEZEMBER', env(t, TR[0] + 0.4, T_FX, 0.3, 0.1), 1720)
        return im
    if t < T_Q:
        if 'fxbg' not in _ic: _ic['fxbg'] = ImageEnhance.Brightness(body(T_FX - 0.01).filter(ImageFilter.GaussianBlur(12))).enhance(0.55)
        im = over(_ic['fxbg'], 'fx', env(t, T_FX, T_Q, 0.3, 0.25))
        return Image.blend(frame(T_FX - 0.01), im, sm((t - T_FX) / 0.3)) if t < T_FX + 0.3 else im
    pq = title('pq').convert('RGB')
    return pq if t > T_Q + 0.3 else Image.blend(frame(T_Q - 0.01), pq, (t - T_Q) / 0.3)
wall()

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
    sound.CH = [(38, [62, 66, 69, 74]), (43, [62, 67, 71, 74]), (45, [64, 69, 73, 76]), (38, [62, 66, 69, 74])]  # D · G · A · D – Vorfreude
    mu = music(L, t_pulse=TR[0], t_drop=T_FIN, t_break=TEND - 3.0, t_logo=TEND, bar=2.0, t_cta=TEND + 1.0)
    fx = buf(L); S2 = lambda s: np.stack([s, s], 1); M = lambda x: x if x.ndim > 1 else S2(x)
    def rip(d=0.35, g=1.0):
        n = T(d); tt = np.arange(n) / SR; cr = (rng.random(n) < 0.08).astype(float) * rng.standard_normal(n)
        s = bpf(rng.standard_normal(n) * 0.6 + cr * 2.5, 700, 6000) * np.exp(-tt / (d * 0.45)) * np.minimum(1, tt / 0.01); return s * g
    for k, tt in enumerate(TR):
        if k < 5: add(fx, S2(rip()), tt + 0.08, 0.9); add(fx, M(whoosh(0.6, 0.35, 400, 5000)), tt + 0.15, 0.35); add(fx, M(pluck(76 + 2 * k, 0.5)), tt + 0.4, 0.22)
        else: add(fx, S2(rip(0.18)), tt + 0.03, 0.6)
    add(fx, M(whoosh(2.2, 1.2, 200, 8000)), T_FL - 0.2, 0.5)
    x = impact(1.0); add(fx, M(reverb(M(x), 1.8, wet=0.3)), T_FIN + 0.35, 0.7); add(fx, M(shimmer(2.5)), T_FIN + 0.4, 0.5)
    add(fx, M(whoosh(0.6, 0.4)), T_FX - 0.2, 0.45); add(fx, M(whoosh(0.6, 0.4)), T_Q - 0.1, 0.45)
    V = os.path.join(ROOT, 'audio', 'vo', 'raw_%s.wav')
    tail = [('09', TEND + 0.5, 1.0), ('10', TEND + 2.8, 1.1)] if brand == 's' else [('m09', TEND + 0.5, 1.0), ('m10', TEND + 2.8, 1.12)]
    vo = [('s04', T_FX + 0.3, 1.15), ('nv09', T_Q + 1.4, 1.0)] + tail
    return mix(L, mu, fx, [(V % n, t, sp) for n, t, sp in vo], os.path.join(OUTF, f'audio_{brand}.wav'))

def video(brand):
    name = {'s': 'Schmacher', 'r': 'Russinov'}[brand]
    endimg = os.path.join(TT, f'end_{brand}.png')
    out = os.path.join(EXP, f'{name}_Kalender_9x16_ohneStartbild.mp4')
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
    print('D35 DONE')

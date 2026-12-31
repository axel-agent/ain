# „Der Betrieb, der zu eng wurde“ – Stummfilm-Parodie (Schwarz-Weiß, Zwischentitel, Ragtime), dann Umschlag in Farbe + Ton
# python3 d22_build.py [frames|audio|video|all|test t1,t2 out.jpg]
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FR3D = os.path.join(HERE, '..', 'out', 'd22'); TT = os.path.join(HERE, 'd22_titles')
OUTF = os.path.join(HERE, '..', 'out', 'd22_comp'); os.makedirs(OUTF, exist_ok=True)
EXP = os.path.join(ROOT, 'export', 'daily', '2026-12-10'); os.makedirs(EXP, exist_ok=True)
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
IMG = os.path.join(HERE, 'd22_img')
_ic = {}
def img(n):
    if n not in _ic:
        im = Image.open(os.path.join(IMG, n)).convert('RGB')
        if im.size != (W, H):
            cw = int(im.height * 9 / 16); x0 = int((im.width - cw) * (0.42 if n == 'nah.jpg' else 0.5)); im = im.crop((x0, 0, x0 + cw, im.height)).resize((W, H), Image.LANCZOS)
        _ic[n] = im
    return _ic[n]
def tbg(tid):
    if ('bg', tid) not in _ic:
        b = Image.new('RGBA', (W, H), (12, 11, 10, 255)); b.alpha_composite(title(tid)); _ic[('bg', tid)] = b.convert('RGB')
    return _ic[('bg', tid)]
_yy, _xx = np.mgrid[0:H, 0:W]
VIG = None; GRAIN = None
def film(im, t, amt=1.0, weave=True):
    global VIG, GRAIN
    if VIG is None:
        d = np.sqrt(((_xx - W / 2) / (W * 0.62)) ** 2 + ((_yy - H / 2) / (H * 0.62)) ** 2); VIG = np.clip(1.15 - 0.75 * d ** 2.2, 0.05, 1)
        GRAIN = [np.random.default_rng(k).normal(0, 13, (H // 2, W // 2)).repeat(2, 0).repeat(2, 1) for k in range(6)]
    fi = int(round(t * FPS)); r = np.random.default_rng(fi + 7)
    g = np.asarray(im.convert('L'), dtype=np.float32)
    g = np.clip((g - 128) * 1.2 + 128 - 18 * (g > 200), 0, 255) * (0.86 if amt == 1.0 else 1.0)
    g = g * (1 + amt * r.uniform(-0.07, 0.07)) + amt * GRAIN[fi % 6]
    g = g * VIG
    o = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8))
    if weave and amt > 0: o = o.transform(o.size, Image.AFFINE, (1, 0, r.uniform(-3, 3) * amt, 0, 1, r.uniform(-4, 4) * amt), Image.BILINEAR)
    d = ImageDraw.Draw(o)
    for j in range(2):  # Kratzer (halten ein paar Bilder)
        rr = np.random.default_rng(fi // 5 * 10 + j)
        if rr.random() < 0.6 * amt: x = rr.uniform(80, 1000); d.line([(x, 0), (x + rr.uniform(-20, 20), H)], fill=int(rr.uniform(170, 235)), width=2)
    for j in range(int(r.integers(0, 5) * amt)):  # Staub
        x, y, s_ = r.uniform(0, W), r.uniform(0, H), r.uniform(2, 9); d.ellipse([x, y, x + s_, y + s_ * r.uniform(0.5, 1.5)], fill=int(r.choice([10, 240])))
    if r.random() < 0.15 * amt:
        x, y = r.uniform(0, W), r.uniform(0, H); d.arc([x, y, x + 60, y + 30], 0, 200, fill=20, width=2)
    o = o.convert('RGB')
    a = np.asarray(o, dtype=np.float32) * np.array([1.0, 0.965, 0.89]); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def iris(im, k, dur=0.45, out=False):
    e = sm(k / dur); e = 1 - e if out else e
    if e >= 1: return im
    rad = 40 + e * 1200; m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse([W / 2 - rad, H / 2 - rad, W / 2 + rad, H / 2 + rad], fill=255)
    return Image.composite(im, Image.new('RGB', (W, H), (8, 8, 8)), m.filter(ImageFilter.GaussianBlur(12)))

def leader(t):
    n = 3 - int(t / 0.5); k = (t % 0.5) / 0.5
    im = Image.new('RGB', (W, H), (150, 150, 150)); d = ImageDraw.Draw(im)
    d.pieslice([540 - 900, 960 - 900, 540 + 900, 960 + 900], -90, -90 + 360 * k, fill=(105, 105, 105))
    d.line([(0, 960), (W, 960)], fill=(30, 30, 30), width=6); d.line([(540, 0), (540, H)], fill=(30, 30, 30), width=6)
    for rad, wd in ((380, 14), (330, 8)): d.ellipse([540 - rad, 960 - rad, 540 + rad, 960 + rad], outline=(240, 240, 240), width=wd)
    f = ImageFont.truetype(os.path.join(HERE, 'fonts', 'PlayfairDisplay.ttf'), 520); f.set_variation_by_name('Black')
    d.text((540, 940), str(max(1, n)), font=f, fill=(20, 20, 20), anchor='mm')
    return film(im, t)

SC = [  # (start, end, art, quelle)
    (1.5, 4.6, 'it', 'i0'), (4.6, 7.0, 'it', 'i1'), (7.0, 9.8, 'gar', None), (9.8, 12.2, 'it', 'i2'), (12.2, 15.2, 'ph', 't0.50.jpg'),
    (15.2, 17.4, 'it', 'i3'), (17.4, 20.0, 'ph', 't1.50.jpg'), (20.0, 21.8, 'it', 'i4'), (21.8, 24.0, 'ph', 'nah.jpg'), (24.0, 25.8, 'it', 'i5'),
    (25.8, 28.0, 'ph', 't2.50.jpg'), (28.0, 29.8, 'it', 'i6'), (29.8, 32.0, 'ph', 't3.50.jpg'), (32.0, 33.6, 'it', 'i7')]
T_B, T_C, T_F, T_Q = 33.6, 34.6, 38.4, 43.4
def scene(t, a, b, kind, src):
    k = t - a
    if kind == 'it':
        im = film(tbg(src), t, 0.8)
        return im
    if kind == 'gar':
        base = title('gar').convert('RGBA'); bb = Image.new('RGBA', (W, H), (216, 210, 198, 255)); bb.alpha_composite(base)
        if k > 1.0:  # fallende Kiste prallt aufs Dach
            kk = k - 1.0; y = -200 + 1900 * kk * kk if kk < 0.5 else 275 - 300 * max(0, (kk - 0.5) * (1 - (kk - 0.5) * 2.2)) * 3
            x = 540 + 260 * max(0, kk - 0.5); rot = -40 * max(0, kk - 0.5)
            bb.alpha_composite(emoji('📦', 170).rotate(rot, expand=True, resample=Image.BICUBIC), (int(x - 90), int(y - 90)))
        sh = 2.2 * math.sin(k * 40) * max(0, 1 - abs(k - 1.6) * 2.5) if k > 1.4 else 0.6 * math.sin(k * 9)
        return film(xform(bb.convert('RGB'), 1.0, sh, 0, 0), t)
    src_im = img(src)
    if src == 't1.50.jpg': im = xform(src_im, 1.12, 0, 0, 160 * (1 - sm(k / (b - a))) - 60)   # Schwenk nach oben
    else: im = xform(src_im, 1.0 + 0.06 * k / (b - a))
    im = film(im, t)
    im = layer(im, title('tge' if src == 'nah.jpg' else 'tgv'), 0.9)
    return iris(im, k) if src in ('t0.50.jpg', 't2.50.jpg') else im

def colorize(t):
    col = xform(img('ecke.jpg'), 1.06 - 0.04 * sm((t - T_C) / 3))
    k = t - T_C
    if k < 0.9:
        bw = film(col, t, 1.0, weave=False); rad = sm(k / 0.9) ** 1.3 * 1250
        m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse([540 - rad, 900 - rad, 540 + rad, 900 + rad], fill=255)
        im = Image.composite(col, bw, m.filter(ImageFilter.GaussianBlur(30)))
        if rad > 10:  # leuchtender Rand
            ring = Image.new('L', (W, H), 0); ImageDraw.Draw(ring).ellipse([540 - rad, 900 - rad, 540 + rad, 900 + rad], outline=255, width=40)
            im = Image.composite(Image.new('RGB', (W, H), (255, 214, 150)), im, ring.filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.8)))
        return im
    return col

def frame(t):
    if t < 1.5: return leader(t)
    for i, (a, b, kind, src) in enumerate(SC):
        if a <= t < b:
            im = scene(t, a, b, kind, src)
            if t - a < 0.06 and i > 0: im = ImageEnhance.Brightness(im).enhance(1.6)  # Klebestelle
            return im
    if t < T_C:   # Doch dann … Film flackert, rutscht durch
        k = t - T_B
        im = film(xform(img('ecke.jpg'), 1.06), t, 1.8)
        if k > 0.45: im = xform(im, 1, 0, 0, ((k - 0.45) * 5200) % H - (H if ((k - 0.45) * 5200) % H > H / 2 else 0))
        if k > 0.8: im = ImageEnhance.Brightness(im).enhance(1 + 6 * (k - 0.8) / 0.2)
        return im
    if t < T_F:
        im = colorize(t)
        return over(im, 'col', env(t, T_C + 0.7, T_F, 0.3, 0.25))
    if t < T_Q:
        bg = ImageEnhance.Brightness(xform(img('ecke.jpg'), 1.02).filter(ImageFilter.GaussianBlur(14))).enhance(0.55)
        im = over(bg, 'fx', env(t, T_F, T_Q, 0.3, 0.25))
        return im if t > T_F + 0.3 else Image.blend(colorize(T_F - 0.01), im, (t - T_F) / 0.3)
    return title('pq').convert('RGB') if t > T_Q + 0.3 else Image.blend(frame(T_Q - 0.01), title('pq').convert('RGB'), (t - T_Q) / 0.3)

def frames():
    from multiprocessing import Pool
    n = int(round(TEND * FPS))
    with Pool(int(os.environ.get('NP', '3'))) as pool: pool.map(_one, range(n), chunksize=8)
def _one(i):
    p = os.path.join(OUTF, f'f{i:05d}.jpg')
    if not os.path.exists(p) or os.environ.get('FORCE'): frame(i / FPS).save(p, quality=93)

_pc = {}
def piano(m, dur=0.9):
    from sound import hz, SR, T
    k_ = (m, dur)
    if k_ not in _pc:
        n = T(dur); tt = np.arange(n) / SR; f = hz(m); x = np.zeros(n)
        for h in range(1, 7):
            for det in (1.0, 1.0035):
                x += np.sin(2 * np.pi * f * h * det * tt * (1 + 0.0004 * h * h)) / h ** 1.3 * np.exp(-tt * (2.2 + h * 0.9)) * (1 if det == 1 else 0.55)
        x *= np.minimum(1, tt / 0.003); x *= np.minimum(1, (dur - tt) / 0.03)
        _pc[k_] = x / np.max(np.abs(x))
    return _pc[k_]
def ragtime(L_, t0, t1):
    from sound import buf, add
    out = buf(L_); bt = 0.3; r = np.random.default_rng(4)
    prog = [((36, 43), [60, 64, 67]), ((36, 43), [60, 64, 67]), ((41, 48), [60, 65, 69]), ((42, 45), [60, 63, 66, 69]),
            ((43, 36), [60, 64, 67]), ((45, 40), [61, 64, 67]), ((38, 45), [60, 62, 66]), ((43, 38), [59, 62, 65, 67])]
    bar = 0; t = t0; mel = 76
    while t < t1 - 0.01:
        (b1, b2), ch = prog[bar % 8]
        for j, (tb, ns, g) in enumerate([(0, [b1, b1 - 12], 0.55), (1, ch, 0.28), (2, [b2, b2 - 12], 0.5), (3, ch, 0.28)]):
            if t + tb * bt < t1:
                for n_ in ns: add(out, np.stack([piano(n_, 0.7)] * 2, 1), t + tb * bt, g, -0.2)
        tones = sorted({c + 12 for c in ch} | {c + 24 for c in ch})
        for e, on in enumerate([1, 0, 1, 1, 0, 1, 1, 0] if bar % 2 == 0 else [1, 1, 0, 1, 1, 0, 1, 1]):
            if on and t + e * bt / 2 < t1:
                mel = min(tones, key=lambda v: abs(v - (mel + r.choice([-4, -2, 2, 3, 5])))) if r.random() < 0.8 else mel
                mel = int(np.clip(mel, 70, 86)); add(out, np.stack([piano(mel, 0.5)] * 2, 1), t + e * bt / 2, 0.34, 0.2)
        t += 4 * bt; bar += 1
    return out

def audio(brand):
    sys.path.insert(0, os.path.join(ROOT, 'audio')); import sound
    from sound import music, add, whoosh, impact, reverb, mix, beep, T, SR, lp, hp, bp, rng, buf, shimmer
    sound.CH = [(48, [64, 67, 72, 76]), (45, [64, 69, 72, 76]), (41, [65, 69, 72, 77]), (43, [62, 67, 71, 74])]  # C · Am · F · G – hell, Farbe
    mu = music(L, t_pulse=T_C - 0.2, t_drop=T_C, t_break=TEND - 3.0, t_logo=TEND, bar=2.0, t_cta=TEND + 1.0)
    fade = np.clip((np.arange(len(mu)) / SR - (T_C - 0.15)) / 0.15, 0, 1); mu = mu * fade[:, None]
    fx = buf(L); S2 = lambda s: np.stack([s, s], 1)
    for j in range(3): add(fx, S2(beep(1000, 0.06)), j * 0.5 + 0.02, 0.5)                                     # Vorspann-Pieps
    pr = ragtime(L, 1.5, 32.0); add(fx, pr, 0, 0.55)
    for nn in (66, 69, 72, 75):                                                                                    # Drama-Tremolo
        for j in range(12): add(fx, S2(piano(nn, 0.25)), 32.0 + j * 0.11, 0.22 * (1 - j / 14))
    n = T(T_C); tt = np.arange(n) / SR                                                                            # Projektor
    clk = np.zeros(n); clk[(np.arange(0, T_C, 1 / 24) * SR).astype(int)] = 1.0
    clk = bp(np.convolve(clk, np.exp(-np.arange(200) / 30)), 900, 5000)[:n] * (0.7 + 0.3 * rng.random(n)) * 0.5
    hum = lp(rng.standard_normal(n), 140) * 0.3; pj = (clk + hum) * np.minimum(1, (T_C - tt) / 0.2)
    add(fx, S2(pj), 0, 0.6)
    for a, b, kind, src in SC[1:]: add(fx, S2(hp(rng.standard_normal(T(0.03)), 2000) * 0.4), a, 0.5)              # Klebestellen
    sl = bp(rng.standard_normal(T(0.6)), 300, 3000) * np.linspace(0.3, 1, T(0.6)); add(fx, S2(sl), T_B + 0.45, 0.35)  # Film rutscht
    x = impact(1.0); x = x if x.ndim > 1 else S2(x); add(fx, reverb(x, 2.0, wet=0.35), T_C, 0.7)
    add(fx, whoosh(0.9, 0.5), T_C - 0.3, 0.6); sh = shimmer(2.5); add(fx, sh if sh.ndim > 1 else S2(sh), T_C, 0.4)
    add(fx, whoosh(0.6, 0.4), T_F - 0.2, 0.5); add(fx, whoosh(0.6, 0.4), T_Q - 0.1, 0.5)
    V = os.path.join(ROOT, 'audio', 'vo', 'raw_%s.wav')
    tail = [('09', TEND + 0.5, 1.0), ('10', TEND + 2.8, 1.1)] if brand == 's' else [('m09', TEND + 0.5, 1.0), ('m10', TEND + 2.8, 1.12)]
    vo = [('s04', T_C + 1.0, 1.15), ('nv09', T_Q + 1.4, 1.0)] + tail
    return mix(L, mu, fx, [(V % n, t, sp) for n, t, sp in vo], os.path.join(OUTF, f'audio_{brand}.wav'))

def video(brand):
    name = {'s': 'Schmacher', 'r': 'Russinov'}[brand]
    endimg = os.path.join(TT, f'end_{brand}.png')
    out = os.path.join(EXP, f'{name}_Stummfilm_9x16_ohneStartbild.mp4')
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
    print('D22 DONE')

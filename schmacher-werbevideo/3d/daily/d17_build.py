# „Eilmeldung: Die Fassade steht!“ – TV-Nachrichten-Format mit echten Fotos (Stand Dez.) + Live-Schaltung ins Innere (3D)
# python3 d17_build.py [frames|audio|video|all]
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FR3D = os.path.join(HERE, '..', 'out', 'd17'); TT = os.path.join(HERE, 'd17_titles')
OUTF = os.path.join(HERE, '..', 'out', 'd17_comp'); os.makedirs(OUTF, exist_ok=True)
EXP = os.path.join(ROOT, 'export', 'daily', '2026-12-05'); os.makedirs(EXP, exist_ok=True)
PH = os.path.join(ROOT, 'referenz-fotos', 'stand-2026-12', 'aufgehuebscht')
FPS, W, H = 24, 1080, 1920
TEND, L = 46.4, 53.6
N3D = 288


def f3d(i):
    i = max(0, min(N3D - 1, i)); p = os.path.join(FR3D, f'f{i:05d}.jpg')
    return Image.open(p).convert('RGB') if os.path.exists(p) else Image.new('RGB', (W, H), (40, 40, 40))

_tc = {}
def title(tid):
    if tid not in _tc: _tc[tid] = Image.open(os.path.join(TT, tid + '.png')).convert('RGBA')
    return _tc[tid]
def over(bg, tid, a, dx=0):
    if a <= 0: return bg
    t = title(tid)
    if a < 1: t = t.copy(); t.putalpha(t.getchannel('A').point(lambda v: int(v * a)))
    b = bg.convert('RGBA')
    if dx: b.alpha_composite(t, (int(dx), 0)) if dx > 0 else b.alpha_composite(t.crop((-int(dx), 0, W, H)), (0, 0))
    else: b.alpha_composite(t)
    return b.convert('RGB')
def env(t, a, b, fi=0.3, fo=0.3):
    if t < a or t > b: return 0
    return min(1, (t - a) / fi if fi else 1, (b - t) / fo if fo else 1)
def sm(k): k = min(1, max(0, k)); return k * k * (3 - 2 * k)

_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.3 * np.clip(((_xx - W / 2) / (W * 0.75)) ** 2 + ((_yy - H / 2) / (H * 0.7)) ** 2, 0, 1))[..., None]
BOT = (1 - 0.45 * np.clip((_yy - 1250) / 670, 0, 1))[..., None]  # unten abdunkeln (Schotter, Lesbarkeit Bauchbinde)
del _yy, _xx
def grade(im, bot=True):
    a = np.asarray(im).astype(np.float32) / 255
    a = np.clip(((a - 0.5) * 1.05 + 0.5) * VIG * (BOT if bot else 1), 0, 1)
    return Image.fromarray((a * 255).astype('uint8'))

# echte Fotos (aufgehübscht + retuschiert), auf Bildhöhe skaliert
_ph = {}
def photo(name, scale):
    k = (name, scale)
    if k not in _ph:
        im = Image.open(os.path.join(PH, name)).convert('RGB'); s = scale * H / im.height
        _ph[k] = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    return _ph[k]
def kb(im, cx, cy, z):
    """Ausschnitt W×H/z um (cx, cy) des skalierten Fotos, auf W×H."""
    w, h = W / z, H / z
    x0 = min(max(0, cx - w / 2), im.width - w); y0 = min(max(0, cy - h / 2), im.height - h)
    return im.transform((W, H), Image.EXTENT, (x0, y0, x0 + w, y0 + h), Image.BICUBIC)
A_ = '2026-12_torseite_ecke_blau_clean.jpg'; B_ = '2026-12_torseite_nah_blau_clean.jpg'; C_ = '2026-12_buerofront_banner_blau.jpg'
def shotA(t):  # Eckfoto: Schwenk von der Stirnseite die Fassade entlang
    im = photo(A_, 1.0); k = sm((t - 0.0) / 7.8)
    return kb(im, 1780 - 900 * k, H / 2, 1.0 + 0.08 * k)
def shotB(t):  # Torseite nah: Zufahrt aufs offene Tor, am Ende hinein
    im = photo(B_, 1.0); k = (t - 7.8) / 6.2
    gx, gy = 0.437 * im.width, 0.705 * im.height  # Mitte der offenen Toröffnung
    z = 1.0 + 0.55 * k + 3.0 * max(0, (t - 12.9) / 1.1) ** 2.2
    w = sm(k)
    return kb(im, im.width * 0.5 + (gx - im.width * 0.5) * w, H / 2 + (gy - H / 2) * min(1, w * 1.2), z)
def shotC(t):  # Bürofront mit Bauzaun-Banner
    im = photo(C_, 1.0); k = sm((t - 25.6) / 4.8)
    return kb(im, im.width * 0.53, im.height * 0.62, 1.05 + 0.2 * k)
def shot3d(t): return f3d(int(round((t - 14.0 + 0.2) * FPS)))

def base(t):
    if t < 7.8: im = grade(shotA(t))
    elif t < 14.0: im = grade(shotB(t))
    elif t < 25.6: im = grade(shot3d(t), bot=False)
    else: im = grade(shotC(min(t, 30.4)))
    # harte Nachrichten-Schnitte mit kurzem Blitz
    for tc, d in [(7.8, 0.25), (14.0, 0.45), (25.6, 0.25)]:
        if tc <= t < tc + d: im = ImageEnhance.Brightness(im).enhance(1 + 1.2 * (1 - (t - tc) / d) ** 2)
    if 13.6 <= t < 14.0: im = ImageEnhance.Brightness(im).enhance(1 - 0.75 * (t - 13.6) / 0.4)  # ins dunkle Tor
    return im
def blur(img, r=16, b=0.5): return ImageEnhance.Brightness(img.filter(ImageFilter.GaussianBlur(r))).enhance(b)

TK = None
def ticker(im, t):
    global TK
    if TK is None: TK = Image.open(os.path.join(TT, 'tick.png')).convert('RGBA')
    off = int((t - 2.4) * 170) % TK.width
    strip = Image.new('RGBA', (W - 230, 74)); strip.alpha_composite(TK.crop((off, 0, min(TK.width, off + W - 230), 74)))
    if TK.width - off < W - 230: strip.alpha_composite(TK.crop((0, 0, W - 230 - (TK.width - off), 74)), (TK.width - off, 0))
    b = im.convert('RGBA'); b.alpha_composite(strip, (230, 1534)); return b.convert('RGB')

def frame(t):
    if t < 2.4:  # Hook: Eilmeldung
        im = grade(kb(photo(A_, 1.0), 1780, H / 2, 1.35 - 0.25 * sm(t / 2.4)))
        im = ImageEnhance.Brightness(im).enhance(0.75)
        if t < 0.18: im = ImageEnhance.Brightness(im).enhance(1 + 2.5 * (1 - t / 0.18))
        im = over(im, 'em', 1, dx=-W * (1 - sm((t - 0.05) / 0.3)) if t < 0.35 else 0)
        im = over(im, 'em2', env(t, 0.9, 2.4, 0.15, 0.15))
        return im
    if t < 30.4:
        im = base(t)
        ch = env(t, 2.4, 30.4, 0.25, 0.3)
        im = over(im, 'chrome', ch)
        if ch >= 1 or t > 3: im = ticker(im, t)
        if t < 14.0: im = over(im, 'ef', env(t, 2.6, 13.3, 0.3, 0.2))
        elif t < 25.6: im = over(im, 'vis', env(t, 14.3, 25.4, 0.3, 0.2))
        else: im = over(im, 'ef', env(t, 25.7, 30.3, 0.3, 0.2))
        for tid, a, b in [('l1', 2.8, 7.6), ('l2', 8.2, 12.6), ('sw', 12.7, 13.9), ('l3', 14.6, 19.9), ('l4', 20.5, 25.3), ('l5', 26.0, 30.2)]:
            e = env(t, a, b, 0.25, 0.2)
            if e: im = over(im, tid, e, dx=-W * 0.25 * (1 - sm((t - a) / 0.3)) if t < a + 0.3 else 0)
        return im
    if t < 35.4:
        bg = blur(grade(shotC(30.4)), 18, 0.42)
        if t < 30.7: bg = Image.blend(grade(shotC(30.4)), bg, (t - 30.4) / 0.3)
        return over(bg, 'wx', env(t, 30.5, 35.4, 0.3, 0.2))
    if t < 43.2: return over(blur(grade(shot3d(25.4), bot=False), 18, 0.45), 'fx', env(t, 35.45, 43.2, 0.3, 0.25))
    return over(blur(grade(shotA(7.7)), 20, 0.36), 'pq', env(t, 43.25, 99, 0.35, 0))

def frames():
    from multiprocessing import Pool
    n = int(round(TEND * FPS))
    with Pool(int(os.environ.get('NP', '3'))) as pool: pool.map(_one, range(n), chunksize=8)
def _one(i):
    p = os.path.join(OUTF, f'f{i:05d}.jpg')
    if not os.path.exists(p) or os.environ.get('FORCE'): frame(i / FPS).save(p, quality=93)

def audio(brand):
    sys.path.insert(0, os.path.join(ROOT, 'audio')); import sound
    from sound import music, ambience, add, whoosh, impact, reverb, mix, beep, T, SR
    sound.CH = [(40, [64, 67, 71, 76]), (36, [64, 67, 72, 76]), (43, [62, 67, 71, 74]), (38, [62, 66, 69, 74])]  # Em · C · G · D – Nachrichten-Puls
    mu = music(L, t_pulse=0.4, t_drop=14.0, t_break=TEND - 3.0, t_logo=TEND, bar=2.0, t_cta=TEND + 1.0)
    fx = ambience(L, [(0, 14.0, 'morning'), (14.0, 25.6, 'interior'), (25.6, 30.4, 'morning')])
    S2 = lambda s: np.stack([s, s], 1)
    def imp(t, g):
        x = impact(g); x = x if x.ndim > 1 else S2(x); add(fx, reverb(x, 1.6, wet=0.3), t, 0.6)
    # Nachrichten-Jingle: Schlag + Fanfare aus Pieptönen
    imp(0.02, 1.0); add(fx, whoosh(0.6, 0.4, 200, 6000), 0.0, 0.6)
    for i, f in enumerate([988, 1319, 1976]): add(fx, S2(beep(f, 0.16)), 0.08 + i * 0.13, 1.2)
    for i, f in enumerate([1319, 988]): add(fx, S2(beep(f, 0.12)), 2.35 + i * 0.11, 0.8)     # Chrome erscheint
    add(fx, whoosh(0.5, 0.35), 7.65, 0.5); imp(7.8, 0.4)
    add(fx, whoosh(1.2, 0.6, 200, 6000), 12.9, 0.8); imp(14.0, 0.8)                         # hinein ins Tor
    add(fx, whoosh(0.5, 0.35), 25.45, 0.5); imp(25.6, 0.4)
    add(fx, whoosh(0.6, 0.4), 30.25, 0.5); add(fx, whoosh(0.6, 0.4), 35.3, 0.5); add(fx, whoosh(0.6, 0.4), 43.1, 0.5)
    V = os.path.join(ROOT, 'audio', 'vo', 'raw_%s.wav')
    tail = [('09', TEND + 0.5, 1.0), ('10', TEND + 2.8, 1.1)] if brand == 's' else [('m09', TEND + 0.5, 1.0), ('m10', TEND + 2.8, 1.12)]
    vo = [('nw01', 0.25, 1.0), ('nw02', 2.7, 1.0), ('nw03', 8.1, 1.05), ('nw04', 14.5, 1.0), ('nw05', 20.7, 1.0), ('fl05', 25.9, 1.0),
          ('nw07', 30.6, 1.08), ('s04', 35.6, 1.15), ('nw08', 43.5, 1.0)] + tail
    return mix(L, mu, fx, [(V % n, t, sp) for n, t, sp in vo], os.path.join(OUTF, f'audio_{brand}.wav'))

def video(brand):
    name = {'s': 'Schmacher', 'r': 'Russinov'}[brand]
    endimg = os.path.join(TT, f'end_{brand}.png')
    out = os.path.join(EXP, f'{name}_Eilmeldung_9x16_ohneStartbild.mp4')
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
    print('D17 DONE')

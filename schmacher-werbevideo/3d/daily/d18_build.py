# „Es ist ein Match!“ – Dating-App-Format: Garage/Keller/Stadtbüro wegwischen, Halle → Match, Profil, Chat
# python3 d17_build.py [frames|audio|video|all]
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FR3D = os.path.join(HERE, '..', 'out', 'd18'); TT = os.path.join(HERE, 'd18_titles')
OUTF = os.path.join(HERE, '..', 'out', 'd18_comp'); os.makedirs(OUTF, exist_ok=True)
EXP = os.path.join(ROOT, 'export', 'daily', '2026-12-06'); os.makedirs(EXP, exist_ok=True)
PH = os.path.join(ROOT, 'referenz-fotos', 'stand-2026-12', 'aufgehuebscht')
FPS, W, H = 24, 1080, 1920
TEND, L = 46.4, 53.6
N3D = 288



_tc = {}
def title(tid):
    if tid not in _tc: _tc[tid] = Image.open(os.path.join(TT, tid + '.png')).convert('RGBA')
    return _tc[tid]
def alpha(t, a):
    if a >= 1: return t
    t = t.copy(); t.putalpha(t.getchannel('A').point(lambda v: int(v * a))); return t
def over(bg, tid, a=1.0):
    if a <= 0: return bg
    b = bg.convert('RGBA'); b.alpha_composite(alpha(title(tid), a)); return b.convert('RGB')
def env(t, a, b, fi=0.3, fo=0.3):
    if t < a or t > b: return 0
    return min(1, (t - a) / fi if fi else 1, (b - t) / fo if fo else 1)
def sm(k): k = min(1, max(0, k)); return k * k * (3 - 2 * k)
def xform(img, s=1.0, rot=0.0, dx=0.0, dy=0.0, cx=W / 2, cy=H / 2):
    """skalieren/drehen um (cx, cy), dann verschieben"""
    if rot: img = img.rotate(rot, resample=Image.BICUBIC, center=(cx, cy))
    if s != 1 or dx or dy: img = img.transform(img.size, Image.AFFINE, (1 / s, 0, cx - (cx + dx) / s, 0, 1 / s, cy - (cy + dy) / s), Image.BICUBIC)
    return img
def layer(base, img, a=1.0):
    b = base.convert('RGBA'); b.alpha_composite(alpha(img, a)); return b.convert('RGB')

# Emoji-Herzen für Match
from PIL import ImageFont, ImageDraw
_hz = {}
def heart(ch, size):
    k = (ch, size)
    if k not in _hz:
        f = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)
        im = Image.new('RGBA', (140, 140)); ImageDraw.Draw(im).text((4, 4), ch, font=f, embedded_color=True)
        _hz[k] = im.resize((size, size), Image.LANCZOS)
    return _hz[k]
rngh = np.random.default_rng(3)
HEARTS = [(rngh.uniform(60, 1020), rngh.uniform(0, 0.9), rngh.uniform(70, 170), rngh.uniform(-1, 1), ['🧡', '💘', '❤️', '💛'][i % 4]) for i in range(26)]

# Karten: (id, Ankunft, Wisch-Start, Wisch-Ende, Richtung)
CARDS = [('cg', 3.0, 4.65, 5.2, -1), ('ck', 5.2, 6.85, 7.4, -1), ('cb', 7.4, 9.05, 9.6, -1), ('ch', 9.6, 12.45, 13.0, 1)]
CC = (W / 2, 1900)  # Drehpunkt unter der Karte
def card_img(cid, stamp_a, stamp):
    c = title(cid).copy()
    if stamp_a > 0: c.alpha_composite(alpha(title(stamp), stamp_a))
    return c
def swipe(t):
    im = title('app').convert('RGB')
    for i, (cid, t0, s0, s1, d) in enumerate(CARDS):
        if t0 <= t < s1:
            if t > s0 - 0.5 and i + 1 < len(CARDS):  # nächste Karte darunter
                e = sm((t - (s0 - 0.5)) / (s1 - s0 + 0.5)); im = layer(im, xform(title(CARDS[i + 1][0]), 0.93 + 0.07 * e, cy=865))
            k = (t - t0)
            st = sm((t - (s0 - 0.45)) / 0.3)
            img = card_img(cid, st, 'stN' if d < 0 else 'stJ')
            lean = d * 4 * sm((t - (s0 - 0.45)) / 0.4)
            if t < s0: rot, dx, s = lean, d * 30 * st, 1.0 + 0.012 * math.sin(k * 3)
            else:
                e = (t - s0) / (s1 - s0); rot, dx, s = lean + d * 22 * e ** 1.5, d * (30 + 1500 * e ** 1.6), 1.0
            if k < 0.25 and i == 0: img = alpha(img, k / 0.25)
            im = layer(im, xform(img, s, -rot, dx, -60 * (t - s0 > 0) * ((t - s0) / (s1 - s0)) ** 2, *CC))
    return im
def match(t):
    k = t - 13.0
    bg = swipe(12.99)
    im = layer(bg, title('match'), min(1, k / 0.2))
    if k < 0.15: im = ImageEnhance.Brightness(im).enhance(1 + 1.5 * (1 - k / 0.15))
    pop = 1 + 0.25 * math.exp(-k * 7) * math.cos(k * 18) if k > 0.05 else 0.6
    b = im.convert('RGBA')
    for x0, d, sz, wob, ch in HEARTS:
        kk = k - d
        if kk <= 0: continue
        y = 1950 - kk * 620 - sz; x = x0 + 40 * wob * math.sin(kk * 3 + x0)
        if y < -200: continue
        b.alpha_composite(alpha(heart(ch, int(sz)), min(1, kk / 0.2) * 0.9), (int(x - sz / 2), int(y)))
    return b.convert('RGB') if True else im
PRO = [('pr1', 15.6), ('pr2', 18.7), ('pr3', 21.8), ('pr4', 24.9), ('pr5', 28.0)]
def profile(t):
    for j in range(len(PRO) - 1, -1, -1):
        pid, t0 = PRO[j]
        if t >= t0: break
    k = (t - t0) / 3.1
    im = xform(title(pid), 1.0 + 0.04 * k, cy=600).convert('RGB')
    if t - t0 < 0.12: im = ImageEnhance.Brightness(im).enhance(1 + 0.8 * (1 - (t - t0) / 0.12))
    return im
def chat(t):
    im = title('chat').convert('RGB')
    for bid, t0, side in [('b1', 31.5, 0), ('b2', 32.75, 1), ('b3', 34.0, 0)]:
        if t >= t0:
            k = t - t0; s = 1 + 0.12 * math.exp(-k * 9) * math.cos(k * 20) if k > 0.06 else 0.85
            im = layer(im, xform(title(bid), s, cx=180 if side == 0 else 900, cy={'b1': 500, 'b2': 820, 'b3': 1100}[bid]), min(1, k / 0.12))
    return im
def blur(img, r=18, b=0.45): return ImageEnhance.Brightness(img.filter(ImageFilter.GaussianBlur(r))).enhance(b)

def frame(t):
    if t < 3.0:
        im = title('app').convert('RGB'); sp = title('splash')
        k = t; s = 0.85 + 0.15 * sm(k / 0.4) + 0.03 * k
        im = layer(Image.new('RGB', (W, H), (12, 16, 24)), xform(sp, s), min(1, k / 0.2))
        if t > 2.7: im = Image.blend(im, swipe(3.0), (t - 2.7) / 0.3)
        return im
    if t < 13.0: return swipe(t)
    if t < 15.6:
        im = match(t)
        if t > 15.35: im = ImageEnhance.Brightness(im).enhance(1 + 2 * (t - 15.35) / 0.25)
        return im
    if t < 31.1: return profile(t)
    if t < 35.4:
        im = chat(t)
        if t < 31.3: im = Image.blend(profile(31.09), im, (t - 31.1) / 0.2)
        return im
    if t < 43.2: return over(blur(title('ch').convert('RGB'), 22, 0.5) if False else blur(profile(28.0)), 'fx', env(t, 35.45, 43.2, 0.3, 0.25))
    return over(blur(title('app').convert('RGB'), 10, 0.6), 'pq', env(t, 43.25, 99, 0.35, 0))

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
    sound.CH = [(45, [64, 69, 73, 76]), (40, [64, 68, 71, 76]), (42, [61, 66, 69, 73]), (38, [62, 66, 69, 74])]  # A · E · F#m · D – Pop
    mu = music(L, t_pulse=0.3, t_drop=13.0, t_break=TEND - 3.0, t_logo=TEND, bar=2.0, t_cta=TEND + 1.0)
    fx = ambience(L, [(0, TEND, 'interior')]) * 0.5
    S2 = lambda s: np.stack([s, s], 1)
    for i, f in enumerate([1319, 1760]): add(fx, S2(beep(f, 0.14)), 0.1 + i * 0.12, 1.0)          # App-Start
    for s0, d in [(4.65, -1), (6.85, -1), (9.05, -1), (12.45, 1)]:
        add(fx, whoosh(0.55, 0.3, 300, 5000), s0 - 0.05, 0.7)
        if d < 0: add(fx, S2(beep(196, 0.16)), s0 - 0.42, 1.2); add(fx, S2(beep(147, 0.2)), s0 - 0.28, 1.2)  # „Nein“-Brummen
        else: add(fx, S2(beep(1047, 0.1)), s0 - 0.5, 1.0)
    for i, f in enumerate([1047, 1319, 1568, 2093, 2637]): add(fx, S2(beep(f, 0.18)), 13.0 + i * 0.09, 1.3)  # Match!
    x = impact(0.5); x = x if x.ndim > 1 else S2(x); add(fx, reverb(x, 1.4, wet=0.3), 13.0, 0.5)
    for t0 in [15.6, 18.7, 21.8, 24.9, 28.0]: add(fx, S2(beep(2400, 0.03)), t0, 0.8)                         # Tippen
    for t0, f in [(31.5, 1568), (32.75, 1175), (34.0, 1568)]: add(fx, S2(beep(f, 0.07)), t0, 1.2); add(fx, S2(beep(f * 1.5, 0.06)), t0 + 0.06, 1.0)
    add(fx, whoosh(0.6, 0.4), 35.3, 0.5); add(fx, whoosh(0.6, 0.4), 43.1, 0.5)
    V = os.path.join(ROOT, 'audio', 'vo', 'raw_%s.wav')
    tail = [('09', TEND + 0.5, 1.0), ('10', TEND + 2.8, 1.1)] if brand == 's' else [('m09', TEND + 0.5, 1.0), ('m10', TEND + 2.8, 1.12)]
    vo = [('hm01', 0.15, 1.0), ('hm02', 3.15, 1.0), ('hm03', 5.35, 1.0), ('hm04', 7.55, 1.0), ('hm05', 9.75, 1.0), ('hm06', 13.15, 1.0), ('hm07', 15.8, 1.0),
          ('hm08', 18.75, 1.03), ('hm09', 21.95, 1.0), ('hm10', 25.0, 1.0), ('hm11', 28.1, 1.0), ('s04', 35.6, 1.15), ('hm12', 43.6, 1.0)] + tail
    return mix(L, mu, fx, [(V % n, t, sp) for n, t, sp in vo], os.path.join(OUTF, f'audio_{brand}.wav'))

def video(brand):
    name = {'s': 'Schmacher', 'r': 'Russinov'}[brand]
    endimg = os.path.join(TT, f'end_{brand}.png')
    out = os.path.join(EXP, f'{name}_Match_9x16_ohneStartbild.mp4')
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
    print('D18 DONE')

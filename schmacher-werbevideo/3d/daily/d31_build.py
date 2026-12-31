# „Die Anzeigetafel“ – Fallblatt-Anzeige wie am Flughafen: Text und echte Fotos (Stand Dez.) klappern Blatt für Blatt um; Finale: ganzer Bildschirm kippt zum Foto
# python3 d31_build.py [frames|audio|video|all|test t1,t2 out.jpg]
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FR3D = os.path.join(HERE, '..', 'out', 'd31'); TT = os.path.join(HERE, 'd31_titles')
OUTF = os.path.join(HERE, '..', 'out', 'd31_comp'); os.makedirs(OUTF, exist_ok=True)
EXP = os.path.join(ROOT, 'export', 'daily', '2026-12-19'); os.makedirs(EXP, exist_ok=True)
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
IMG = os.path.join(HERE, 'd31_img'); OR = (240, 128, 30)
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
FCH = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
BG = (17, 23, 33); TILE = (34, 37, 44); WH = (240, 236, 225); ORc = (245, 140, 40)
rng0 = np.random.default_rng(31)
def pretty(im):
    im = ImageEnhance.Color(im).enhance(1.25); im = ImageEnhance.Contrast(im).enhance(1.08); return ImageEnhance.Brightness(im).enhance(1.04)
def cropA(n, aw, ah, fx=0.5, fy=0.5):
    im = Image.open(os.path.join(IMG, n)).convert('RGB'); a = aw / ah
    if im.width / im.height > a: cw = int(im.height * a); x0 = int((im.width - cw) * fx); im = im.crop((x0, 0, x0 + cw, im.height))
    else: ch = int(im.width / a); y0 = int((im.height - ch) * fy); im = im.crop((0, y0, im.width, y0 + ch))
    return pretty(im.resize((aw, ah), Image.LANCZOS))
# --- Fallblatt-Mechanik ---
def flip(A, B, p):
    """ein Blatt von Bild A nach Bild B kippen (p 0..1); A, B gleich groß"""
    w, h = A.size; m = h // 2
    if p <= 0: return A
    if p >= 1: return B
    out = Image.new('RGB', (w, h)); out.paste(B.crop((0, 0, w, m)), (0, 0)); out.paste(A.crop((0, m, w, h)), (0, m))
    c = math.cos(p * math.pi)
    if c > 0:   # oberes Blatt von A klappt nach unten weg
        hh = max(1, int(m * c)); fl = ImageEnhance.Brightness(A.crop((0, 0, w, m)).resize((w, hh))).enhance(1 - 0.5 * p); out.paste(fl, (0, m - hh))
    else:       # unteres Blatt von B klappt herunter
        hh = max(1, int((h - m) * -c)); fl = ImageEnhance.Brightness(B.crop((0, m, w, h)).resize((w, hh))).enhance(0.55 + 0.45 * (p - 0.5) * 2); out.paste(fl, (0, m))
    return out
_ct = {}
def cell(ch, cw, chh, col=WH):
    k = (ch, cw, chh, col)
    if k not in _ct:
        im = Image.new('RGB', (cw, chh), BG); d = ImageDraw.Draw(im); d.rounded_rectangle([1, 1, cw - 2, chh - 2], 7, fill=TILE)
        d.rectangle([1, 1, cw - 2, chh // 2], fill=(40, 43, 51))
        if ch.strip(): f = ImageFont.truetype(FCH, int(chh * 0.66)); d.text((cw / 2, chh / 2 + 2), ch, font=f, fill=col, anchor='mm')
        d.line([(0, chh // 2), (cw, chh // 2)], fill=(8, 10, 14), width=3)
        _ct[k] = im
    return _ct[k]
CH = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÜ0123456789+-·:'
NR, NC, CW, CHH, GAP = 3, 16, 60, 100, 4
X0 = (W - NC * (CW + GAP) + GAP) // 2; YR = [200, 312, 424]
PX, PY, PW_, PH_ = 60, 590, 960, 1080; TS = 120
# Szenen: (Start, [Zeile 1-3], Farben, Foto, fx, fy, Etikett)
SC = [(0.0, ['NÄCHSTER HALT:', 'KLAGENFURT-', 'EBENTHAL'], [WH, ORc, ORc], '20261215_142439.jpg', 0.5, 0.42),
      (5.2, ['HALLE + BÜRO', '+ LAGER', 'ZU VERMIETEN'], [WH, WH, ORc], '20261215_144400.jpg', 0.5, 0.45),
      (10.6, ['JE CA. 150 M²', '7 EINHEITEN', ''], [WH, ORc, WH], '20261215_142522.jpg', 0.55, 0.5),
      (16.0, ['GROSSES', 'SEKTIONALTOR', ''], [WH, ORc, WH], '20261124_115036.jpg', 0.5, 0.5),
      (21.4, ['FUSSBODEN-', 'HEIZUNG', 'LIEGT SCHON'], [WH, ORc, WH], '20261215_142653.jpg', 0.45, 0.5),
      (26.8, ['OBEN: BÜRO', 'MIT WC', 'AUF GALERIE'], [WH, ORc, WH], '20261215_144554.jpg', 0.5, 0.35)]
T_WOW, T_ZV, T_FX, T_Q = 31.8, 33.2, 35.4, 43.2
FT = 0.085   # Dauer je Zwischenblatt
def centre(s): s = s[:NC]; l = (NC - len(s)) // 2; return ' ' * l + s + ' ' * (NC - len(s) - l)
ROWS = [[centre(r) for r in s[1]] for s in SC]
SEQ = {}   # (Szene, Zeile, Spalte) -> (Start, [Zeichenfolge])
for i, s in enumerate(SC):
    for r in range(NR):
        for c in range(NC):
            old = ROWS[i - 1][r][c] if i > 0 else ' '; new = ROWS[i][r][c]
            if old == new and new == ' ' and rng0.random() < 0.7: continue
            k = int(rng0.integers(2, 6)); mid_ = [CH[int(rng0.integers(0, len(CH)))] for _ in range(k)]
            SEQ[(i, r, c)] = (s[0] + 0.15 + c * 0.035 + r * 0.12 + rng0.uniform(0, 0.05), [old] + mid_ + [new])
TL = {}    # Foto-Kacheln: (Szene, Zeile, Spalte) -> Start
for i, s in enumerate(SC):
    for r in range(PH_ // TS):
        for c in range(PW_ // TS):
            TL[(i, r, c)] = s[0] + 0.9 + r * 0.07 + c * 0.04 + rng0.uniform(0, 0.12)
TD = 0.24
_pp = {}
def panel(i):
    if i < 0:
        if -1 not in _pp:
            im = Image.new('RGB', (PW_, PH_), BG); d = ImageDraw.Draw(im)
            for r in range(PH_ // TS):
                for c in range(PW_ // TS): im.paste(cell(' ', TS - 4, TS - 4), (c * TS + 2, r * TS + 2))
            _pp[-1] = im
        return _pp[-1]
    if i not in _pp:
        s = SC[i]; ph = cropA(s[3], PW_, PH_, s[4], s[5]); d = ImageDraw.Draw(ph)
        for r in range(1, PH_ // TS): d.line([(0, r * TS), (PW_, r * TS)], fill=(10, 12, 16), width=3)
        for c in range(1, PW_ // TS): d.line([(c * TS, 0), (c * TS, PH_)], fill=(10, 12, 16), width=3)
        _pp[i] = ph
    return _pp[i]
def board(t):
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    d.rounded_rectangle([X0 - 24, YR[0] - 24, W - X0 + 24, YR[-1] + CHH + 24], 18, fill=(10, 13, 19))
    i = max(j for j in range(len(SC)) if SC[j][0] <= t)
    for r in range(NR):
        col = SC[i][2][r]
        for c in range(NC):
            x, y = X0 + c * (CW + GAP), YR[r]; sq = None
            for j in range(i, -1, -1):
                if (j, r, c) in SEQ: sq = (j, SEQ[(j, r, c)]); break
            if sq is None: im.paste(cell(' ', CW, CHH), (x, y)); continue
            j, (t0, seq) = sq; cj = SC[j][2][r]; cprev = SC[j - 1][2][r] if j > 0 else WH
            n = (t - t0) / FT
            if n <= 0: im.paste(cell(seq[0], CW, CHH, cprev), (x, y)); continue
            k = int(n)
            if k >= len(seq) - 1: im.paste(cell(seq[-1], CW, CHH, cj), (x, y)); continue
            A = cell(seq[k], CW, CHH, cprev if k == 0 else WH); B = cell(seq[k + 1], CW, CHH, cj if k + 1 == len(seq) - 1 else WH)
            im.paste(flip(A, B, n - k), (x, y))
    # Foto-Tafel
    pa = Image.new('RGB', (PW_, PH_))
    for r in range(PH_ // TS):
        for c in range(PW_ // TS):
            t0 = TL[(i, r, c)]; p = (t - t0) / TD; box = (c * TS, r * TS, c * TS + TS, r * TS + TS)
            A = panel(i - 1).crop(box); B = panel(i).crop(box); pa.paste(flip(A, B, p), box[:2])
    d.rounded_rectangle([PX - 14, PY - 14, PX + PW_ + 14, PY + PH_ + 14], 16, fill=(10, 13, 19)); im.paste(pa, (PX, PY))
    return im
def tag(im, txt, a=1.0, y=1726):
    if a <= 0: return im
    d = ImageDraw.Draw(im, 'RGBA'); w = d.textlength(txt, font=FB) + 50
    d.rounded_rectangle([540 - w / 2, y, 540 + w / 2, y + 56], 16, fill=(30, 36, 48, int(230 * a))); d.text((540, y + 28), txt, font=FB, fill=(255, 255, 255, int(255 * a)), anchor='mm'); return im
# --- Finale: ganzer Bildschirm als Fallblatt-Wand ---
GT = 120
def wowimgs():
    if 'wA' not in _ic:
        _ic['wB'] = cropA('ecke_ganz.jpg', W, H, 0.62, 0.5)
        _ic['wT'] = {(r, c): T_WOW + (r + c) * 0.045 + rng0.uniform(0, 0.08) for r in range(H // GT) for c in range(W // GT)}
        zs = 'ZU VERMIETEN!'; _ic['zv'] = [(zs[c], T_ZV + c * 0.05, [CH[int(rng0.integers(0, len(CH)))] for _ in range(int(rng0.integers(3, 7)))]) for c in range(len(zs))]
    return _ic['wB']
def wow(t):
    B = wowimgs(); A = board(T_WOW - 0.001) if 'wA' not in _ic else _ic['wA']; _ic['wA'] = A
    out = Image.new('RGB', (W, H))
    for (r, c), t0 in _ic['wT'].items():
        box = (c * GT, r * GT, c * GT + GT, r * GT + GT); out.paste(flip(A.crop(box), B.crop(box), (t - t0) / 0.26), box[:2])
    if t > T_WOW + 2.2:
        d = ImageDraw.Draw(out); k = min(1, (t - T_WOW - 2.2) / 0.5)
        for r in range(H // GT + 1): d.line([(0, r * GT), (W, r * GT)], fill=(10, 12, 16), width=max(0, int(3 * (1 - k))))
        for c in range(W // GT + 1): d.line([(c * GT, 0), (c * GT, H)], fill=(10, 12, 16), width=max(0, int(3 * (1 - k))))
    else:
        d = ImageDraw.Draw(out)
        for r in range(H // GT + 1): d.line([(0, r * GT), (W, r * GT)], fill=(10, 12, 16), width=3)
        for c in range(W // GT + 1): d.line([(c * GT, 0), (c * GT, H)], fill=(10, 12, 16), width=3)
    if t > T_ZV:   # große Fallblatt-Zeile „ZU VERMIETEN!“
        cw, chh, g = 70, 120, 4; x0 = (W - 13 * (cw + g) + g) // 2; y = 1360
        d = ImageDraw.Draw(out, 'RGBA'); d.rounded_rectangle([x0 - 20, y - 20, W - x0 + 20, y + chh + 20], 18, fill=(10, 13, 19, 235))
        for c, (ch, t0, mids) in enumerate(_ic['zv']):
            seq = [' '] + mids + [ch]; n = (t - t0) / FT; k = int(max(0, n))
            if n <= 0: im_ = cell(' ', cw, chh)
            elif k >= len(seq) - 1: im_ = cell(ch, cw, chh, ORc)
            else: im_ = flip(cell(seq[k], cw, chh), cell(seq[k + 1], cw, chh, ORc if k + 1 == len(seq) - 1 else WH), n - k)
            out.paste(im_, (x0 + c * (cw + g), y))
    return xform(out, 1 + 0.02 * max(0, t - T_WOW - 2.2))
def frame(t):
    if t < T_WOW:
        im = board(t)
        if t < 0.3: im = Image.blend(Image.new('RGB', (W, H)), im, t / 0.3)
        return tag(im, 'ECHTE FOTOS · STAND DEZEMBER', env(t, 1.6, T_WOW, 0.3, 0.1))
    if t < T_FX: return tag(wow(t), 'ECHTES FOTO · STAND DEZEMBER', env(t, T_WOW + 2.0, 99, 0.3, 0.1), 1700)
    if t < T_Q:
        if 'fxbg' not in _ic: _ic['fxbg'] = ImageEnhance.Brightness(wow(T_FX - 0.01).filter(ImageFilter.GaussianBlur(12))).enhance(0.55)
        im = over(_ic['fxbg'], 'fx', env(t, T_FX, T_Q, 0.3, 0.25))
        return Image.blend(wow(T_FX - 0.01), im, sm((t - T_FX) / 0.3)) if t < T_FX + 0.3 else im
    pq = title('pq').convert('RGB')
    return pq if t > T_Q + 0.3 else Image.blend(frame(T_Q - 0.01), pq, (t - T_Q) / 0.3)
for _i in range(-1, len(SC)): panel(_i)
wowimgs()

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
    sound.CH = [(38, [62, 66, 69, 74]), (43, [62, 67, 71, 74]), (40, [64, 67, 71, 76]), (36, [64, 67, 72, 76])]  # D · G · Em · C – Reisefieber
    mu = music(L, t_pulse=SC[1][0], t_drop=T_WOW, t_break=TEND - 3.0, t_logo=TEND, bar=2.0, t_cta=TEND + 1.0)
    fx = buf(L); S2 = lambda s: np.stack([s, s], 1); M = lambda x: x if x.ndim > 1 else S2(x)
    n = T(0.012); e = np.exp(-np.arange(n) / SR * 400)
    clk = [hp(rng.standard_normal(n), 1800) * e for _ in range(6)]
    def click(t, g):
        c = clk[int(rng.integers(0, 6))]; pan = rng.uniform(0.3, 1.0); x = np.stack([c * pan, c * (1.3 - pan)], 1); add(fx, x, t, g)
    for (i, r, c), (t0, seq) in SEQ.items():
        for k in range(len(seq) - 1): click(t0 + k * FT + FT * 0.5, 0.16)
    for k, t0 in TL.items(): click(t0 + TD * 0.5, 0.12)
    wowimgs()
    for k, t0 in _ic['wT'].items(): click(t0 + 0.13, 0.1)
    for ch, t0, mids in _ic['zv']:
        for k in range(len(mids) + 1): click(t0 + k * FT + FT * 0.5, 0.2)
    # Gong wie am Flughafen
    for j, m in enumerate([76, 72, 67]): add(fx, M(pluck(m, 1.6)), 0.35 + j * 0.42, 0.35)
    add(fx, M(whoosh(1.0, 0.6, 200, 6000)), T_WOW - 0.3, 0.5); x = impact(1.0); add(fx, M(reverb(M(x), 1.8, wet=0.3)), T_ZV + 0.7, 0.6); add(fx, M(shimmer(2.0)), T_ZV + 0.75, 0.45)
    add(fx, M(whoosh(0.6, 0.4)), T_FX - 0.2, 0.45); add(fx, M(whoosh(0.6, 0.4)), T_Q - 0.1, 0.45)
    V = os.path.join(ROOT, 'audio', 'vo', 'raw_%s.wav')
    tail = [('09', TEND + 0.5, 1.0), ('10', TEND + 2.8, 1.1)] if brand == 's' else [('m09', TEND + 0.5, 1.0), ('m10', TEND + 2.8, 1.12)]
    vo = [('s04', T_FX + 0.3, 1.15), ('nv09', T_Q + 1.4, 1.0)] + tail
    return mix(L, mu, fx, [(V % n, t, sp) for n, t, sp in vo], os.path.join(OUTF, f'audio_{brand}.wav'))

def video(brand):
    name = {'s': 'Schmacher', 'r': 'Russinov'}[brand]
    endimg = os.path.join(TT, f'end_{brand}.png')
    out = os.path.join(EXP, f'{name}_Anzeigetafel_9x16_ohneStartbild.mp4')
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
    print('D31 DONE')

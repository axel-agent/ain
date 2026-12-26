# Homepage-Film „Eine Halle – viele Möglichkeiten“ (16:9) – Komposition, Ton, Untertitel, Endfertigung
# python3 home_build.py [frames|audio|video|srt|all]
# Fassungen: lang (ca. 2:21, Teil 1 + Vertiefung) und kurz (ca. 1:34, nur Teil 1), je Schmacher und Russinov.
import os, sys, subprocess
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FR3D = os.path.join(HERE, '..', 'out', 'home2'); TT = os.path.join(HERE, 'home_titles')
OUTF = os.path.join(HERE, '..', 'out', 'home_comp'); os.makedirs(OUTF, exist_ok=True)
EXP = os.path.join(ROOT, 'export', 'homepage'); os.makedirs(EXP, exist_ok=True)
FPS, W, H = 24, 1920, 1080
NREND = 129 * FPS
CUTS = [7, 12, 18, 26, 31, 36, 40, 44, 47.5, 53, 57.5, 62, 68, 75, 79, 85, 89, 97, 103, 108, 114, 120]
VER = {'lang': {'tend': 129.0, 'L': 139.0}, 'kurz': {'tend': 89.0, 'L': 96.0}}

def f3d(i):
    i = max(0, min(NREND - 1, i)); p = os.path.join(FR3D, f'f{i:05d}.jpg')
    return Image.open(p).convert('RGB') if os.path.exists(p) else Image.new('RGB', (W, H), (40, 40, 40))
def at(t): return f3d(int(round(t * FPS)))
_tc = {}
def title(tid):
    if tid not in _tc: _tc[tid] = Image.open(os.path.join(TT, tid + '.png')).convert('RGBA')
    return _tc[tid]
def over(bg, tid, a):
    if a <= 0: return bg
    t = title(tid)
    if a < 1: t = t.copy(); t.putalpha(t.getchannel('A').point(lambda v: int(v * a)))
    b = bg.convert('RGBA'); b.alpha_composite(t); return b.convert('RGB')
def env(t, a, b, fi=0.35, fo=0.35):
    if t < a or t > b: return 0
    return min(1, (t - a) / fi if fi else 1, (b - t) / fo if fo else 1)
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.22 * np.clip(((_xx - W / 2) / (W * 0.7)) ** 2 + ((_yy - H / 2) / (H * 0.75)) ** 2, 0, 1))[..., None]
del _yy, _xx
def grade(im):
    a = np.asarray(im).astype(np.float32) / 255
    l = a.mean(2, keepdims=True); w = np.clip((l - 0.4) * 1.5, 0, 1)
    a = a + (1 - w) * np.array([-0.01, 0.0, 0.02]) * (1 - l) + w * np.array([0.03, 0.012, -0.02]) * l
    a = np.clip(((a - 0.5) * 1.06 + 0.5) * VIG, 0, 1)
    return Image.fromarray((a * 255).astype('uint8'))

LAYERS = [('title', 0.6, 6.6), ('l02', 7.3, 11.7), ('l03', 12.4, 17.7), ('l04', 18.7, 25.6), ('badge', 26.2, 57.3), ('badge', 62.2, 78.8), ('badge', 85.2, 88.8), ('badge', 97.2, 107.8),
          ('l05', 26.5, 35.7), ('l06', 36.3, 43.7), ('l07', 44.3, 47.3), ('l08', 47.8, 52.7), ('l09', 53.4, 61.7), ('l10', 62.4, 67.7),
          ('l11', 68.4, 74.7), ('l12', 75.3, 78.7), ('l13', 79.4, 88.7), ('fx', 89.2, 96.7), ('v14', 97.4, 102.7), ('v15', 103.3, 107.7), ('v16', 108.3, 113.7),
          ('v17', 114.4, 119.7), ('v18', 120.8, 128.6)]
XF = 0.3  # weiche Blende an jedem Schnitt (letztes Bild der vorigen Einstellung blendet aus)
def frame(t):
    im = grade(at(t))
    for c in CUTS:
        if c <= t < c + XF: im = Image.blend(grade(f3d(int(round(c * FPS)) - 1)), im, (t - c) / XF); break
    if t < 0.6: im = ImageEnhance.Brightness(im).enhance(t / 0.6)
    for tid, a, b in LAYERS:
        e = env(t, a, b)
        if e: im = over(im, tid, e)
    return im
def _one(i):
    p = os.path.join(OUTF, f'f{i:05d}.jpg')
    if not os.path.exists(p) or os.environ.get('FORCE'): frame(i / FPS).save(p, quality=94)
def frames():
    from multiprocessing import Pool
    with Pool(int(os.environ.get('NP', '4'))) as pool: pool.map(_one, range(NREND), chunksize=8)

# ------------------------------------------------------------ Sprecher (id, Start, Tempo)
VO1 = [('h01', 0.8, 1.0), ('h02', 7.4, 1.0), ('h03', 12.4, 1.0), ('h04', 18.8, 1.0), ('h05', 26.3, 1.0), ('h06', 36.2, 1.0), ('h07', 44.2, 1.0),
       ('h08', 47.8, 1.0), ('h09', 53.3, 1.0), ('h10', 62.4, 1.0), ('h11', 68.4, 1.0), ('h19', 79.4, 1.0)]
VO2 = [('h13', 89.0, 1.1), ('h14', 97.3, 1.0), ('h15', 103.2, 1.0), ('h16', 108.2, 1.05), ('h17', 114.4, 1.0), ('h18', 121.0, 1.0)]
def vo_items(ver, brand):
    te = VER[ver]['tend']
    tail = [('09', te + 0.6, 1.0), ('10', te + 2.9, 1.1)] if brand == 's' else [('m09', te + 0.6, 1.0), ('m10', te + 2.9, 1.12)]
    return VO1 + (VO2 if ver == 'lang' else []) + tail
def vo_text():
    d = {}
    for l in open(os.path.join(ROOT, 'audio', 'vo_lines.txt'), encoding='utf-8'):
        if '|' in l: k, v = l.rstrip('\n').split('|', 1); d[k] = v
    return d
def wavdur(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)

def audio(ver, brand):
    sys.path.insert(0, os.path.join(ROOT, 'audio')); import sound
    from sound import music, ambience, add, whoosh, reverb, mix, shimmer, gate, impact
    from mix_film2 import engine
    te, L = VER[ver]['tend'], VER[ver]['L']
    sound.CH = [(36, [64, 67, 71, 76]), (45, [64, 69, 72, 76]), (41, [65, 69, 72, 77]), (43, [62, 67, 71, 74])]  # Cmaj7 · Am · Fmaj7 · G – hell, hochwertig
    mu = music(L, t_pulse=0.0, t_drop=18.0, t_break=te - 4.0, t_logo=te, bar=2.5, t_cta=te + 1.0)
    segs = [(0, 26, 'morning'), (26, 57.5, 'interior'), (57.5, 62, 'morning'), (62, 79, 'interior'), (79, 85, 'morning'), (85, 89, 'interior'), (89, 97, 'morning'),
            (97, 108, 'interior'), (108, 129, 'morning')]
    fx = ambience(L, [(a, min(b, te), k) for a, b, k in segs if a < te])
    for c in [x for x in CUTS if x < te]: add(fx, whoosh(0.5, 0.6), c - 0.25, 0.1)
    add(fx, reverb(np.stack([impact(0.7)] * 2, 1), 2.6, wet=0.35), 18.0, 0.45); add(fx, whoosh(1.4, 0.6), 17.0, 0.35)
    gate(fx, 15.5, 17.9); gate(fx, 26.0, 28.0); gate(fx, 57.5, 59.1); gate(fx, 68.2, 70.6)
    add(fx, engine(4.0), 26.6, 0.5); add(fx, engine(3.6), 58.9, 0.55); add(fx, engine(3.2), 68.0, 0.45); add(fx, engine(3.4), 79.0, 0.35)
    add(fx, shimmer(3.0), 48.0, 0.35)
    V = os.path.join(ROOT, 'audio', 'vo', 'raw_%s.wav')
    return mix(L, mu, fx, [(V % n, t, sp) for n, t, sp in vo_items(ver, brand)], os.path.join(OUTF, f'audio_{ver}_{brand}.wav'))

NAME = {'s': 'Schmacher', 'r': 'Russinov'}
def srt(ver, brand):
    tx = vo_text(); out = []
    def ts(x): h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60; return f'{h:02d}:{m:02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}'
    items = vo_items(ver, brand)
    for i, (n, t, sp) in enumerate(items, 1):
        d = wavdur(os.path.join(ROOT, 'audio', 'vo', f'raw_{n}.wav')) / sp
        nxt = items[i][1] - 0.05 if i < len(items) else 1e9
        txt = tx[n]
        if n in ('10', 'm10'): txt = '0664 1200745' if brand == 's' else '0463 203520'
        if n == 'm09': txt = 'Russinov Immobilien. Ruf jetzt an!'
        out.append(f'{i}\n{ts(t)} --> {ts(min(t + d + 0.3, nxt))}\n{txt}\n')
    p = os.path.join(EXP, f'{NAME[brand]}_Homepage-Film_{ver}.srt'); open(p, 'w', encoding='utf-8').write('\n'.join(out)); return p

def video(ver, brand):
    te, L = VER[ver]['tend'], VER[ver]['L']
    endimg = os.path.join(TT, f'end_{brand}.png')
    out = os.path.join(EXP, f'{NAME[brand]}_Homepage-Film_{ver}_16x9.mp4')
    nfr = int(round(te * FPS))
    fc = (f"[0:v]trim=end_frame={nfr},tpad=stop_mode=clone:stop_duration={L - te + 0.5:.2f}[b];[1:v]format=rgba,fade=t=in:st={te:.2f}:d=0.5:alpha=1[e];"
          f"[b][e]overlay=0:0:enable='gte(t,{te:.2f})',fade=t=out:st={L - 0.4:.2f}:d=0.4,format=yuv420p[v]")
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-framerate', '24', '-i', os.path.join(OUTF, 'f%05d.jpg'), '-loop', '1', '-t', f'{L + 0.5:.2f}', '-i', endimg,
                    '-i', os.path.join(OUTF, f'audio_{ver}_{brand}.wav'), '-filter_complex', fc, '-map', '[v]', '-map', '2:a', '-r', '24', '-c:v', 'libx264', '-preset', 'slow',
                    '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-crf', '20', '-maxrate', '7M', '-bufsize', '14M', '-c:a', 'aac', '-b:a', '192k', '-t', f'{L:.2f}', '-movflags', '+faststart', out], check=True)
    return out

def poster():  # Vorschaubild für den Video-Player der Homepage
    over(grade(at(5.0)), 'title', 1).save(os.path.join(EXP, 'Homepage-Film_Vorschaubild.jpg'), quality=92)

if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('frames', 'all'): frames()
    if w in ('audio', 'all'): [audio(v, b) for v in VER for b in 'sr']
    if w in ('srt', 'all'): [srt(v, b) for v in VER for b in 'sr']
    if w in ('video', 'all'): [video(v, b) for v in VER for b in 'sr']; poster()
    print('HOME DONE')

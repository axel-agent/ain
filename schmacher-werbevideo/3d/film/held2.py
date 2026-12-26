# Plakat-Heros „Winterabend“ mit Schneefall und Hinweis: held_winter.jpg (Tor, 9:16-Startbild), held_winterreihe.jpg (Fensterfront, 4:5)
import cv2, numpy as np
from PIL import Image, ImageDraw
import film1 as A
def mk(n, box, w, out, g, lab):
    x0, y0, x1, y1 = box; a = cv2.imread(f'{A.HERE}/fertig/{n}.jpg').astype(np.float32)[y0:y1, x0:x1] / 255; f = w / (x1 - x0); a = cv2.resize(a, None, fx=f, fy=f, interpolation=cv2.INTER_AREA); h = a.shape[0]
    l = a.mean(2, keepdims=True); a = (l + (a - l) * 1.12).clip(0, 9) ** .88 * g; a = np.where(a > .8, .8 + .2 * np.tanh((a - .8) / .2), a); r = np.random.default_rng(3); lay = np.zeros((h, w), np.float32)
    for k, s, al in ((260, 1.6, .6), (60, 3.0, .55), (8, 8, .28)):
        q = np.zeros((h, w), np.float32)
        for _ in range(k): cv2.circle(q, (int(r.random() * w), int(r.random() * h)), max(1, int(s * (1 + r.random()))), float(.5 + .5 * r.random()), -1, cv2.LINE_AA)
        lay = np.maximum(lay, cv2.GaussianBlur(q, (0, 0), s * .45) * al)
    a = a * (1 - lay[..., None]) + np.array([.95, .9, .87]) * lay[..., None]; p = Image.fromarray((a[..., ::-1].clip(0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(p, 'RGBA'); x, y = lab
    d.rounded_rectangle([x, y, x + 510, y + 47], 12, fill=(0, 0, 0, 150)); d.text((x + 255, y + 24), 'Visualisierung auf Basis echter Fotos', font=A.F('SemiBold', 27), fill='white', anchor='mm'); p.save(f'{A.HERE}/fertig/{out}.jpg', quality=94)
mk('tor_w1', (60, 1080, 1848, 2740), 1294, 'held_winter', 1.22, (744, 155)); mk('buero_w1', (900, 60, 3700, 1848), 1294, 'held_winterreihe', 1.25, (744, 155))

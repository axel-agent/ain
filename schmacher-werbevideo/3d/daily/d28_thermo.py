# Wärmebild-Look (Falschfarben „Iron“) für echte Fotos
import numpy as np
from PIL import Image, ImageFilter
STOPS = [(0.0, (8, 4, 30)), (0.18, (40, 20, 120)), (0.34, (110, 20, 150)), (0.52, (200, 30, 90)), (0.68, (240, 90, 20)), (0.84, (255, 190, 30)), (1.0, (255, 252, 220))]
def iron(h):
    h = np.clip(h, 0, 1); out = np.zeros(h.shape + (3,), np.float32)
    for (a, ca), (b, cb) in zip(STOPS, STOPS[1:]):
        m = (h >= a) & (h <= b); k = ((h - a) / (b - a))[m][:, None]
        out[m] = np.array(ca) * (1 - k) + np.array(cb) * k
    return out
def heat(im, kind):
    a = np.asarray(im.convert('RGB'), np.float32) / 255; h, w = a.shape[:2]
    lum = a.mean(2); yy = np.mgrid[0:h, 0:w][0] / h
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    red = np.clip((r - np.maximum(g, b)) * 3.0, 0, 1)                       # rote Heizrohre
    if kind == 'out':  H = 0.06 + 0.40 * lum ** 1.3
    elif kind == 'pipes': H = 0.30 + 0.15 * lum + 0.55 * red + 0.12 * np.clip((yy - 0.45) * 2, 0, 1)
    else: H = 0.28 + 0.18 * lum + 0.40 * np.clip((yy - 0.55) * 2.2, 0, 1) ** 0.8   # Boden warm
    blue = np.clip((b - r) * 2.5, 0, 1); H = H - 0.12 * blue * (yy < 0.5)          # Himmel/Fenster kalt
    Hi = Image.fromarray((np.clip(H, 0, 1) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(w / 250))
    return np.asarray(Hi, np.float32) / 255
def thermo(im, kind):
    H = heat(im, kind); col = iron(H)
    g = np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(2.2)).filter(ImageFilter.FIND_EDGES), np.float32) / 255  # Konturen (MSX-artig)
    col = col + 70 * np.clip((g - 0.02) * 9, 0, 1)[..., None]
    return Image.fromarray(np.clip(col, 0, 255).astype('uint8'))

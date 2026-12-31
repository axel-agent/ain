# Bauplan-Look: Kantenbild weiß auf Blueprint-Blau, schrittweise gezeichnet
import numpy as np
from PIL import Image, ImageFilter
BLUE = np.array([22, 66, 124], np.float32); GRID = np.array([60, 110, 170], np.float32)
def edges(im):
    g = np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(1.4)), np.float32)
    gx = np.zeros_like(g); gy = np.zeros_like(g); gx[:, 1:-1] = g[:, 2:] - g[:, :-2]; gy[1:-1] = g[2:] - g[:-2]
    m = np.hypot(gx, gy); m = np.clip((m - 10) / 28, 0, 1)
    return m
def paper(w, h, step=54):
    a = np.ones((h, w, 3), np.float32) * BLUE
    yy, xx = np.mgrid[0:h, 0:w]; v = ((xx % step) < 2) | ((yy % step) < 2); a[v] = GRID
    v2 = ((xx % (step * 5)) < 3) | ((yy % (step * 5)) < 3); a[v2] = GRID * 1.12
    r = np.random.default_rng(3).normal(0, 4, (h, w, 1)); a += r
    return a
def order_map(w, h, seed=1):
    r = np.random.default_rng(seed); n = Image.fromarray((r.random((h // 40 + 2, w // 40 + 2)) * 255).astype('uint8')).resize((w, h), Image.BICUBIC)
    n = np.asarray(n, np.float32) / 255
    yy = np.mgrid[0:h, 0:w][0] / h
    return np.clip(0.55 * n + 0.45 * yy, 0, 1)
class BP:
    def __init__(self, im, seed=1):
        self.color = np.asarray(im.convert('RGB'), np.float32); h, w = self.color.shape[:2]
        self.e = edges(im); self.p = paper(w, h); self.R = order_map(w, h, seed); self.w, self.h = w, h
    def draw(self, p, cr=0.0, cx=None, cy=None):
        """p: Zeichen-Fortschritt 0..1, cr: Farb-Radius-Fortschritt 0..1 (Kreis ab cx,cy)"""
        m = np.clip((p * 1.15 - self.R) / 0.06, 0, 1) * self.e
        bp = self.p * (1 - m[..., None]) + np.array([245, 248, 255], np.float32) * m[..., None]
        if cr > 0:
            cx = self.w / 2 if cx is None else cx; cy = self.h / 2 if cy is None else cy
            yy, xx = np.mgrid[0:self.h, 0:self.w]; d = np.hypot(xx - cx, yy - cy); R = cr * np.hypot(self.w, self.h)
            k = np.clip((R - d) / 140, 0, 1)[..., None]
            col = self.color * (1 - 0.35 * m[..., None] * (1 - k))
            bp = bp * (1 - k) + col * k
        return Image.fromarray(np.clip(bp, 0, 255).astype('uint8'))

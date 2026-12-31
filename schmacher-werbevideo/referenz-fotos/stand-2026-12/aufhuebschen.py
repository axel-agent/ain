#!/usr/bin/env python3
"""Baustellenfotos aufhübschen: grauen Himmel durch Abendhimmel ersetzen, Farben/Kontrast,
Boden abdunkeln, Vignette, Hochskalieren. Aufruf: python3 aufhuebschen.py [stimmung]
stimmung: blau (Standard) | sunset"""
import cv2, numpy as np, glob, os, sys

MOOD = sys.argv[1] if len(sys.argv) > 1 else 'blau'
SRC, DST = '.', 'aufgehuebscht'
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def sky_mask(img):
    h, w = img.shape[:2]
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    edges = cv2.Laplacian(cv2.GaussianBlur(gray, (5, 5), 0), cv2.CV_32F)
    tex = cv2.GaussianBlur(np.abs(edges), (9, 9), 0)
    cand = ((hsv[..., 2] > 175) & (hsv[..., 1] < 70) & (((hsv[..., 0] > 85) & (hsv[..., 0] < 130)) | (hsv[..., 1] < 30)) & (tex < 3.0)).astype(np.uint8)
    cand = cv2.morphologyEx(cand, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab = cv2.connectedComponents(cand)
    keep = set(np.unique(lab[0:3, :])) - {0}
    # auch Flächen, die oben links/rechts den Rand berühren
    keep |= set(np.unique(lab[: h // 3, 0])) - {0}
    keep |= set(np.unique(lab[: h // 3, -1])) - {0}
    m = np.isin(lab, list(keep)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    # Löcher füllen
    inv = (1 - m).astype(np.uint8)
    n2, lab2 = cv2.connectedComponents(inv)
    for i in range(1, n2):
        comp = lab2 == i
        ys, xs = np.where(comp)
        if ys.max() < h * 0.6 and comp.sum() < h * w * 0.01:
            m[comp] = 1
    m = cv2.dilate(m, np.ones((5, 5), np.uint8))  # Kantensaum mitnehmen (sonst heller Halo)
    m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.5)
    return np.clip(m, 0, 1)


def make_sky(h, w, horizon):
    y = np.linspace(0, 1, h)[:, None]
    t = np.clip(y / max(horizon, 0.05), 0, 1) ** 1.3
    if MOOD == 'sunset':
        top, mid, low = np.array([95, 55, 40]), np.array([150, 110, 120]), np.array([120, 185, 250])
    else:
        top, mid, low = np.array([170, 105, 45]), np.array([225, 175, 120]), np.array([235, 225, 220])
    a = np.clip(t * 2, 0, 1)[..., None]
    b = np.clip(t * 2 - 1, 0, 1)[..., None]
    col = top * (1 - a) + mid * a
    col = col * (1 - b) + low * b
    sky = np.broadcast_to(col, (h, w, 3)).astype(np.float32).copy()
    # weiche Wolken
    rng = np.random.default_rng(7)
    cl = np.zeros((h, w), np.float32)
    for s, amp in [(8, 1.0), (16, 0.5), (40, 0.25)]:
        nz = rng.random((max(2, h // (h // s)), max(2, w // (h // s)))).astype(np.float32)
        nz = cv2.resize(nz, (w, h), interpolation=cv2.INTER_CUBIC)
        cl += amp * nz
    cl = cv2.GaussianBlur(cl / 1.75, (0, 0), h / 35)
    cl = np.clip((cl - 0.5) * 2.2, 0, 1) * (1 - t * 0.6)
    cl = cl[..., None]
    cloud = np.array([245, 245, 250]) if MOOD != 'sunset' else np.array([170, 190, 245])
    sky = sky * (1 - 0.55 * cl) + cloud * 0.55 * cl
    return sky


def grade(img, sky_m):
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    l = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(l)
    lab = cv2.merge([l, a, b])
    out = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR).astype(np.float32)
    hsv = cv2.cvtColor(out.astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.35, 0, 255)
    out = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
    # leicht warm
    warm = np.array([0.95, 1.0, 1.07]) if MOOD != 'sunset' else np.array([0.88, 0.98, 1.12])
    out *= warm
    # S-Kurve
    x = out / 255
    out = 255 * (x - 0.6 * x * (1 - x) * (1 - 2 * x))
    return np.clip(out, 0, 255)


def process(path):
    img = cv2.imread(path)
    h, w = img.shape[:2]
    m = sky_mask(img)
    rows = np.where(m.mean(axis=1) > 0.05)[0]
    horizon = (rows.max() / h) if len(rows) else 0.4
    sky = make_sky(h, w, horizon)
    g = grade(img, m)
    mm = m[..., None]
    out = g * (1 - mm) + sky * mm
    # Licht auf der Fassade: sanfter warmer Verlauf von oben links
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    glow = np.exp(-(((xx / w - 0.2) ** 2) + ((yy / h - 0.25) ** 2)) / 0.25)[..., None]
    out = out * (1 + 0.06 * glow * (1 - mm))
    # Boden (unteres Drittel) etwas abdunkeln
    floor = np.clip((yy / h - 0.72) / 0.28, 0, 1)[..., None]
    out = out * (1 - 0.35 * floor)
    # Vignette
    r = np.sqrt(((xx / w - 0.5) * 1.2) ** 2 + ((yy / h - 0.5)) ** 2)
    out = out * (1 - 0.35 * np.clip(r - 0.35, 0, 1)[..., None] ** 1.2)
    out = np.clip(out, 0, 255).astype(np.uint8)
    # 2x hochskalieren + Schärfen
    out = cv2.resize(out, (w * 2, h * 2), interpolation=cv2.INTER_LANCZOS4)
    bl = cv2.GaussianBlur(out, (0, 0), 1.6)
    out = cv2.addWeighted(out, 1.45, bl, -0.45, 0)
    name = os.path.splitext(os.path.basename(path))[0]
    dst = f'{DST}/{name}_{MOOD}.jpg'
    cv2.imwrite(dst, out, [cv2.IMWRITE_JPEG_QUALITY, 92])
    pass  # Maske bei Bedarf speichern
    print(dst)


for p in sorted(glob.glob(f'{SRC}/*.jpg')):
    process(p)

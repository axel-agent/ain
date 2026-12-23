# Macht aus echten Baustellenfotos die FERTIGE Halle (Gebäude unverändert, nur Boden/Vorplatz + Baustellen-Kram).
# Ergebnis ist eine bearbeitete Aufnahme -> immer als „Visualisierung auf Basis echter Fotos“ kennzeichnen, nie als „Echtes Foto“.
# Koordinaten in 700x1515; Arbeitsgröße 1294x2800. Modelle: MODELS=/pfad (lama.onnx = opencv/inpainting_lama von Hugging Face)
import sys, os, numpy as np, cv2
SRC = os.environ.get('SRC', '/tmp/claude-0/s/264913237526/scratchpad/src'); MODELS = os.environ.get('MODELS', '/tmp/claude-0/s/264913237526/scratchpad/models')
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'fertig'); os.makedirs(OUT, exist_ok=True)
S = {
 'front': dict(src='20261215_142439', kind='asphalt', hz=905, vx=900,
    top=[(0,872),(226,875),(390,880),(664,885),(700,887)],
    rm=[(300,728,320,752),(676,855,700,892)]),
 'tor': dict(src='20261124_115036', kind='asphalt', hz=800, vx=470, sky=1,
    top=[(0,931),(165,932),(222,935),(614,938),(700,940)],
    rm=[(232,750,328,890),(536,912,594,962),(648,838,700,945)]),
 'halle': dict(src='20261215_144400', kind='concrete', hz=640, vx=500,
    top=[(0,794),(60,781),(200,746),(370,712),(570,711),(652,709),(654,772),(690,777),(700,784)],
    rm=[(118,640,207,765),(0,712,58,790),(638,625,656,745),(664,735,682,794),(376,676,470,703),(472,670,562,703)]),
 'mitte': dict(src='20261215_144345', kind='concrete', hz=730, vx=470,
    top=[(0,889),(35,880),(258,804),(478,805),(545,805),(568,793),(672,884),(674,908),(700,918)],
    rm=[(0,728,84,888),(652,730,676,850),(262,772,380,800),(384,738,476,794)]),
 'galerie': dict(src='20261215_144554', kind='concrete', hz=690, vx=330,
    top=[(0,790),(66,766),(275,751),(322,748),(345,748),(512,800),(522,806),(548,812),(700,862)],
    rm=[(36,712,92,770),(64,712,190,748),(192,694,270,744),(504,696,521,800),(30,755,64,900)]),
 'innen': dict(src='20261215_144508', kind='concrete', hz=640, vx=250,
    top=[(0,664),(105,654),(390,654),(418,651),(490,652),(502,661),(600,672),(700,682)],
    rm=[(592,556,618,676),(682,598,700,684)]),
 'buero': dict(src='20261215_142522', kind='asphalt', hz=1290, vx=3700, k=1,
    top=[(0,1762),(430,1722),(870,1676),(1980,1531),(2140,1520),(2640,1460),(3000,1414),(3600,1362),(4000,1350)], rm=[(1085,1020,1150,1070)]),
 'oben': dict(src='20261124_154200', k=1, rm=[(1015,1025,1474,1175),(1300,1000,1476,1085),[(1626,985),(1880,972),(2752,940),(2752,1160),(1626,1322)]]),
}
rng = np.random.default_rng(5)
_net = None
def lama(im, box, extra=None):
    """Rechteck (Arbeits-Pixel) ausbessern"""
    global _net
    if _net is None:
        import onnxruntime as ort; _net = ort.InferenceSession(os.path.join(MODELS, 'lama.onnx'), providers=['CPUExecutionProvider'])
    H, W = im.shape[:2]; pg = None
    if isinstance(box, np.ndarray): pg = box; box = [*box.min(0), *box.max(0)]
    x0, y0, x1, y1 = map(int, box); s = int(max(x1 - x0, y1 - y0) * 2.4); s = min(max(s, 256), W, H); cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    X = int(np.clip(cx - s // 2, 0, W - s)); Y = int(np.clip(cy - s // 2, 0, H - s)); c = im[Y:Y + s, X:X + s]
    m = np.zeros((s, s), np.uint8); m[max(0, y0 - Y):y1 - Y, max(0, x0 - X):x1 - X] = 255
    if pg is not None: m[:] = 0; cv2.fillPoly(m, [np.int32(pg - [X, Y])], 255)
    a = cv2.resize(c, (512, 512), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; mm = (cv2.resize(m, (512, 512)) > 0).astype(np.float32)
    n = [i.name for i in _net.get_inputs()]; o = _net.run(None, {n[0]: a.transpose(2, 0, 1)[None], n[1]: mm[None, None]})[0][0].transpose(1, 2, 0)
    if o.max() <= 2: o = o * 255
    o = cv2.resize(o, (s, s), interpolation=cv2.INTER_CUBIC).clip(0, 255); g = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 2.5)[..., None]
    im[Y:Y + s, X:X + s] = (c * (1 - g) + o * g).astype(np.uint8)
def noise(u, v, seed):
    r = np.random.default_rng(seed).random((256, 256)).astype(np.float32); r = np.pad(r, ((0, 1), (0, 1)), 'wrap')
    return cv2.remap(r, np.mod(u, 256).astype(np.float32), np.mod(v, 256).astype(np.float32), cv2.INTER_LINEAR) - 0.5
def fbm(u, v, seed, n=4): return sum(noise(u * 2 ** k, v * 2 ** k, seed + k) / 1.7 ** k for k in range(n))
def run(name):
    c = S[name]; K = c.get('k', 1294 / 700); im = cv2.imread(os.path.join(SRC, c['src'] + '.png')); H, W = im.shape[:2]
    for b in c['rm']: lama(im, np.array(b) if isinstance(b, list) else [int(round(q * K)) for q in b])
    if 'top' not in c: cv2.imwrite(os.path.join(OUT, name + '.jpg'), im, [1, 95]); print(name, 'ok'); return
    im = im.astype(np.float32); P = np.array(c['top'], np.float32) * K; xs = np.arange(W); yb = np.interp(xs, P[:, 0], P[:, 1]).astype(np.float32)
    SS = 2; poly = np.vstack([P, [[W, H], [0, H]]]); mk = np.zeros((H * SS, W * SS), np.uint8); cv2.fillPoly(mk, [np.int32(poly * SS)], 255)
    M = cv2.resize(mk, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32); hz = c['hz'] * K if c['hz'] * K < yb.min() - 60 else yb.min() - 130
    z = 900.0 / np.maximum(Y - hz, 12); u = (X - c['vx'] * K) * z / 900 * 3; v = z * 3      # Bodenebene (~Meter)
    d = np.maximum(Y - yb[None], 0)
    # echtes Licht: Helligkeit des Original-Bodens stark geglättet (nur innerhalb des Bodens)
    lum = im.mean(2); w = M[..., 0]; q = 90
    L = cv2.GaussianBlur(np.minimum(lum, 215) * w, (0, 0), q) / (cv2.GaussianBlur(w, (0, 0), q) + 1e-3); L = L / np.median(L[w > .5]); L = np.clip(L, .5, 1.6) ** (0.45 if c['kind'] == 'concrete' else 0.3)
    fade = np.clip(1.6 / z, 0, 1)                                                         # feine Körnung nur im Nahbereich
    if c['kind'] == 'concrete':
        base = np.array([168, 172, 174], np.float32); t = 1 + 0.055 * fbm(u * 1.3, v * 1.3, 11) + 0.04 * fbm(u * 9, v * 9, 31) * np.clip(4 / z, 0, 1) + 0.035 * rng.standard_normal((H, W)).astype(np.float32) * fade
        fl = base * (t * L)[..., None]
        my = np.clip(2 * yb[None] - Y, 0, H - 1); ref = cv2.remap(im, X, my, cv2.INTER_LINEAR)                # Spiegelung an der Wandkante
        r1 = cv2.GaussianBlur(ref, (0, 0), sigmaX=7, sigmaY=16); r2 = cv2.GaussianBlur(ref, (0, 0), sigmaX=22, sigmaY=60); g = np.clip(d / 420, 0, 1)[..., None]; ref = r1 * (1 - g) + r2 * g
        fr = (0.46 * np.exp(-d / 520) + 0.10)[..., None] * (1 + 0.25 * fbm(u * 2, v * 2, 51))[..., None]
        fl = fl * (1 - fr) + ref * fr * 1.06
    else:
        base = np.array([92, 89, 86], np.float32); g1 = rng.standard_normal((H, W)).astype(np.float32); g2 = cv2.resize(rng.standard_normal((H // 3 + 1, W // 3 + 1)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
        nah = np.clip((Y - yb.max()) / (H - yb.max()), 0, 1); gr = g1 * (.10 - .04 * nah) + g2 * .12 * nah
        t = 1 + 0.10 * fbm(u * .8, v * .8, 11) + 0.06 * fbm(u * 5, v * 5, 31) * np.clip(4 / z, 0, 1) + gr * np.clip(.35 + nah * 1.2, 0, 1)
        fl = base * (t * L)[..., None]; fl *= (1.18 - .22 * nah)[..., None]
        k = np.clip(1 - np.abs(d - 15) / 11, 0, 1)[..., None]; k = np.minimum(1, k * 3)                                     # heller Randstein entlang der Fassade
        fl = fl * (1 - k * .8) + np.array([150, 154, 157], np.float32) * (1 + .05 * g1[..., None]) * k * .8
    ao = 1 - 0.38 * np.exp(-d / 14) - 0.10 * np.exp(-d / 70); fl *= ao[..., None]
    out = im * (1 - M) + fl * M
    if c.get('sky'):                                                                       # Wolken bleiben, Himmel freundlicher
        hsv = cv2.cvtColor(im.clip(0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV); s = np.zeros((H, W), np.float32)
        roof = np.interp(xs, [0, 320 * K, 700 * K], [378 * K, 345 * K, 301 * K]); s[Y < roof[None] - 1] = 1; s = cv2.GaussianBlur(s, (0, 0), 1.2)[..., None]
        b = im.mean(2, keepdims=True) / 255; cl = np.clip((b - .74) / .2, 0, 1); g = (Y / (378 * K))[..., None].clip(0, 1); blue = np.array([205, 130, 62]) * (1 - g) + np.array([232, 188, 138]) * g
        out = out * (1 - s) + (blue * (1 - cl) + np.array([250, 247, 243]) * cl) * s
    out = out.clip(0, 255).astype(np.uint8); cv2.imwrite(os.path.join(OUT, name + '.jpg'), out, [1, 95]); print(name, 'ok', flush=True)
if __name__ == '__main__':
    for n in (sys.argv[1:] or S): run(n)

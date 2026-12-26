# Macht aus echten Baustellenfotos die FERTIGE Halle (Gebäude unverändert, nur Boden/Vorplatz + Baustellen-Kram).
# Ergebnis ist eine bearbeitete Aufnahme -> immer als „Visualisierung auf Basis echter Fotos“ kennzeichnen, nie als „Echtes Foto“.
# Koordinaten in 700x1515; Arbeitsgröße 1848x4000 (volle Auflösung). Modelle: MODELS=/pfad (lama.onnx = opencv/inpainting_lama von Hugging Face)
import sys, os, numpy as np, cv2
SRC = os.environ.get('SRC', '/tmp/claude-0/s/264913237526/scratchpad/src'); MODELS = os.environ.get('MODELS', '/tmp/claude-0/s/264913237526/scratchpad/models')
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'fertig'); os.makedirs(OUT, exist_ok=True)
S = {
 'front': dict(src='20261215_142439', kind='asphalt', hz=781, vx=900,
    top=[(0,872),(226,875),(390,880),(664,885),(700,887)],
    rm=[(300,728,320,752),(676,855,700,892),(300,735,322,750)]),
 'tor': dict(src='20261124_115036', kind='asphalt', hz=779, vx=470, sky=1,
    top=[(0,931),(165,932),(222,935),(614,938),(700,940)],
    rm=[(232,750,328,890),(536,912,594,962),(648,838,700,945)]),
 'halle': dict(src='20261215_144400', kind='concrete', hz=626, vx=500,
    top=[(0,794),(60,781),(200,746),(370,712),(570,711),(652,709),(654,772),(690,777),(700,784)],
    rm=[(118,640,207,765),(0,712,58,790),(638,625,656,745),(664,735,682,794),(374,688,572,708),(505,640,522,700),(480,672,502,698),(664,735,682,794)]),
 'mitte': dict(src='20261215_144345', kind='concrete', hz=724, vx=470,
    top=[(0,889),(35,880),(258,804),(478,805),(545,805),(568,793),(672,884),(674,908),(700,918)],
    rm=[(0,728,84,888),(652,730,676,850),(262,772,480,801),(376,758,412,790),(404,735,430,790),(560,770,572,792)]),
 'galerie': dict(src='20261215_144554', kind='concrete', hz=675, vx=330,
    top=[(0,790),(66,766),(275,751),(322,748),(345,748),(512,800),(522,806),(548,812),(700,862)],
    rm=[(36,712,92,770),(60,732,274,756),(186,712,234,744),(504,696,521,800),(504,696,521,800),(30,755,64,900)],
    fill=[((215,488),[(187,513),(322,529),(322,556),(187,543)]),((360,520),[(337,532),(352,535),(352,545),(364,549),(428,553),(446,561),(446,567),(337,556)]),((360,520),[(458,563),(472,567),(472,570),(458,569)]),((140,495),[(100,555),(111,533),(119,535),(167,540),(159,529),(165,519),(171,519),(172,561)])]),
 'innen': dict(src='20261215_144508', kind='concrete', hz=548, vx=250,
    top=[(0,664),(105,654),(390,654),(418,651),(490,652),(502,661),(600,672),(700,682)],
    rm=[(592,556,618,676),(682,598,700,684)]),
 'buero': dict(src='20261215_142522', kind='asphalt', hz=1215, vx=3700, k=1,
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
def ton(im, c):
    """Architekturfoto-Entwicklung: Weißabgleich, Schatten öffnen, Lichter halten, Mikrokontrast"""
    x = im / 255 * (np.array([1.09, 1.0, .955], np.float32) if c['kind'] == 'concrete' else np.array([.97, 1.0, 1.03], np.float32)); H, W = x.shape[:2]
    l = np.log(x.mean(2) + .02); s = cv2.resize(l, (W // 4, H // 4), interpolation=cv2.INTER_AREA); r = 61; b = lambda a: cv2.blur(a, (r, r)); m = b(s); va = b(s * s) - m * m; a = va / (va + .06); A = cv2.resize(b(a), (W, H)); B = cv2.resize(b(m - a * m), (W, H)); base = A * l + B
    z = np.log(.60 if c['kind'] == 'concrete' else .40); gain = np.where(base < z, (z - base) * (.50 if c['kind'] == 'concrete' else .34), (z - base) * .22); o = z * 0 + base + gain + (l - base) * 1.12
    x = x * np.exp(o - l)[..., None]; x = np.where(x > .8, .8 + .2 * np.tanh((x - .8) / .2), x); return (x.clip(0, 1) * 255).astype(np.float32)
def run(name):
    c = S[name]; K = c.get('k', 1848 / 700); im = cv2.imread(os.path.join(SRC, c['src'] + '.png')); H, W = im.shape[:2]
    for b in c['rm']: lama(im, np.array(b) if isinstance(b, list) else [int(round(q * K)) for q in b])
    if 'top' not in c: im = cv2.fastNlMeansDenoisingColored(im, None, 4, 6, 5, 15); im = (255 * (ton(im.astype(np.float32), dict(kind='concrete')) / 255) ** .72 * np.array([.92, 1, 1.05])).clip(0, 255).astype(np.uint8); cv2.imwrite(os.path.join(OUT, name + '.jpg'), im, [1, 95]); print(name, 'ok'); return
    for (sx, sy), pg in c.get('fill', []):                                                                # Holzstapel hinter dem Geländer -> Wandfarbe
        x_, y_ = int(sx * K), int(sy * K); col = im[y_ - 12:y_ + 12, x_ - 12:x_ + 12].reshape(-1, 3).mean(0); m_ = np.zeros((H, W), np.uint8); cv2.fillPoly(m_, [np.int32(np.array(pg) * K)], 255); m_ = cv2.GaussianBlur(m_.astype(np.float32) / 255, (0, 0), 1)[..., None]
        im = (im * (1 - m_) + (col + rng.standard_normal((H, W, 1)) * 2.5) * m_).clip(0, 255).astype(np.uint8)
    im = ton(im.astype(np.float32), c); P = np.array(c['top'], np.float32) * K; xs = np.arange(W); yb = np.interp(xs, P[:, 0], P[:, 1]).astype(np.float32); q = W / 1294 if W < 2000 else 1.3
    poly = np.vstack([P, [[W, H], [0, H]]]); mk = np.zeros((H * 2, W * 2), np.uint8); cv2.fillPoly(mk, [np.int32(poly * 2)], 255); M = cv2.resize(mk, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32); D = np.maximum(Y - c['hz'] * K, 20); f = 1848.
    u = (X - c['vx'] * K) * 3 / D; v = f * 3 / D; px = 3 * f / D ** 2                                   # Bodenebene; px = Bodenlänge je Bildpixel (für Texturausblendung)
    d = np.maximum(Y - yb[None], 0) / q
    def tex(fr, seed): return noise(u * fr, v * fr, seed) * 2 * np.clip(1.6 - 2.2 * px * fr, 0, 1)      # feine Textur verschwindet in der Ferne statt zu flimmern
    lum = im.mean(2); w = cv2.resize(M[..., 0], (W // 4, H // 4)); l4 = cv2.resize(np.minimum(lum, 235), (W // 4, H // 4), interpolation=cv2.INTER_AREA); L = cv2.GaussianBlur(l4 * w, (0, 0), 34) / (cv2.GaussianBlur(w, (0, 0), 34) + 1e-3)
    L = cv2.resize(L, (W, H), interpolation=cv2.INTER_LINEAR); L = np.clip(L / np.median(L[M[..., 0] > .5]), .6, 1.5) ** (.35 if c['kind'] == 'concrete' else .2)
    if c['kind'] == 'concrete':                                                                           # geglätteter, heller Industrieboden
        t = 1 + .035 * tex(.8, 11) + .02 * tex(3.3, 12) + .015 * tex(11, 13) + .02 * tex(42, 14) + .035 * tex(130, 15) - .10 * np.clip(tex(70, 16) - .72, 0, 1) * 3
        fl = np.array([186, 189, 190], np.float32) * (t * L)[..., None]
        ref = cv2.remap(im, X, np.clip(2 * yb[None] - Y, 0, H - 1).astype(np.float32), cv2.INTER_LINEAR); lv = [cv2.GaussianBlur(ref, (0, 0), sigmaX=a * q, sigmaY=b * q) for a, b in [(1.6, 4), (5, 13), (15, 42)]]
        g = np.clip(d / 260, 0, 1)[..., None]; h = np.clip((d - 200) / 420, 0, 1)[..., None]; ref = (lv[0] * (1 - g) + lv[1] * g) * (1 - h) + lv[2] * h
        fr = ((.50 * np.exp(-d / 420) + .10) * (1 + .12 * tex(2.2, 51)))[..., None]; fl = fl * (1 - fr) + ref * fr * 1.05
    else:                                                                                                 # frischer Asphalt mit Gesteinskörnung
        st = tex(120, 33); t = 1 + .05 * tex(.5, 11) + .05 * tex(55, 32) + .20 * st + .22 * tex(230, 34) + .55 * np.clip(tex(90, 35) - .74, 0, 1)
        fl = np.array([84, 81, 79], np.float32) * (t * L)[..., None]; fl *= (1.12 - .14 * np.clip(d / 1200, 0, 1))[..., None]
    ao = 1 - .42 * np.exp(-d / 7) - .14 * np.exp(-d / 55); fl *= ao[..., None]
    out = im * (1 - M) + fl * M
    if c.get('sky'):                                                                       # Wolken bleiben, Himmel freundlicher
        hsv = cv2.cvtColor(im.clip(0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV); s = np.zeros((H, W), np.float32)
        roof = np.interp(xs, [0, 320 * K, 700 * K], [378 * K, 345 * K, 301 * K]); s[Y < roof[None] - 1] = 1; s = cv2.GaussianBlur(s, (0, 0), 1.2)[..., None]
        b = im.mean(2, keepdims=True) / 255; cl = .82 * np.clip((b - .80) / .2, 0, 1) ** 1.6; g = (Y / (378 * K))[..., None].clip(0, 1); blue = np.array([205, 130, 62]) * (1 - g) + np.array([232, 188, 138]) * g
        out = out * (1 - s) + (blue * (1 - cl) + np.array([250, 247, 243]) * cl) * s
    if name == 'tor':
        q_ = np.zeros((H, W), np.uint8); cv2.fillPoly(q_, [np.int32(np.array([(222, 545), (596, 519), (600, 937), (224, 935)]) * K)], 255); q_ = cv2.GaussianBlur(q_.astype(np.float32) / 255, (0, 0), 2)[..., None]
        inn = out / 255; k_ = inn.clip(0, 1) ** .62; k_ = k_ + .22 * (k_ * k_ * (3 - 2 * k_) - k_) * 2 - .02; tag = 255 * k_.clip(0, 1); day = out * (1 - q_) + tag * q_
        g = (Y / (378 * K))[..., None].clip(0, 1); sky = np.array([92, 50, 26]) * (1 - g) + np.array([138, 122, 138]) * g + np.array([-10, 40, 90]) * g ** 3 * .8; sky += (out - cv2.GaussianBlur(out, (0, 0), 60)) * .12
        ext = (out / 255).clip(0, 1) ** 1.25 * np.array([.50, .36, .30]) * 255; nt = ext * (1 - s) + sky * s
        warm = 255 * (k_.clip(0, 1) ** .84 * np.array([.70, .93, 1.12])).clip(0, 1); nt = nt * (1 - q_) + warm * q_
        cx = 412 * K; e = np.exp(-((X - cx) / (260 * K + (Y - 937 * K).clip(0) * .5)) ** 2) * np.exp(-(Y - 937 * K).clip(0) / (260 * K)) * (Y > 930 * K); spill = cv2.GaussianBlur(e.astype(np.float32), (0, 0), 8)[..., None] * M
        nt = nt + out * spill * np.array([.45, .85, 1.15]) * 1.0
        gl = cv2.GaussianBlur(cv2.resize((warm * q_).astype(np.float32), (W // 8, H // 8)), (0, 0), 22); nt = nt + cv2.resize(gl, (W, H)) * .22 * (1 - q_)
        cv2.imwrite(os.path.join(OUT, 'abend.jpg'), nt.clip(0, 255).astype(np.uint8), [1, 95]); out = day
    out = out.clip(0, 255).astype(np.uint8); cv2.imwrite(os.path.join(OUT, name + '.jpg'), out, [1, 95]); print(name, 'ok', flush=True)
if __name__ == '__main__':
    for n in (sys.argv[1:] or S): run(n)

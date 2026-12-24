# Winterabend-Fassungen der fertigen Bilder: Schnee am Vorplatz, blaue Stunde, Licht aus (w0) / an (w1). Gebäude unverändert.
# python3 winter.py  ->  fertig/{front,buero}_w0/_w1.jpg, tor_w1.jpg, {halle,mitte,galerie,innen}_n.jpg
import sys, os, numpy as np, cv2
import fertig as Z
K = 1848 / 700; P = lambda n: os.path.join(Z.OUT, n)
def soft(poly, sh, s=1.2):
    m = np.zeros(sh[:2], np.uint8); cv2.fillPoly(m, [np.int32(p) for p in poly], 255); return cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), s)[..., None]
def geo(name, sh):
    c = Z.S[name]; k = c.get('k', K); H, W = sh[:2]; T = np.array(c['top'], np.float32) * k; yb = np.interp(np.arange(W), T[:, 0], T[:, 1]).astype(np.float32)
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32); D = np.maximum(Y - c['hz'] * k, 20); u = (X - c['vx'] * k) * 3 / D; v = 1848. * 3 / D; return X, Y, yb, D, u, v
def schnee(name, sh, tracks=()):
    """geschlossene Schneedecke auf der Bodenebene (BGR 0..1, Abendblau), Reifenspuren optional; dazu Bodenmaske"""
    X, Y, yb, D, u, v = geo(name, sh); px = 3 * 1848. / D ** 2; H, W = sh[:2]
    def tx(f, s): return Z.noise(u * f, v * f, s) * 2 * np.clip(1.6 - 2.2 * px * f, 0, 1)
    h = .045 * tx(.35, 1) + .035 * tx(1.1, 2) + .03 * tx(3.1, 3); g = .05 * tx(40, 4) + .06 * tx(110, 5)
    t = np.zeros((H, W), np.float32)
    for c in tracks:
        w = u - c + .03 * tx(.8, 9); a = np.exp(-(w / .115) ** 4); t = np.maximum(t, a * (.86 + .14 * np.sin(v * 60 + np.abs(w) * 40) * np.clip(1.6 - px * 40, 0, 1)) * np.clip(1.25 + tx(2.4, 7), .4, 1)); g = g + .10 * np.exp(-((np.abs(w) - .17) / .04) ** 2)
    s = np.array([.60, .47, .385], np.float32) * (1 + h + g)[..., None]; s = s * (1 - .30 * t[..., None]); far = np.clip((D / (H * .5)), 0, 1)[..., None]; s = s * (.86 + .22 * far)
    sp = np.clip(tx(160, 6) - .86, 0, 1) * 2.2; s = s + sp[..., None] * .5; d = np.maximum(Y - yb[None], 0)
    s *= (1 - .30 * np.exp(-d / 9) - .16 * np.exp(-d / 70))[..., None]
    drift = 14 + 9 * np.interp(np.arange(W), np.arange(0, W, 90), np.random.default_rng(3).random(len(np.arange(0, W, 90)))); M = np.clip(Y - (yb - drift * .55)[None] + .5, 0, 1); return s, cv2.GaussianBlur(M, (0, 0), 1.5)[..., None]
def himmel(sh, y1):
    g = (np.mgrid[0:sh[0], 0:sh[1]][0] / y1).clip(0, 1)[..., None].astype(np.float32); s = np.array([.36, .215, .135]) * (1 - g) + np.array([.62, .47, .40]) * g
    n = cv2.resize(np.random.default_rng(2).random((9, 6)).astype(np.float32), (sh[1], sh[0]), interpolation=cv2.INTER_CUBIC); return s * (.93 + .14 * n[..., None])
def nacht(im, k=(.46, .34, .29)): return (im / 255.) ** 1.22 * np.array(k, np.float32)
def glow(a, s, k): g = cv2.GaussianBlur(cv2.resize(a.astype(np.float32), None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA), (0, 0), s); return cv2.resize(g, a.shape[1::-1]) * k
def save(n, x): cv2.imwrite(P(n + '.jpg'), (x.clip(0, 1) * 255).astype(np.uint8), [1, 95]); print(n, flush=True)
def abendbild():
    '''beleuchtete Halle; Fenster und offene Hintertür zeigen Nacht statt Tageslicht'''
    ab = (cv2.imread(P('abend.jpg')) / 255.).astype(np.float32); n = np.array([.20, .13, .09], np.float32)
    m = soft([[(1192, 2036), (1274, 2036), (1277, 2204), (1284, 2226), (1188, 2226), (1194, 2204)], [(851, 2049), (930, 2049), (930, 2118), (851, 2118)], [(943, 2049), (1021, 2049), (1021, 2117), (943, 2117)]], ab.shape, 1)
    c = ab[1812:1880, 846:1178]; k = cv2.dilate((c.mean(2) > .62).astype(np.uint8), np.ones((5, 5), np.uint8)); m[1812:1880, 846:1178] = np.maximum(m[1812:1880, 846:1178], cv2.GaussianBlur(k.astype(np.float32), (0, 0), 1)[..., None])
    return ab * (1 - m) + (n + ab * .05) * m
def innenbild():
    ab = abendbild(); return ab, np.float32([(222, 545), (596, 519), (600, 937), (224, 935)]) * K
def front():
    im = cv2.imread(P('front.jpg')).astype(np.float32); H, W = im.shape[:2]; sky = soft([[(0, 0), (1848, 0), (1848, 1050), (1806, 1050), (1802, 1143), (1200, 1250), (900, 1303), (450, 1384), (0, 1465)]], im.shape)
    b = nacht(im); b = b * (1 - sky) + himmel(im.shape, 1450) * sky; sn, M = schnee('front', im.shape); w0 = b * (1 - M) + sn * M; ps = []
    def gate(xs, L, R, xl, xr):
        for a, c in xs:
            for (l0, l1), (r0, r1) in zip(L, R):
                y = lambda x, p, q: p + (q - p) * (x - xl) / (xr - xl); ps.append([(a, y(a, l0, r0)), (c, y(c, l0, r0)), (c, y(c, l1, r1)), (a, y(a, l1, r1))])
    gate([(1036, 1182), (1198, 1350), (1365, 1530), (1546, 1722)], [(1646, 1738), (1759, 1853), (1874, 1973), (1992, 2088)], [(1584, 1690), (1706, 1808), (1834, 1943), (1966, 2074)], 1034, 1730); n2 = len(ps)
    gate([(153, 251), (264, 365), (379, 487), (499, 590)], [(1735, 1804), (1817, 1902), (1919, 1997), (2011, 2096)], [(1699, 1774), (1796, 1877), (1891, 1979), (2004, 2085)], 150, 592)
    ab, q = innenbild(); lit = np.zeros_like(im)
    for dst, sel in ((np.float32([(1010, 1560), (1750, 1490), (1750, 2330), (1010, 2310)]), ps[:n2]), (np.float32([(110, 1680), (640, 1630), (640, 2310), (110, 2300)]), ps[n2:])):
        w = cv2.warpPerspective(ab, cv2.getPerspectiveTransform(q, dst), (W, H)); w = cv2.GaussianBlur(w, (0, 0), 2.2); lit = np.where(soft(sel, im.shape, .1) > .02, w, lit)
    A_ = soft(ps, im.shape, 1.1); w0 = w0 * (1 - A_) + b * .55 * A_; G = soft(ps[:n2], im.shape, 1.1); inn = lit * 1.22 + np.array([.02, .05, .08]); g0 = b * .55; w0 = w0 * (1 - G) + g0 * G; w1 = w0 * (1 - G) + (inn + g0 * .12) * G
    X, Y, yb, D, u, v = geo('front', im.shape); d = np.maximum(Y - yb[None], 0)
    sp = sum(np.exp(-((X - cx) / (wd + d * .55)) ** 2) * a for cx, wd, a in ((1385, 380, 1),)) * np.exp(-d / 620) * np.clip(d / 120, 0, 1) ** .7; w1 = w1 + sn * M * sp[..., None] * np.array([.22, .62, 1.05])
    w1 = w1 + glow(inn * G, 16, .30) * (1 - G) + glow(inn * G, 60, .22) * (1 - G); save('front_w0', w0); save('front_w1', w1)
def buero():
    im = cv2.imread(P('buero.jpg')).astype(np.float32); H, W = im.shape[:2]; lum = im.mean(2)
    sky = soft([[(1372, 0), (1950, 256), (2330, 424), (2970, 706), (3570, 980), (3580, 1000), (3602, 1210), (3602, 1140), (3700, 1130), (3850, 1165), (4000, 1205), (4000, 0)]], im.shape)
    b = nacht(im, (.44, .33, .30)); b = b * (1 - sky) + himmel(im.shape, 1200) * sky
    far = soft([[(3603, 1130), (4000, 1130), (4000, 1365), (3603, 1370)]], im.shape) * (1 - sky); b = b * (1 - far) + (b * .35 + np.array([.36, .28, .235])) * far
    sn, M = schnee('buero', im.shape); w0 = b * (1 - M) + sn * M; g = np.zeros((H, W), np.float32)
    room = np.zeros_like(im); q = lambda x0, x1, a0, a1, b0, b1: [(x0, a0), (x1, a1), (x1, b1), (x0, b0)]
    PS = [[(1087, 327), (1268, 372), (1254, 590), (1077, 556)], [(1302, 402), (1498, 448), (1488, 644), (1290, 602)], [(1537, 467), (1693, 507), (1688, 690), (1527, 655)], [(1732, 527), (1833, 556), (1828, 724), (1726, 700)],
          [(1392, 1111), (1595, 1111), (1595, 1319), (1381, 1317)], [(1626, 1113), (1804, 1119), (1800, 1318), (1622, 1319)], [(2381, 1166), (2459, 1171), (2455, 1310), (2373, 1307)], [(2477, 1171), (2555, 1176), (2550, 1310), (2471, 1310)],
          q(2162, 2240, 660, 684, 801, 820), q(2261, 2361, 692, 719, 827, 850), q(2384, 2472, 726, 752, 856, 875), q(2489, 2541, 759, 773, 880, 890),
          q(2727, 2763, 830, 842, 935, 943), q(2775, 2831, 843, 861, 945, 958), q(2843, 2893, 864, 879, 961, 973), q(2904, 2930, 883, 891, 975, 981),
          q(3050, 3070, 926, 931, 1013, 1016), q(3077, 3112, 934, 943, 1017, 1023), q(3120, 3153, 946, 955, 1026, 1033), q(3161, 3174, 958, 962, 1035, 1038),
          q(3261, 3271, 990, 993, 1060, 1062), q(3277, 3301, 994, 1001, 1062, 1067), q(3308, 3330, 1003, 1009, 1068, 1073), q(3335, 3342, 1012, 1014, 1074, 1076),
          q(3417, 3435, 1036, 1040, 1096, 1099), q(3440, 3456, 1043, 1047, 1100, 1103), q(3523, 3535, 1068, 1071, 1119, 1121), q(3540, 3552, 1073, 1076, 1121, 1123),
          q(2857, 2898, 1198, 1200, 1303, 1303), q(2908, 2957, 1200, 1202, 1303, 1303), q(3143, 3170, 1212, 1213, 1304, 1304), q(3177, 3197, 1213, 1214, 1304, 1303), q(3327, 3345, 1225, 1226, 1302, 1302), q(3351, 3368, 1226, 1227, 1302, 1302), q(3463, 3474, 1233, 1234, 1301, 1301), q(3479, 3489, 1234, 1235, 1301, 1300), q(3563, 3574, 1240, 1241, 1299, 1299), q(3578, 3588, 1241, 1242, 1299, 1298)]
    Y0, X0 = np.mgrid[0:H, 0:W].astype(np.float32)
    for n_, p in enumerate(PS):                                                          # Raum hinter Glas: helle Decke, Licht fällt nach unten ab, Laibung dunkler
        P4 = np.float32(p); x0, x1 = int(P4[:, 0].min()) - 6, int(P4[:, 0].max()) + 6; y0, y1 = int(P4[:, 1].min()) - 6, int(P4[:, 1].max()) + 6; sl = np.s_[y0:y1, x0:x1]
        M3 = cv2.getPerspectiveTransform(P4, np.float32([(0, 0), (1, 0), (1, 1), (0, 1)])); z = M3[2, 0] * X0[sl] + M3[2, 1] * Y0[sl] + M3[2, 2]; u = (M3[0, 0] * X0[sl] + M3[0, 1] * Y0[sl] + M3[0, 2]) / z; w = (M3[1, 0] * X0[sl] + M3[1, 1] * Y0[sl] + M3[1, 2]) / z
        up = P4[:, 1].max() < 1130; lv = (1.22 - .50 * w.clip(0, 1)) if up else (.80 + .30 * np.exp(-((w - .25) / .4) ** 2)); lv = lv * (.90 + .16 * np.sin(n_ * 2.4)) * (1 - .30 * np.exp(-u.clip(0, 9) / .10)) * (1 - .16 * np.exp(-(1 - u).clip(0, 9) / .08))
        c = np.array([.40, .74, 1.02]) * (1 - .5 * w.clip(0, 1)[..., None] * .35 * np.array([1, .5, 0])); room[sl] = np.where((lv > 0)[..., None], lv[..., None] * c, 0); m = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(m, [np.int32((P4 - [x0, y0]) * 16)], 255, cv2.LINE_AA, 4); g[sl] = np.maximum(g[sl], cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), .8))
    G = g[..., None]; g0 = b * .75; w0 = w0 * (1 - G) + g0 * G; X, Y, yb, D, u, v = geo('buero', im.shape)
    w1 = w0 * (1 - G) + (room + b * .22) * G; d = np.maximum(Y - yb[None], 0)
    sp = sum(np.exp(-((X + d * .35 - cx) / (w + d * .5)) ** 2) * a for cx, w, a in ((1600, 260, 1), (2465, 120, .8), (2905, 70, .7), (3170, 50, .6), (3350, 40, .5))) * np.exp(-d / 260) * np.clip(d / 60, 0, 1) ** .6
    w1 = w1 + sn * M * sp[..., None] * np.array([.18, .52, .9]) + glow(room * G, 9, .32) * (1 - G) + glow(room * G, 40, .30) * (1 - G); save('buero_w0', w0); save('buero_w1', w1)
def tor():
    ab = abendbild(); day = cv2.imread(P('tor.jpg')).astype(np.float32); H, W = ab.shape[:2]; X, Y, yb, D, u, v = geo('tor', ab.shape)
    roof = np.interp(np.arange(W), [0, 320 * K, 700 * K], [378 * K, 345 * K, 301 * K]); sky = cv2.GaussianBlur((Y < roof[None] - 1).astype(np.float32), (0, 0), 1.2)[..., None]; q = soft([np.array([(222, 545), (596, 519), (600, 937), (224, 935)]) * K], ab.shape, 2)
    b = nacht(day, (.45, .335, .285)); b = b * (1 - sky) + himmel(ab.shape, 378 * K) * sky; sn, M = schnee('tor', ab.shape, (-1.95, -.55)); M = M * (1 - q)
    w = b * (1 - M) + sn * M; inn = ab * 1.10; w = w * (1 - q) + inn * q; d = (Y - 937 * K).clip(0); e = np.exp(-((X - 412 * K) / (235 * K + d * .5)) ** 2) * np.exp(-d / (300 * K)) * (Y > 930 * K)
    w = w + sn * M * cv2.GaussianBlur(e, (0, 0), 8)[..., None] * np.array([.35, .95, 1.55]) + glow(inn * q, 22, .20) * (1 - q) + glow(inn * q, 70, .14) * (1 - q); save('tor_w1', w)
def innen_(name, polys, wand=None):
    im = (cv2.imread(P(name + '.jpg')) / 255.).astype(np.float32); m = soft(polys, im.shape, 1.3)
    x = im ** 1.12 * np.array([.70, .885, 1.0]); l = x.mean(2, keepdims=True); bl = np.clip((im[..., :1] - im[..., 2:]) * 6, 0, 1); x = x * (1 - bl * .7) + l * np.array([.78, .95, 1.06]) * bl * .7
    if wand: q = soft([wand], im.shape, 22); x = x * (1 - q * .55)                       # Tageslicht vom offenen Tor zurücknehmen
    x = x * (1 - m) + (np.array([.23, .15, .105]) + im.mean(2, keepdims=True) * .05) * m; save(name + '_n', x)
if __name__ == '__main__':
    J = {'front': front, 'buero': buero, 'tor': tor, 'halle': lambda: innen_('halle', [[(1032, 1638), (1138, 1634), (1138, 1739), (1032, 1739)], [(1154, 1634), (1270, 1628), (1270, 1735), (1154, 1737)]], [(0, 1350), (90, 1350), (140, 2120), (0, 2150)]),
         'mitte': lambda: innen_('mitte', [[(744, 1859), (863, 1859), (863, 1971), (744, 1971)], [(881, 1860), (1007, 1860), (1007, 1972), (881, 1972)]]),
         'galerie': lambda: innen_('galerie', [[(176, 1343), (294, 1357), (294, 1462), (184, 1455)], [(312, 1357), (452, 1372), (452, 1424), (312, 1412)], [(200, 1737), (344, 1739), (346, 1852), (206, 1852)], [(362, 1739), (494, 1739), (494, 1850), (366, 1850)]], [(0, 1280), (122, 1330), (122, 1450), (75, 2000), (0, 2100)])}
    for n in (sys.argv[1:] or J): J[n]()

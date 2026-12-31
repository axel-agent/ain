# Sektionaltor im Foto „innen“ fährt hoch: Ebenen aus dem echten Foto. python3 tor_auf.py -> fertig/innen_aussen.jpg, innen_tor.png
import sys, os, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); K = 1.0476
P = lambda x, y: (x * K, y * K + 600)
QT = np.float32([P(207, 198), P(1000, 285), P(975, 1074), P(252, 1070)])           # Torblatt im Foto
GW, GH = 800, 900
if __name__ == '__main__':
    im = cv2.imread(f'{HERE}/fertig/innen.jpg'); M = cv2.getPerspectiveTransform(np.float32([P(225, 232), P(978, 308), P(965, 827), P(262, 800)]), np.float32([[0, 0], [1, 0], [1, 1], [0, 1]])); Mi = np.linalg.inv(M)
    q = lambda x, y: cv2.perspectiveTransform(np.float32([[P(x, y)]]), M)[0, 0]
    sp = [((424, 254), (447, 806)), ((620, 270), (628, 813)), ((806, 290), (803, 820))]; X = [np.mean([q(*a)[0], q(*b)[0]]) for a, b in sp]
    zl = [(q(235, a)[1] + q(975, c)[1]) / 2 for a, c in ((361, 426), (388, 447), (514, 564), (537, 582), (660, 700), (682, 713))]; dx = .008
    xs = [(0, X[0] - dx), (X[0] + dx, X[1] - dx), (X[1] + dx, X[2] - dx), (X[2] + dx, 1)]; ys = [(0, zl[0]), (zl[1], zl[2]), (zl[3], zl[4]), (zl[5], 1)]; glas = np.zeros(im.shape[:2], np.uint8)
    for a, b in xs:
        for c, d in ys: cv2.fillPoly(glas, [np.int32(cv2.perspectiveTransform(np.float32([[[a, c], [b, c], [b, d], [a, d]]]), Mi)[0] + .5)], 255)
    tor = np.zeros_like(glas); cv2.fillPoly(tor, [np.int32(QT)], 255)
    # Aussicht ohne Sprossen: Himmel und Nachbarhalle je aus den Glasflächen weich ergänzt, Wand nach unten gezogen, Hügel aus dem Foto „buero“, Asphalt
    x0, y0, w, h = 190, 780, 900, 960; c = im[y0:y0 + h, x0:x0 + w].astype(np.float32); g = cv2.erode(glas, np.ones((11, 11)))[y0:y0 + h, x0:x0 + w] > 0
    def halb(P_): m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.int32(P_)], 255); return m > 0
    wand = halb([(0, 432), (412, 497), (412, h), (0, h)]); seite = halb([(412, 497), (461, 505), (455, h), (412, h)]); rauch = halb([(300, 422), (322, 422), (322, 484), (300, 482)]); hm = ~wand & ~seite; 
    def ergaenzt(m, s1): k = (m & g).astype(np.float32); f = sum(cv2.GaussianBlur(c * k[..., None], (0, 0), q) * v for q, v in s1); n = sum(cv2.GaussianBlur(k, (0, 0), q) * v for q, v in s1); return f / (n[..., None] + 1e-9)
    Y = np.arange(h, dtype=np.float32)[:, None, None]; himmel = cv2.GaussianBlur(ergaenzt(hm & ~rauch, [(60, 1), (170, .01)]), (0, 0), 30); wo = cv2.resize(np.random.default_rng(5).random((26, 7)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * .6 + cv2.resize(np.random.default_rng(6).random((60, 18)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * .4
    unten = np.float32([240, 228, 214]); k = np.clip((Y - 560) / 300, 0, 1); himmel = himmel * (1 - k) + unten * k; wo = (np.clip((wo - .48) * 3, 0, 1)[..., None] * np.exp(-((Y - 600) / 190) ** 2)) * .55; himmel = himmel * (1 - wo) + 250 * wo
    b = cv2.imread(f'{HERE}/fertig/buero.jpg'); hu = cv2.resize(b[1090:1215, 3600:4000], (460, 144)).astype(np.float32); l = cv2.GaussianBlur(hu.mean(2), (0, 0), 1.5); a = np.clip((168 - l) / 22, 0, 1); a[:36] = 0; a = np.maximum.accumulate(a, 0)[..., None]; himmel[770:914, 440:900] = himmel[770:914, 440:900] * (1 - a) + (hu * .8 + 48) * a
    av = np.median(c[wand & g], 0); W_ = np.where((g & wand)[..., None], c, av); W_ = W_ * np.where(Y < 655, 1, 1 - .10 * (Y - 655) / 260); W_[655:672, 153:196] = c[645, 160:190].mean(0); W_[672:678, 150:199] = 60; W_[560::95] -= 12
    sa = np.median(c[seite & g], 0) if (seite & g).any() else av * .7; S_ = np.where((g & seite)[..., None], c, sa * .95); W_ = np.where((np.abs(Y[..., 0] - (432 + np.arange(w)[None] * .158)) < 5)[..., None], 62, W_); o = np.where(wand[..., None], W_, np.where(seite[..., None], S_, himmel))
    o = np.where((rauch & g)[..., None], c, o); r = 912; o[r:] = np.float32([128, 124, 120]) + (Y[r:] - r) * .35; o = cv2.GaussianBlur(o, (0, 0), 2.2); out = im.astype(np.float32); out[y0:y0 + h, x0:x0 + w] = o
    cv2.imwrite(f'{HERE}/fertig/innen_aussen.jpg', out.clip(0, 255), [1, 95]); T = cv2.getPerspectiveTransform(QT, np.float32([[0, 0], [GW, 0], [GW, GH], [0, GH]])); al = 255 - cv2.GaussianBlur(glas, (0, 0), 1.0) * .94
    cv2.imwrite(f'{HERE}/fertig/innen_tor.png', cv2.warpPerspective(np.dstack([im, al.astype(np.uint8)]), T, (GW, GH), flags=cv2.INTER_AREA))

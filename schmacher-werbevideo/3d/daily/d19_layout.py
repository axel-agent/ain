# Ermittlerwand „Akte Ebenthal“: Layout (Brett-Koordinaten 2160×3840) – wird von d19_titles.py und d19_build.py benutzt
BW, BH = 2160, 3840
CENTER = (1080, 1610)   # Pin am Fahndungsfoto
# id, Bild, x, y, w, h, Drehung, Beschriftung, Stempel
ITEMS = [
    ('p1', 'front.jpg', 110, 640, 860, 760, -4, 'Tatort: Klagenfurt-Ebenthal', 'Echtes Foto'),
    ('p2', 'nah.jpg', 1190, 620, 860, 760, 3, 'Beweis A: großes Sektionaltor', 'Echtes Foto'),
    ('p3', 'n0.50.jpg', 90, 1560, 620, 980, 3, 'Beweis B: Halle + Lager', 'Visualisierung'),
    ('p4', 'n1.50.jpg', 1450, 1560, 620, 980, -3, 'Beweis C: Büro mit WC', 'Visualisierung'),
    ('p5', 'n2.50.jpg', 120, 2700, 620, 980, -2, 'Beweis D: Fußbodenheizung', 'Visualisierung'),
    ('p6', 'n4.50.jpg', 1420, 2700, 620, 980, 2, 'Beweis E: 7 Hallen', 'Visualisierung'),
]
NOTES = [('n1', 790, 2780, 580, 330, -3, 'je ca. 150 m²<br>Halle + Büro'), ('n2', 800, 3200, 570, 330, 2, 'Miete?<br>auf Anfrage!')]
MUG = (760, 1590, 640, 980)
def pin(it):
    _, _, x, y, w, h, *_ = it; return (x + w / 2, y + 26)

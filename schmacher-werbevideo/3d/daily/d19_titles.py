import sys, subprocess, json
sys.path.insert(0, '.'); from d19_layout import *
P = 'file:///home/user/ain/schmacher-werbevideo/3d/daily/d19_img/'
CSS = '''html,body{margin:0;overflow:hidden;background:transparent;font-family:Inter,sans-serif;color:#fff}
.t{position:absolute;inset:0;display:none}.t.on{display:block}
.board{position:absolute;left:0;top:0;width:2160px;height:3840px;background:
 radial-gradient(circle at 20% 30%,rgba(0,0,0,.12) 0 2px,transparent 3px) 0 0/23px 29px,
 radial-gradient(circle at 70% 60%,rgba(255,255,255,.07) 0 1.5px,transparent 2.5px) 0 0/17px 21px,
 linear-gradient(135deg,#7a5a3a,#5e4329 50%,#6d4f31)}
.pol{position:absolute;background:#f3efe6;padding:26px 26px 120px;box-shadow:0 18px 40px rgba(0,0,0,.55);box-sizing:border-box}
.pol .im{width:100%;height:100%;background-size:cover;background-position:center;filter:saturate(.75) contrast(1.08)}
.pol .cap{position:absolute;left:26px;right:26px;bottom:24px;font-family:'Courier 10 Pitch',monospace;font-weight:700;color:#1a1a1a;font-size:46px;line-height:1.05}
.pol .st{position:absolute;right:40px;top:44px;border:5px solid #c22;color:#c22;font-weight:900;font-size:30px;letter-spacing:.12em;text-transform:uppercase;padding:4px 14px;transform:rotate(6deg);background:rgba(255,255,255,.75)}
.pin{position:absolute;width:44px;height:44px;border-radius:50%;background:radial-gradient(circle at 35% 35%,#ff6b6b,#b40f0f 60%,#5a0000);box-shadow:4px 8px 10px rgba(0,0,0,.5);margin:-22px 0 0 -22px;z-index:5}
.note{position:absolute;background:linear-gradient(#ffe46b,#f7d23e);color:#222;font-family:'Courier 10 Pitch',monospace;font-weight:700;font-size:56px;line-height:1.1;padding:50px 36px;box-sizing:border-box;box-shadow:0 14px 30px rgba(0,0,0,.45)}
.title{position:absolute;left:230px;top:150px;width:1700px;height:380px;background:#efe6cf;box-shadow:0 18px 40px rgba(0,0,0,.55);transform:rotate(-1deg);color:#1a1a1a;font-family:'Courier 10 Pitch',monospace;padding:40px 60px;box-sizing:border-box}
.title .a{font-size:52px;letter-spacing:.08em}.title .b{font-size:150px;font-weight:700;line-height:1.05;margin-top:10px}
.title .s{position:absolute;right:70px;top:250px;border:8px solid #c22;color:#c22;font-family:Inter;font-weight:900;font-size:50px;letter-spacing:.1em;padding:6px 22px;transform:rotate(8deg)}
.mug{position:absolute;background:#1b1f26;box-shadow:0 22px 50px rgba(0,0,0,.6);border:16px solid #f3efe6;box-sizing:border-box;overflow:hidden}
.mug .lines{position:absolute;inset:0;background:repeating-linear-gradient(#2b313b 0 4px,transparent 4px 90px)}
.mug .q{position:absolute;left:0;right:0;top:170px;text-align:center;font-weight:900;font-size:420px;color:#f0801e;line-height:1}
.mug .sil{position:absolute;left:50%;top:120px;width:360px;height:520px;margin-left:-180px;background:radial-gradient(circle at 50% 28%,#3a414d 0 120px,transparent 121px),radial-gradient(ellipse at 50% 100%,#3a414d 0 230px,transparent 231px)}
.mug .lb{position:absolute;left:0;right:0;bottom:0;background:#f3efe6;color:#111;font-family:'Courier 10 Pitch',monospace;font-weight:700;font-size:62px;text-align:center;padding:24px 10px}
.mug .who{position:absolute;left:0;right:0;top:330px;text-align:center;font-weight:900;font-size:120px;line-height:.95;letter-spacing:-.02em}
.mug .who span{color:#f0801e}
.mug .ic{position:absolute;left:0;right:0;top:120px;text-align:center;font-family:'Noto Color Emoji';font-size:180px}
.stamp2{position:absolute;border:12px solid #d92020;color:#d92020;font-weight:900;font-size:96px;letter-spacing:.06em;padding:8px 30px;transform:rotate(-10deg);background:rgba(255,240,230,.85);box-shadow:0 10px 30px rgba(0,0,0,.4)}
'''
def board(rev):
    h = '<div class="board"></div>'
    h += '<div class="title"><div class="a">KRIMINALAKTE · KLAGENFURT-EBENTHAL</div><div class="b">AKTE EBENTHAL</div><div class="s">VERTRAULICH</div></div>'
    for (i, img, x, y, w, hh, r, cap, st) in ITEMS:
        h += f'<div class="pol" style="left:{x}px;top:{y}px;width:{w}px;height:{hh}px;transform:rotate({r}deg)"><div class="im" style="background-image:url({P}{img})"></div><div class="st">{st}</div><div class="cap">{cap}</div></div>'
    for (i, x, y, w, hh, r, tx) in NOTES:
        h += f'<div class="note" style="left:{x}px;top:{y}px;width:{w}px;height:{hh}px;transform:rotate({r}deg)">{tx}</div>'
    x, y, w, hh = MUG
    if rev:
        inner = '<div class="ic">🧑‍🔧</div><div class="who" style="top:360px">DEIN<br><span>BETRIEB</span></div><div class="lb">VERDÄCHTIG</div>'
    else:
        inner = '<div class="lines"></div><div class="sil"></div><div class="q">?</div><div class="lb">VERDÄCHTIG</div>'
    h += f'<div class="mug" style="left:{x}px;top:{y}px;width:{w}px;height:{hh}px">{inner}</div>'
    if rev: h += f'<div class="stamp2" style="left:{x - 60}px;top:{y + 700}px">MOTIV: MEHR PLATZ</div>'
    for it in ITEMS: px, py = pin(it); h += f'<div class="pin" style="left:{px}px;top:{py}px"></div>'
    h += f'<div class="pin" style="left:{CENTER[0]}px;top:{CENTER[1]}px"></div>'
    for (i, x, y, w, hh, r, tx) in NOTES: h += f'<div class="pin" style="left:{x + w / 2}px;top:{y + 20}px"></div>'
    return h
src = open('d18_titles.html').read()
ends = src[src.index('<div class="t" id="end_s">'):src.index('<div class="t" id="pq">')]
endcss = src[src.index('.end{'):src.index('.tc{')]
cards = '''
<div class="t" id="hk"><div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;font-family:'Courier 10 Pitch',monospace">
<div style="font-size:54px;letter-spacing:.2em;color:#d9c9a8">KRIMINALAKTE</div><div style="font-size:150px;font-weight:700;margin-top:20px">AKTE<br>EBENTHAL</div>
<div style="margin-top:40px;font-family:Inter;font-weight:900;font-size:52px;border:8px solid #d92020;color:#ff4a4a;padding:8px 26px;transform:rotate(-6deg)">STRENG VERTRAULICH</div></div></div>
<div class="t" id="fx"><div style="position:absolute;left:80px;right:80px;top:260px;background:#efe6cf;color:#1a1a1a;font-family:'Courier 10 Pitch',monospace;padding:60px 60px 50px;box-shadow:0 30px 80px rgba(0,0,0,.6);transform:rotate(-1deg)">
<div style="font-size:40px;letter-spacing:.12em">ERMITTLUNGSERGEBNIS</div><div style="font-family:Inter;font-weight:900;font-size:80px;line-height:1.02;margin:18px 0 26px">Halle + Büro + Lager<br><span style="color:#d0621a">zu vermieten</span></div>
<div style="font-size:44px;font-weight:700;line-height:1.55">■ 7 Hallen mit Büro, Neubau<br>■ je ca. 150 m² Nutzfläche<br>■ unten Halle, oben Büro + WC<br>■ großes Sektionaltor<br>■ Fußbodenheizung<br>■ Bezug voraussichtl. Q1/Q2 2027<br>■ Klagenfurt-Ebenthal</div>
<div style="position:absolute;right:40px;bottom:-40px;border:8px solid #d92020;color:#d92020;font-family:Inter;font-weight:900;font-size:54px;padding:6px 20px;transform:rotate(-12deg)">BEWIESEN</div></div></div>
<div class="t" id="pq"><div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center">
<div style="font-family:'Courier 10 Pitch',monospace;font-size:96px;font-weight:700">Fall abschließen?</div><div style="font-weight:900;font-size:190px;color:#f0801e;margin-top:30px;line-height:1">Ruf an!</div></div></div>
<div class="t" id="cap"><div style="position:absolute;left:0;right:0;top:1500px;text-align:center"><span id="ct" style="display:inline-block;background:rgba(10,12,16,.85);border-left:12px solid #d92020;font-family:'Courier 10 Pitch',monospace;font-weight:700;font-size:62px;padding:18px 34px"></span></div></div>
'''
html = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{endcss}</style></head><body>'
html += f'<div class="t" id="bA" style="width:2160px;height:3840px">{board(False)}</div><div class="t" id="bB" style="width:2160px;height:3840px">{board(True)}</div>'
html += cards + ends + '<script>const q=new URLSearchParams(location.search);const id=q.get("s");if(id)document.getElementById(id).classList.add("on");if(q.get("c"))document.getElementById("ct").textContent=q.get("c");</script></body></html>'
open('d19_titles.html', 'w').write(html)
caps = {'c1': 'Tatort: Klagenfurt-Ebenthal', 'c2': 'Beweis A: großes Sektionaltor', 'c3': 'Beweis B: Halle + Lager, bis 7 m', 'c4': 'Beweis C: Büro mit WC', 'c5': 'Beweis D: Fußbodenheizung', 'c6': 'Beweis E: 7 Hallen mit Büro', 'c7': 'Je ca. 150 m² · Miete auf Anfrage'}
js = '''const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const f = 'file:///home/user/ain/schmacher-werbevideo/3d/daily/d19_titles.html'; const o = '/home/user/ain/schmacher-werbevideo/3d/daily/d19_titles/';
  let p = await b.newPage({ viewport: { width: 2160, height: 3840 } });
  for (const id of ['bA','bB']) { await p.goto(`${f}?s=${id}`); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(600); await p.screenshot({ path: o + id + '.jpg', type: 'jpeg', quality: 93 }); }
  p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const id of ['hk','fx','pq','end_s','end_r']) { await p.goto(`${f}?s=${id}`); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(250); await p.screenshot({ path: o + id + '.png', omitBackground: true }); }
  const caps = CAPS;
  for (const [k, v] of Object.entries(caps)) { await p.goto(`${f}?s=cap&c=${encodeURIComponent(v)}`); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(150); await p.screenshot({ path: o + k + '.png', omitBackground: true }); }
  await b.close(); })();'''.replace('CAPS', json.dumps(caps, ensure_ascii=False))
open('d19_titles.cjs', 'w').write(js)
subprocess.run(['node', 'd19_titles.cjs'], check=True)

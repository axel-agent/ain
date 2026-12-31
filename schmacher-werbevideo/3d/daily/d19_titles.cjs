const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const f = 'file:///home/user/ain/schmacher-werbevideo/3d/daily/d19_titles.html'; const o = '/home/user/ain/schmacher-werbevideo/3d/daily/d19_titles/';
  let p = await b.newPage({ viewport: { width: 2160, height: 3840 } });
  for (const id of ['bA','bB']) { await p.goto(`${f}?s=${id}`); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(600); await p.screenshot({ path: o + id + '.jpg', type: 'jpeg', quality: 93 }); }
  p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const id of ['hk','fx','pq','end_s','end_r']) { await p.goto(`${f}?s=${id}`); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(250); await p.screenshot({ path: o + id + '.png', omitBackground: true }); }
  const caps = {"c1": "Tatort: Klagenfurt-Ebenthal", "c2": "Beweis A: großes Sektionaltor", "c3": "Beweis B: Halle + Lager, bis 7 m", "c4": "Beweis C: Büro mit WC", "c5": "Beweis D: Fußbodenheizung", "c6": "Beweis E: 7 Hallen mit Büro", "c7": "Je ca. 150 m² · Miete auf Anfrage"};
  for (const [k, v] of Object.entries(caps)) { await p.goto(`${f}?s=cap&c=${encodeURIComponent(v)}`); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(150); await p.screenshot({ path: o + k + '.png', omitBackground: true }); }
  await b.close(); })();
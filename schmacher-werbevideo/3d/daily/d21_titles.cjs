const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const f = 'file:///home/user/ain/schmacher-werbevideo/3d/daily/d21_titles.html';
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const id of ["pinS", "pinD", "calc", "dest", "eta", "m1", "m2", "m3", "m4", "tagv", "tage", "arr", "fx", "pq", "end_s", "end_r"]) { await p.goto(`${f}?s=${id}`); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(250);
    await p.screenshot({ path: `/home/user/ain/schmacher-werbevideo/3d/daily/d21_titles/${id}.png`, omitBackground: true }); }
  const q = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 2 });
  await q.goto(`${f}?s=map`); await q.evaluate(() => document.fonts.ready); await q.waitForTimeout(250);
  await q.screenshot({ path: '/home/user/ain/schmacher-werbevideo/3d/daily/d21_titles/map2x.png' });
  await b.close(); })();

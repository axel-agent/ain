const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const f = 'file:///home/user/ain/schmacher-werbevideo/3d/daily/d25_titles.html';
  for (const id of ["table", "box", "box2", "c0", "c1", "c2", "c3", "c4", "miss", "fit", "m0", "m1", "m2", "fx", "pq", "end_s", "end_r"]) { await p.goto(`${f}?s=${id}`); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(250);
    await p.screenshot({ path: `/home/user/ain/schmacher-werbevideo/3d/daily/d25_titles/${id}.png`, omitBackground: true }); }
  await b.close(); })();
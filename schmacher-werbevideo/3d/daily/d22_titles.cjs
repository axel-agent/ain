const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const f = 'file:///home/user/ain/schmacher-werbevideo/3d/daily/d22_titles.html';
  for (const id of ["i0", "i1", "i2", "i3", "i4", "i5", "i6", "i7", "gar", "tgv", "tge", "col", "fx", "pq", "end_s", "end_r"]) { await p.goto(`${f}?s=${id}`); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(250);
    await p.screenshot({ path: `/home/user/ain/schmacher-werbevideo/3d/daily/d22_titles/${id}.png`, omitBackground: true }); }
  await b.close(); })();
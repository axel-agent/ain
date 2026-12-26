const { chromium } = require('playwright'); const fs = require('fs');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const f = 'file:///home/user/ain/schmacher-werbevideo/3d/daily/d30_titles.html', O = '/home/user/ain/schmacher-werbevideo/3d/daily/d30_titles/';
  for (const id of ["c0","c1","c2","c3","c4","c5","c6","c7","fx","pq","end_s","end_r"]) { await p.goto(`${f}?s=${id}`); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
    await p.screenshot({ path: `${O}${id}.png`, omitBackground: true }); }
  await b.close(); })();


const { chromium } = require('playwright'); const fs = require('fs');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const f = 'file:///home/user/ain/schmacher-werbevideo/3d/daily/d31_titles.html', O = '/home/user/ain/schmacher-werbevideo/3d/daily/d31_titles/';
  for (const id of ["fx","pq","end_s","end_r"]) { await p.goto(`${f}?s=${id}`); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
    await p.screenshot({ path: `${O}${id}.png`, omitBackground: true }); }
  await b.close(); })();


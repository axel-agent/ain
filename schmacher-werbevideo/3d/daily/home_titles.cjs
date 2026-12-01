const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  const f = 'file:///home/user/ain/schmacher-werbevideo/3d/daily/home_titles.html';
  for (const id of ['title', 'l04', 'badge', 'fx', 'v18', 'end_s', 'end_r', 'l02', 'l03', 'l05', 'l06', 'l07', 'l08', 'l09', 'l10', 'l11', 'l12', 'l13', 'v14', 'v15', 'v16', 'v17']) { await p.goto(`${f}?s=${id}`); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(150);
    await p.screenshot({ path: `/home/user/ain/schmacher-werbevideo/3d/daily/home_titles/${id}.png`, omitBackground: true }); }
  await b.close(); })();

const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const f = 'file:///home/user/ain/schmacher-werbevideo/3d/daily/d20_titles.html';
  for (const id of ["kit", "hook", "rec", "ig1", "ig2", "ig3", "ig4", "ig5", "bowl", "stir", "oven", "ovcap", "done", "fx", "pq", "end_s", "end_r"]) { await p.goto(`${f}?s=${id}`); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(250);
    await p.screenshot({ path: `/home/user/ain/schmacher-werbevideo/3d/daily/d20_titles/${id}.png`, omitBackground: true }); }
  await b.close(); })();
const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const f = 'file:///home/user/ain/schmacher-werbevideo/3d/daily/d17_titles.html';
  for (const id of ['chrome','em','em2','ef','vis','l1','l2','sw','l3','l4','l5','wx','fx','pq','end_s','end_r']) {
    await p.goto(`${f}?s=${id}`); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(150);
    await p.screenshot({ path: `/home/user/ain/schmacher-werbevideo/3d/daily/d17_titles/${id}.png`, omitBackground: true }); }
  // Laufband als langer Streifen
  await p.goto(`${f}?s=tick`); await p.evaluate(() => document.fonts.ready);
  const w = await p.evaluate(() => Math.ceil(document.getElementById('tk').getBoundingClientRect().width));
  await p.setViewportSize({ width: w, height: 74 }); await p.goto(`${f}?s=tick`); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(150);
  await p.screenshot({ path: '/home/user/ain/schmacher-werbevideo/3d/daily/d17_titles/tick.png', omitBackground: true, clip: { x: 0, y: 0, width: w, height: 74 } });
  console.log('tick width', w); await b.close(); })();

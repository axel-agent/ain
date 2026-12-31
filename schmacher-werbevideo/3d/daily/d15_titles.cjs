const { chromium } = require('playwright'); const path = require('path');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const f = 'file:///home/user/ain/schmacher-werbevideo/3d/daily/d15_titles.html';
  for (const id of ['h1','bx','s1','s2','s3','s4','s5','s6','s7','s8','s9','loc','fx','pq','end_s','end_r']) {
    await p.goto(`${f}?s=${id}`); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(150);
    await p.screenshot({ path: `/home/user/ain/schmacher-werbevideo/3d/daily/d15_titles/${id}.png`, omitBackground: true }); }
  await b.close(); })();

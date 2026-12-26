const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const f = 'file:///home/user/ain/schmacher-werbevideo/3d/daily/d18_titles.html';
  for (const id of ['app','splash','cg','ck','cb','ch','stN','stJ','match','pr1','pr2','pr3','pr4','pr5','chat','b1','b2','b3','fx','pq','end_s','end_r']) {
    await p.goto(`${f}?s=${id}`); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(250);
    await p.screenshot({ path: `/home/user/ain/schmacher-werbevideo/3d/daily/d18_titles/${id}.png`, omitBackground: true }); }
  await b.close(); })();

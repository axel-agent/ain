const { chromium } = require('playwright'); const fs = require('fs');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const f = 'file:///home/user/ain/schmacher-werbevideo/3d/daily/d26_titles.html', O = '/home/user/ain/schmacher-werbevideo/3d/daily/d26_titles/';
  for (const id of ["mail", "note", "desk", "ans", "stamp", "ok", "a0", "a1", "a2", "fx", "pq", "end_s", "end_r"]) { await p.goto(`${f}?s=${id}`); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
    await p.screenshot({ path: `${O}${id}.png`, omitBackground: true }); }
  await p.goto(`${f}?s=cv`); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(400);
  const el = await p.$('#cvpage'); await el.screenshot({ path: `${O}cv.png` });
  const pos = await p.evaluate(() => { const o = {}; const r0 = document.getElementById('cvpage').getBoundingClientRect();
    for (const e of document.querySelectorAll('#cvpage [id]')) { const r = e.getBoundingClientRect(); o[e.id] = [r.left - r0.left, r.top - r0.top, r.width, r.height]; }
    const m = document.getElementById('mnew'); if (m) {} return o; });
  await p.goto(`${f}?s=mail`); const mr = await p.evaluate(() => { const r = document.getElementById('mnew').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; });
  pos.mnew = mr; fs.writeFileSync(`${O}pos.json`, JSON.stringify(pos, null, 1));
  await b.close(); })();

const { chromium } = require('playwright'); const path = require('path');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1350 } });
  for (const [k, n] of [['s', 'Schmacher'], ['r', 'Russinov']]) {
    const o = { b: k, hero: 'fb_img/ecke_ganz.jpg', kick: 'Neubau · Klagenfurt-Ebenthal' };
    await p.goto('file://' + path.join(__dirname, 'fb_komplett.html') + '?' + new URLSearchParams(o)); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(400);
    await p.screenshot({ path: process.argv[2] + `_${n}.jpg`, type: 'jpeg', quality: 93 }); }
  await b.close(); })();

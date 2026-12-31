// Einzelbilder des Drohnenflugs: node film/drohne_render.cjs <Teil> <Teile> [Ende s] [Skala]   (fortsetzbar, vorhandene Bilder werden übersprungen)
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path'); const root = path.join(__dirname, '..');
const [, , k, n, end = '38.5', scale = '0.85'] = process.argv, FPS = 24, OUT = path.join(root, process.env.OUTD || 'out/drohne'); fs.mkdirSync(OUT, { recursive: true });
const ty = { '.html': 'text/html', '.js': 'text/javascript' }; const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]); fs.readFile(path.join(root, u), (e, d) => { r.writeHead(e ? 404 : 200, { 'Content-Type': ty[path.extname(u)] || 'application/octet-stream' }); r.end(d); }); });
(async () => {
  await new Promise(r => srv.listen(0, r)); const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-sandbox'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); p.on('pageerror', e => console.log('PAGEERR', e.message));
  await p.goto(`http://localhost:${srv.address().port}/index.html?scale=${scale}&ao=1&w=1080&h=1920&film=2&daily=drohne1&notitles=1&real=1${process.env.QS || ''}`); await p.waitForFunction(() => window.READY === true, null, { timeout: 300000 });
  for (let f = +k; f < end * FPS; f += +n) { const o = `${OUT}/f${String(f).padStart(5, '0')}.jpg`; if (fs.existsSync(o)) continue;
    const u = await p.evaluate(t => { window.renderAt(t); return document.querySelector('#stage canvas').toDataURL('image/jpeg', .95); }, f / FPS); fs.writeFileSync(o + '.t', Buffer.from(u.split(',')[1], 'base64')); fs.renameSync(o + '.t', o); }
  await b.close(); srv.close(); console.log('PART DONE', k);
})();

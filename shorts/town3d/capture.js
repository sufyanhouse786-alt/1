// usage: node capture.js <story> <outdir> [times=comma list | all] [fps=30]
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const [story, outdir, times = 'all', fpsArg = '30'] = process.argv.slice(2);
const root = __dirname;
const types = { '.js': 'text/javascript', '.html': 'text/html' };
const srv = http.createServer((req, res) => {
  const p = path.join(root, decodeURIComponent(req.url.split('?')[0]));
  fs.readFile(p, (e, d) => { if (e) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'Content-Type': types[path.extname(p)] || 'application/octet-stream' }); res.end(d); });
});
srv.listen(0, async () => {
  const port = srv.address().port;
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 720, height: 1280 } });
  page.on('console', m => { if (m.type() === 'error') console.error('PAGE:', m.text()); });
  page.on('pageerror', e => console.error('PAGEERR:', e.message));
  await page.goto(`http://127.0.0.1:${port}/index.html?story=${story}`);
  await page.waitForFunction('window.READY === true', null, { timeout: 60000 });
  const dur = await page.evaluate('window.DUR');
  const fps = +fpsArg;
  fs.mkdirSync(outdir, { recursive: true });
  let list;
  if (times === 'all') list = [...Array(Math.round(dur * fps)).keys()].map(i => [i, i / fps]);
  else if (times.includes('-')) { const [a, b] = times.split('-').map(Number); list = []; for (let i = a; i < Math.min(b, Math.round(dur * fps)); i++) list.push([i, i / fps]); }
  else list = times.split(',').map((s, i) => [i, +s]);
  const t0 = Date.now();
  for (const [i, t] of list) {
    const url = await page.evaluate(t => window.renderAt(t), t);
    fs.writeFileSync(path.join(outdir, `f${String(i).padStart(5, '0')}.jpg`), Buffer.from(url.split(',')[1], 'base64'));
    if (i % 60 === 0) console.log(`frame ${i}/${list.length} ${((Date.now() - t0) / 1000).toFixed(1)}s`);
  }
  console.log(`done ${list.length} frames in ${((Date.now() - t0) / 1000).toFixed(1)}s`);
  await browser.close(); srv.close();
});

#!/usr/bin/env node
// Screenshots of every screen in Day, Night and Red against the running simulator, plus an end-to-end check that each
// screen renders without errors. Needs Chrome/Chromium and puppeteer-core (npm i puppeteer-core; CI installs it), or
// Playwright if puppeteer-core is not there.
//   node app/tools/screenshots.mjs [--out docs/img/06-screens] [--chrome /path/to/chrome] [--sizes desktop,phone]
// Station screens (Board test, Factory test, Box label) are opened with ?station=1.
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import { startSim, sleep } from '../tests/sim.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const APP = path.resolve(here, '..');
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const OUT = path.resolve(arg('--out', path.join(APP, '../docs/img/06-screens')));
const CHROME = arg('--chrome', process.env.CHROME || ['/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
  'C:/Program Files/Google/Chrome/Application/chrome.exe'].find((p) => fs.existsSync(p)));
const SIZES = { desktop: { width: 1440, height: 1000 }, phone: { width: 412, height: 915, isMobile: true, deviceScaleFactor: 2 } };
const sizes = arg('--sizes', 'desktop').split(',');
const require = createRequire(process.env.PUPPETEER_DIR ? path.join(process.env.PUPPETEER_DIR, 'x.js') : import.meta.url);
let puppeteer = null, playwright = null;
try { puppeteer = require('puppeteer-core'); } catch (e) {
  const gReq = createRequire(path.join(process.env.NODE_PATH || '/opt/node-tools/node_modules', 'x.js'));
  try { playwright = require('playwright'); } catch (e2) { playwright = gReq('playwright'); }
}
/** One browser and page at a given size, with the same few calls for puppeteer-core and Playwright. */
async function openPage(size) {
  const v = SIZES[size];
  if (puppeteer) {
    const browser = await puppeteer.launch({ executablePath: CHROME, headless: true, args: ['--no-sandbox', '--disable-gpu'] });
    const page = await browser.newPage();
    await page.setViewport(v);
    return { browser, page, kill: () => browser.process().kill('SIGKILL'), waitFn: (f, o, a) => page.waitForFunction(f, o, a) };
  }
  const browser = await playwright.chromium.launch({ executablePath: CHROME, headless: true, args: ['--no-sandbox', '--disable-gpu'] });
  const ctx = await browser.newContext({ viewport: { width: v.width, height: v.height }, deviceScaleFactor: v.deviceScaleFactor || 1, isMobile: !!v.isMobile, hasTouch: !!v.isMobile });
  const page = await ctx.newPage();
  return { browser, page, kill: () => browser.close(), waitFn: (f, o, a) => page.waitForFunction(f, a, o) };
}

const SCREENS = arg('--screens', 'connect,dashboard,sky,align,rig,roll,camera,night,gallery,pec,health,update,settings,boards,factory,boxlabel').split(',');
const STATION = new Set(['boards', 'factory', 'boxlabel']);
const THEMES = arg('--themes', 'day,night,red').split(',');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.woff2': 'font/woff2', '.svg': 'image/svg+xml', '.png': 'image/png', '.json': 'application/json' };

const server = http.createServer((req, res) => {
  const p = path.join(APP, decodeURIComponent(new URL(req.url, 'http://x').pathname));
  if (!p.startsWith(APP) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); res.end(); return; }
  res.writeHead(200, { 'Content-Type': TYPES[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});
await new Promise((r) => server.listen(5599, r));
const sim = await startSim(['--speed', '1']);
fs.mkdirSync(OUT, { recursive: true });
const report = [];
try {
  // put the simulated head in an interesting state: tracking Capella with the field held
  const { StClient } = await import('../shared/stclient.js');
  const c = new StClient({ url: sim.url });
  await c.connect();
  await c.gotoRaDec(5.27815, 45.99799);
  await c.waitFor((s) => s.mode === 'tracking', 120000);
  await c.rotatorPA(c.state.radec.rot_d);
  await c.sync(5.27815 + 20 / 3600 / 15, 45.99799 + 15 / 3600);
  c.close();
  for (const size of sizes) {
    for (const theme of THEMES) {
      for (const scr of SCREENS) {
        // one browser per screen: nothing (sockets, timers, caches) carries over from the previous page
        const { browser, page, kill, waitFn } = await openPage(size);
        const guard = setTimeout(() => { try { kill(); } catch (e) { /* gone */ } }, 60000);
        try {
        const errors = [];
        page.on('pageerror', (e) => errors.push(e.message));
        page.on('console', (m) => { if (m.type() === 'error' && !/favicon|ERR_CONNECTION_REFUSED|Failed to load resource|blocked by CORS policy/.test(m.text())) errors.push(m.text()); });
        await page.goto(`http://127.0.0.1:5599/ui/index.html?head=127.0.0.1:8080&theme=${theme}${STATION.has(scr) ? '&station=1' : ''}#/${scr}`, { waitUntil: 'load' });
        await waitFn((s) => window.__screenReady === s && window.__st && window.__st.state, { timeout: 20000 }, scr).catch(async () => { const d = await page.evaluate(() => ({ conn: window.__st && window.__st.conn, why: window.__st && window.__st.connWhy, ready: window.__screenReady })).catch((er) => er.message); errors.push('not ready: ' + JSON.stringify(d)); });
        await sleep(scr === 'pec' || scr === 'health' || scr === 'rig' ? 2500 : 1500);
        // the red veil is fixed to the window; stretch it over the whole page for a full-page picture
        await page.evaluate(() => { const v = document.getElementById('theme-red'); if (v) { v.style.bottom = 'auto'; v.style.height = document.documentElement.scrollHeight + 'px'; } });
        // phone: grow the window to the whole page first, so the fixed bottom bar sits at the foot of the picture, not over content
        if (size === 'phone') {
          const h = await page.evaluate(() => document.documentElement.scrollHeight);
          if (puppeteer) await page.setViewport({ ...SIZES[size], height: h }); else await page.setViewportSize({ width: SIZES[size].width, height: h });
          await sleep(300);
          await page.evaluate(() => { const v = document.getElementById('theme-red'); if (v) v.style.height = document.documentElement.scrollHeight + 'px'; });
        }
        const file = path.join(OUT, `${scr}-${theme}${size === 'desktop' ? '' : '-' + size}.png`);
        await page.screenshot({ path: file, fullPage: true });
        const empty = await page.evaluate(() => document.querySelector('#view').innerText.trim().length < 20);
        report.push({ screen: scr, theme, size, ok: errors.length === 0 && !empty, errors, file: path.relative(path.join(APP, '..'), file) });
        console.log(`${errors.length || empty ? 'FAIL' : 'PASS'} ${scr} ${theme} ${size}${errors.length ? '  ' + errors.join(' | ') : ''}`);
        } catch (e) { report.push({ screen: scr, theme, size, ok: false, errors: [String(e.message || e)] }); console.log(`FAIL ${scr} ${theme} ${size}  ${e.message}`); }
        clearTimeout(guard);
        if (process.env.ST_DEBUG) console.log('  sim after page:', await fetch(sim.http + '/startracker/v1/op', { method: 'POST', body: '{"v":1,"id":1,"op":"job.status"}', signal: AbortSignal.timeout(3000) }).then((r) => r.text()).catch((e) => 'NO ANSWER ' + e.message));
        await browser.close().catch(() => {});
      }
    }
  }
} finally {
  await sim.stop();
  server.closeAllConnections();
  server.close();
}
fs.writeFileSync(path.join(OUT, 'report.json'), JSON.stringify(report, null, 1));
const bad = report.filter((r) => !r.ok).length;
console.log(`${report.length - bad} of ${report.length} screen renders passed`);
process.exit(bad ? 1 : 0);

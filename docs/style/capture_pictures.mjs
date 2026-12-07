// Screenshots of project pages for the style guide (docs/style/img/).
// Usage: node docs/style/capture_pictures.mjs   (Playwright + Chromium)
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
import { mkdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const out = path.join(root, 'docs/style/img');
mkdirSync(out, { recursive: true });
const shots = [
  ['docs/website/index.html', 'website-day.png', 'day', 1280, 820],
  ['docs/website/index.html', 'website-night.png', 'night', 1280, 820],
  ['docs/guides/p0-build-guide.html', 'build-guide.png', 'day', 1100, 820],
  ['hardware/production/rfq/reducers/canopus-reducer-rfq.html', 'rfq-cover.png', 'day', 1100, 820],
];
const b = await chromium.launch();
for (const [file, name, mode, w, h] of shots) {
  const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
  await p.addInitScript((m) => { try { for (const k of Object.keys(localStorage)) localStorage.removeItem(k); } catch (e) {} window.__mode = m; }, mode);
  await p.goto('file://' + path.join(root, file));
  await p.evaluate(() => document.fonts.ready);
  if (mode === 'night') {
    // Use the page's own switch: the first button whose text is "Night".
    const btn = p.getByRole('button', { name: /^night$/i }).first();
    if (await btn.count()) await btn.click(); else console.warn('no Night button on', file);
    await p.waitForTimeout(200);
  }
  await p.screenshot({ path: path.join(out, name) });
  await p.close();
  console.log('wrote', name);
}
await b.close();

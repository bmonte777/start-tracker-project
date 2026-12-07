// Canopus working book: print HTML files to PDF with headless Chromium (Playwright), one browser for every job.
// Usage: node tools/book/print.mjs jobs.json
//   jobs.json = [{ "html": "/abs/file.html", "pdf": "/abs/out.pdf", "css": "optional extra CSS", "wait": 0 }, ...]
// Page size and margins come from each page's @page rule (preferCSSPageSize). Fonts are waited for before printing.
import { createRequire } from 'node:module';
import fs from 'node:fs';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');

const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const browser = await chromium.launch();
const page = await browser.newPage();
for (const j of jobs) {
  await page.goto('file://' + j.html, { waitUntil: 'load' });
  if (j.css) await page.addStyleTag({ content: j.css });
  if (j.script) await page.evaluate(j.script);
  await page.evaluate(() => document.fonts.ready);
  await page.evaluate(async () => {
    const imgs = [...document.images];
    await Promise.all(imgs.map((i) => (i.complete ? null : new Promise((r) => { i.onload = i.onerror = r; }))));
  });
  if (j.wait) await page.waitForTimeout(j.wait);
  await page.emulateMedia({ media: 'print' });
  await page.pdf({ path: j.pdf, preferCSSPageSize: true, printBackground: true, format: 'A4', outline: !!j.outline, tagged: !!j.outline });
  console.log('printed', j.pdf.split('/').pop());
}
await browser.close();

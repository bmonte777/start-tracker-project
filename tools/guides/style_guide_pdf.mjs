// Prints docs/guides/canopus-style-guide.html (Day mode) to docs/guides/canopus-style-guide.pdf.
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const src = pathToFileURL(path.join(root, 'docs/guides/canopus-style-guide.html')).href + '?theme=day';
const b = await chromium.launch();
const p = await b.newPage();
await p.goto(src, { waitUntil: 'load' });
await p.pdf({ path: path.join(root, 'docs/guides/canopus-style-guide.pdf'), format: 'A4', printBackground: true,
  displayHeaderFooter: true, headerTemplate: '<span></span>',
  footerTemplate: '<div style="font-size:8px;width:100%;text-align:center;color:#888">Canopus style guide · <span class="pageNumber"></span> / <span class="totalPages"></span></div>' });
await b.close();
console.log('pdf written');

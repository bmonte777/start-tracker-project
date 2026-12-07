#!/usr/bin/env node
// Re-make the station sample PDFs in hardware/production/assembly/station/ from the sample report JSON there:
// the A4 end-of-line report and the 62 × 36 mm serial label, in the Turned fonts (D118) from app/ui/fonts.
//   node app/tools/station_samples.mjs [--out dir]
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { labelPdf, reportPdf } from '../shared/factory.js';
import { setPdfFonts } from '../shared/pdfmini.js';

const here = path.dirname(fileURLToPath(import.meta.url));
const DIR = path.join(here, '../../hardware/production/assembly/station');
const i = process.argv.indexOf('--out');
const OUT = i > 0 ? path.resolve(process.argv[i + 1]) : DIR;
const font = (f) => fs.readFileSync(path.join(here, '../ui/fonts', f));
setPdfFonts({ regular: font('instrument-sans-latin-400-normal.ttf'), bold: font('instrument-sans-latin-600-normal.ttf'),
  mono: font('jetbrains-mono-latin-400-normal.ttf') });
fs.mkdirSync(OUT, { recursive: true });
for (const f of fs.readdirSync(DIR).filter((n) => /^sample-report-.*\.json$/.test(n))) {
  const rep = JSON.parse(fs.readFileSync(path.join(DIR, f), 'utf8'));
  fs.writeFileSync(path.join(OUT, `sample-report-${rep.serial}.pdf`), reportPdf(rep));
  fs.writeFileSync(path.join(OUT, `sample-label-${rep.serial}.pdf`), labelPdf(rep));
  console.log('wrote', `sample-report-${rep.serial}.pdf`, `sample-label-${rep.serial}.pdf`);
}

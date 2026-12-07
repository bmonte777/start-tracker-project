// Canopus — the box label at station S6 (Phase 8, deliverable 10; D112, D114): 100 × 150 mm, portrait, black only,
// for a direct-thermal label printer. Same layout as tools/production/box_print.py (box_label), which made the template
// hardware/production/packaging/label/box-label-template.pdf: wordmark, serial with its QR code, the pack serial
// (the pack ships fitted inside the head, D114), packing date, contents, gross weight and box size, handling symbols.
// Used by the "Box label" page (app/ui/screens/boxlabel.js) and the node tests.
import { Pdf } from './pdfmini.js';
import { qrEncode } from './qr.js';
import { packSerial, validSerial } from './factory.js';

/** From hardware/production/packaging/packaging.json (box_and_foam.py, rev A, 7 Dec 2026). */
export const BOX = { outer_mm: [465, 365, 365], gross_kg: 9.2, rev: 'A' };
export const BOX_LABEL_MM = { w: 100, h: 150 };
export const CONTENTS = ['1  Canopus head, pack inside', '1  Latitude wedge', '1  Accessory bag: hex keys 2 / 2.5 / 3 mm,',
  '    USB-C cable, shutter cable', '1  Quick-start card'];

const pad2 = (n) => String(n).padStart(2, '0');
export const isoDate = (d = new Date()) => `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}`;

/** The fields printed on one box label. Throws on a serial that is not CAN-<batch>-<nnnn> (D112). */
export function boxLabelData(serial, { packed = new Date(), grossKg = BOX.gross_kg, eol = null } = {}) {
  const s = String(serial || '').trim().toUpperCase();
  if (!validSerial(s)) throw new Error('serial number: CAN-<batch>-<4 digits>, for example CAN-P2-0001');
  return { serial: s, pack: packSerial(s), packed: packed instanceof Date ? isoDate(packed) : String(packed), grossKg, box: BOX.outer_mm,
    eol: eol || null };
}

/** The 100 × 150 mm label as PDF bytes (mm from the top-left corner; box_print.py lays the same out from the bottom).
 *  Turned (D118), still black on white for the thermal printer (D112): "Canopus" wordmark in Instrument Sans SemiBold on
 *  the left, Instrument Sans text, JetBrains Mono for the pack serial and the date. Call loadPdfFonts() first in the app
 *  so the fonts are embedded; without them the PDF falls back to Helvetica and Courier. */
export function boxLabelPdf(data) {
  const { w, h } = BOX_LABEL_MM;
  const K = '#000000';
  const pdf = new Pdf({ title: `Canopus box label ${data.serial}` });
  const pg = pdf.page(w, h);
  const wm = 10 / 25.4 * 72;                                    // wordmark cap: 10 mm type, as box_print.wordmark
  pg.text(6, 17, wm, 'Canopus', { bold: true, color: K, track: -0.03 * wm });
  pg.line(5, 22, w - 5, 22, { lw: 0.8, color: K });
  pg.text(6, 28, 7, 'Motorised three-axis astro head', { color: K });
  const q = qrEncode(data.serial);
  const cell = 31 / (q.size + 2);
  pg.qr(w - 36 + cell, 35 + cell, q, cell);
  pg.text(6, 36, 6.5, 'Serial', { color: K });
  pg.text(6, 42, 13, data.serial, { bold: true, maxW: 56, color: K });
  pg.text(6, 50, 6.5, 'Battery pack', { color: K });
  pg.text(6, 55, 9, data.pack, { mono: true, maxW: 56, color: K });
  pg.text(6, 63, 6.5, 'Packed', { color: K });
  pg.text(6, 68, 9, data.packed || '____-__-__', { mono: true, color: K });
  pg.line(5, 73, w - 5, 73, { lw: 0.8, color: K });
  pg.text(6, 80, 8, 'Contents', { bold: true, color: K });
  let y = 86;
  for (const r of CONTENTS) { pg.text(6, y, 7, r, { color: K }); y += 4; }
  pg.line(5, y - 1, w - 5, y - 1, { lw: 0.8, color: K });
  pg.text(6, y + 5, 7, `Gross ${data.grossKg.toFixed(1)} kg`, { color: K });
  pg.text(6, y + 10, 7, `Box ${data.box[0]} x ${data.box[1]} x ${data.box[2]} mm`, { color: K });
  if (data.eol) pg.text(6, y + 15, 7, `End-of-line test ${data.eol}`, { color: K });
  // handling symbols (ISO 780 shapes, as box_print.arrows_up and glass): 18 mm high, bottom 6 mm above the edge
  const S = 18, base = h - 6;
  const ax = w - 18;                                             // "this way up": two arrows over a bar
  for (const dx of [-S * 0.22, S * 0.22]) {
    pg.line(ax + dx, base - S * 0.12, ax + dx, base - S * 0.72, { lw: S * 0.07 * 2.835, color: K });
    pg.poly([[ax + dx - S * 0.13, base - S * 0.66], [ax + dx + S * 0.13, base - S * 0.66], [ax + dx, base - S * 0.92]], { fill: K });
  }
  pg.line(ax - S * 0.4, base - S * 0.04, ax + S * 0.4, base - S * 0.04, { lw: S * 0.07 * 2.835, color: K });
  const gx = w - 42;                                             // "fragile": a stemmed glass
  pg.poly([[gx - S * 0.22, base - S * 0.92], [gx + S * 0.22, base - S * 0.92], [gx + S * 0.2, base - S * 0.68], [gx + S * 0.12, base - S * 0.52],
    [gx + S * 0.03, base - S * 0.46], [gx + S * 0.03, base - S * 0.12], [gx + S * 0.16, base - S * 0.06], [gx - S * 0.16, base - S * 0.06],
    [gx - S * 0.03, base - S * 0.12], [gx - S * 0.03, base - S * 0.46], [gx - S * 0.12, base - S * 0.52], [gx - S * 0.2, base - S * 0.68]], { fill: K });
  pg.text(6, h - 6, 5, `Canopus box label rev ${BOX.rev}`, { color: K });
  return pdf.bytes();
}

/** The same label as an HTML page for the system print dialog (page size 100 × 150 mm, no margins). qrSvg from qr.js.
 *  fontBase: where the app's font files are (app/ui/fonts, as seen from the page that prints). */
export function boxLabelHtml(data, qrSvg, fontBase = '') {
  const e = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const ff = (fam, file, wt) => (fontBase ? `@font-face{font-family:'${fam}';font-weight:${wt};src:url(${fontBase}${file}) format('woff2')}` : '');
  return `<!doctype html><html><head><title>${e(data.serial)}</title><style>
  ${ff('Instrument Sans', 'instrument-sans-latin-400-normal.woff2', 400)}${ff('Instrument Sans', 'instrument-sans-latin-600-normal.woff2', 600)}${ff('JetBrains Mono', 'jetbrains-mono-latin-400-normal.woff2', 400)}
  @page{size:100mm 150mm;margin:0} html,body{margin:0;background:#fff;color:#000;font-family:"Instrument Sans",Inter,Arial,sans-serif}
  .b{width:100mm;height:150mm;box-sizing:border-box;padding:0 5mm;position:relative;overflow:hidden}
  .w{position:absolute;left:6mm;top:6.5mm;font-weight:600;font-size:28.35pt;line-height:1;letter-spacing:-.03em}
  .r1{position:absolute;left:5mm;right:5mm;top:21.6mm;border-top:.8mm solid #000} .r2{top:72.6mm}
  .t{position:absolute;left:6mm;white-space:nowrap} .s{font-size:7pt} .k{font-size:6.5pt} .v{font-size:13pt;font-weight:600}
  .m{font-family:"JetBrains Mono",Consolas,monospace;font-size:9pt} .c{font-size:8pt;font-weight:600}
  .q{position:absolute;right:5mm;top:35mm;width:31mm;height:31mm} .q svg{width:100%;height:100%}
  .f{position:absolute;left:6mm;bottom:5mm;font-size:5pt}</style></head><body><div class="b">
  <div class="w">Canopus</div><div class="r1"></div><div class="t s" style="top:25.5mm">Motorised three-axis astro head</div>
  <div class="q">${qrSvg(data.serial, 1)}</div>
  <div class="t k" style="top:33.7mm">Serial</div><div class="t v" style="top:37.4mm">${e(data.serial)}</div>
  <div class="t k" style="top:47.7mm">Battery pack</div><div class="t m" style="top:51.8mm">${e(data.pack)}</div>
  <div class="t k" style="top:60.7mm">Packed</div><div class="t m" style="top:64.8mm">${e(data.packed)}</div><div class="r1 r2"></div>
  <div class="t c" style="top:77.2mm">Contents</div>
  ${CONTENTS.map((c, i) => `<div class="t s" style="top:${83.5 + i * 4}mm">${e(c).replace(/^ {4}/, '&emsp;&ensp;')}</div>`).join('')}
  <div class="r1" style="top:${86 + CONTENTS.length * 4 - 1.4}mm"></div>
  <div class="t s" style="top:${86 + CONTENTS.length * 4 + 2.5}mm">Gross ${data.grossKg.toFixed(1)} kg</div>
  <div class="t s" style="top:${86 + CONTENTS.length * 4 + 7.5}mm">Box ${data.box.join(' x ')} mm</div>
  ${data.eol ? `<div class="t s" style="top:${86 + CONTENTS.length * 4 + 12.5}mm">End-of-line test ${e(data.eol)}</div>` : ''}
  <div class="f">Canopus box label rev ${BOX.rev}</div></div></body></html>`;
}

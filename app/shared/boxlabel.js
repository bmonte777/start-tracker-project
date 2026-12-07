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

/** The 100 × 150 mm label as PDF bytes (mm from the top-left corner, as box_print.py lays it out from the bottom). */
export function boxLabelPdf(data) {
  const { w, h } = BOX_LABEL_MM;
  const pdf = new Pdf({ title: `Canopus box label ${data.serial}` });
  const pg = pdf.page(w, h);
  // wordmark: a four-point star and CANOPUS, centred 17 mm from the top
  pg.text(w / 2, 19, 26, 'CANOPUS', { bold: true, align: 'center' });
  pg.line(5, 22, w - 5, 22, { lw: 0.8 });
  pg.text(6, 28, 7, 'Motorised three-axis astro head');
  const q = qrEncode(data.serial);
  const cell = 31 / (q.size + 2);
  pg.qr(w - 36 + cell, 35 + cell, q, cell);
  pg.text(6, 36, 6.5, 'Serial');
  pg.text(6, 42, 12, data.serial, { bold: true, maxW: 56 });
  pg.text(6, 50, 6.5, 'Battery pack (fitted in the head)');
  pg.text(6, 55, 9, data.pack, { maxW: 56 });
  pg.text(6, 63, 6.5, 'Packed');
  pg.text(6, 68, 9, data.packed || '____-__-__');
  pg.line(5, 73, w - 5, 73, { lw: 0.8 });
  pg.text(6, 80, 7.5, 'Contents', { bold: true });
  let y = 86;
  for (const r of CONTENTS) { pg.text(6, y, 7, r); y += 4; }
  pg.line(5, y - 1, w - 5, y - 1, { lw: 0.8 });
  pg.text(6, y + 5, 7, `Gross ${data.grossKg.toFixed(1)} kg`);
  pg.text(6, y + 10, 7, `Box ${data.box[0]} x ${data.box[1]} x ${data.box[2]} mm`);
  if (data.eol) pg.text(6, y + 15, 7, `End-of-line test ${data.eol}`);
  // handling symbols, drawn: "this way up" arrows and "fragile" glass (ISO 780 shapes, simplified)
  const ax = w - 18, ay = h - 6;
  for (const dx of [0, 7]) {
    pg.line(ax + dx, ay, ax + dx, ay - 14, { lw: 1.2 });
    pg.line(ax + dx - 2.5, ay - 11, ax + dx, ay - 14.5, { lw: 1.2 });
    pg.line(ax + dx + 2.5, ay - 11, ax + dx, ay - 14.5, { lw: 1.2 });
  }
  pg.line(ax - 3, ay + 0.5, ax + 10, ay + 0.5, { lw: 1.2 });
  const gx = w - 40, gy = h - 6;
  pg.line(gx, gy - 17, gx + 9, gy - 17, { lw: 1 }); pg.line(gx, gy - 17, gx + 2, gy - 9, { lw: 1 }); pg.line(gx + 9, gy - 17, gx + 7, gy - 9, { lw: 1 });
  pg.line(gx + 2, gy - 9, gx + 7, gy - 9, { lw: 1 }); pg.line(gx + 4.5, gy - 9, gx + 4.5, gy - 2, { lw: 1 }); pg.line(gx + 1.5, gy, gx + 7.5, gy, { lw: 1.2 });
  pg.text(6, h - 6, 5, `Canopus box label rev ${BOX.rev}`);
  return pdf.bytes();
}

/** The same label as an HTML page for the system print dialog (page size 100 × 150 mm, no margins). qrSvg from qr.js. */
export function boxLabelHtml(data, qrSvg) {
  const e = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  return `<!doctype html><html><head><title>${e(data.serial)}</title><style>
  @page{size:100mm 150mm;margin:0} html,body{margin:0;background:#fff;color:#000;font-family:Arial,Helvetica,sans-serif}
  .b{width:100mm;height:150mm;box-sizing:border-box;padding:4mm 5mm;position:relative;overflow:hidden}
  .w{text-align:center;font-weight:700;font-size:26pt;letter-spacing:.12em;border-bottom:.8mm solid #000;padding-bottom:1mm}
  .s{font-size:7pt;margin:2mm 0 0} .k{font-size:6.5pt;margin-top:3mm} .v{font-size:12pt;font-weight:700} .m{font-family:Consolas,monospace;font-size:9pt}
  .q{position:absolute;right:5mm;top:33mm;width:31mm;height:31mm} .q svg{width:100%;height:100%}
  hr{border:0;border-top:.8mm solid #000;margin:3mm 0} ul{list-style:none;padding:0;margin:1mm 0;font-size:7pt;line-height:1.5}
  .f{position:absolute;left:5mm;bottom:4mm;font-size:5pt}</style></head><body><div class="b">
  <div class="w">CANOPUS</div><div class="s">Motorised three-axis astro head</div><div class="q">${qrSvg(data.serial, 1)}</div>
  <div class="k">Serial</div><div class="v">${e(data.serial)}</div>
  <div class="k">Battery pack (fitted in the head)</div><div class="m">${e(data.pack)}</div>
  <div class="k">Packed</div><div class="m">${e(data.packed)}</div><hr>
  <b style="font-size:7.5pt">Contents</b><ul>${CONTENTS.map((c) => `<li>${e(c).replace(/^ {4}/, '&emsp;&ensp;')}</li>`).join('')}</ul><hr>
  <div class="s">Gross ${data.grossKg.toFixed(1)} kg</div><div class="s">Box ${data.box.join(' x ')} mm</div>
  ${data.eol ? `<div class="s">End-of-line test ${e(data.eol)}</div>` : ''}
  <div class="f">Canopus box label rev ${BOX.rev}</div></div></body></html>`;
}

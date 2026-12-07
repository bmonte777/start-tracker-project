// Canopus — a small PDF writer for the test station's reports and labels (Phase 8, deliverable 8).
// Text in the PDF base fonts Helvetica and Helvetica-Bold (WinAnsi), filled and stroked rectangles and lines.
// Units are millimetres from the top-left corner of the page. No dependencies: the Windows app, Android and node share it.

const MM = 72 / 25.4;
// Helvetica advance widths (per 1,000 em) for characters 32–126, from the standard AFM
const W = [278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278, 333, 278, 278, 556, 556, 556, 556, 556, 556, 556, 556,
  556, 556, 278, 278, 584, 584, 584, 556, 1015, 667, 667, 722, 722, 667, 611, 778, 722, 278, 500, 667, 556, 833, 722, 778, 667,
  778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 278, 278, 278, 469, 556, 333, 556, 556, 500, 556, 556, 278, 556, 556, 222,
  222, 500, 222, 833, 556, 556, 556, 556, 333, 500, 278, 556, 500, 722, 500, 500, 500, 334, 260, 334, 584];
// characters outside Latin-1 that WinAnsi has (0x80–0x9F), and plain stand-ins for the rest
const WIN = { '€': 0x80, '‚': 0x82, '„': 0x84, '…': 0x85, '‘': 0x91, '’': 0x92, '“': 0x93, '”': 0x94, '•': 0x95, '–': 0x96, '—': 0x97, '™': 0x99 };
const SUB = { '″': '"', '′': "'", '−': '-', '≤': '<=', '≥': '>=', '→': '->', '×': 'x', '✓': 'v', '✗': 'x', '≈': '~', 'Δ': 'd' };

function winAnsi(s) {
  const out = [];
  for (const ch of String(s)) {
    if (SUB[ch]) { for (const c of SUB[ch]) out.push(c.charCodeAt(0)); continue; }
    const c = ch.codePointAt(0);
    if (WIN[ch]) out.push(WIN[ch]);
    else if (c < 256 && !(c >= 0x80 && c < 0xa0)) out.push(c);   // × is 0xD7 but was mapped above for readability
    else out.push(63);                                            // '?'
  }
  return out;
}

/** Width of a string in mm at a font size in points (bold is about 6 % wider). */
export function textWidth(s, size, bold = false) {
  let w = 0;
  for (const c of winAnsi(s)) w += c >= 32 && c <= 126 ? W[c - 32] : 556;
  return (w / 1000) * size * (bold ? 1.06 : 1) / MM;
}

const num = (v) => (Math.round(v * 100) / 100).toString();
function rgb(c) {
  if (!c) return [0, 0, 0];
  const h = c.replace('#', '');
  return [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
}

class Page {
  constructor(w, h) { this.w = w; this.h = h; this.ops = []; }
  _y(y) { return (this.h - y) * MM; }
  /** Text with its baseline at y. opt: bold, color, align ('left' | 'right' | 'center'), maxW (mm: shrinks to fit). */
  text(x, y, size, s, opt = {}) {
    let sz = size;
    if (opt.maxW) { const w = textWidth(s, sz, opt.bold); if (w > opt.maxW) sz = sz * opt.maxW / w; }
    const w = textWidth(s, sz, opt.bold);
    const xx = opt.align === 'right' ? x - w : opt.align === 'center' ? x - w / 2 : x;
    const bytes = winAnsi(s).map((c) => (c === 40 || c === 41 || c === 92 ? '\\' + String.fromCharCode(c) : c < 32 || c > 126 ? '\\' + c.toString(8).padStart(3, '0') : String.fromCharCode(c))).join('');
    const [r, g, b] = rgb(opt.color);
    this.ops.push(`BT /${opt.bold ? 'F2' : 'F1'} ${num(sz)} Tf ${num(r)} ${num(g)} ${num(b)} rg ${num(xx * MM)} ${num(this._y(y))} Td (${bytes}) Tj ET`);
    return w;
  }
  rect(x, y, w, h, opt = {}) {
    const p = `${num(x * MM)} ${num(this._y(y + h))} ${num(w * MM)} ${num(h * MM)} re`;
    if (opt.fill) { const [r, g, b] = rgb(opt.fill); this.ops.push(`${num(r)} ${num(g)} ${num(b)} rg ${p} f`); }
    if (opt.stroke) { const [r, g, b] = rgb(opt.stroke); this.ops.push(`${num(opt.lw ?? 0.3)} w ${num(r)} ${num(g)} ${num(b)} RG ${p} S`); }
  }
  line(x1, y1, x2, y2, opt = {}) {
    const [r, g, b] = rgb(opt.color);
    this.ops.push(`${num(opt.lw ?? 0.3)} w ${num(r)} ${num(g)} ${num(b)} RG ${num(x1 * MM)} ${num(this._y(y1))} m ${num(x2 * MM)} ${num(this._y(y2))} l S`);
  }
  /** A QR code from qr.js, `cell` mm per module, top-left at x, y (no quiet zone drawn). */
  qr(x, y, q, cell) {
    const parts = [];
    for (let r = 0; r < q.size; r++) for (let c = 0; c < q.size; c++) {
      if (q.modules[r][c]) parts.push(`${num((x + c * cell) * MM)} ${num(this._y(y + (r + 1) * cell))} ${num(cell * MM + 0.02)} ${num(cell * MM + 0.02)} re`);
    }
    this.ops.push(`0 0 0 rg ${parts.join(' ')} f`);
  }
}

export class Pdf {
  constructor(meta = {}) { this.pages = []; this.meta = meta; }
  page(wMm = 210, hMm = 297) { const p = new Page(wMm, hMm); this.pages.push(p); return p; }
  /** The finished file as bytes. */
  bytes() {
    const objs = [];
    const add = (s) => { objs.push(s); return objs.length; };
    const cat = add(null), pagesId = add(null);
    const f1 = add('<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>');
    const f2 = add('<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>');
    const kids = [];
    for (const p of this.pages) {
      const content = p.ops.join('\n');
      const cId = add(`<< /Length ${content.length} >>\nstream\n${content}\nendstream`);
      kids.push(add(`<< /Type /Page /Parent ${pagesId} 0 R /MediaBox [0 0 ${num(p.w * MM)} ${num(p.h * MM)}] ` +
        `/Resources << /Font << /F1 ${f1} 0 R /F2 ${f2} 0 R >> >> /Contents ${cId} 0 R >>`));
    }
    objs[cat - 1] = `<< /Type /Catalog /Pages ${pagesId} 0 R >>`;
    objs[pagesId - 1] = `<< /Type /Pages /Kids [${kids.map((k) => `${k} 0 R`).join(' ')}] /Count ${kids.length} >>`;
    const esc = (s) => String(s).replace(/[()\\]/g, (c) => '\\' + c).replace(/[^\x20-\x7e]/g, '?');
    const info = add(`<< /Title (${esc(this.meta.title || 'Canopus')}) /Producer (Canopus station app) ` +
      `/CreationDate (D:${(this.meta.date || new Date().toISOString()).replace(/[-:T]/g, '').slice(0, 14)}Z) >>`);
    let out = '%PDF-1.4\n%\xe2\xe3\xcf\xd3\n';
    const offs = [];
    objs.forEach((o, i) => { offs.push(out.length); out += `${i + 1} 0 obj\n${o}\nendobj\n`; });
    const xref = out.length;
    out += `xref\n0 ${objs.length + 1}\n0000000000 65535 f \n` + offs.map((o) => `${String(o).padStart(10, '0')} 00000 n \n`).join('');
    out += `trailer\n<< /Size ${objs.length + 1} /Root ${cat} 0 R /Info ${info} 0 R >>\nstartxref\n${xref}\n%%EOF\n`;
    const b = new Uint8Array(out.length);
    for (let i = 0; i < out.length; i++) b[i] = out.charCodeAt(i) & 0xff;
    return b;
  }
}

/** Base64 of bytes (for the Windows bridge and data: links). */
export function toBase64(bytes) {
  if (typeof Buffer !== 'undefined') return Buffer.from(bytes).toString('base64');
  let s = '';
  for (let i = 0; i < bytes.length; i += 0x8000) s += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
  return btoa(s);
}

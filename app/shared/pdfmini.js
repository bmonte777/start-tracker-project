// Canopus — a small PDF writer for the test station's reports and labels (Phase 8, deliverable 8).
// Text in the "Turned" fonts (D118): Instrument Sans Regular and SemiBold, JetBrains Mono for serials and dates, embedded
// as TrueType (WinAnsi) once setPdfFonts / loadPdfFonts has the font files; before that, the PDF base fonts Helvetica,
// Helvetica-Bold and Courier. Filled and stroked rectangles and lines.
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
// Latin-1 characters Instrument Sans has no glyph for
const SUB_SANS = { '±': '+/-', 'µ': 'u', '²': '2', '³': '3', '¹': '1', '¼': '1/4', '½': '1/2', '¾': '3/4', '¬': '-', '¤': '?', '¦': '|', '\u00ad': '-' };

// ------------------------------------------------------------------ embedded TrueType fonts
// FONTS.F1 regular, F2 bold (SemiBold), F3 mono: { name, bytes, unitsPerEm, widths[32..255] per 1,000 em, bbox, ascent, descent, cap }
let FONTS = null;
const be16 = (b, o) => (b[o] << 8) | b[o + 1];
const s16 = (b, o) => { const v = be16(b, o); return v & 0x8000 ? v - 0x10000 : v; };
const be32 = (b, o) => ((b[o] << 24) >>> 0) + (b[o + 1] << 16) + (b[o + 2] << 8) + b[o + 3];
const WIN_INV = Object.fromEntries(Object.entries(WIN).map(([ch, c]) => [c, ch.codePointAt(0)]));

/** Read what a simple TrueType font object needs from a .ttf file: metrics, the Unicode cmap and the PostScript name. */
function parseTtf(bytes) {
  const b = bytes instanceof Uint8Array ? bytes : new Uint8Array(bytes);
  const tables = {};
  for (let i = 0, n = be16(b, 4); i < n; i++) { const o = 12 + i * 16; tables[String.fromCharCode(b[o], b[o + 1], b[o + 2], b[o + 3])] = be32(b, o + 8); }
  const head = tables.head, hhea = tables.hhea, hmtx = tables.hmtx, os2 = tables['OS/2'];
  const upm = be16(b, head + 18);
  const bbox = [s16(b, head + 36), s16(b, head + 38), s16(b, head + 40), s16(b, head + 42)];
  const nH = be16(b, hhea + 34);
  const adv = (g) => be16(b, hmtx + 4 * Math.min(g, nH - 1));
  // cmap format 4, platform 3 encoding 1
  const cm = tables.cmap; let sub = 0;
  for (let i = 0, n = be16(b, cm + 2); i < n; i++) { const o = cm + 4 + i * 8; if (be16(b, o) === 3 && be16(b, o + 2) === 1) sub = cm + be32(b, o + 4); }
  const glyph = (u) => {
    if (!sub || be16(b, sub) !== 4) return 0;
    const segX2 = be16(b, sub + 6), ends = sub + 14, starts = ends + segX2 + 2, deltas = starts + segX2, offs = deltas + segX2;
    for (let i = 0; i < segX2 / 2; i++) {
      if (u > be16(b, ends + 2 * i)) continue;
      const st = be16(b, starts + 2 * i); if (u < st) return 0;
      const ro = be16(b, offs + 2 * i), d = be16(b, deltas + 2 * i);
      if (!ro) return (u + d) & 0xffff;
      const g = be16(b, offs + 2 * i + ro + 2 * (u - st)); return g ? (g + d) & 0xffff : 0;
    }
    return 0;
  };
  const widths = [], has = new Set();
  for (let c = 32; c <= 255; c++) { const u = WIN_INV[c] || c, g = glyph(u); if (g) has.add(c); widths.push(Math.round(adv(g) * 1000 / upm)); }
  let name = 'Font';
  const nm = tables.name;
  if (nm) {
    const cnt = be16(b, nm + 2), str = nm + be16(b, nm + 4);
    for (let i = 0; i < cnt; i++) {
      const r = nm + 6 + i * 12;
      if (be16(b, r + 6) !== 6) continue;
      const len = be16(b, r + 8), off = str + be16(b, r + 10), wide = be16(b, r) !== 1;
      let t = ''; for (let k = 0; k < len; k += wide ? 2 : 1) t += String.fromCharCode(wide ? be16(b, off + k) : b[off + k]);
      name = t.replace(/[^A-Za-z0-9-]/g, ''); break;
    }
  }
  const k = 1000 / upm;
  return { name, bytes: b, widths, has, bbox: bbox.map((v) => Math.round(v * k)),
    ascent: Math.round(s16(b, hhea + 4) * k), descent: Math.round(s16(b, hhea + 6) * k),
    cap: os2 && be16(b, os2) >= 2 ? Math.round(s16(b, os2 + 88) * k) : 700 };
}

/** Use these TrueType files (bytes) for every PDF made from now on: { regular, bold, mono }. */
export function setPdfFonts({ regular, bold, mono }) {
  FONTS = { F1: parseTtf(regular), F2: parseTtf(bold), F3: parseTtf(mono) };
}
/** Fetch the bundled font files (app/ui/fonts) once; true when the PDFs will carry the Turned fonts. */
export async function loadPdfFonts(base = 'fonts/') {
  if (FONTS) return true;
  try {
    const get = async (f) => new Uint8Array(await (await fetch(base + f)).arrayBuffer());
    setPdfFonts({ regular: await get('instrument-sans-latin-400-normal.ttf'), bold: await get('instrument-sans-latin-600-normal.ttf'),
      mono: await get('jetbrains-mono-latin-400-normal.ttf') });
    return true;
  } catch (e) { return false; }
}
export const pdfFontsLoaded = () => !!FONTS;

function winAnsi(s, font = null) {
  const out = [];
  for (const ch of String(s)) {
    if (SUB[ch]) { for (const c of SUB[ch]) out.push(c.charCodeAt(0)); continue; }
    if (font && SUB_SANS[ch] && font !== 'F3' && FONTS) { for (const c of SUB_SANS[ch]) out.push(c.charCodeAt(0)); continue; }
    const c = ch.codePointAt(0);
    if (WIN[ch]) out.push(WIN[ch]);
    else if (c < 256 && !(c >= 0x80 && c < 0xa0)) out.push(c);   // × is 0xD7 but was mapped above for readability
    else out.push(63);                                            // '?'
  }
  return out;
}

const fontKey = (bold, mono) => (mono ? 'F3' : bold ? 'F2' : 'F1');
/** Width of a string in mm at a font size in points (with the base fonts: Helvetica, bold about 6 % wider, Courier 600). */
export function textWidth(s, size, bold = false, mono = false) {
  const k = fontKey(bold, mono);
  let w = 0;
  if (FONTS) { const f = FONTS[k]; for (const c of winAnsi(s, k)) w += c >= 32 && c <= 255 ? f.widths[c - 32] : 500; return (w / 1000) * size / MM; }
  for (const c of winAnsi(s)) w += mono ? 600 : c >= 32 && c <= 126 ? W[c - 32] : 556;
  return (w / 1000) * size * (bold && !mono ? 1.06 : 1) / MM;
}

/** "Turned" print colours (D118, tools/style/turned.py, Day): pages print light. */
export const TURNED = { ink: '#23262A', muted: '#53585E', faint: '#5F6469', line: '#BEC2C6', panel: '#F3F3F1', ground: '#E3E4E2',
  titanium: '#8D939A', accent: '#5B3F9E', accentSoft: '#E9E4F4', ok: '#266B42', okSoft: '#E2EFE6', warn: '#8A4E00', bad: '#B42318', badSoft: '#F7E1DE' };

const num = (v) => (Math.round(v * 100) / 100).toString();
function rgb(c) {
  if (!c) return [0, 0, 0];
  const h = c.replace('#', '');
  return [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
}

class Page {
  constructor(w, h) { this.w = w; this.h = h; this.ops = []; }
  _y(y) { return (this.h - y) * MM; }
  /** Text with its baseline at y. opt: bold, mono, color, align ('left' | 'right' | 'center'), maxW (mm: shrinks to fit),
   *  track (letter spacing in points). */
  text(x, y, size, s, opt = {}) {
    let sz = size;
    const k = fontKey(opt.bold, opt.mono), tr = opt.track || 0, n = winAnsi(s, k).length;
    const width = (z) => textWidth(s, z, opt.bold, opt.mono) + (tr * n) / MM;
    if (opt.maxW) { const w = width(sz); if (w > opt.maxW) sz = sz * opt.maxW / w; }
    const w = width(sz);
    const xx = opt.align === 'right' ? x - w : opt.align === 'center' ? x - w / 2 : x;
    const bytes = winAnsi(s, k).map((c) => (c === 40 || c === 41 || c === 92 ? '\\' + String.fromCharCode(c) : c < 32 || c > 126 ? '\\' + c.toString(8).padStart(3, '0') : String.fromCharCode(c))).join('');
    const [r, g, b] = rgb(opt.color);
    // Tc (letter spacing) lives on after ET, so every text run sets it
    this.ops.push(`BT /${k} ${num(sz)} Tf ${num(tr)} Tc ${num(r)} ${num(g)} ${num(b)} rg ${num(xx * MM)} ${num(this._y(y))} Td (${bytes}) Tj ET`);
    return w;
  }
  /** Rectangle, top-left x, y. opt: fill, stroke, lw, r (corner radius, mm). */
  rect(x, y, w, h, opt = {}) {
    let p = `${num(x * MM)} ${num(this._y(y + h))} ${num(w * MM)} ${num(h * MM)} re`;
    if (opt.r) {
      const r = Math.min(opt.r, w / 2, h / 2), k = 0.4477 * r, X = (v) => num(v * MM), Y = (v) => num(this._y(v));
      p = `${X(x + r)} ${Y(y)} m ${X(x + w - r)} ${Y(y)} l ${X(x + w - k)} ${Y(y)} ${X(x + w)} ${Y(y + k)} ${X(x + w)} ${Y(y + r)} c ` +
        `${X(x + w)} ${Y(y + h - r)} l ${X(x + w)} ${Y(y + h - k)} ${X(x + w - k)} ${Y(y + h)} ${X(x + w - r)} ${Y(y + h)} c ` +
        `${X(x + r)} ${Y(y + h)} l ${X(x + k)} ${Y(y + h)} ${X(x)} ${Y(y + h - k)} ${X(x)} ${Y(y + h - r)} c ` +
        `${X(x)} ${Y(y + r)} l ${X(x)} ${Y(y + k)} ${X(x + k)} ${Y(y)} ${X(x + r)} ${Y(y)} c h`;
    }
    if (opt.fill) { const [r, g, b] = rgb(opt.fill); this.ops.push(`${num(r)} ${num(g)} ${num(b)} rg ${p} f`); }
    if (opt.stroke) { const [r, g, b] = rgb(opt.stroke); this.ops.push(`${num(opt.lw ?? 0.3)} w ${num(r)} ${num(g)} ${num(b)} RG ${p} S`); }
  }
  line(x1, y1, x2, y2, opt = {}) {
    const [r, g, b] = rgb(opt.color);
    this.ops.push(`${num(opt.lw ?? 0.3)} w ${num(r)} ${num(g)} ${num(b)} RG ${num(x1 * MM)} ${num(this._y(y1))} m ${num(x2 * MM)} ${num(this._y(y2))} l S`);
  }
  /** A closed polygon through [[x, y], …] (mm). opt: fill, stroke, lw. */
  poly(pts, opt = {}) {
    const p = pts.map(([x, y], i) => `${num(x * MM)} ${num(this._y(y))} ${i ? 'l' : 'm'}`).join(' ') + ' h';
    if (opt.fill) { const [r, g, b] = rgb(opt.fill); this.ops.push(`${num(r)} ${num(g)} ${num(b)} rg ${p} f`); }
    if (opt.stroke) { const [r, g, b] = rgb(opt.stroke); this.ops.push(`${num(opt.lw ?? 0.3)} w ${num(r)} ${num(g)} ${num(b)} RG ${p} S`); }
  }
  /** A filled circle (and/or outline), centre x, y, radius r (mm). opt: fill, stroke, lw. */
  circle(x, y, r, opt = {}) {
    const k = 0.5523 * r, X = (v) => num(v * MM), Y = (v) => num(this._y(v));
    const p = `${X(x + r)} ${Y(y)} m ${X(x + r)} ${Y(y - k)} ${X(x + k)} ${Y(y - r)} ${X(x)} ${Y(y - r)} c ` +
      `${X(x - k)} ${Y(y - r)} ${X(x - r)} ${Y(y - k)} ${X(x - r)} ${Y(y)} c ${X(x - r)} ${Y(y + k)} ${X(x - k)} ${Y(y + r)} ${X(x)} ${Y(y + r)} c ` +
      `${X(x + k)} ${Y(y + r)} ${X(x + r)} ${Y(y + k)} ${X(x + r)} ${Y(y)} c h`;
    if (opt.fill) { const [r1, g, b] = rgb(opt.fill); this.ops.push(`${num(r1)} ${num(g)} ${num(b)} rg ${p} f`); }
    if (opt.stroke) { const [r1, g, b] = rgb(opt.stroke); this.ops.push(`${num(opt.lw ?? 0.3)} w ${num(r1)} ${num(g)} ${num(b)} RG ${p} S`); }
  }
  /** Lathe-ring glyph (the one Turned ornament) centred at x, y, outer radius r mm; violet boss unless boss is false. */
  rings(x, y, r, opt = {}) {
    const col = opt.color || TURNED.ink, n = opt.n || 3;
    for (let i = 0; i < n; i++) this.circle(x, y, r * (1 - i / (n + 0.6)), { stroke: col, lw: opt.lw ?? 0.35 });
    if (opt.boss !== false) this.circle(x, y, r * 0.3, { fill: opt.boss || TURNED.accent });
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
    const bin = (bytes) => { let t = ''; for (let i = 0; i < bytes.length; i += 0x8000) t += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000)); return t; };
    const font = (base, f) => {
      if (!f) return add(`<< /Type /Font /Subtype /Type1 /BaseFont /${base} /Encoding /WinAnsiEncoding >>`);
      const file = add(`<< /Length ${f.bytes.length} /Length1 ${f.bytes.length} >>\nstream\n${bin(f.bytes)}\nendstream`);
      const desc = add(`<< /Type /FontDescriptor /FontName /${f.name} /Flags 32 /FontBBox [${f.bbox.join(' ')}] /ItalicAngle 0 ` +
        `/Ascent ${f.ascent} /Descent ${f.descent} /CapHeight ${f.cap} /StemV 80 /FontFile2 ${file} 0 R >>`);
      return add(`<< /Type /Font /Subtype /TrueType /BaseFont /${f.name} /FirstChar 32 /LastChar 255 /Widths [${f.widths.join(' ')}] ` +
        `/Encoding /WinAnsiEncoding /FontDescriptor ${desc} 0 R >>`);
    };
    const f1 = font('Helvetica', FONTS?.F1), f2 = font('Helvetica-Bold', FONTS?.F2), f3 = font('Courier', FONTS?.F3);
    const kids = [];
    for (const p of this.pages) {
      const content = p.ops.join('\n');
      const cId = add(`<< /Length ${content.length} >>\nstream\n${content}\nendstream`);
      kids.push(add(`<< /Type /Page /Parent ${pagesId} 0 R /MediaBox [0 0 ${num(p.w * MM)} ${num(p.h * MM)}] ` +
        `/Resources << /Font << /F1 ${f1} 0 R /F2 ${f2} 0 R /F3 ${f3} 0 R >> >> /Contents ${cId} 0 R >>`));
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

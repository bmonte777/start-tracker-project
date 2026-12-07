// Box label (station S6, Phase 8, deliverable 10; D112, D114): the 100 × 150 mm label for the shipping box, with the
// head serial and its QR code, the pack serial (the pack ships fitted in the head), the packing date, contents, weight
// and box size. Prints through the system dialog on the S6 direct-thermal printer, or saves the PDF.
// Logic: app/shared/boxlabel.js (tested in tests/boardtest.test.mjs).
import { $, esc, pageHead, prefs, toast } from '../app.js';
import { BOX, boxLabelData, boxLabelHtml, boxLabelPdf, isoDate } from '../../shared/boxlabel.js';
import { loadPdfFonts } from '../../shared/pdfmini.js';

const FONTS = new URL('fonts/', location.href).href;   // Turned fonts for the label page and the PDF (D118)
import { nextSerial, validSerial } from '../../shared/factory.js';
import { qrSvg } from '../../shared/qr.js';

export function leave() { window.onkeydown = null; }

function printHtml(html) {
  const f = document.createElement('iframe');
  f.style.cssText = 'position:fixed;right:0;bottom:0;width:0;height:0;border:0';
  document.body.appendChild(f);
  f.contentDocument.open(); f.contentDocument.write(html); f.contentDocument.close();
  setTimeout(() => { f.contentWindow.focus(); f.contentWindow.print(); setTimeout(() => f.remove(), 60000); }, 200);
}

export async function render(root) {
  loadPdfFonts('fonts/');
  const last = prefs.get('box-last-serial', '');
  root.innerHTML = pageHead('Station S6', 'Box label',
    'The label for the shipping box: head serial and QR code, the pack fitted inside the head, packing date, contents, weight and box size.') + `
  <div class="grid three factory">
    <section class="card lead span2"><h2>Head going into the box</h2>
      <div class="row2 wide1"><label class="f">Head serial (scan the head label)<input id="serial" autocomplete="off" spellcheck="false"
          value="${esc(last ? nextSerial(last) : prefs.get('factory-last-serial', '') || 'CAN-P2-0001')}" placeholder="CAN-P2-0001"></label>
        <label class="f">Packed on<input id="date" type="date" value="${isoDate()}"></label></div>
      <div class="row2 wide1 mt"><label class="f">End-of-line result (optional)<input id="eol" maxlength="30" placeholder="PASS 2027-03-01"></label>
        <label class="f">Gross weight, kg<input id="kg" type="number" step="0.1" min="1" max="30" value="${BOX.gross_kg}"></label></div>
      <div class="btns mt"><button id="print" class="primary">Print label (Enter)</button><button id="pdf">Save PDF</button></div>
      <p class="small mt">Before printing: head in the bottom tray with its pack fitted (D114), wedge and accessory bag in their pockets, quick-start card on top,
        lid tray in. The label goes on the box's front panel, top right. Printer: 100 × 150 mm direct-thermal labels; set the paper size once in the print dialog.</p></section>
    <section class="card"><h2>Preview</h2><div id="prev" style="background:#fff;border-radius:8px;padding:6px;max-width:260px"></div>
      <p class="small" id="msg"></p></section>
  </div>`;
  const read = () => boxLabelData($('#serial', root).value, { packed: $('#date', root).value || isoDate(), grossKg: Number($('#kg', root).value) || BOX.gross_kg,
    eol: $('#eol', root).value.trim() || null });
  const preview = () => {
    const s = $('#serial', root).value.trim().toUpperCase();
    if (!validSerial(s)) { $('#prev', root).innerHTML = ''; $('#msg', root).textContent = 'Serial: CAN-<batch>-<4 digits>'; return null; }
    const d = read();
    const html = boxLabelHtml(d, qrSvg, FONTS);
    $('#prev', root).innerHTML = `<iframe title="Label preview" style="width:100mm;height:150mm;border:0;transform:scale(.62);transform-origin:0 0;margin-bottom:-57mm"></iframe>`;
    const f = $('#prev iframe', root);
    f.contentDocument.open(); f.contentDocument.write(html); f.contentDocument.close();
    $('#msg', root).textContent = `Pack ${d.pack} · ${d.packed}`;
    return d;
  };
  for (const id of ['#serial', '#date', '#eol', '#kg']) $(id, root).oninput = preview;
  const done = (d) => { prefs.set('box-last-serial', d.serial); $('#serial', root).value = nextSerial(d.serial); preview(); };
  $('#print', root).onclick = () => {
    const d = preview();
    if (!d) { toast('Scan the head serial first', 'bad'); return; }
    printHtml(boxLabelHtml(d, qrSvg, FONTS));
    toast(`Label for ${d.serial}`);
    done(d);
  };
  $('#pdf', root).onclick = () => {
    const d = preview();
    if (!d) return;
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([boxLabelPdf(d)], { type: 'application/pdf' }));
    a.download = `box-label-${d.serial}.pdf`;
    document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 2000);
  };
  window.onkeydown = (e) => { if (e.key === 'Enter' && e.target.id === 'serial') $('#print', root).click(); };
  preview();
}

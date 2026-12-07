// Board test (test station S1, Phase 8, D113): runs the station script of hardware/production/board-jigs/README.md
// on the pogo-pin jigs ST-931/932/933 through the interface board ST-934, or on the simulated station (no hardware).
// Every board gets a report kept against its serial (JSON + A4 PDF) and a line in the running log; a board with no
// JLCPCB 2D code gets a 24 × 12 mm station label. Logic: app/shared/boardtest.js (tested in tests/boardtest.test.mjs).
import { $, esc, pageHead, prefs, toast } from '../app.js';
import { hasShell, native } from '../../shared/native.js';
import {
  BOARDS, BOARD_STEPS, BOARD_STEP_LABEL, boardBand, boardCsvRow, boardLabelPdf, boardReportBase, boardReportPdf, boardUnit,
  buildBoardReport, nextBoardSerial, nominalSeconds, runBoardTest, validBoardSerial,
} from '../../shared/boardtest.js';
import { SimJig } from '../../shared/jigsim.js';
import { validSerial } from '../../shared/factory.js';
import { qrSvg } from '../../shared/qr.js';
import { loadPdfFonts, toBase64 } from '../../shared/pdfmini.js';

let ac = null, alive = false;
export function leave() { alive = false; if (ac) ac.abort(); ac = null; window.onkeydown = null; }

/** Faults the simulated station can put on the board in the nest, to see each failure path. */
const SIM_FAULTS = {
  'ST-501': [['', 'Good board'], ['short', 'Short on the supply'], ['rail', '+3V3 rail low (3.10 V)'], ['menuL', 'ESP32 cannot load the RP2354A (SWD fallback)'],
    ['swd', 'SWD dead too (BOOTSEL + USB fallback)'], ['vmot16', 'Boost reads 14.8 V at 16 V'], ['oldRp', 'RP2354A keeps an old version']],
  'ST-520': [['', 'Good board'], ['jump', 'Encoder jumps during the turn'], ['weakField', 'Weak magnetic field'], ['crc', 'SPI CRC errors'], ['noPwm', 'No PWM output']],
  'ST-602': [['', 'Good board'], ['noWake', 'Gauge does not wake'], ['gaugeOffsetMv', 'Gauge reads 40 mV high per cell'], ['fuseDriven', 'Fuse gate driven'], ['fetOpen', 'Discharge FET open']],
};
const faultObj = (k) => (!k ? {} : k === 'rail' ? { rail: { '+3V3': 3.10 } } : k === 'crc' ? { crc: 3 } : k === 'gaugeOffsetMv' ? { gaugeOffsetMv: 40 } : { [k]: true });

function download(name, bytes, type) {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([bytes], { type }));
  a.download = name;
  document.body.appendChild(a);
  a.click();
  setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 2000);
}
function printBoardLabel(serial) {
  const f = document.createElement('iframe');
  f.style.cssText = 'position:fixed;right:0;bottom:0;width:0;height:0;border:0';
  document.body.appendChild(f);
  const d = f.contentDocument, F = new URL('fonts/', location.href).href;
  d.open();
  d.write(`<!doctype html><html><head><title>${esc(serial)}</title><style>@page{size:24mm 12mm;margin:0}
    @font-face{font-family:'Instrument Sans';font-weight:600;src:url(${F}instrument-sans-latin-600-normal.woff2) format('woff2')}
    @font-face{font-family:'JetBrains Mono';font-weight:400;src:url(${F}jetbrains-mono-latin-400-normal.woff2) format('woff2')}
    html,body{margin:0;background:#fff;color:#000;font-family:"Instrument Sans",Inter,Arial,sans-serif}
    .l{width:24mm;height:12mm;display:flex;align-items:center;gap:1mm;padding:0 1mm;box-sizing:border-box;overflow:hidden}
    .l svg{width:9mm;height:9mm;flex:none} b{display:block;font-size:4.8pt;font-weight:600} i{font-style:normal;font-size:4.6pt;font-family:"JetBrains Mono",Consolas,monospace}</style></head>
    <body><div class="l">${qrSvg(serial, 1)}<div><b>${esc(serial.split('-')[0])}</b><i>${esc(serial.split('-').slice(1).join('-'))}</i></div></div></body></html>`);
  d.close();
  setTimeout(() => { f.contentWindow.focus(); f.contentWindow.print(); setTimeout(() => f.remove(), 60000); }, 200);
}

export async function render(root) {
  loadPdfFonts('fonts/');   // report PDFs in the Turned fonts (D118)
  const board0 = prefs.get('board-kind', 'ST-501');
  root.innerHTML = pageHead('Test station S1', 'Board test',
    'Each mainboard, cartridge board and battery board on its pogo-pin jig before it goes into a head (D113): short check, rails, programming, encoder and gauge checks.') + `
  <div class="grid three factory">
    <section class="card lead span2"><h2>Board in the jig</h2>
      <div class="row2 wide1"><label class="f">Board<select id="kind">${Object.entries(BOARDS).map(([k, d]) => `<option value="${k}"${k === board0 ? ' selected' : ''}>${esc(d.title)} · jig ${d.jig}</option>`).join('')}</select></label>
        <label class="f">Operator<input id="op" maxlength="12" value="${esc(prefs.get('factory-operator', ''))}" placeholder="initials"></label></div>
      <div class="row2 wide1 mt"><label class="f">Board serial (scan its code)<input id="serial" autocomplete="off" spellcheck="false" placeholder="ST501-P2-0001"></label>
        <label class="f">Station<input id="station" maxlength="16" value="${esc(prefs.get('board-station', 'S1-A'))}"></label></div>
      <div class="row2 wide1 mt"><label class="f">Fitted in head (optional)<input id="head" autocomplete="off" spellcheck="false" placeholder="CAN-P2-0001"></label>
        <label class="f">Release ESP32 / RP2354A<input id="rel" value="${esc(prefs.get('board-release', '0.2.0/0.2.0'))}" placeholder="0.2.0/0.2.0"></label></div>
      <div class="row2 wide1 mt"><label class="f">Station<select id="link"><option value="sim">Simulated station (no hardware)</option>
          <option value="jig"${hasShell() ? '' : ' disabled'}>ST-934 jig on this laptop${hasShell() ? '' : ' (Windows app only)'}</option></select></label>
        <label class="f" id="faultbox">Simulated board<select id="fault"></select></label></div>
      <div class="btns mt"><button id="start" class="primary">Start (Enter)</button><button id="abort" class="danger" disabled>Abort</button><button id="newlabel">Print a board label</button></div>
      <p class="small mt">Scan the board's code (or print a station label for a board without one), lay it in the nest, close the clamp, press Start. Green: pass tray. Red: fail tray, with the printed report.</p></section>
    <section class="card"><h2>Status</h2><div id="state" class="state">Ready</div><div class="progress"><span id="bar" style="width:0"></span></div>
      <table class="mt"><tr><td>Board</td><td id="sn">—</td></tr><tr><td>Step</td><td id="stp">—</td></tr><tr><td>Machine time</td><td id="el">—</td></tr>
        <tr><td>Items</td><td id="cnt">—</td></tr></table></section>
    <section class="card lead span3" id="prompt" hidden><h2>Operator</h2><div id="ptext" class="state" style="font-size:22px"></div>
      <div class="btns mt"><button id="pfail" class="danger" style="min-width:160px">Cannot do it (F)</button></div></section>
    <section class="card span2"><h2>Results</h2><div class="results" style="max-height:520px"><table id="res"><thead><tr><th>Step</th><th>Item</th><th>Value</th><th>Pass band</th><th>Verdict</th></tr></thead><tbody></tbody></table></div>
      <p class="small">* working limit until the P1 bring-up sets it.</p></section>
    <section class="card"><h2>Steps</h2><ol class="steps" id="steps"></ol></section>
    <section class="card" id="done" hidden><h2>Report</h2><div id="verdict" class="state"></div><p id="why" class="small"></p>
      <div class="btns"><button id="again">Save again</button><button id="folder">Open folder</button></div><p id="saved" class="small mt"></p></section>
  </div>`;
  alive = true;
  const kind = $('#kind', root), fault = $('#fault', root), link = $('#link', root);
  let status = null, report = null, promptAnswer = null;
  const jigOf = () => BOARDS[kind.value].jig;
  const setKind = () => {
    prefs.set('board-kind', kind.value);
    fault.innerHTML = SIM_FAULTS[kind.value].map(([k, t]) => `<option value="${k}">${esc(t)}</option>`).join('');
    const last = prefs.get(`board-last-${kind.value}`, '');
    $('#serial', root).value = nextBoardSerial(last, kind.value, prefs.get('factory-batch', 'P2'));
    steps(null);
  };
  link.onchange = () => { $('#faultbox', root).hidden = link.value !== 'sim'; };

  const steps = (s) => {
    const jig = s?.jig || jigOf();
    $('#steps', root).innerHTML = BOARD_STEPS[jig].map((k) => {
      const t = s?.step_s?.[k];
      const fail = (s?.results || []).some((r) => r.step === k && r.verdict === 'fail');
      const cls = t !== undefined ? (fail ? 'step bad' : 'step done') : s?.step === k ? 'step on' : 'step';
      return `<li class="${cls}"><div><b${fail ? ' class="bad-t"' : ''}>${esc(BOARD_STEP_LABEL[k] || k)}</b>${t !== undefined ? `<div class="small">${t.toFixed(1)} s</div>` : ''}</div></li>`;
    }).join('');
  };
  const results = (s) => {
    $('#res tbody', root).innerHTML = (s.results || []).map((r) => {
      const u = boardUnit(r.unit || ''), b = boardBand(r);
      const cls = r.verdict === 'fail' ? 'bad-t' : r.verdict === 'pass' ? 'ok-t' : '';
      const v = Math.abs(r.value) >= 100 ? r.value.toFixed(1) : Math.abs(r.value) >= 1 ? r.value.toFixed(2) : r.value.toFixed(3);
      return `<tr><td>${esc(BOARD_STEP_LABEL[r.step] || r.step)}</td><td>${esc(r.item)}${r.pending_p1 ? ' *' : ''}</td><td>${esc(v + u)}</td>` +
        `<td>${b === 'record' ? '—' : esc(b + u)}</td><td class="${cls}"><b>${esc(r.verdict.toUpperCase())}</b>${r.note ? `<div class="small">${esc(r.note)}</div>` : ''}</td></tr>`;
    }).join('');
  };
  const show = (s) => {
    if (!alive) return;
    status = s;
    const running = s.state === 'running';
    $('#state', root).textContent = { running: 'Testing', passed: 'Passed', failed: 'Failed', aborted: 'Aborted' }[s.state] || s.state;
    $('#state', root).className = 'state ' + (s.state === 'passed' || running ? 'ok' : 'bad');
    const done = Object.keys(s.step_s || {}).length;
    $('#bar', root).style.width = `${running ? Math.min(99, (done / s.steps) * 100) : 100}%`;
    $('#sn', root).textContent = `${s.serial} (${s.board})`;
    $('#stp', root).textContent = running && s.step ? `${s.step_no} of ${s.steps} · ${BOARD_STEP_LABEL[s.step] || s.step}` : '—';
    $('#el', root).textContent = `${(s.elapsed_s || 0).toFixed(1)} s (about ${nominalSeconds(s.jig)} s)`;
    const n = (v) => (s.results || []).filter((r) => r.verdict === v).length;
    $('#cnt', root).textContent = `${n('pass')} pass · ${n('fail')} fail · ${n('record')} recorded`;
    if (!running || s.step !== 'spindle') $('#prompt', root).hidden = true;
    steps(s); results(s);
  };

  const save = async () => {
    const pdf = boardReportPdf(report), base = boardReportBase(report), json = JSON.stringify(report, null, 2);
    if (hasShell()) {
      try {
        const r = await native('boardSave', { serial: report.serial, base, json, pdf_b64: toBase64(pdf), csv_row: boardCsvRow(report) });
        $('#saved', root).textContent = `Saved in ${r.folder}`;
        return;
      } catch (e) { toast('Could not save: ' + e.message, 'bad'); }
    }
    download(`${base}.json`, json, 'application/json');
    download(`${base}.pdf`, pdf, 'application/pdf');
    $('#saved', root).textContent = `Downloaded ${base}.json and .pdf`;
  };
  $('#again', root).onclick = () => report && save();
  $('#folder', root).hidden = !hasShell();
  $('#folder', root).onclick = () => report && native('boardOpenFolder', { serial: report.serial }).catch((e) => toast(e.message, 'bad'));
  $('#newlabel', root).onclick = () => {
    const s = $('#serial', root).value.trim().toUpperCase();
    if (!validBoardSerial(s)) { toast('Type or scan a board serial first', 'bad'); return; }
    printBoardLabel(s);
  };
  $('#pfail', root).onclick = () => { if (promptAnswer) promptAnswer({ ok: false, note: 'operator could not turn the spindle' }); };

  const start = async () => {
    if (status?.state === 'running') return;
    const serial = $('#serial', root).value.trim().toUpperCase();
    if (!validBoardSerial(serial)) { toast('Board serial: scan the board code, or use ST501-P2-0001 and print a label', 'bad'); return; }
    const head = $('#head', root).value.trim().toUpperCase();
    if (head && !validSerial(head)) { toast('Head serial: CAN-<batch>-<4 digits>, or leave it empty', 'bad'); return; }
    const [esp, rp] = $('#rel', root).value.split('/').map((x) => x.trim());
    prefs.set('board-release', `${esp}/${rp}`);
    prefs.set('factory-operator', $('#op', root).value.trim());
    prefs.set('board-station', $('#station', root).value.trim());
    const sim = link.value === 'sim';
    const jigLink = sim
      ? new SimJig({ plate: jigOf(), release: { esp, rp }, faults: faultObj(fault.value), seed: Date.now() % 100000, latencyMs: 25 })
      : { cmd: (line) => native('jigCommand', { line }) };
    ac = new AbortController();
    report = null;
    $('#done', root).hidden = true; $('#saved', root).textContent = '';
    $('#start', root).disabled = true; $('#abort', root).disabled = false;
    const started = new Date();
    const st = await runBoardTest(jigLink, {
      board: kind.value, serial, release: { esp, rp }, signal: ac.signal, onStatus: show,
      timeScale: sim ? 0.2 : 1,
      onPrompt: (p) => new Promise((resolve) => {
        promptAnswer = resolve;
        $('#ptext', root).textContent = p.text;
        $('#prompt', root).hidden = false;
        if (sim) setTimeout(() => jigLink.operatorTurn(), 800);               // the simulated operator turns the spindle
      }),
    });
    promptAnswer = null;
    show(st);
    $('#start', root).disabled = false; $('#abort', root).disabled = true;
    if (!alive) return;
    report = buildBoardReport(st, { started, finished: new Date(), station: $('#station', root).value.trim(), operator: $('#op', root).value.trim(),
      head_serial: head, simulated: sim });
    $('#done', root).hidden = false;
    $('#verdict', root).textContent = report.verdict;
    $('#verdict', root).className = 'state ' + (report.verdict === 'PASS' ? 'ok' : 'bad');
    $('#why', root).textContent = report.verdict === 'PASS' ? 'All items within limits: take the board out, put it in the pass tray.'
      : `${report.reason}. Fail tray, with the printed report.`;
    await save();
    if (report.verdict !== 'ABORTED') {
      prefs.set(`board-last-${kind.value}`, serial);
      $('#serial', root).value = nextBoardSerial(serial, kind.value, serial.split('-')[1] || 'P2');
    }
  };
  $('#start', root).onclick = start;
  $('#abort', root).onclick = () => ac && ac.abort();
  kind.onchange = setKind;
  window.onkeydown = (e) => {
    if (!alive) return;
    if (e.key === 'Enter' && e.target.id === 'serial') start();
    if ((e.key === 'f' || e.key === 'F') && !$('#prompt', root).hidden && e.target.tagName !== 'INPUT') $('#pfail', root).click();
  };
  setKind();
  link.onchange();
}

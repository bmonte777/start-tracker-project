// Factory test (test station S5, Phase 8 deliverable 8 part 2): drives the head's end-of-line test (factory.*, API 1.2),
// shows the operator prompts with Pass / Fail, live progress and results, then keeps the report per serial (JSON + PDF)
// and prints the serial label. On Windows the files go to Documents\Canopus\Factory\<serial>\ through the backend
// (st_bridge.factorySave); in a plain browser they download. Logic: app/shared/factory.js (tested in tests/factory.test.mjs).
import { $, esc, needHead, pageHead, prefs, store, toast } from '../app.js';
import { hasShell, native } from '../../shared/native.js';
import {
  LOADED_PRESETS, RETEST, STEPS, STEP_LABEL, Station, buildReport, csvRow, fmtBand, fmtUnit, labelPdf, loadedCheckDue, nextSerial,
  overallProgress, planSteps, reportBase, reportPdf, validSerial,
} from '../../shared/factory.js';
import { qrSvg } from '../../shared/qr.js';
import { loadPdfFonts, toBase64 } from '../../shared/pdfmini.js';

let timer = null, alive = false;
export function leave() { alive = false; if (timer) clearTimeout(timer); timer = null; window.onkeydown = null; }

const mins = (s) => (s >= 90 ? `${(s / 60).toFixed(1)} min` : `${Math.round(s)} s`);

function download(name, bytes, type) {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([bytes], { type }));
  a.download = name;
  document.body.appendChild(a);
  a.click();
  setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 2000);
}

/** Print the 62 × 36 mm label (TZe-261 tape) through the system print dialog (pick the label printer once; it is remembered). */
function printLabel(rep) {
  const f = document.createElement('iframe');
  f.style.cssText = 'position:fixed;right:0;bottom:0;width:0;height:0;border:0';
  document.body.appendChild(f);
  const d = f.contentDocument, F = new URL('fonts/', location.href).href;
  d.open();
  d.write(`<!doctype html><html><head><title>${esc(rep.serial)}</title><style>
    @font-face{font-family:'Instrument Sans';font-weight:400;src:url(${F}instrument-sans-latin-400-normal.woff2) format('woff2')}
    @font-face{font-family:'Instrument Sans';font-weight:600;src:url(${F}instrument-sans-latin-600-normal.woff2) format('woff2')}
    @page{size:62mm 36mm;margin:0} html,body{margin:0;background:#fff;color:#000;font-family:"Instrument Sans",Inter,Arial,sans-serif}
    .l{width:62mm;height:36mm;display:flex;align-items:center;gap:2mm;padding:0 2mm;box-sizing:border-box;overflow:hidden}
    .l svg{width:25mm;height:25mm;flex:none} .t b{display:block;font-size:9pt;font-weight:600;letter-spacing:-.03em} .t .s{font-size:12pt;font-weight:600;margin:1mm 0}
    .t i{display:block;font-style:normal;font-size:6.5pt}</style></head><body><div class="l">${qrSvg(rep.serial, 3)}
    <div class="t"><b>Canopus</b><div class="s">${esc(rep.serial)}</div>
    <i>${rep.loaded ? 'Loaded check' : 'End-of-line'} ${esc(rep.verdict)} ${esc(rep.finished.slice(0, 10))}</i>
    <i>fw ${esc(rep.head.fw || '—')} · ${esc(rep.operator || '')}</i></div></div></body></html>`);
  d.close();
  setTimeout(() => { f.contentWindow.focus(); f.contentWindow.print(); setTimeout(() => f.remove(), 60000); }, 200);
}

export async function render(root) {
  loadPdfFonts('fonts/');   // report and label PDFs in the Turned fonts (D118)
  const last = prefs.get('factory-last-serial', '');
  root.innerHTML = pageHead('Test station S5', 'Factory test',
    'The end-of-line test the head runs on itself: power, operator checks, encoders, map, travel, lost motion, tracking, park and the 30 min PEC run-in.') + `
  <div class="grid three factory">
    <section class="card lead span2" id="runcard"><h2>Head on the stand</h2>
      <div class="row2 wide1"><label class="f">Serial number<input id="serial" autocomplete="off" spellcheck="false" value="${esc(nextSerial(last, prefs.get('factory-batch', 'P2')))}" placeholder="CAN-P2-0001"></label>
        <label class="f">Operator<input id="op" maxlength="12" value="${esc(prefs.get('factory-operator', ''))}" placeholder="initials"></label></div>
      <div class="row2 mt"><label class="f">Run<select id="preset"><option value="full">Full test (about 43 min)</option>
          <option value="after_mechanical_fix">Re-test after a mechanical fix (no operator checks)</option><option value="without_pec">Without the PEC run-in (13 min)</option>
          <option value="loaded_sample">Loaded sample check, payload dummy (about 12 min)</option>
          <option value="custom">Choose the steps…</option></select></label>
        <label class="f">Station<input id="station" maxlength="16" value="${esc(prefs.get('factory-station', 'S5-A'))}"></label></div>
      <details id="custom" class="mt"><summary>Steps to run</summary><div class="kv mt" id="steplist">${STEPS.map((s) => `<label class="chk"><input type="checkbox" value="${s}" checked> ${esc(STEP_LABEL[s])}</label>`).join('')}</div></details>
      <div class="btns mt"><button id="start" class="primary">Start test</button><button id="abort" class="danger" disabled>Abort</button></div>
      <p class="small mt" id="before">Before you start: head on the stand plate, pack in, test load on port B, shutter tester on the 2.5 mm jack, charger ready (not plugged in).</p></section>
    <section class="card"><h2>Status</h2><div id="state" class="state">Ready</div><div class="progress"><span id="bar" style="width:0"></span></div>
      <table class="mt"><tr><td>Serial</td><td id="sn">—</td></tr><tr><td>Step</td><td id="stp">—</td></tr><tr><td>Elapsed</td><td id="el">—</td></tr>
        <tr><td>Left (about)</td><td id="left">—</td></tr><tr><td>Items</td><td id="cnt">—</td></tr></table></section>
    <section class="card lead span3" id="prompt" hidden><h2>Operator check</h2><div id="ptext" class="state" style="font-size:22px"></div>
      <label class="f mt">Note (optional)<input id="pnote" maxlength="80" placeholder="what you saw"></label>
      <div class="btns mt" id="pbtns"><button id="pass" class="primary" style="min-width:140px">Pass</button><button id="fail" class="danger" style="min-width:140px">Fail</button></div></section>
    <section class="card span2"><h2>Results</h2><div class="results" style="max-height:520px"><table id="res"><thead><tr><th>Step</th><th>Item</th><th>Value</th><th>Pass band</th><th>Verdict</th></tr></thead><tbody></tbody></table></div>
      <p class="small">* working limit until the P0/P1 measurements set it.</p></section>
    <section class="card"><h2>Steps</h2><ol class="steps" id="steps"></ol></section>
    <section class="card" id="done" hidden><h2>Report</h2><div id="verdict" class="state"></div><p id="why" class="small"></p>
      <div class="btns"><button id="label" class="primary">Print label</button><button id="again">Save again</button><button id="folder">Open folder</button></div>
      <p id="saved" class="small mt"></p></section>
  </div>`;
  if (needHead(root)) return;
  alive = true;
  const st = new Station(store.client);
  let limits = null, run = null, report = null, answered = '';
  try { limits = await st.limits(); } catch (e) { toast('This head has no factory-test mode (firmware older than API 1.2)', 'bad'); return; }

  const preset = $('#preset', root), custom = $('#custom', root);
  const loadedRun = () => LOADED_PRESETS.has(preset.value);
  const BEFORE = $('#before', root).textContent;
  preset.onchange = () => {
    custom.open = preset.value === 'custom';
    $('#before', root).textContent = loadedRun()
      ? 'Loaded sample check (D111), on a head that has passed the full test: head on the stand plate, pack in, payload dummy ST-904/905 at hand with the mass on its centre mark. The head asks when to fit it, when to move the mass to +30 mm and when to take it off.'
      : BEFORE;
  };
  const skipList = () => {
    if (preset.value !== 'custom') return RETEST[preset.value] || [];
    return [...root.querySelectorAll('#steplist input')].filter((i) => !i.checked).map((i) => i.value);
  };

  const steps = (s) => {
    const plan = s?.serial ? planSteps(run?.skip || [], !!run?.loaded) : planSteps(skipList(), loadedRun());
    $('#steps', root).innerHTML = plan.map((k) => {
      const t = s?.step_s?.[k];
      const fail = (s?.results || []).some((r) => r.step === k && r.verdict === 'fail');
      const cls = t !== undefined ? (fail ? 'step bad' : 'step done') : s?.step === k ? 'step on' : 'step';
      const note = t !== undefined ? mins(t) : s?.step === k ? 'running…' : mins(limits.step_nominal_s?.[k] ?? 0);
      return `<li class="${cls}"><div><b${fail ? ' class="bad-t"' : ''}>${esc(STEP_LABEL[k] || k)}</b><div class="small">${esc(note)}</div></div></li>`;
    }).join('');
  };
  steps(null);
  root.querySelectorAll('#steplist input').forEach((i) => { i.onchange = () => steps(null); });
  preset.addEventListener('change', () => steps(null));

  const results = (s) => {
    $('#res tbody', root).innerHTML = (s.results || []).map((r) => {
      const u = fmtUnit(r.unit || ''), b = fmtBand(r);
      const cls = r.verdict === 'fail' ? 'bad-t' : r.verdict === 'pass' ? 'ok-t' : '';
      return `<tr><td>${esc(STEP_LABEL[r.step] || r.step)}</td><td>${esc(r.item)}${r.pending_p1 ? ' *' : ''}</td><td>${Number(r.value).toFixed(2)}${esc(u)}</td>` +
        `<td>${b === 'record' ? '—' : esc(b + u)}</td><td class="${cls}"><b>${esc(r.verdict.toUpperCase())}</b>${r.note ? `<div class="small">${esc(r.note)}</div>` : ''}</td></tr>`;
    }).join('');
  };

  const prompt = (s) => {
    const box = $('#prompt', root);
    const show = s.state === 'running' && s.prompt && (s.needs_answer || s.step === 'charge');
    box.hidden = !show;
    if (!show) return;
    $('#ptext', root).textContent = s.prompt;
    $('#pbtns', root).hidden = !s.needs_answer;
    if (s.needs_answer && answered !== s.step) { $('#pass', root).disabled = false; $('#fail', root).disabled = false; }
  };
  const answer = async (ok) => {
    const s = run?.last;
    if (!s?.needs_answer) return;
    answered = s.step;
    $('#pass', root).disabled = true; $('#fail', root).disabled = true;
    try { await st.confirm(s.step, ok, $('#pnote', root).value); $('#pnote', root).value = ''; } catch (e) { answered = ''; toast(e.headMsg || e.message, 'bad'); }
  };
  $('#pass', root).onclick = () => answer(true);
  $('#fail', root).onclick = () => answer(false);
  window.onkeydown = (e) => {                                   // keyboard at the station: P = pass, F = fail
    if (!alive || $('#prompt', root).hidden || e.target.tagName === 'INPUT') return;
    if (e.key === 'p' || e.key === 'P') answer(true);
    if (e.key === 'f' || e.key === 'F') answer(false);
  };

  const save = async () => {
    const pdf = reportPdf(report), lab = labelPdf(report), base = reportBase(report);
    const json = JSON.stringify(report, null, 2);
    if (hasShell()) {
      try {
        const r = await native('factorySave', { serial: report.serial, base, json, pdf_b64: toBase64(pdf), label_b64: toBase64(lab), csv_row: csvRow(report) });
        $('#saved', root).textContent = `Saved in ${r.folder}`;
        return;
      } catch (e) { toast('Could not save: ' + e.message, 'bad'); }
    }
    download(`${base}.json`, json, 'application/json');
    download(`${base}.pdf`, pdf, 'application/pdf');
    $('#saved', root).textContent = `Downloaded ${base}.json and .pdf`;
  };
  $('#again', root).onclick = () => report && save();
  $('#label', root).onclick = () => report && printLabel(report);
  $('#folder', root).onclick = () => (hasShell() && report ? native('factoryOpenFolder', { serial: report.serial }).catch((e) => toast(e.message, 'bad')) : toast('Needs the Windows app'));
  $('#folder', root).hidden = !hasShell();

  const showStatus = async (s) => {
    if (!alive) return;
    if (run) run.last = s;
    const running = s.state === 'running';
    $('#state', root).textContent = { idle: 'Ready', running: 'Testing', passed: 'Passed', failed: 'Failed', aborted: 'Aborted' }[s.state] || s.state;
    $('#state', root).className = 'state ' + (s.state === 'passed' || running ? 'ok' : s.state === 'failed' || s.state === 'aborted' ? 'bad' : '');
    $('#bar', root).style.width = (overallProgress(s) * 100).toFixed(1) + '%';
    $('#sn', root).textContent = s.serial || '—';
    $('#stp', root).textContent = running ? `${s.step_no} of ${s.steps} · ${STEP_LABEL[s.step] || s.step}` : '—';
    $('#el', root).textContent = mins(s.elapsed_s || 0);
    $('#left', root).textContent = running ? mins(s.remaining_s || 0) : '—';
    const n = (v) => (s.results || []).filter((r) => r.verdict === v).length;
    $('#cnt', root).textContent = `${n('pass')} pass · ${n('fail')} fail · ${n('record')} recorded`;
    $('#start', root).disabled = running; $('#abort', root).disabled = !running;
    steps(s); results(s); prompt(s);
    if (run && !running && !run.finished) {
      run.finished = true;
      report = buildReport(s, { started: run.started, finished: new Date(), station: run.station, operator: run.operator, info: store.client.info, skip: run.skip, loaded: run.loaded });
      $('#done', root).hidden = false;
      $('#verdict', root).textContent = report.verdict;
      $('#verdict', root).className = 'state ' + (report.verdict === 'PASS' ? 'ok' : 'bad');
      const due = !report.loaded && report.verdict === 'PASS' && loadedCheckDue(report.serial, { produced: prefs.get('factory-produced', 0) });
      $('#why', root).textContent = (report.reason ? `First failure: ${report.reason}. Red tag, report on the head, rework shelf.`
        : `All items within limits. Fit the pass label; the pack in this box is ${report.pack_serial}.`) +
        (due ? ' This head is due for the loaded sample check (D111): choose "Loaded sample check" and run it now.' : '');
      if (!report.loaded && report.verdict === 'PASS') prefs.set('factory-produced', prefs.get('factory-produced', 0) + 1);
      await save();
      if (!report.loaded) {                                     // a loaded check re-uses a serial; the next new head is unchanged
        prefs.set('factory-last-serial', report.serial);
        $('#serial', root).value = nextSerial(report.serial);
      }
    }
  };

  const poll = async () => {
    if (!alive) return;
    try { await showStatus(await st.status()); } catch (e) { /* link drop: the head keeps testing; poll again */ }
    timer = setTimeout(poll, 1000);
  };

  $('#start', root).onclick = async (e) => {
    const serial = $('#serial', root).value.trim().toUpperCase();
    if (!validSerial(serial)) { toast('Serial number: CAN-<batch>-<4 digits>, for example CAN-P2-0001', 'bad'); return; }
    const skip = skipList();
    prefs.set('factory-operator', $('#op', root).value.trim());
    prefs.set('factory-station', $('#station', root).value.trim());
    prefs.set('factory-batch', serial.split('-')[1]);
    e.target.disabled = true;
    try {
      const loaded = loadedRun();
      await st.start(serial, skip, { loaded });
      run = { started: new Date(), skip, loaded, station: $('#station', root).value.trim(), operator: $('#op', root).value.trim(), finished: false, last: null };
      report = null; answered = '';
      $('#done', root).hidden = true; $('#saved', root).textContent = '';
      toast(`Testing ${serial}`);
    } catch (err) { toast(err.headMsg || err.message, 'bad'); e.target.disabled = false; }
  };
  $('#abort', root).onclick = async () => { if (confirm('Abort the test? Every axis stops; nothing is saved on the head.')) { try { await st.abort(); } catch (e) { toast(e.message, 'bad'); } } };

  // a test that was already running (page reopened) is picked up again; its report is kept when it ends
  try {
    const s0 = await st.status();
    if (s0.state === 'running') run = { started: new Date(Date.now() - (s0.elapsed_s || 0) * 1000), skip: [], loaded: false, station: $('#station', root).value, operator: $('#op', root).value, finished: false, last: s0 };
  } catch (e) { /* */ }
  poll();
}

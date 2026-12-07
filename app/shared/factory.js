// Canopus — the test-station logic (Phase 8, deliverable 8 part 2): drives the head's factory-test mode
// (API 1.2 factory.*, firmware/esp32s3/components/st_proto/factory.cpp), builds the report kept per serial (JSON and
// PDF) and the serial label (62 × 36 mm, QR code). Used by the "Factory test" page (app/ui/screens/factory.js) and by
// the node tests against the simulator (app/tests/factory.test.mjs). Plan: hardware/production/assembly/assembly-line-plan.md.
import { Pdf, TURNED, textWidth } from './pdfmini.js';
import { qrEncode } from './qr.js';

/** Serial numbers (D112): CAN-<batch>-<4 digits>, e.g. CAN-P2-0001 (P2 pilot), CAN-2701-0042 (production batch 2027-01).
 *  The pack in the same box carries CANPK-<batch>-<4 digits> with the same batch and number. */
export const SERIAL_RE = /^CAN-[A-Z0-9]{2,6}-\d{4}$/;
export function validSerial(s) { return SERIAL_RE.test(String(s || '').trim().toUpperCase()); }
export const PACK_SERIAL_RE = /^CANPK-[A-Z0-9]{2,6}-\d{4}$/;
/** The pack serial that goes with a head serial (D112): CAN-P2-0007 -> CANPK-P2-0007. */
export function packSerial(headSerial) {
  const s = String(headSerial || '').trim().toUpperCase();
  return validSerial(s) ? s.replace(/^CAN-/, 'CANPK-') : '';
}
/** The serial after the last one used at this station (same batch, number + 1). */
export function nextSerial(last, batch = 'P2') {
  const m = /^CAN-([A-Z0-9]{2,6})-(\d{4})$/.exec(String(last || '').toUpperCase());
  if (!m) return `CAN-${batch}-0001`;
  return `CAN-${m[1]}-${String((parseInt(m[2], 10) + 1) % 10000).padStart(4, '0')}`;
}

export const STEPS = ['power', 'charge', 'buttons', 'display', 'led', 'port_b', 'shutter', 'radio', 'encoders', 'calibration', 'range',
  'lost_motion', 'tracking', 'park', 'pec'];
export const STEP_LABEL = {
  power: 'Power and rails', charge: 'USB-C charger', buttons: 'Buttons', display: 'Display', led: 'Status LED', port_b: 'Port B load',
  shutter: 'Shutter port', radio: 'Wi-Fi and BLE', encoders: 'Encoder noise', calibration: 'Encoder map', range: 'Full travel',
  lost_motion: 'Lost motion', tracking: 'Tracking', park: 'Park', pec: 'PEC run-in',
  load: 'Fit payload dummy', balance_centre: 'Balance, mass centred', shift: 'Mass to +30 mm', balance: 'Balance, +30 mm',
  loaded_tracking: 'Loaded tracking', unload: 'Remove dummy',
};
/** The loaded sample check (D111): payload dummy ST-904/905, run after tracking and before park with factory.start {loaded:true}. */
export const LOADED_STEPS = ['load', 'balance_centre', 'shift', 'balance', 'loaded_tracking', 'unload'];
export const OPERATOR_STEPS = ['buttons', 'display', 'led', 'port_b', 'shutter', 'radio', 'load', 'shift', 'unload'];
/** Re-test presets (assembly line plan, "When a head fails"). */
export const RETEST = {
  full: [],
  after_mechanical_fix: ['charge', 'buttons', 'display', 'led', 'port_b', 'shutter', 'radio'],
  without_pec: ['pec'],
  // D111: on a head that has just passed the full test: power, the six loaded steps, park (about 12 min on the stand)
  loaded_sample: STEPS.filter((k) => k !== 'power' && k !== 'park'),
};
/** Presets that add the loaded steps. */
export const LOADED_PRESETS = new Set(['loaded_sample']);
/** The steps a run will make, in the head's order (power .. tracking, [loaded check], park, pec). */
export function planSteps(skip = [], loaded = false) {
  const order = [...STEPS.slice(0, STEPS.indexOf('park')), ...(loaded ? LOADED_STEPS : []), 'park', 'pec'];
  return order.filter((k) => !skip.includes(k));
}
/**
 * Is this head due for the loaded sample check (D111)? 1 in 25 during P2 and the first 100 heads of production
 * (numbers 0001, 0026, 0051, 0076 of each batch), then 1 in 50 (0001, 0051, ...) once those all passed (allPassed).
 */
export function loadedCheckDue(serial, { produced = 0, allPassed = true } = {}) {
  const m = /^CAN-([A-Z0-9]{2,6})-(\d{4})$/.exec(String(serial || '').trim().toUpperCase());
  if (!m) return false;
  const n = parseInt(m[2], 10);
  const every = m[1] === 'P2' || produced < 100 || !allPassed ? 25 : 50;
  return (n - 1) % every === 0;
}

/** Thin wrapper over a connected StClient. */
export class Station {
  constructor(client) { this.client = client; }
  limits() { return this.client.request('factory.limits'); }
  /** Start the test; a head still parked from an earlier test (or from the box) is unparked first. */
  async start(serial, skip = [], { loaded = false } = {}) {
    await this.client.request('unpark');                // harmless when not parked; the head refuses to test a parked head
    const args = { serial: String(serial).trim().toUpperCase(), skip };
    if (loaded) args.loaded = true;                     // D111 loaded sample check (API 1.2, firmware with D111)
    return this.client.request('factory.start', args);
  }
  status() { return this.client.request('factory.status'); }
  confirm(step, ok, note = '') { return this.client.request('factory.confirm', { step, ok: !!ok, note: String(note || '') }); }
  abort() { return this.client.request('factory.abort'); }
  /**
   * Poll until the test ends. onStatus(status) is called every poll; onPrompt(status) when a prompt needs an answer
   * (return {ok, note} or a promise of it; the station page shows Pass / Fail buttons, the tests answer at once).
   */
  async run({ pollMs = 1000, onStatus, onPrompt, timeoutMs = 4 * 3600e3 } = {}) {
    const t0 = Date.now();
    let asked = '';
    for (;;) {
      const st = await this.status();
      if (onStatus) onStatus(st);
      if (st.state !== 'running') return st;
      if (st.needs_answer && onPrompt && asked !== st.step) {
        asked = st.step;
        Promise.resolve(onPrompt(st)).then((a) => (a ? this.confirm(st.step, a.ok, a.note) : null)).catch(() => { asked = ''; });
      }
      if (Date.now() - t0 > timeoutMs) throw new Error('factory test did not end');
      await new Promise((r) => setTimeout(r, pollMs));
    }
  }
}

/** Overall progress 0..1: head time so far against that plus the nominal time still to run (factory.status remaining_s). */
export function overallProgress(st) {
  if (!st || st.state === 'idle') return 0;
  if (st.state !== 'running') return 1;
  const doneS = Object.values(st.step_s || {}).reduce((a, s) => a + s, 0) + (st.step_elapsed_s || 0);
  const total = doneS + (Number.isFinite(st.remaining_s) ? st.remaining_s : 0);
  return total > 0 ? Math.min(0.995, doneS / total) : 0;
}

const pad2 = (n) => String(n).padStart(2, '0');
function stamp(d) { return `${d.getFullYear()}${pad2(d.getMonth() + 1)}${pad2(d.getDate())}-${pad2(d.getHours())}${pad2(d.getMinutes())}`; }
function localIso(d) {
  const o = -d.getTimezoneOffset();
  return `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}T${pad2(d.getHours())}:${pad2(d.getMinutes())}:${pad2(d.getSeconds())}` +
    `${o >= 0 ? '+' : '-'}${pad2(Math.floor(Math.abs(o) / 60))}:${pad2(Math.abs(o) % 60)}`;
}

/**
 * The report kept against the serial: everything factory.status returned plus who, where and with what.
 * meta: {info (hello: name, fw, api, platform), station, operator, started (Date), finished (Date), skip, app}
 */
export function buildReport(st, meta = {}) {
  const started = meta.started instanceof Date ? meta.started : new Date();
  const finished = meta.finished instanceof Date ? meta.finished : new Date();
  const results = (st.results || []).map((r) => ({ ...r }));
  const verdict = st.state === 'passed' ? 'PASS' : st.state === 'failed' ? 'FAIL' : st.state === 'aborted' ? 'ABORTED' : String(st.state || '').toUpperCase();
  return {
    kind: 'canopus-eol-report',
    version: 1,
    serial: st.serial,
    verdict,
    reason: st.reason || '',
    started: localIso(started),
    finished: localIso(finished),
    head_time_s: st.elapsed_s,
    station: meta.station || '',
    operator: meta.operator || '',
    app: meta.app || 'Canopus station app',
    head: { name: meta.info?.name || '', fw: meta.info?.fw || '', api: meta.info?.api || '', platform: meta.info?.platform || '' },
    skipped: meta.skip || [],
    loaded: !!meta.loaded,
    pack_serial: packSerial(st.serial),
    step_s: st.step_s || {},
    counts: {
      pass: results.filter((r) => r.verdict === 'pass').length,
      fail: results.filter((r) => r.verdict === 'fail').length,
      record: results.filter((r) => r.verdict === 'record').length,
      pending_p1: results.filter((r) => r.pending_p1).length,
    },
    results,
  };
}

/** File name stem: CAN-P2-0001_20261207-1432_PASS */
export function reportBase(rep) {
  const d = new Date(rep.finished);
  return `${rep.serial}_${stamp(Number.isNaN(d.getTime()) ? new Date() : d)}_${rep.verdict}`;
}

/** One line for the station's running log (factory-log.csv). */
export const CSV_HEADER = 'serial,finished,verdict,reason,head_time_s,pass,fail,record,station,operator,fw';
export function csvRow(rep) {
  const q = (v) => { const s = String(v ?? ''); return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s; };
  return [rep.serial, rep.finished, rep.verdict, rep.reason, rep.head_time_s, rep.counts.pass, rep.counts.fail, rep.counts.record,
    rep.station, rep.operator, rep.head.fw].map(q).join(',');
}

const band = (r) => {
  const f = (v) => (v === null || v === undefined ? null : Number(v));
  const lo = f(r.lo), hi = f(r.hi);
  if (lo === null && hi === null) return 'record';
  if (lo !== null && hi !== null && lo === hi) return `= ${lo}`;
  if (lo !== null && hi !== null && lo === 0) return `<= ${hi}`;
  if (lo !== null && hi !== null) return `${lo} – ${hi}`;
  return lo !== null ? `>= ${lo}` : `<= ${hi}`;
};
const UNIT = { arcsec: '″', C: '°C', '': '' };
export const fmtUnit = (u) => (u in UNIT ? UNIT[u] : ` ${u}`);
export const fmtBand = band;

/** The A4 report as PDF bytes (prints light; one or more pages). Graphic system "Turned" (D118): Instrument Sans, ink and
 *  muted text, thin steel rules, violet only for the overall PASS; pass and fail items in the ok and bad colours. */
export function reportPdf(rep) {
  const T = TURNED;
  const pdf = new Pdf({ title: `Canopus end-of-line test ${rep.serial}`, date: new Date(rep.finished).toISOString?.() });
  const ok = rep.verdict === 'PASS';
  let pg, y, pageNo = 0;
  const L = 15, R = 195;
  const head = () => {
    pg = pdf.page(210, 297);
    pageNo++;
    pg.rings(L + 2.6, 16.4, 2.6);
    pg.text(L + 7, 18, 11, 'Canopus', { bold: true, color: T.ink, track: -0.33 });
    pg.text(L + 25, 18, 9, rep.loaded ? 'Loaded sample check report' : 'End-of-line test report', { color: T.muted });
    pg.text(R, 18, 9, `${rep.serial} · page ${pageNo}`, { align: 'right', color: T.muted });
    pg.line(L, 21.5, R, 21.5, { color: T.line, lw: 0.4 });
    y = 29;
  };
  head();
  pg.text(L, 39, 24, rep.serial, { bold: true, color: T.ink, track: -0.4 });
  pg.rect(150, 28, 45, 14, { fill: ok ? T.accent : T.bad, r: 7 });
  pg.text(172.5, 38, 17, rep.verdict, { bold: true, color: '#FFFFFF', align: 'center' });
  y = 49;
  const kv = [
    ['Finished', rep.finished.replace('T', ' ')], ['Started', rep.started.replace('T', ' ')],
    ['Head time', `${(rep.head_time_s / 60).toFixed(1)} min`], ['Station / operator', `${rep.station || '—'} / ${rep.operator || '—'}`],
    ['Firmware / API', `${rep.head.fw || '—'} / ${rep.head.api || '—'}${rep.head.platform === 'simulator' ? ' (simulator)' : ''}`],
    ['Items', `${rep.counts.pass} pass, ${rep.counts.fail} fail, ${rep.counts.record} recorded; ${rep.counts.pending_p1} on limits pending P1 (*)`],
  ];
  if (rep.loaded) kv.push(['Run', 'Loaded sample check with the payload dummy ST-904/905 (D111)']);
  else if (rep.skipped.length) kv.push(['Steps skipped', rep.skipped.join(', ')]);
  if (rep.pack_serial) kv.push(['Pack in the box', rep.pack_serial]);
  if (rep.reason) kv.push(['First failure', rep.reason]);
  for (const [k, v] of kv) {
    const first = k === 'First failure';
    pg.text(L, y, 9.5, k, { color: T.muted });
    pg.text(L + 38, y, 9.5, v, { bold: first, color: first ? T.bad : T.ink, maxW: R - L - 38 });
    y += 5.4;
  }
  // step times
  y += 4;
  pg.text(L, y, 12, 'Steps', { bold: true, color: T.ink, track: -0.24 });
  y += 6;
  const steps = Object.entries(rep.step_s);
  const colW = (R - L) / 3;
  steps.forEach(([k, s], i) => {
    const cx = L + (i % 3) * colW, cy = y + Math.floor(i / 3) * 4.8;
    const fails = rep.results.some((r) => r.step === k && r.verdict === 'fail');
    pg.circle(cx + 1.2, cy - 1.1, 1.1, { fill: fails ? T.bad : T.ok });
    pg.text(cx + 4, cy, 9, STEP_LABEL[k] || k, { color: fails ? T.bad : T.ink, bold: fails });
    pg.text(cx + colW - 6, cy, 9, s >= 90 ? `${(s / 60).toFixed(1)} min` : `${s.toFixed(0)} s`, { align: 'right', color: T.muted });
  });
  y += Math.ceil(steps.length / 3) * 4.8 + 5;
  // results
  const cols = [L, L + 26, L + 74, L + 106, L + 140, L + 160];   // step, item, value, band, verdict, note
  const tableHead = () => {
    pg.text(L, y, 12, 'Results', { bold: true, color: T.ink, track: -0.24 });
    y += 5.5;
    pg.rect(L, y - 3.7, R - L, 5.2, { fill: T.panel, r: 1 });
    ['Step', 'Item', 'Value', 'Pass band', 'Verdict', 'Note'].forEach((h, i) => pg.text(cols[i] + 1.5, y, 8.5, h, { color: T.muted }));
    y += 5.2;
  };
  tableHead();
  for (const r of rep.results) {
    if (y > 280) { head(); tableHead(); }
    const fail = r.verdict === 'fail';
    if (fail) pg.rect(L, y - 3.4, R - L, 4.6, { fill: T.badSoft });
    const u = fmtUnit(r.unit || '');
    pg.text(cols[0] + 1.5, y, 8.5, STEP_LABEL[r.step] || r.step, { maxW: 24, color: T.ink });
    pg.text(cols[1] + 1.5, y, 8.5, r.item + (r.pending_p1 ? ' *' : ''), { maxW: 46, color: T.ink });
    pg.text(cols[2] + 1.5, y, 8.5, `${Number(r.value).toFixed(2)}${u}`, { maxW: 30, color: T.ink });
    pg.text(cols[3] + 1.5, y, 8.5, band(r) === 'record' ? '—' : `${band(r)}${u}`, { maxW: 32, color: T.ink });
    pg.text(cols[4] + 1.5, y, 8.5, r.verdict.toUpperCase(), { bold: true, color: fail ? T.bad : r.verdict === 'record' ? T.muted : T.ok });
    if (r.note) pg.text(cols[5] + 1.5, y, 7.5, r.note, { color: T.muted, maxW: R - cols[5] - 2 });
    pg.line(L, y + 1.2, R, y + 1.2, { color: T.line, lw: 0.2 });
    y += 4.6;
  }
  if (y > 270) head();
  y += 4;
  const foot = [
    '* Working limit until the P0/P1 measurements set it (docs/08-production.md, "Numbers pending P1").',
    'Report kept against the serial number with its JSON twin. Limits and steps: hardware/production/assembly/assembly-line-plan.md.',
  ];
  for (const f of foot) { pg.text(L, y, 7.5, f, { color: T.muted, maxW: R - L }); y += 4; }
  return pdf.bytes();
}

/**
 * The serial label, 62 × 36 mm on Brother TZe-261 laminated tape (36 mm, black on white; PT-P900W, D108 equipment list).
 * The printer's printable band on 36 mm tape is 27 mm, so everything sits in the middle 27 mm: QR code of the serial,
 * name, serial, result and firmware. Turned type (D118): "Canopus" wordmark and serial in Instrument Sans SemiBold.
 */
export const LABEL_MM = { w: 62, h: 36, band: 27 };
export function labelPdf(rep) {
  const pdf = new Pdf({ title: `Canopus label ${rep.serial}` });
  const pg = pdf.page(LABEL_MM.w, LABEL_MM.h);
  const top = (LABEL_MM.h - LABEL_MM.band) / 2;
  const q = qrEncode(rep.serial);
  const cell = 25 / (q.size + 2);
  pg.qr(2.5 + cell, top + 1 + cell, q, cell);
  const x = 29;
  pg.text(x, top + 6, 9, 'Canopus', { bold: true, track: -0.27 });
  pg.text(x, top + 13.5, 11, rep.serial, { bold: true, maxW: 31 });
  pg.text(x, top + 19.5, 6.5, `${rep.loaded ? 'Loaded check' : 'End-of-line'} ${rep.verdict} ${String(rep.finished).slice(0, 10)}`, { maxW: 31 });
  pg.text(x, top + 24.5, 6.5, `fw ${rep.head?.fw || '—'} · ${rep.operator || ''}`.trim(), { maxW: 31 });
  return pdf.bytes();
}

/** Width check used by the tests: the serial must fit the label's text column at 11 pt. */
export const labelSerialFits = (serial) => textWidth(serial, 11, true) <= 31;

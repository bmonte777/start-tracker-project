// The test-station app (Phase 8, deliverable 8 part 2): app/shared/factory.js against the simulator's factory-test mode.
// The simulator runs with --station (a simulated operator plugs the charger in when asked) and --data (PEC tables saved).
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { after, before, describe, test } from 'node:test';
import { StClient } from '../shared/stclient.js';
import {
  CSV_HEADER, LOADED_STEPS, RETEST, STEPS, Station, buildReport, csvRow, labelPdf, labelSerialFits, loadedCheckDue, nextSerial,
  overallProgress, packSerial, planSteps, reportBase, reportPdf, validSerial,
} from '../shared/factory.js';
import { qrEncode, qrSvg } from '../shared/qr.js';
import { setPdfFonts } from '../shared/pdfmini.js';
import { startSim } from './sim.mjs';

let sim, c, data;
before(async () => {
  data = fs.mkdtempSync(path.join(os.tmpdir(), 'canopus-station-'));
  sim = await startSim(['--speed', '100', '--station', '--data', data, '--raw-encoder'], 8093);
  c = new StClient({ url: sim.url, app: 'station-test' });
  await c.connect();
});
after(async () => { c.close(); await sim.stop(); fs.rmSync(data, { recursive: true, force: true }); });

const pdfText = (b) => Buffer.from(b).toString('latin1');

describe('serials, labels and reports (no head)', () => {
  test('serial numbers: format and the next one', () => {
    assert.ok(validSerial('CAN-P2-0001') && validSerial('can-2701-0042'));
    assert.ok(!validSerial('CAN-0001') && !validSerial('CANP2-0001') && !validSerial(''));
    assert.equal(nextSerial('CAN-P2-0009'), 'CAN-P2-0010');
    assert.equal(nextSerial('', 'P2'), 'CAN-P2-0001');
    assert.ok(labelSerialFits('CAN-2701-0042') && labelSerialFits('CAN-P2-0001'));
    assert.equal(packSerial('can-2701-0042'), 'CANPK-2701-0042');   // D112: the pack in the same box
    assert.equal(packSerial('nonsense'), '');
  });
  test('loaded sample check: which heads, and the plan (D111)', () => {
    const due = (b, n, o) => loadedCheckDue(`CAN-${b}-${String(n).padStart(4, '0')}`, o);
    assert.deepEqual([1, 2, 25, 26, 51, 76].map((n) => due('P2', n)), [true, false, false, true, true, true]);
    assert.ok(due('2701', 26, { produced: 50 }));                          // first 100: 1 in 25
    assert.ok(!due('2701', 26, { produced: 150 }) && due('2701', 51, { produced: 150 }));   // then 1 in 50
    assert.ok(due('2701', 26, { produced: 150, allPassed: false }));       // back to 1 in 25 after a failure
    assert.deepEqual(planSteps(RETEST.loaded_sample, true), ['power', ...LOADED_STEPS, 'park']);
    assert.deepEqual(planSteps([], false), STEPS);
    assert.equal(planSteps([], true).length, STEPS.length + LOADED_STEPS.length);
  });
  test('QR code of a serial: version 1, finder patterns in three corners', () => {
    const q = qrEncode('CAN-P2-0001');
    assert.equal(q.size, 21);
    for (const [x, y] of [[0, 0], [14, 0], [0, 14]]) {
      assert.ok(q.modules[y][x] && q.modules[y + 6][x + 6] && q.modules[y + 3][x + 3] && !q.modules[y + 1][x + 1]);
    }
    assert.ok(q.modules[13][8], 'dark module');
    assert.match(qrSvg('CAN-P2-0001'), /^<svg[^>]+viewBox="0 0 29 29"/);
    assert.equal(qrEncode('x'.repeat(150)).version, 8);
  });
  test('report and label PDFs are well formed', () => {
    const st = { state: 'failed', serial: 'CAN-P2-0099', reason: 'lost_motion.alt', elapsed_s: 2547, step_s: { power: 1, lost_motion: 52 },
      results: [{ step: 'power', item: 'pack_v', value: 7.9, lo: 6.4, hi: 8.45, unit: 'V', verdict: 'pass', pending_p1: false },
        { step: 'lost_motion', item: 'alt', value: 59, lo: 0, hi: 20, unit: 'arcsec', verdict: 'fail', pending_p1: true }] };
    const rep = buildReport(st, { station: 'S5-A', operator: 'BM', info: { fw: '0.2.0', api: '1.2', platform: 'simulator' } });
    assert.equal(rep.verdict, 'FAIL');
    assert.deepEqual(rep.counts, { pass: 1, fail: 1, record: 0, pending_p1: 1 });
    assert.match(reportBase(rep), /^CAN-P2-0099_\d{8}-\d{4}_FAIL$/);
    assert.equal(CSV_HEADER.split(',').length, csvRow(rep).split(',').length);
    for (const [b, pages] of [[reportPdf(rep), 1], [labelPdf(rep), 1]]) {
      const t = pdfText(b);
      assert.ok(t.startsWith('%PDF-1.4') && t.trimEnd().endsWith('%%EOF'));
      assert.equal((t.match(/\/Type \/Page /g) || []).length, pages);
      const xref = parseInt(/startxref\n(\d+)/.exec(t)[1], 10);
      assert.equal(t.slice(xref, xref + 4), 'xref');
      const offs = [...t.matchAll(/^(\d{10}) 00000 n $/gm)].map((m) => parseInt(m[1], 10));
      offs.forEach((o, i) => assert.equal(t.slice(o, o + `${i + 1} 0 obj`.length), `${i + 1} 0 obj`));
    }
    assert.ok(pdfText(reportPdf(rep)).includes('(CAN-P2-0099) Tj') && pdfText(reportPdf(rep)).includes('(FAIL) Tj'));
    assert.match(pdfText(labelPdf(rep)), /MediaBox \[0 0 175\.75 102\.05\]/);   // 62 x 36 mm (TZe-261)
  });
  test('report PDF carries the Turned fonts (D118) once they are set', () => {
    const font = (f) => fs.readFileSync(path.join(path.dirname(new URL(import.meta.url).pathname), '../ui/fonts', f));
    setPdfFonts({ regular: font('instrument-sans-latin-400-normal.ttf'), bold: font('instrument-sans-latin-600-normal.ttf'),
      mono: font('jetbrains-mono-latin-400-normal.ttf') });
    const rep = JSON.parse(fs.readFileSync(path.join(path.dirname(new URL(import.meta.url).pathname), '../../hardware/production/assembly/station/sample-report-CAN-P2-0001.json'), 'utf8'));
    const t = pdfText(reportPdf(rep));
    for (const s of ['/BaseFont /InstrumentSans-Regular', '/BaseFont /InstrumentSans-SemiBold', '/BaseFont /JetBrainsMono-Regular', '/FontFile2', '(CAN-P2-0001) Tj', '(PASS) Tj']) assert.ok(t.includes(s), s);
    const offs = [...t.matchAll(/^(\d{10}) 00000 n $/gm)].map((m) => parseInt(m[1], 10));
    offs.forEach((o, i) => assert.equal(t.slice(o, o + `${i + 1} 0 obj`.length), `${i + 1} 0 obj`));
  });
});

describe('end-of-line test on the simulator', () => {
  test('limits list the PEC run-in and nominal step times', async () => {
    const lim = await new Station(c).limits();
    assert.deepEqual(lim.steps, STEPS);
    assert.ok(lim.limits.some((l) => l.key === 'pec.pp' && l.pending_p1));
    assert.ok(lim.step_nominal_s.pec > 1500 && lim.prompts.led.includes('LED'));
  });

  test('a new head: every step, PEC run-in included, prompts answered at the station; report and label made', async () => {
    const s = new Station(c);
    const started = new Date();
    await s.start('can-p2-0101');
    const prompts = [];
    let maxProg = 0, sawPec = false;
    const st = await s.run({
      pollMs: 100,
      onStatus: (x) => { maxProg = Math.max(maxProg, overallProgress(x)); if (x.step === 'pec') sawPec = true; },
      onPrompt: (x) => { prompts.push(x.step); return { ok: true, note: 'station test' }; },
      timeoutMs: 180000,
    });
    assert.equal(st.state, 'passed', st.reason);
    assert.equal(st.serial, 'CAN-P2-0101');
    assert.deepEqual(prompts, ['buttons', 'display', 'led', 'port_b', 'shutter', 'radio']);
    assert.ok(sawPec && maxProg > 0.9);
    assert.deepEqual(Object.keys(st.step_s), STEPS);
    const pec = st.results.filter((r) => r.step === 'pec');
    assert.ok(pec.find((r) => r.item === 'saved').value === 1 && pec.filter((r) => r.item.endsWith('.pp')).length === 3);
    for (const k of ['pec0', 'pec1', 'pec2']) assert.ok(fs.readdirSync(data).some((f) => f.startsWith(k)), `${k} saved`);
    const rep = buildReport(st, { started, finished: new Date(), station: 'S5-A', operator: 'BM', info: c.info });
    assert.equal(rep.verdict, 'PASS');
    assert.equal(rep.counts.fail, 0);
    assert.ok(rep.counts.pass >= 45);
    const pdf = pdfText(reportPdf(rep));
    assert.ok(pdf.includes('(PEC run-in) Tj') && pdf.includes('(PASS) Tj'));
    assert.ok(labelPdf(rep).length > 2000);
  });

  test('a re-test after a mechanical fix skips the operator steps; abort stops it', async () => {
    const s = new Station(c);
    await s.start('CAN-P2-0102', [...RETEST.after_mechanical_fix, 'pec']);
    let st = await s.status();
    assert.equal(st.state, 'running');
    assert.equal(st.steps, STEPS.length - RETEST.after_mechanical_fix.length - 1);
    await assert.rejects(s.confirm('led', true), /current step|no answer|invalid/);
    for (let i = 0; i < 100 && st.step !== 'calibration'; i++) { await new Promise((r) => setTimeout(r, 50)); st = await s.status(); }
    assert.equal(st.step, 'calibration');
    await s.abort();
    st = await s.status();
    assert.equal(st.state, 'aborted');
    assert.match(st.reason, /calibration/);
  });

  test('the loaded sample check preset: dummy fitted, balance reads the +30 mm offset, 10 min loaded tracking (D111)', async () => {
    const lim = await new Station(c).limits();
    assert.deepEqual(lim.loaded_steps, LOADED_STEPS);
    assert.ok(lim.limits.some((l) => l.key === 'balance.shift' && l.pending_p1 && l.lo > 0));
    const s = new Station(c);
    await s.start('CAN-P2-0101', RETEST.loaded_sample, { loaded: true });
    const prompts = [];
    const st = await s.run({ pollMs: 100, onPrompt: (x) => { prompts.push(x.step); return { ok: true }; }, timeoutMs: 120000 });
    assert.equal(st.state, 'passed', st.reason);
    assert.deepEqual(prompts, ['load', 'shift', 'unload']);
    assert.deepEqual(Object.keys(st.step_s), ['power', ...LOADED_STEPS, 'park']);
    const v = (step, item) => st.results.find((r) => r.step === step && r.item === item).value;
    assert.ok(v('balance', 'shift') > 0.03, `shift ${v('balance', 'shift')}`);   // the simulated operator moved the mass
    assert.ok(Math.abs(v('balance_centre', 'imbalance')) < 0.01);
    assert.ok(v('loaded_tracking', 'rms_az') < 15);
    const rep = buildReport(st, { station: 'S5-A', operator: 'BM', info: c.info, skip: RETEST.loaded_sample, loaded: true });
    assert.equal(rep.pack_serial, 'CANPK-P2-0101');
    const pdf = pdfText(reportPdf(rep));
    assert.ok(/loaded sample check/i.test(pdf) && pdf.includes('(PASS) Tj') && pdf.includes('CANPK-P2-0101'));
    assert.ok(pdfText(labelPdf(rep)).includes('Loaded check PASS'));
  });

  test('an operator "no" fails the head and names the step', async () => {
    const s = new Station(c);
    await s.start('CAN-P2-0103', ['calibration', 'range', 'lost_motion', 'tracking', 'pec']);
    const st = await s.run({ pollMs: 100, onPrompt: (x) => ({ ok: x.step !== 'display', note: x.step === 'display' ? 'dead row 12' : '' }), timeoutMs: 60000 });
    assert.equal(st.state, 'failed');
    assert.match(st.reason, /^display\.operator: dead row 12/);
    const rep = buildReport(st, {});
    assert.equal(rep.verdict, 'FAIL');
    assert.ok(pdfText(reportPdf(rep)).includes('dead row 12'));
  });
});

// Board test at S1 (Phase 8, D113) and the box label at S6 (D112, D114): the station script of
// hardware/production/board-jigs/README.md against the simulated station (app/shared/jigsim.js), reports and labels.
// No head and no simulator binary needed.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, test } from 'node:test';
import {
  BOARDS, BOARD_CSV_HEADER, BOARD_LIMITS, BOARD_STEPS, MT6835_READ, MUX, boardCsvRow, boardLabelPdf, boardReportBase, boardReportPdf,
  buildBoardReport, crc8, decodeMt6835, nextBoardSerial, runBoardTest, validBoardSerial,
} from '../shared/boardtest.js';
import { SimJig } from '../shared/jigsim.js';
import { BOX, boxLabelData, boxLabelHtml, boxLabelPdf } from '../shared/boxlabel.js';
import { qrSvg } from '../shared/qr.js';

const here = path.dirname(fileURLToPath(import.meta.url));
const REL = { esp: '0.2.0', rp: '0.2.0' };
const pdfText = (b) => Buffer.from(b).toString('latin1');
const noSleep = () => Promise.resolve();

async function run(board, faults = {}, extra = {}) {
  const sim = new SimJig({ plate: BOARDS[board].jig, release: REL, faults, ...extra.sim });
  const prompts = [];
  const statuses = [];
  const st = await runBoardTest(sim, {
    board, serial: extra.serial || nextBoardSerial('', board), release: REL, sleep: noSleep,
    onStatus: (s) => statuses.push(s.step),
    onPrompt: (p) => { prompts.push(p.step); if (p.step === 'spindle' && !extra.noTurn) sim.operatorTurn(); return new Promise(() => {}); },
    ...extra.opts,
  });
  return { st, sim, prompts, statuses };
}
const item = (st, step, it) => st.results.find((r) => r.step === step && r.item === it);
function wellFormed(bytes, pages = 1) {
  const t = pdfText(bytes);
  assert.ok(t.startsWith('%PDF-1.4') && t.trimEnd().endsWith('%%EOF'));
  assert.equal((t.match(/\/Type \/Page /g) || []).length, pages);
  const xref = parseInt(/startxref\n(\d+)/.exec(t)[1], 10);
  assert.equal(t.slice(xref, xref + 4), 'xref');
  [...t.matchAll(/^(\d{10}) 00000 n $/gm)].map((m) => parseInt(m[1], 10))
    .forEach((o, i) => assert.equal(t.slice(o, o + `${i + 1} 0 obj`.length), `${i + 1} 0 obj`));
  return t;
}

describe('board test: script data', () => {
  test('the mux map matches the probe lists of the jigs (board_jigs.py output)', () => {
    for (const jig of ['ST-931', 'ST-932', 'ST-933']) {
      const rows = fs.readFileSync(path.join(here, `../../hardware/production/board-jigs/probes-${jig}.csv`), 'utf8').trim().split(/\r?\n/).slice(1);
      const mux = rows.map((r) => r.split(',')).filter((c) => /^mux \d+$/.test(c.at(-1)));
      assert.equal(mux.length, Object.keys(MUX[jig]).length, jig);
      for (const c of mux) {
        const ch = parseInt(c.at(-1).slice(4), 10);
        const net = c[3] === '+3V3' && c[1] === 'J5' ? 'J5_3V3' : c[3] === '+3V3' && c[1] === 'J6' ? 'J6_3V3' : c[3].replace(/_J$/, '');
        assert.equal(MUX[jig][net], ch, `${jig} ${c[1]} ${net}`);
      }
    }
  });
  test('every limit belongs to a step of its jig; serials', () => {
    for (const [jig, lims] of Object.entries(BOARD_LIMITS)) for (const l of lims) assert.ok(BOARD_STEPS[jig].includes(l.step), `${jig} ${l.step}`);
    assert.equal(nextBoardSerial('', 'ST-520'), 'ST520-P2-0001');
    assert.equal(nextBoardSerial('ST520-P2-0009', 'ST-520'), 'ST520-P2-0010');
    assert.equal(nextBoardSerial('ST501-P2-0009', 'ST-602', '2701'), 'ST602-2701-0001');
    assert.ok(validBoardSerial('st501-p2-0001') && validBoardSerial('JLC2412345678A') && !validBoardSerial('a b') && !validBoardSerial('x'));
  });
  test('MT6835 frame: CRC-8 and angle decode as the firmware does', () => {
    assert.equal(crc8([0x00]), 0x00);
    assert.equal(crc8([0x01]), 0x07);                                      // x^8+x^2+x+1
    const raw = 0x123456 & 0x1fffff;
    const d = [(raw >> 13) & 0xff, (raw >> 5) & 0xff, ((raw & 0x1f) << 3) | 2];
    const f = decodeMt6835('0000' + d.concat(crc8(d)).map((b) => b.toString(16).padStart(2, '0')).join(''));
    assert.equal(f.raw, raw); assert.equal(f.status, 2); assert.ok(f.crc_ok);
    assert.ok(!decodeMt6835('0000FFFFFFFF').crc_ok);
    assert.equal(MT6835_READ.slice(0, 4), 'A003');
  });
});

describe('board test on the simulated station', () => {
  test('ST-931 mainboard: every step passes; images written; the station ends with the supply off', async () => {
    const { st, sim } = await run('ST-501');
    assert.equal(st.state, 'passed', st.reason);
    assert.deepEqual(Object.keys(st.step_s), BOARD_STEPS['ST-931']);
    assert.equal(st.path, 'menu');
    assert.deepEqual(st.versions, REL);
    assert.ok(item(st, 'bringup_menu', 'VMOT_16').value > 15.5);
    assert.equal(item(st, 'idle', 'i_idle').verdict, 'record');
    assert.ok(item(st, 'idle', 'i_idle').pending_p1);
    assert.equal(sim.psu.on, false);
    assert.ok(st.results.filter((r) => r.verdict === 'pass').length >= 18);
  });
  test('ST-931: the menu holds the motor rail (item H) while ST-934 reads VMOT, then drops it', async () => {
    const { st, sim } = await run('ST-501');
    const holds = sim.log.filter((l) => l.startsWith('uart H'));
    assert.deepEqual(holds.slice(0, 3), ['uart H 10', 'uart H 16', 'uart H 0']);
    assert.ok(!sim.log.some((l) => l.startsWith('uart 9')), 'item 9 is the C1 bench test, not a hold');
    assert.match(item(st, 'bringup_menu', 'VMOT_10').note, /held at 10 V/);
    assert.equal(sim.vmot, 0);
    await sim.cmd('psu on');                                                    // the run ended with the supply off
    assert.deepEqual(await sim.cmd('uart H 12'), { pass: false, lines: ['FAIL  rail hold: volts must be 0, 10 or 16 (got 12)'] });
  });
  test('ST-931: RP2354A falls back to SWD, then to BOOTSEL + USB', async () => {
    let { st } = await run('ST-501', { menuL: true });
    assert.equal(st.state, 'passed', st.reason);
    assert.equal(st.path, 'swd');
    assert.equal(item(st, 'bringup_menu', 'menu_L').verdict, 'record');
    ({ st } = await run('ST-501', { menuL: true, swd: true }));
    assert.equal(st.state, 'passed', st.reason);
    assert.equal(st.path, 'usb');
  });
  test('ST-931 failures stop at the right step and switch the station off', async () => {
    const cases = [[{ short: true }, 'short.i_supply'], [{ rail: { '+3V3': 3.10 } }, 'rails.+3V3'], [{ vmot16: true }, 'bringup_menu.VMOT_16'],
      [{ oldRp: true }, 'production.rp_version']];
    for (const [faults, reason] of cases) {
      const { st, sim } = await run('ST-501', faults);
      assert.equal(st.state, 'failed', JSON.stringify(faults));
      assert.equal(st.reason, reason);
      assert.equal(sim.psu.on, false, 'supply off after a failure');
      assert.equal(sim.relay[1], 0);
    }
  });
  test('ST-932 cartridge board: the operator turns the spindle when asked; full turn, no jumps', async () => {
    const { st, prompts } = await run('ST-520');
    assert.equal(st.state, 'passed', st.reason);
    assert.deepEqual(prompts, ['spindle']);
    assert.ok(item(st, 'spindle', 'travel').value >= 360);
    assert.ok(item(st, 'spindle', 'max_jump').value < 1);
    assert.ok(item(st, 'spi_rest', 'spread').value < 10, 'spread at rest in arc-seconds');
    assert.ok(Math.abs(item(st, 'pwm', 'freq').value - 994) < 20);
  });
  test('ST-932 failures: jump, weak field, bad CRC, no PWM; no turn fails the travel', async () => {
    for (const [faults, reason] of [[{ jump: true }, 'spindle.max_jump'], [{ weakField: true }, 'spi_rest.status'], [{ crc: 3 }, 'spi_rest.crc_errors'], [{ noPwm: true }, 'pwm.freq']]) {
      const { st } = await run('ST-520', faults);
      assert.equal(st.state, 'failed', JSON.stringify(faults));
      assert.equal(st.reason, reason);
    }
    const { st } = await run('ST-520', {}, { noTurn: true, opts: { turnTimeoutMs: 300 } });
    assert.equal(st.reason, 'spindle.travel');
  });
  test('ST-933 battery board: wake, SMBus voltages, fuse low, FETs conduct; gauge and FET faults fail', async () => {
    let { st } = await run('ST-602');
    assert.equal(st.state, 'passed', st.reason);
    assert.ok(Math.abs(item(st, 'smbus', 'voltage').value - 7.40) < 0.05);
    assert.ok(item(st, 'smbus', 'cell1').pending_p1);
    for (const [faults, reason] of [[{ noWake: true }, 'wake.gauge_answers'], [{ gaugeOffsetMv: 40 }, 'smbus.voltage'], [{ fuseDriven: true }, 'fuse.FUSE_G'],
      [{ fetOpen: true }, 'load.drop']]) {
      ({ st } = await run('ST-602', faults));
      assert.equal(st.state, 'failed', JSON.stringify(faults));
      assert.equal(st.reason, reason);
    }
  });
  test('wrong plate set in the frame is refused before anything is powered', async () => {
    const sim = new SimJig({ plate: 'ST-933', release: REL });
    const st = await runBoardTest(sim, { board: 'ST-501', serial: 'ST501-P2-0001', release: REL, sleep: noSleep });
    assert.equal(st.state, 'failed');
    assert.match(st.reason, /plates in the frame are ST-933/);
    assert.ok(!sim.log.some((l) => l.startsWith('psu on')));
  });
  test('abort stops the run and leaves the station off', async () => {
    const ac = new AbortController();
    const sim = new SimJig({ plate: 'ST-931', release: REL });
    const st = await runBoardTest(sim, { board: 'ST-501', serial: 'ST501-P2-0002', release: REL, sleep: noSleep, signal: ac.signal,
      onStatus: (s) => { if (s.step === 'esp_bringup') ac.abort(); } });
    assert.equal(st.state, 'aborted');
    assert.match(st.reason, /esp_bringup/);
    assert.equal(sim.psu.on, false);
  });
  test('reports per board serial: JSON, CSV row, A4 PDF and the 24 × 12 mm board label', async () => {
    const { st } = await run('ST-602', { fetOpen: true }, { serial: 'st602-p2-0003' });
    const rep = buildBoardReport(st, { station: 'S1-A', operator: 'BM', head_serial: 'CAN-P2-0001', simulated: true });
    assert.equal(rep.serial, 'ST602-P2-0003');
    assert.equal(rep.verdict, 'FAIL');
    assert.equal(rep.jig, 'ST-933');
    assert.match(boardReportBase(rep), /^ST602-P2-0003_\d{8}-\d{4}_FAIL$/);
    assert.equal(BOARD_CSV_HEADER.split(',').length, boardCsvRow(rep).split(',').length);
    const t = wellFormed(boardReportPdf(rep));
    assert.ok(t.includes('(ST602-P2-0003) Tj') && t.includes('(FAIL) Tj') && t.includes('SIMULATED') && t.includes('CAN-P2-0001'));
    const lab = wellFormed(boardLabelPdf('ST501-P2-0001'));
    assert.match(lab, /MediaBox \[0 0 68\.03 34\.02\]/);                  // 24 x 12 mm
  });
});

describe('box label at S6', () => {
  test('fields: pack serial from the head serial (D112), pack fitted in the head (D114)', () => {
    const d = boxLabelData('can-2701-0042', { packed: new Date(2027, 0, 15) });
    assert.deepEqual([d.serial, d.pack, d.packed, d.grossKg], ['CAN-2701-0042', 'CANPK-2701-0042', '2027-01-15', 9.2]);
    assert.throws(() => boxLabelData('CAN-42'), /CAN-<batch>/);
    const pk = JSON.parse(fs.readFileSync(path.join(here, '../../hardware/production/packaging/packaging.json'), 'utf8'));
    assert.deepEqual(BOX.outer_mm, pk.box.outer_mm.map(Math.round));         // same box as deliverable 10
    assert.equal(BOX.gross_kg, Math.round(pk.gross_kg * 10) / 10);
  });
  test('100 × 150 mm PDF and the print page carry the serial, the pack and the QR code', () => {
    const d = boxLabelData('CAN-P2-0001', { packed: '2027-03-02', eol: 'PASS 2027-03-01' });
    const t = wellFormed(boxLabelPdf(d));
    assert.match(t, /MediaBox \[0 0 283\.46 425\.2\]/);
    for (const s of ['(CAN-P2-0001) Tj', '(CANPK-P2-0001) Tj', '(2027-03-02) Tj', 'pack inside', 'Gross 9.2 kg']) assert.ok(t.includes(s), s);
    const h = boxLabelHtml(d, qrSvg);
    assert.ok(h.includes('size:100mm 150mm') && h.includes('CANPK-P2-0001') && h.includes('<svg'));
  });
});

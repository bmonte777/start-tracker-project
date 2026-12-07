// Canopus — board test at station S1 (Phase 8, deliverable 4; D113): the station script of
// hardware/production/board-jigs/README.md section 4, run on the pogo-pin jigs ST-931 (mainboard ST-501 rev B),
// ST-932 (cartridge board ST-520) and ST-933 (battery board ST-602) through the interface board ST-934.
// The script talks to the station through a "jig link": one text line in, one JSON object out, the ST-934 command set
// (id, mux, adc, ishunt, relay, spi, smb, pwm, pin, vload) plus three station devices the app drives itself:
// psu (the Korad KA3305P supply), flash (esptool and OpenOCD) and uart (the ESP32 bring-up menu over J5).
// The simulated jig (app/shared/jigsim.js) answers the same lines, so the page and the tests (tests/boardtest.test.mjs)
// run the real script. Used by the "Board test" page (app/ui/screens/boards.js).
import { Pdf, TURNED } from './pdfmini.js';
import { qrEncode } from './qr.js';

/** The three boards, their jig and the line times of the board-jig README (section 4). */
export const BOARDS = {
  'ST-501': { jig: 'ST-931', title: 'Mainboard ST-501 rev B', prefix: 'ST501', operator_s: 45, machine_s: 180, per_head: 1 },
  'ST-520': { jig: 'ST-932', title: 'Cartridge board ST-520', prefix: 'ST520', operator_s: 20, machine_s: 35, per_head: 3 },
  'ST-602': { jig: 'ST-933', title: 'Battery board ST-602', prefix: 'ST602', operator_s: 25, machine_s: 40, per_head: 1 },
};
export const JIG_BOARD = Object.fromEntries(Object.entries(BOARDS).map(([b, d]) => [d.jig, b]));

/** ST-934 analogue multiplexer channel of every measured pad (hardware/production/board-jigs/probes-ST-93x.csv, column "channel"). */
export const MUX = {
  'ST-931': { VSYS: 0, VBAT: 1, '+1V1': 2, '+3V3A': 3, VMOT: 4, VM_IN: 5, VBUS_CHG: 6, VPB: 7, PDA_LDO3V3: 8, CHG_REGN: 9, CHG_STAT: 10,
    J5_3V3: 11, J6_3V3: 12, '+3V3': 13, '+5V': 14, VBUS_A: 15 },
  'ST-932': { '+3V3': 0, NTC: 1 },
  'ST-933': { PRES: 0, FUSE_G: 1, VCC: 2 },
};

/**
 * Board serials (D119, Q95 approved 7 Dec 2026): the 2D code JLCPCB prints on the board is used as it is; a board without one gets a
 * station label <prefix>-<batch>-<nnnn>, e.g. ST501-P2-0001, the batch as the head's (D112).
 */
export const BOARD_SERIAL_RE = /^[A-Z0-9][A-Z0-9_.\-]{3,39}$/;
export const validBoardSerial = (s) => BOARD_SERIAL_RE.test(String(s || '').trim().toUpperCase());
export function nextBoardSerial(last, board = 'ST-501', batch = 'P2') {
  const pre = BOARDS[board]?.prefix || 'ST501';
  const m = /^([A-Z0-9]+)-([A-Z0-9]{2,6})-(\d{4})$/.exec(String(last || '').toUpperCase());
  if (!m || m[1] !== pre) return `${pre}-${batch}-0001`;
  return `${pre}-${m[2]}-${String((parseInt(m[3], 10) + 1) % 10000).padStart(4, '0')}`;
}

/** Steps per jig, in order, with the operator-facing names. */
export const BOARD_STEPS = {
  'ST-931': ['short', 'rails', 'off_state', 'esp_bringup', 'bringup_menu', 'rp_fallback', 'production', 'idle', 'off'],
  'ST-932': ['supply', 'pwm', 'spi_rest', 'spindle', 'ntc', 'off'],
  'ST-933': ['cells', 'wake', 'smbus', 'fuse', 'pres', 'load', 'off'],
};
export const BOARD_STEP_LABEL = {
  short: 'Short check', rails: 'Rails', off_state: 'Outputs off', esp_bringup: 'ESP32 bring-up image', bringup_menu: 'Bring-up menu',
  rp_fallback: 'RP2354A image', production: 'Production images', idle: 'Idle current', off: 'Supply off',
  supply: 'Supply current', pwm: 'PWM output', spi_rest: 'SPI at rest', spindle: 'Magnet spindle turn', ntc: 'NTC pad',
  cells: 'Cell simulator', wake: 'Gauge wake', smbus: 'SMBus voltages', fuse: 'Fuse gate', pres: 'Pack-present pad', load: 'Load through the FETs',
};
/** Nominal machine time per step, s (for the progress bar; README section 4 totals). */
const NOMINAL_S = {
  short: 2, rails: 4, off_state: 2, esp_bringup: 25, bringup_menu: 40, rp_fallback: 15, production: 85, idle: 5, off: 2,
  supply: 2, pwm: 2, spi_rest: 3, spindle: 20, ntc: 1, cells: 2, wake: 3, smbus: 3, fuse: 1, pres: 1, load: 3,
};
export const nominalSeconds = (jig) => BOARD_STEPS[jig].reduce((a, k) => a + (NOMINAL_S[k] || 1), 0);

/**
 * The limits (README section 4; sources there). lo/hi null = recorded only. pending_p1: a working limit until the P1
 * bring-up sets it (docs/08-production.md, "Numbers pending P1").
 */
export const BOARD_LIMITS = {
  'ST-931': [
    { step: 'short', item: 'i_supply', lo: 0.030, hi: 0.120, unit: 'A', src: 'Bring-up companion B2' },
    { step: 'rails', item: 'VSYS', lo: 7.30, hi: 7.40, unit: 'V', src: 'Bring-up companion B3' },
    { step: 'rails', item: '+3V3', lo: 3.27, hi: 3.39, unit: 'V', src: 'B3' },
    { step: 'rails', item: '+5V', lo: 4.90, hi: 5.10, unit: 'V', src: 'B3' },
    { step: 'rails', item: '+1V1', lo: 1.05, hi: 1.15, unit: 'V', src: 'B3' },
    { step: 'rails', item: '+3V3A', lo: 3.27, hi: 3.39, unit: 'V', src: 'B3' },
    { step: 'rails', item: 'VMOT', lo: 0, hi: 0.20, unit: 'V', src: 'B3 (motor rail off)' },
    { step: 'off_state', item: 'VBUS_CHG', lo: 0, hi: 0.20, unit: 'V', src: 'ports off with no USB' },
    { step: 'off_state', item: 'VPB', lo: 0, hi: 0.20, unit: 'V', src: 'ports off with no USB' },
    { step: 'off_state', item: 'VBUS_A', lo: 0, hi: 0.20, unit: 'V', src: 'ports off with no USB' },
    { step: 'esp_bringup', item: 'written', lo: 1, hi: 1, unit: '', src: 'esptool write + verify' },
    { step: 'bringup_menu', item: 'menu_1', lo: 1, hi: 1, unit: '', src: 'B6 VSYS by the ESP32 ADC' },
    { step: 'bringup_menu', item: 'menu_2', lo: 1, hi: 1, unit: '', src: 'B7 I2C scan' },
    { step: 'bringup_menu', item: 'menu_8', lo: 1, hi: 1, unit: '', src: 'B10 step generators' },
    { step: 'bringup_menu', item: 'VMOT_10', lo: 9.5, hi: 10.5, unit: 'V', src: 'C1 motor rail 10 V' },
    { step: 'bringup_menu', item: 'VMOT_16', lo: 15.5, hi: 16.5, unit: 'V', src: 'C1 motor rail 16 V' },
    { step: 'rp_fallback', item: 'written', lo: 1, hi: 1, unit: '', src: 'menu L, else SWD, else BOOTSEL + USB' },
    { step: 'production', item: 'esp_version', lo: 1, hi: 1, unit: '', src: 'release bundle' },
    { step: 'production', item: 'rp_version', lo: 1, hi: 1, unit: '', src: 'release bundle' },
    { step: 'idle', item: 'i_idle', lo: null, hi: null, unit: 'A', src: 'P1 bring-up', pending_p1: true },
  ],
  'ST-932': [
    { step: 'supply', item: 'i_3v3', lo: 0.015, hi: 0.028, unit: 'A', src: 'Bring-up companion A3' },
    { step: 'pwm', item: 'freq', lo: 914.5, hi: 1073.5, unit: 'Hz', src: 'A4: 994 Hz ± 8 %' },
    { step: 'spi_rest', item: 'crc_errors', lo: 0, hi: 0, unit: '', src: 'MT6835 frame CRC' },
    { step: 'spi_rest', item: 'status', lo: 0, hi: 0, unit: '', src: 'MT6835 status bits clear' },
    { step: 'spindle', item: 'travel', lo: 360, hi: null, unit: 'deg', src: 'one full turn' },
    { step: 'spindle', item: 'max_jump', lo: 0, hi: 2.0, unit: 'deg', src: 'no jump over 2° (a step against its neighbours)' },
    { step: 'spindle', item: 'weak_field', lo: 0, hi: 0, unit: '', src: 'field in range at the 1.5 mm gap (D96)' },
  ],
  'ST-933': [
    { step: 'wake', item: 'VCC', lo: 6.5, hi: 7.6, unit: 'V', src: 'gauge VCC between the FETs (fed through the charge FET body diode even asleep)' },
    { step: 'wake', item: 'gauge_answers', lo: 1, hi: 1, unit: '', src: 'BQ40Z50 answers on SMBus after the wake pulse' },
    { step: 'smbus', item: 'voltage', lo: 7.35, hi: 7.45, unit: 'V', src: '7.40 V ± 50 mV (before calibration)', pending_p1: true },
    { step: 'smbus', item: 'cell1', lo: 3.675, hi: 3.725, unit: 'V', src: '3.70 V ± 25 mV (before calibration)', pending_p1: true },
    { step: 'smbus', item: 'cell2', lo: 3.675, hi: 3.725, unit: 'V', src: '3.70 V ± 25 mV (before calibration)', pending_p1: true },
    { step: 'fuse', item: 'FUSE_G', lo: 0, hi: 0.5, unit: 'V', src: 'the fuse must not be driven' },
    { step: 'load', item: 'drop', lo: 0, hi: 0.20, unit: 'V', src: 'PACK+ within 0.2 V of BP: both FETs on' },
  ],
};
const limitOf = (jig, step, item) => BOARD_LIMITS[jig].find((l) => l.step === step && l.item === item);

/** MT6835 burst angle read (firmware/rp2354a/src/hw_encoder.c): tx A0 03 00 00 00 00; rx bytes 2..5 = ANGLE[20:13],
 *  ANGLE[12:5], ANGLE[4:0]|STATUS[2:0], CRC-8 (x^8+x^2+x+1) over the three data bytes. */
export const MT6835_READ = 'A00300000000';
export function crc8(bytes) {
  let crc = 0;
  for (const b of bytes) { crc ^= b; for (let i = 0; i < 8; i++) crc = crc & 0x80 ? ((crc << 1) ^ 0x07) & 0xff : (crc << 1) & 0xff; }
  return crc;
}
export function decodeMt6835(rxHex) {
  const b = String(rxHex).match(/../g).map((h) => parseInt(h, 16));
  const d = b.slice(2, 6);
  const raw = (d[0] << 13) | (d[1] << 5) | (d[2] >> 3);
  return { raw, deg: (raw / 2097152) * 360, status: d[2] & 7, crc_ok: crc8(d.slice(0, 3)) === d[3] && !d.every((x) => x === 0xff) };
}

const sleepReal = (ms) => new Promise((r) => setTimeout(r, ms));

class Stop extends Error {}

/**
 * Run the station script for one board. link.cmd(line) -> Promise<object> (an object with err throws).
 * opts: board ('ST-501' | 'ST-520' | 'ST-602'), serial, release {esp, rp} (versions the production images must report),
 *       onStatus(status), onPrompt({step, text, kind}) -> Promise<{ok, note}> (kind 'action': the script goes on while
 *       the prompt shows; the answer only matters if it is a Fail), sleep(ms), timeScale (tests: 0.01).
 * Returns the final status {state: passed|failed|aborted, board, jig, serial, results, step_s, reason, path, versions}.
 */
export async function runBoardTest(link, opts = {}) {
  const board = opts.board || 'ST-501';
  const def = BOARDS[board];
  if (!def) throw new Error(`unknown board ${board}`);
  const jig = def.jig;
  const sleep = opts.sleep || sleepReal;
  const scale = opts.timeScale ?? 1;
  const wait = (ms) => sleep(Math.max(0, ms * scale));
  const steps = BOARD_STEPS[jig];
  const st = { state: 'running', board, jig, serial: String(opts.serial || '').trim().toUpperCase(), step: '', step_no: 0, steps: steps.length,
    results: [], step_s: {}, reason: '', notes: [], elapsed_s: 0, nominal_s: nominalSeconds(jig) };
  const t0 = Date.now();
  const emit = () => { st.elapsed_s = (Date.now() - t0) / 1000; if (opts.onStatus) opts.onStatus(structuredClone(st)); };
  let aborted = false;
  const abortCheck = () => { if (aborted || opts.signal?.aborted) { aborted = true; throw new Stop('aborted'); } };

  const cmd = async (line) => {
    abortCheck();
    const r = await link.cmd(line);
    if (!r || r.err) throw new Error(`${line.split(' ')[0]}: ${r?.err || 'no answer'}`);
    return r;
  };
  const adc = async (net) => { await cmd(`mux ${MUX[jig][net]}`); return Number((await cmd('adc')).v); };
  const add = (step, item, value, note = '') => {
    const l = limitOf(jig, step, item) || { lo: null, hi: null, unit: '' };
    const v = Number(value);
    let verdict = 'record';
    if (l.lo !== null || l.hi !== null) verdict = (l.lo === null || v >= l.lo - 1e-9) && (l.hi === null || v <= l.hi + 1e-9) ? 'pass' : 'fail';
    st.results.push({ step, item, value: v, lo: l.lo, hi: l.hi, unit: l.unit, verdict, pending_p1: !!l.pending_p1, note });
    return verdict;
  };
  const ask = (step, text, kind = 'confirm') => (opts.onPrompt ? Promise.resolve(opts.onPrompt({ step, text, kind })) : Promise.resolve({ ok: true }));

  const RUN = {
    // ---------------------------------------------------------------- ST-931 mainboard
    async short() {
      await cmd('psu set 7.40 0.30'); await cmd('psu on'); await wait(500);
      const m = await cmd('psu meas');
      add('short', 'i_supply', m.i);
    },
    async rails() { for (const n of ['VSYS', '+3V3', '+5V', '+1V1', '+3V3A', 'VMOT']) add('rails', n, await adc(n)); },
    async off_state() { for (const n of ['VBUS_CHG', 'VPB', 'VBUS_A']) add('off_state', n, await adc(n)); },
    async esp_bringup() {
      const r = await cmd('flash esp bringup');
      add('esp_bringup', 'written', r.ok && r.verified ? 1 : 0, r.note || '');
    },
    async bringup_menu() {
      await cmd('psu set 7.40 1.00');
      for (const k of ['1', '2', '8']) { const r = await cmd(`uart ${k}`); add('bringup_menu', `menu_${k}`, r.pass ? 1 : 0, (r.lines || []).slice(-1)[0] || ''); }
      const l = await cmd('uart L');                                           // RP2354A image over its own SWD lines
      st.rp_by_menu = !!l.pass;
      add('bringup_menu', 'menu_L', l.pass ? 1 : 0, l.pass ? 'RP2354A loaded by the ESP32' : 'falls back to the Debug Probe (step 6)');
      // menu item H: the RP2354A holds the rail at one level (120 s at most) while ST-934 reads TP30
      for (const v of [10, 16]) {
        const h = await cmd(`uart H ${v}`); await wait(300);
        add('bringup_menu', `VMOT_${v}`, await adc('VMOT'), (h.lines || []).slice(-1)[0] || '');
      }
      await cmd('uart H 0');
    },
    async rp_fallback() {
      if (st.rp_by_menu) { st.path = 'menu'; add('rp_fallback', 'written', 1, 'by the bring-up menu (L)'); return; }
      let r = await cmd('flash rp swd bringup');
      st.path = 'swd';
      if (!(r.ok && r.verified)) {
        await cmd('relay 1 1'); await cmd('psu off'); await wait(300); await cmd('psu on'); await wait(500);   // BOOTSEL held at power-up
        r = await cmd('flash rp usb bringup');
        await cmd('relay 1 0');
        st.path = 'usb';
      }
      add('rp_fallback', 'written', r.ok && r.verified ? 1 : 0, `path: ${st.path}`);
    },
    async production() {
      const e = await cmd('flash esp release');
      const p = await cmd('flash rp esp release');                              // through the ESP32, as the field update does
      const v = await cmd('uart v');
      st.versions = { esp: v.esp, rp: v.rp };
      const want = opts.release || {};
      add('production', 'esp_version', e.ok && v.esp === want.esp ? 1 : 0, `${v.esp} (release ${want.esp})`);
      add('production', 'rp_version', p.ok && v.rp === want.rp ? 1 : 0, `${v.rp} (release ${want.rp})`);
    },
    async idle() { await wait(1000); add('idle', 'i_idle', (await cmd('psu meas')).i, 'limit pending P1'); },
    // ---------------------------------------------------------------- ST-932 cartridge board
    async supply() {
      await cmd('psu set 3.30 0.05'); await cmd('psu on'); await wait(200);
      add('supply', 'i_3v3', (await cmd('psu meas')).i);
    },
    async pwm() {
      await cmd('pin cal_en 0');
      const r = await cmd('pwm');
      add('pwm', 'freq', r.hz); add('pwm', 'duty', r.duty, 'follows the angle');
    },
    async spi_rest() {
      const deg = []; let crc = 0, status = 0;
      for (let i = 0; i < 20; i++) {
        const f = decodeMt6835((await cmd(`spi ${MT6835_READ}`)).rx);
        if (!f.crc_ok) crc++; else { deg.push(f.deg); status |= f.status; }
      }
      add('spi_rest', 'crc_errors', crc); add('spi_rest', 'status', status);
      const spread = deg.length ? (Math.max(...deg) - Math.min(...deg)) * 3600 : 0;
      add('spi_rest', 'spread', spread, 'arc-seconds, 20 reads at rest');
    },
    async spindle() {
      let answer = null;
      ask('spindle', 'Turn the magnet spindle one full turn, slowly and steadily.', 'action').then((a) => { answer = a; }).catch(() => {});
      let prev = null, travel = 0, weak = 0;
      const steps = [];
      const t = Date.now();
      while (Math.abs(travel) < 362) {
        abortCheck();
        if (answer && answer.ok === false) { st.notes.push(`operator: ${answer.note || 'spindle failed'}`); break; }
        if (Date.now() - t > (opts.turnTimeoutMs ?? 30000)) break;           // 30 s for one turn, then the travel check fails
        const f = decodeMt6835((await cmd(`spi ${MT6835_READ}`)).rx);
        if (!f.crc_ok) continue;
        if (f.status & 2) weak++;
        if (prev !== null) {
          let d = f.deg - prev;
          if (d > 180) d -= 360; else if (d < -180) d += 360;
          travel += d;
          steps.push(d);
        }
        prev = f.deg;
        await wait(50);
      }
      // a jump is a step out of line with its neighbours (the hand turns smoothly; a missing code or a glitch does not)
      let maxJump = 0;
      for (let i = 1; i + 1 < steps.length; i++) maxJump = Math.max(maxJump, Math.abs(steps[i] - (steps[i - 1] + steps[i + 1]) / 2));
      add('spindle', 'travel', Math.abs(travel)); add('spindle', 'max_jump', maxJump, 'step against its neighbours'); add('spindle', 'weak_field', weak);
    },
    async ntc() { add('ntc', 'NTC', await adc('NTC'), 'bead fitted at S2'); },
    // ---------------------------------------------------------------- ST-933 battery board
    async cells() {
      await cmd('psu cells 3.70 3.70 0.10'); await cmd('psu on'); await wait(300);
      add('cells', 'i_cells', (await cmd('psu meas')).i, 'gauge in shutdown');
    },
    async wake() {
      await cmd('relay 2 1'); await wait(1000); await cmd('relay 2 0'); await wait(200);
      add('wake', 'VCC', await adc('VCC'));
      let answers = 0;                                                        // VCC alone does not prove the wake: the gauge must answer
      try { await cmd('smb 0x0B 0x09 2'); answers = 1; } catch (e) { if (e instanceof Stop) throw e; }
      add('wake', 'gauge_answers', answers);
    },
    async smbus() {
      const word = async (c) => { const r = await cmd(`smb 0x0B 0x${c.toString(16).toUpperCase().padStart(2, '0')} 2`); return (r.data[0] | (r.data[1] << 8)) / 1000; };
      add('smbus', 'voltage', await word(0x09));                               // Voltage, mV (firmware power_chips.cpp)
      add('smbus', 'cell1', await word(0x3f)); add('smbus', 'cell2', await word(0x3e));   // CellVoltage1, CellVoltage2
    },
    async fuse() { add('fuse', 'FUSE_G', await adc('FUSE_G')); },
    async pres() { add('pres', 'PRES', await adc('PRES')); },
    async load() {
      await cmd('relay 3 1'); await wait(2000);
      const bp = Number((await cmd('psu meas')).v), pk = Number((await cmd('vload')).v);
      await cmd('relay 3 0');
      add('load', 'drop', bp - pk, `BP ${bp.toFixed(2)} V, PACK+ ${pk.toFixed(2)} V`);
    },
    async off() { await cmd('psu off'); },
  };

  try {
    const id = await cmd('id');
    st.jig_id = id;
    if (id.plate && id.plate !== jig) throw new Error(`the plates in the frame are ${id.plate}, not ${jig}: change the plate set`);
  } catch (e) {
    st.state = aborted ? 'aborted' : 'failed'; st.reason = e.message; emit(); return st;
  }
  const safeOff = async () => { for (const l of ['uart H 0', 'relay 1 0', 'relay 2 0', 'relay 3 0', 'psu off']) { try { await link.cmd(l); } catch (e) { /* */ } } };
  for (let i = 0; i < steps.length; i++) {
    const k = steps[i];
    st.step = k; st.step_no = i + 1; emit();
    const ts = Date.now();
    try {
      await RUN[k]();
    } catch (e) {
      if (e instanceof Stop || aborted) { st.state = 'aborted'; st.reason = `aborted at ${k}`; break; }
      st.results.push({ step: k, item: 'error', value: 0, lo: null, hi: null, unit: '', verdict: 'fail', pending_p1: false, note: e.message });
    }
    st.step_s[k] = (Date.now() - ts) / 1000;
    const bad = st.results.find((r) => r.step === k && r.verdict === 'fail');
    if (bad) { st.state = 'failed'; st.reason = `${k}.${bad.item}`; break; }
    if (st.state !== 'running') break;
  }
  if (st.state === 'running') st.state = 'passed';
  if (st.state !== 'passed') await safeOff();
  st.step = '';
  emit();
  return st;
}

// ------------------------------------------------------------------------------------------------ reports
const pad2 = (n) => String(n).padStart(2, '0');
function localIso(d) {
  const o = -d.getTimezoneOffset();
  return `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}T${pad2(d.getHours())}:${pad2(d.getMinutes())}:${pad2(d.getSeconds())}` +
    `${o >= 0 ? '+' : '-'}${pad2(Math.floor(Math.abs(o) / 60))}:${pad2(Math.abs(o) % 60)}`;
}

/** The report kept against the board serial. meta: {station, operator, started, finished, head_serial, simulated, app}. */
export function buildBoardReport(st, meta = {}) {
  const finished = meta.finished instanceof Date ? meta.finished : new Date();
  const started = meta.started instanceof Date ? meta.started : new Date(finished.getTime() - (st.elapsed_s || 0) * 1000);
  const results = (st.results || []).map((r) => ({ ...r }));
  return {
    kind: 'canopus-board-report', version: 1,
    serial: st.serial, board: st.board, jig: st.jig,
    verdict: st.state === 'passed' ? 'PASS' : st.state === 'failed' ? 'FAIL' : 'ABORTED',
    reason: st.reason || '',
    started: localIso(started), finished: localIso(finished), machine_s: Math.round((st.elapsed_s || 0) * 10) / 10,
    station: meta.station || '', operator: meta.operator || '', app: meta.app || 'Canopus station app',
    head_serial: meta.head_serial || '',
    simulated: !!meta.simulated,
    rp_path: st.path || '', versions: st.versions || null, notes: st.notes || [],
    step_s: st.step_s || {},
    counts: { pass: results.filter((r) => r.verdict === 'pass').length, fail: results.filter((r) => r.verdict === 'fail').length,
      record: results.filter((r) => r.verdict === 'record').length, pending_p1: results.filter((r) => r.pending_p1).length },
    results,
  };
}
export function boardReportBase(rep) {
  const d = new Date(rep.finished);
  const x = Number.isNaN(d.getTime()) ? new Date() : d;
  return `${rep.serial}_${x.getFullYear()}${pad2(x.getMonth() + 1)}${pad2(x.getDate())}-${pad2(x.getHours())}${pad2(x.getMinutes())}_${rep.verdict}`;
}
export const BOARD_CSV_HEADER = 'serial,board,jig,finished,verdict,reason,machine_s,pass,fail,record,rp_path,head_serial,station,operator,simulated';
export function boardCsvRow(rep) {
  const q = (v) => { const s = String(v ?? ''); return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s; };
  return [rep.serial, rep.board, rep.jig, rep.finished, rep.verdict, rep.reason, rep.machine_s, rep.counts.pass, rep.counts.fail, rep.counts.record,
    rep.rp_path, rep.head_serial, rep.station, rep.operator, rep.simulated ? 1 : 0].map(q).join(',');
}

const UNIT = { deg: '°', '': '' };
export const boardUnit = (u) => (u in UNIT ? UNIT[u] : ` ${u}`);
export function boardBand(r) {
  if (r.lo === null && r.hi === null) return 'record';
  if (r.lo !== null && r.hi !== null && r.lo === r.hi) return `= ${r.lo}`;
  if (r.lo === 0 && r.hi !== null) return `<= ${r.hi}`;
  if (r.lo !== null && r.hi !== null) return `${r.lo} – ${r.hi}`;
  return r.lo !== null ? `>= ${r.lo}` : `<= ${r.hi}`;
}
const fmtVal = (r) => (Math.abs(r.value) >= 100 ? r.value.toFixed(1) : Math.abs(r.value) >= 1 ? r.value.toFixed(2) : r.value.toFixed(3));

/** A4 report (prints light); it travels with a failed board in the "fail" tray. Graphic system "Turned" (D118), as the
 *  end-of-line report in factory.js: Instrument Sans, ink and muted text, steel rules, violet only for the overall PASS. */
export function boardReportPdf(rep) {
  const T = TURNED;
  const pdf = new Pdf({ title: `Canopus board test ${rep.serial}` });
  const ok = rep.verdict === 'PASS';
  const L = 15, R = 195;
  const pg = pdf.page(210, 297);
  pg.rings(L + 2.6, 16.4, 2.6);
  pg.text(L + 7, 18, 11, 'Canopus', { bold: true, color: T.ink, track: -0.33 });
  pg.text(L + 25, 18, 9, 'Board test report (S1)', { color: T.muted });
  pg.text(R, 18, 9, `${rep.jig} · ${rep.board}`, { align: 'right', color: T.muted });
  pg.line(L, 21.5, R, 21.5, { color: T.line, lw: 0.4 });
  pg.text(L, 39, 22, rep.serial, { bold: true, maxW: 125, color: T.ink, track: -0.4 });
  pg.rect(150, 28, 45, 14, { fill: ok ? T.accent : T.bad, r: 7 });
  pg.text(172.5, 38, 17, rep.verdict, { bold: true, color: '#FFFFFF', align: 'center' });
  let y = 49;
  const kv = [['Board', `${BOARDS[rep.board]?.title || rep.board} on jig ${rep.jig}`], ['Finished', rep.finished.replace('T', ' ')],
    ['Machine time', `${rep.machine_s} s`], ['Station / operator', `${rep.station || '—'} / ${rep.operator || '—'}`],
    ['Items', `${rep.counts.pass} pass, ${rep.counts.fail} fail, ${rep.counts.record} recorded; ${rep.counts.pending_p1} pending P1 (*)`]];
  if (rep.versions) kv.push(['Firmware written', `ESP32 ${rep.versions.esp} · RP2354A ${rep.versions.rp} (RP2354A path: ${rep.rp_path || '—'})`]);
  if (rep.head_serial) kv.push(['Fitted in head', rep.head_serial]);
  if (rep.simulated) kv.push(['Jig', 'SIMULATED (station-app simulator, not a real board)']);
  if (rep.reason) kv.push(['First failure', rep.reason]);
  for (const [k, v] of kv) {
    const first = k === 'First failure';
    pg.text(L, y, 9.5, k, { color: T.muted });
    pg.text(L + 38, y, 9.5, v, { bold: first || k === 'Jig', color: first ? T.bad : k === 'Jig' ? T.warn : T.ink, maxW: R - L - 38 });
    y += 5.4;
  }
  y += 5;
  const cols = [L, L + 34, L + 64, L + 92, L + 124, L + 142];
  pg.text(L, y, 12, 'Results', { bold: true, color: T.ink, track: -0.24 }); y += 5.5;
  pg.rect(L, y - 3.7, R - L, 5.2, { fill: T.panel, r: 1 });
  ['Step', 'Item', 'Value', 'Pass band', 'Verdict', 'Note'].forEach((h, i) => pg.text(cols[i] + 1.5, y, 8.5, h, { color: T.muted }));
  y += 5.2;
  for (const r of rep.results) {
    if (y > 282) break;
    const fail = r.verdict === 'fail', u = boardUnit(r.unit || '');
    if (fail) pg.rect(L, y - 3.4, R - L, 4.6, { fill: T.badSoft });
    pg.text(cols[0] + 1.5, y, 8.5, BOARD_STEP_LABEL[r.step] || r.step, { maxW: 32, color: T.ink });
    pg.text(cols[1] + 1.5, y, 8.5, r.item + (r.pending_p1 ? ' *' : ''), { maxW: 28, color: T.ink });
    pg.text(cols[2] + 1.5, y, 8.5, `${fmtVal(r)}${u}`, { maxW: 26, color: T.ink });
    pg.text(cols[3] + 1.5, y, 8.5, boardBand(r) === 'record' ? '—' : `${boardBand(r)}${u}`, { maxW: 30, color: T.ink });
    pg.text(cols[4] + 1.5, y, 8.5, r.verdict.toUpperCase(), { bold: true, color: fail ? T.bad : r.verdict === 'record' ? T.muted : T.ok });
    if (r.note) pg.text(cols[5] + 1.5, y, 7.5, r.note, { color: T.muted, maxW: R - cols[5] - 2 });
    pg.line(L, y + 1.2, R, y + 1.2, { color: T.line, lw: 0.2 });
    y += 4.6;
  }
  y += 4;
  pg.text(L, Math.min(y, 288), 7.5, '* Working limit until the P1 bring-up sets it. Limits and steps: hardware/production/board-jigs/README.md, section 4.', { color: T.muted, maxW: R - L });
  return pdf.bytes();
}

/** Station label for a board without a JLCPCB 2D code: 24 × 12 mm on TZe-231 (12 mm tape), QR + serial, black on white.
 *  Turned type (D118): board part in Instrument Sans SemiBold, the rest of the serial in JetBrains Mono. */
export const BOARD_LABEL_MM = { w: 24, h: 12 };
export function boardLabelPdf(serial) {
  const pdf = new Pdf({ title: `Canopus board label ${serial}` });
  const pg = pdf.page(BOARD_LABEL_MM.w, BOARD_LABEL_MM.h);
  const q = qrEncode(serial);
  const cell = 8 / q.size;
  pg.qr(1, 2, q, cell);
  pg.text(10, 5.2, 3.8, serial.split('-')[0], { bold: true, maxW: 13 });
  pg.text(10, 9.0, 3.6, serial.split('-').slice(1).join('-'), { mono: true, maxW: 13 });
  return pdf.bytes();
}

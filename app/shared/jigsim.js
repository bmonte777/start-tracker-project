// Canopus — simulated board-test station (Phase 8, D113): the interface board ST-934, the KA3305P supply, the flashers
// and a board in the nest, answering the same command lines as the real station (app/shared/boardtest.js). It lets the
// station app's "Board test" page and the node tests run the real station script with no hardware. Faults can be put
// on the simulated board to see each failure path. Nothing here describes a measured board: the values are the
// limits' middles with a little noise.

/** A small deterministic random source, so test runs repeat. */
function rng(seed = 1) {
  let s = seed >>> 0 || 1;
  return () => { s ^= s << 13; s >>>= 0; s ^= s >> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; };
}
function crc8(bytes) {
  let crc = 0;
  for (const b of bytes) { crc ^= b; for (let i = 0; i < 8; i++) crc = crc & 0x80 ? ((crc << 1) ^ 0x07) & 0xff : (crc << 1) & 0xff; }
  return crc;
}
const hex = (bytes) => bytes.map((b) => b.toString(16).toUpperCase().padStart(2, '0')).join('');

/**
 * new SimJig({plate: 'ST-931' | 'ST-932' | 'ST-933', release: {esp, rp}, faults: {...}, seed})
 * faults (all optional): short (mainboard draws the supply limit), rail: {'+3V3': 3.10, ...} (a rail reads this),
 *   menuL (the ESP32 cannot load the RP2354A: SWD fallback), swd (SWD fails too: BOOTSEL fallback), vmot16 (16 V boost reads 14.8),
 *   oldRp (the RP2354A reports an old version), weakField, jump (one 5° jump during the turn), crc (n bad frames at rest),
 *   noPwm, gaugeOffsetMv (cell readings off by this), noWake (gauge never wakes), fuseDriven, fetOpen.
 * operatorTurn(): the simulated operator turns the magnet spindle (the page calls it when the prompt shows).
 */
export class SimJig {
  constructor({ plate = 'ST-931', release = { esp: '0.2.0', rp: '0.2.0' }, faults = {}, seed = 7, latencyMs = 0 } = {}) {
    Object.assign(this, { plate, release, faults, latencyMs });
    this.r = rng(seed);
    this.psu = { on: false, v: 0, lim: 0, cells: null };
    this.mux = 0; this.relay = { 1: 0, 2: 0, 3: 0 };
    this.vmot = 0; this.flashed = { esp: null, rp: null }; this.bootselAtPower = false;
    this.angle = 123.456; this.turning = 0; this.jumped = false; this.badFrames = faults.crc || 0;
    this.woken = false; this.log = [];
  }
  operatorTurn() { this.turning = 360 + 12; }
  close() {}
  n(a) { return (this.r() - 0.5) * 2 * a; }                       // noise ±a
  _supplyCurrent() {
    const p = this.psu;
    if (!p.on) return 0;
    if (this.plate === 'ST-931') {
      if (this.faults.short) return p.lim;
      const base = this.flashed.esp === 'release' ? 0.092 : this.flashed.esp ? 0.078 : 0.062;
      return Math.min(p.lim, base + (this.vmot ? 0.012 : 0) + this.n(0.002));
    }
    if (this.plate === 'ST-932') return Math.min(p.lim, 0.0215 + this.n(0.0008));
    return this.woken ? 0.00041 + this.n(0.00002) : 0.000018 + this.n(0.000002);
  }
  _volts(ch) {
    const on = this.psu.on && !(this.plate === 'ST-931' && this.faults.short);
    const f = this.faults.rail || {};
    if (this.plate === 'ST-931') {
      const names = ['VSYS', 'VBAT', '+1V1', '+3V3A', 'VMOT', 'VM_IN', 'VBUS_CHG', 'VPB', 'PDA_LDO3V3', 'CHG_REGN', 'CHG_STAT', 'J5_3V3', 'J6_3V3', '+3V3', '+5V', 'VBUS_A'];
      const nm = names[ch];
      if (!on) return Math.abs(this.n(0.003));
      if (nm in f) return f[nm] + this.n(0.002);
      const vmot = this.vmot === 16 && this.faults.vmot16 ? 14.8 : this.vmot;
      const nominal = { VSYS: 7.36, VBAT: 7.38, '+1V1': 1.10, '+3V3A': 3.31, VMOT: vmot || 0.01, VM_IN: 7.33, VBUS_CHG: 0.02, VPB: 0.01, PDA_LDO3V3: 3.30,
        CHG_REGN: 5.0, CHG_STAT: 3.3, J5_3V3: 3.30, J6_3V3: 3.30, '+3V3': 3.31, '+5V': 5.01, VBUS_A: 0.01 }[nm] ?? 0;
      return Math.max(0, nominal + this.n(nominal > 1 ? 0.006 : 0.004));
    }
    if (this.plate === 'ST-932') return on ? [3.30, 1.62][ch] ?? 0 : 0;
    // ST-933: PRES, FUSE_G, VCC
    const stack = this.psu.on && this.psu.cells ? this.psu.cells[0] + this.psu.cells[1] : 0;
    if (ch === 0) return 0.01 + Math.abs(this.n(0.003));
    if (ch === 1) return this.faults.fuseDriven ? 3.2 : 0.02 + Math.abs(this.n(0.005));
    if (ch === 2) return this.woken ? stack - 0.02 + this.n(0.005) : Math.max(0, stack - 0.65);
    return 0;
  }
  _frame() {
    if (this.badFrames > 0) { this.badFrames--; return 'FFFF' + 'FFFFFFFF'; }
    if (this.turning > 0) {
      let step = Math.min(3 + this.n(0.3), this.turning);
      this.turning -= step;
      if (this.faults.jump && !this.jumped && this.turning < 200) { step += 5; this.jumped = true; }
      this.angle = (this.angle + step) % 360;
    }
    const a = (this.angle + this.n(0.0004) + 360) % 360;
    const raw = Math.round((a / 360) * 2097152) & 0x1fffff;
    const status = this.faults.weakField ? 2 : 0;
    const d = [(raw >> 13) & 0xff, (raw >> 5) & 0xff, ((raw & 0x1f) << 3) | status];
    return hex([0, 0, ...d, crc8(d)]);
  }
  /** One command line in, one JSON object out (as the real station does). */
  async cmd(line) {
    if (this.latencyMs) await new Promise((r) => setTimeout(r, this.latencyMs));
    this.log.push(line);
    const [c, ...a] = String(line).trim().split(/\s+/);
    const need = (cond, err) => { if (!cond) throw Object.assign(new Error(err), { sim: true }); };
    try {
      switch (c) {
        case 'id': return { id: 'ST-934', fw: 'sim-1', plate: this.plate, simulated: true };
        case 'psu': {
          const p = this.psu;
          if (a[0] === 'set') { p.v = +a[1]; p.lim = +a[2]; p.cells = null; return { ok: true }; }
          if (a[0] === 'cells') { p.cells = [+a[1], +a[2]]; p.v = p.cells[0] + p.cells[1]; p.lim = +a[3]; return { ok: true }; }
          if (a[0] === 'on') { p.on = true; this.bootselAtPower = !!this.relay[1]; return { ok: true }; }
          if (a[0] === 'off') { p.on = false; this.vmot = 0; this.woken = false; return { ok: true }; }
          if (a[0] === 'meas') {
            const i = this._supplyCurrent();
            const v = !p.on ? 0 : this.plate === 'ST-931' && this.faults.short ? 0.42 : p.v - (this.plate === 'ST-933' && this.relay[3] ? 0.01 : 0);
            return { v: Math.round(v * 1000) / 1000, i: Math.round(i * 1e6) / 1e6 };
          }
          return { err: 'psu: set|cells|on|off|meas' };
        }
        case 'mux': need(+a[0] >= 0 && +a[0] < 32, 'channel 0-31'); this.mux = +a[0]; return { ok: true, ch: this.mux };
        case 'adc': return { v: Math.round(this._volts(this.mux) * 10000) / 10000 };
        case 'ishunt': return { a: this._supplyCurrent() };
        case 'relay': {
          const k = +a[0], v = +a[1] ? 1 : 0;
          need(k >= 1 && k <= 3, 'relay 1-3');
          if (k === 2 && v && this.plate === 'ST-933' && this.psu.on && !this.faults.noWake) this.woken = true;
          this.relay[k] = v;
          return { ok: true };
        }
        case 'vload': {
          const stack = this.psu.cells ? this.psu.cells[0] + this.psu.cells[1] : 0;
          const v = this.relay[3] && this.woken && this.psu.on && !this.faults.fetOpen ? stack - 0.05 + this.n(0.005) : 0;
          return { v: Math.round(v * 1000) / 1000 };
        }
        case 'pin': return { ok: true, pin: a[0], v: +a[1] };
        case 'pwm':
          need(this.plate === 'ST-932' && this.psu.on, 'no signal');
          if (this.faults.noPwm) return { hz: 0, duty: 0 };
          return { hz: Math.round((994 + this.n(6)) * 10) / 10, duty: Math.round((this.angle / 360) * 1000) / 1000 };
        case 'spi':
          need(this.plate === 'ST-932' && this.psu.on, 'no answer');
          return { rx: this._frame() };
        case 'smb': {
          need(this.plate === 'ST-933' && this.woken, 'nack');
          const cmdc = parseInt(a[1], 16);
          const stack = this.psu.cells[0] + this.psu.cells[1];
          const off = this.faults.gaugeOffsetMv || 0;
          const mv = cmdc === 0x09 ? stack * 1000 + this.n(6) + 2 * off : cmdc === 0x3f ? this.psu.cells[1] * 1000 + this.n(4) + off
            : cmdc === 0x3e ? this.psu.cells[0] * 1000 + this.n(4) + off : 0;
          const w = Math.round(mv) & 0xffff;
          return { data: [w & 0xff, w >> 8] };
        }
        case 'flash': {
          need(this.plate === 'ST-931', 'no target');
          need(this.psu.on && !this.faults.short, 'no target power');
          const [chip, how, image] = a.length === 2 ? [a[0], 'uart', a[1]] : a;
          if (chip === 'esp') { this.flashed.esp = image; return { ok: true, verified: true, image }; }
          if (how === 'swd') { if (this.faults.swd) return { ok: false, verified: false, note: 'SWD: no ACK' }; this.flashed.rp = image; return { ok: true, verified: true }; }
          if (how === 'usb') { if (!this.bootselAtPower) return { ok: false, verified: false, note: 'no RP2350 boot device' }; this.flashed.rp = image; return { ok: true, verified: true }; }
          if (how === 'esp') { need(this.flashed.esp === 'release' && this.flashed.rp, 'ESP32 has no link to the RP2354A'); this.flashed.rp = image; return { ok: true, verified: true }; }
          return { err: 'flash esp <image> | flash rp swd|usb|esp <image>' };
        }
        case 'uart': {
          need(this.plate === 'ST-931' && this.psu.on && this.flashed.esp, 'no console');
          const k = a[0];
          if (k === 'L') {
            if (this.faults.menuL) return { pass: false, lines: ['L load RP2354A over SWD ... FAIL (no ACK)'] };
            this.flashed.rp = 'bringup'; return { pass: true, lines: ['L load RP2354A over SWD ... PASS'] };
          }
          if (k === 'H') {                                                      // bring-up menu item H (st_sys/bringup.cpp)
            const v = +a[1] || 0;
            if (![0, 10, 16].includes(v)) return { pass: false, lines: [`FAIL  rail hold: volts must be 0, 10 or 16 (got ${a[1]})`] };
            this.vmot = v;
            return { pass: true, lines: [v ? `PASS  motor rail held at ${v} V; off after 120 s or on 0` : 'PASS  motor rail off'] };
          }
          if (k === 'v') {
            const ver = (img, v) => (img === 'release' ? v : img ? '0.0.0-bringup' : '');
            return { esp: ver(this.flashed.esp, this.release.esp), rp: this.faults.oldRp ? '0.1.9' : ver(this.flashed.rp, this.release.rp) };
          }
          if (['1', '2', '8'].includes(k)) {
            const label = { 1: 'VSYS by ADC 7.36 V', 2: 'I2C scan 9 of 9 devices', 8: 'step generators 3 of 3' }[k];
            return { pass: true, lines: [`${k} ${label} ... PASS`] };
          }
          return { err: 'menu key' };
        }
        default: return { err: `unknown command ${c}` };
      }
    } catch (e) {
      return { err: e.message };
    }
  }
}

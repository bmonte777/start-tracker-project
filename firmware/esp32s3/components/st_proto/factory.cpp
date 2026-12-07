// Canopus — factory-test mode, the end-of-line test (see st_factory.h and docs/08-production.md).
#include "st_factory.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstring>

namespace st {

static int64_t ang(double deg) { return (int64_t)std::llround(deg / 360.0 * 4294967296.0); }
static double wrap180(double d) { d = std::fmod(d + 180.0, 360.0); if (d < 0) d += 360.0; return d - 180.0; }
static double mean(const std::vector<double> &v) { if (v.empty()) return 0; double s = 0; for (double x : v) s += x; return s / v.size(); }
static double rms_about_mean(const std::vector<double> &v)
{
    if (v.size() < 2) return 0;
    double m = mean(v), s = 0;
    for (double x : v) s += (x - m) * (x - m);
    return std::sqrt(s / v.size());
}
static double r2(double x) { return std::round(x * 100.0) / 100.0; }
static const char *AX[ST_AXES] = {"az", "alt", "roll"};
static std::string hexs(uint32_t v) { char b[12]; std::snprintf(b, sizeof b, "%x", (unsigned)v); return b; }

// ------------------------------------------------------------------------------------------------- limits
// Every number below is a working limit. "pending" = set from the P0/P1 measurement named in docs/08-production.md
// "Numbers pending P1" (row number in brackets); the rest come from the cell, rail and encoder datasheets or the spec.
const FactoryLimit FACTORY_LIMITS[] = {
    {"power.pack_v", 6.40, 8.45, "V", "2S Li-ion, 3.20-4.225 V per cell (pack shipped part-charged)", false, false},
    {"power.cell_dv", 0.0, 0.030, "V", "cell balance at the gauge; [9] pack test limits", true, false},
    {"power.gauge", 1, 1, "", "gauge answers (cycles, SoH, cell voltages; D79)", false, false},
    {"power.link", 1, 1, "", "ESP32-S3 <-> RP2354A link up", false, false},
    {"power.motion_faults", 0, 0, "", "no motion fault since power-up", false, false},
    {"power.vmot_10", 9.5, 10.5, "V", "motor rail at its 10 V tracking set point, +/-5 % (motion core faults below 8.8 V)", false, false},
    {"power.pack_temp", 5, 40, "C", "pack temperature in the test room", false, false},
    {"charge.detect_s", 0, 60, "s", "USB-C PD charger seen on port A within 60 s of the prompt", false, false},
    {"encoders.flags", 1, 1, "", "all three MT6835 read, no ENC_BAD flag", false, false},
    {"encoders.noise_rms", 0, 8.0, "arcsec", "holding noise, MT6835 0.0015 deg RMS = 5.4\" + margin; [3] encoder noise", true, false},
    {"calibration.after_rms", 0, 20.0, "arcsec", "what the map leaves: reducer periodic error (+/-20\" = 14.1\" RMS) and encoder noise (5.4\") = 15.1\" RSS; [5]", true, false},
    {"calibration.raw_pp", 0, 1100, "arcsec", "raw non-linearity, MT6835 +/-0.07 deg (504\" p-p) x 2; a wrong magnet gap fails it; [4]", true, false},
    {"range.travel", 1, 1, "", "each axis reaches both travel ends and returns", false, false},
    {"range.follow_max", 0, 120, "arcsec", "worst encoder-minus-command while slewing at 8 deg/s; slip fault at 180\"; [7]", true, false},
    {"range.vmot_16", 15.2, 16.8, "V", "lowest motor rail while slewing on the 16 V rail, +/-5 % (motion core faults below 14 V)", false, false},
    {"range.faults", 0, 0, "", "no new slip, stall or driver fault bit during the range test", false, false},
    {"range.load_min", NAN, NAN, "SG", "lowest StallGuard reading while slewing (record only until P0 M7 sets a limit) [7]", true, true},
    {"range.slew_s", NAN, NAN, "s", "time for the range test of this axis (record only)", false, true},
    {"lost_motion.az", 0, 20.0, "arcsec", "raw lost motion, encoder correction off; spec 4.5: 12\" predicted, <= 20\" maker; [2]", true, false},
    {"lost_motion.alt", 0, 20.0, "arcsec", "as azimuth; [2]", true, false},
    {"lost_motion.roll", 0, 35.0, "arcsec", "size 14 reducer: 26\" predicted (spec 4.5); [2]", true, false},
    {"tracking.rms_az", 0, 15.0, "arcsec", "60 s sidereal, encoder-minus-command RMS (noise + reducer error, no PEC); [12]", true, false},
    {"tracking.rms_alt", 0, 15.0, "arcsec", "as azimuth; [12]", true, false},
    {"park.time_s", 0, 120, "s", "reaches park and reports parked", false, false},
    // PEC run-in (D110): all three axes at once at 15.04"/s for two wave-generator turns, encoder correction off
    {"pec.pp", 0, 60.0, "arcsec", "raw periodic error p-p over one wave-generator turn (12-harmonic fit); spec 4.1 +/-20\" = 40\" p-p, + 50 %; [19]", true, false},
    {"pec.noise_rms", 0, 8.0, "arcsec", "what the fit leaves per bin: encoder noise and non-periodic error; a rough reducer or slipping belt fails it; [19]", true, false},
    {"pec.faults", 0, 0, "", "no new slip, stall, driver or thermal fault during the 29 min run-in (early failures)", false, false},
    {"pec.saved", 1, 1, "", "three PEC tables saved in flash and playing", false, false},
    // loaded sample check (D111): payload dummy ST-904/905 (3.96 kg) on the clamp, 1 head in 25 at P2 and the first 100.
    // The mass slides from the centre mark to +30 mm: 3.80 kg x 9.81 x 0.030 = 1.12 N.m of altitude unbalance (x cos 15 deg
    // in the balance pose). Estimated reading through 300:1 at 70 % x 95 % against 21 mN.m of drag at the motor: 0.054.
    {"balance_centre.imbalance", NAN, NAN, "", "cal.balance with the dummy's mass on its centre mark (record: the head's own up/down asymmetry)", true, true},
    {"balance.imbalance", NAN, NAN, "", "cal.balance with the mass at +30 mm (record)", true, true},
    {"balance.shift", 0.030, NAN, "", "+30 mm reading minus centre reading: the head must see 1.1 N.m as front-heavy; estimate 0.054, limit half that; [20]", true, false},
    {"loaded_tracking.rms_az", 0, 15.0, "arcsec", "10 min sidereal with the dummy at +30 mm, encoder-minus-command RMS; as tracking; [12]", true, false},
    {"loaded_tracking.rms_alt", 0, 15.0, "arcsec", "as azimuth, the axis carrying the unbalance; [12]", true, false},
    {"loaded_tracking.faults", 0, 0, "", "no slip, stall, driver or thermal fault while tracking loaded", false, false},
};
const int FACTORY_LIMITS_N = (int)(sizeof FACTORY_LIMITS / sizeof FACTORY_LIMITS[0]);

static const char *PROMPT[] = {
    "", "Plug the USB-C PD charger into port A (charge).",
    "Press the four bezel buttons in turn. Did the display show all four presses?",
    "The display shows the test pattern (all pixels on, then the serial number). Is it complete, with no dead rows?",
    "The status LED cycles red, green, blue. Were all three colours seen through the light pipe?",
    "Port B now powers the 15 W test load. Is the load lamp on?",
    "The shutter tester on the 2.5 mm jack should blink focus and release three times. Did it?",
    "The station app shows the head's Wi-Fi and BLE signal. Are both above -70 dBm at 1 m?",
};
static const char *LOADED_PROMPT[] = {          // Load, BalanceCentre, Shift, Balance, LoadedTracking, Unload (D111)
    "Fit the payload dummy ST-904 in the clamp (rail centred, clamp tight) with the mass ST-905 on its centre mark. Done?",
    "",
    "Slide the mass to the +30 mm mark (towards the front of the rail) and lock it. Done?",
    "", "",
    "Take the payload dummy off the clamp. Done?",
};
static const char *prompt_text(Factory::Step s)
{
    if ((int)s >= (int)Factory::Step::Charge && (int)s <= (int)Factory::Step::Radio) return PROMPT[(int)s];
    if ((int)s >= (int)Factory::Step::Load && (int)s <= (int)Factory::Step::Unload) {
        const char *t = LOADED_PROMPT[(int)s - (int)Factory::Step::Load];
        return t[0] ? t : nullptr;
    }
    return nullptr;
}

bool Factory::is_prompt(Step s)
{
    return (s >= Step::Buttons && s <= Step::Radio) || s == Step::Load || s == Step::Shift || s == Step::Unload;
}

const char *Factory::step_name(Step s)
{
    static const char *n[] = {"power", "charge", "buttons", "display", "led", "port_b", "shutter", "radio", "encoders",
                              "calibration", "range", "lost_motion", "tracking", "park", "pec",
                              "load", "balance_centre", "shift", "balance", "loaded_tracking", "unload"};
    return (int)s < (int)Step::Count ? n[(int)s] : "?";
}

double Factory::step_nominal_s(Step s)
{
    // simulator head times (test_factory.cpp, operator prompts answered at once); PEC: moves + lead-in + 2 x 862 s + park;
    // loaded sample check: pose + swing, swing, goto + 600 s
    static const double t[] = {1, 2, 1, 1, 1, 1, 1, 1, 6, 425, 181, 52, 70, 25, 1800, 1, 15, 1, 13, 631, 1};
    return (int)s < (int)Step::Count ? t[(int)s] : 0;
}

Factory::Factory(Head &h, Services &s) : head_(h), svc_(s) {}

bool Factory::active()
{
    std::lock_guard<std::recursive_mutex> l(mu_);
    return st_ == State::Running;
}

const FactoryLimit *Factory::limit(const std::string &key) const
{
    for (int i = 0; i < FACTORY_LIMITS_N; i++) if (key == FACTORY_LIMITS[i].key) return &FACTORY_LIMITS[i];
    return nullptr;
}

void Factory::check(const std::string &item, double value, const std::string &note)
{
    Step s = plan_[idx_];
    std::string key = std::string(step_name(s)) + "." + item;
    const FactoryLimit *L = limit(key);
    if (!L && item.find('.') != std::string::npos) L = limit(std::string(step_name(s)) + "." + item.substr(item.find('.') + 1));
    Result r;
    r.step = step_name(s); r.item = item; r.value = r2(value); r.note = note;
    if (L) {
        r.lo = L->lo; r.hi = L->hi; r.unit = L->unit; r.pending = L->pending;
        bool ok = (std::isnan(L->lo) || value >= L->lo - 1e-9) && (std::isnan(L->hi) || value <= L->hi + 1e-9);
        r.verdict = L->record_only ? "record" : ok ? "pass" : "fail";
    } else {
        r.lo = r.hi = NAN; r.verdict = "record";
    }
    results_.push_back(r);
}

// ------------------------------------------------------------------------------------------------- commands
std::string Factory::start(cJSON *args)
{
    std::lock_guard<std::recursive_mutex> l(mu_);
    if (st_ == State::Running) return "invalid state: a factory test is already running (factory.abort first)";
    HeadState s = head_.state();
    if (s.tracking || s.activity != Activity::Idle) return "invalid state: stop tracking and moves first";
    if (s.at_park) return "parked";
    if (svc_.job_active()) return "invalid state: a job is running";
    cJSON *sn = args ? cJSON_GetObjectItemCaseSensitive(args, "serial") : nullptr;
    if (!cJSON_IsString(sn) || !sn->valuestring[0] || std::strlen(sn->valuestring) > 32) return "invalid arguments: serial (1-32 characters)";
    std::vector<std::string> skip;
    cJSON *sk = args ? cJSON_GetObjectItemCaseSensitive(args, "skip") : nullptr, *it;
    if (sk && cJSON_IsArray(sk)) cJSON_ArrayForEach(it, sk) {
        if (!cJSON_IsString(it)) return "invalid arguments: skip";
        bool known = false;
        for (int i = 0; i < (int)Step::Count; i++) if (it->valuestring == std::string(step_name((Step)i))) known = true;
        if (!known) return std::string("invalid step ") + it->valuestring;
        skip.push_back(it->valuestring);
    }
    cJSON *ld = args ? cJSON_GetObjectItemCaseSensitive(args, "loaded") : nullptr;
    if (ld && !cJSON_IsBool(ld)) return "invalid arguments: loaded (true/false)";
    loaded_ = cJSON_IsTrue(ld);
    // order: power .. tracking, [the loaded sample check], park, pec
    std::vector<Step> order;
    for (int i = (int)Step::Power; i <= (int)Step::Tracking; i++) order.push_back((Step)i);
    if (loaded_) for (int i = (int)Step::Load; i <= (int)Step::Unload; i++) order.push_back((Step)i);
    order.push_back(Step::Park);
    order.push_back(Step::Pec);
    plan_.clear();
    for (Step st : order)
        if (std::find(skip.begin(), skip.end(), step_name(st)) == skip.end()) plan_.push_back(st);
    if (plan_.empty()) return "invalid arguments: every step skipped";
    serial_ = sn->valuestring;
    results_.clear(); step_times_.clear(); reason_.clear();
    bal_centre_ = NAN;
    // factory envelope: no payload on the head, so the widest roll travel any payload allows (P1, -172 to +6 deg) and
    // no tripod or altitude cap; the encoder maps then cover what every customer setting can reach. Put back at the end.
    saved_ = head_.settings();
    Settings fs = saved_;
    fs.payload = 1; fs.pier_extension = true; fs.mode = MountMode::AltAz;
    head_.apply_settings(fs);
    idx_ = 0;
    st_ = State::Running;
    t_start_ = head_.now_s();
    head_.add_fault("factory test started, serial " + serial_);
    begin_step(t_start_);
    return "";
}

std::string Factory::confirm(const std::string &step, bool ok, const std::string &note)
{
    std::lock_guard<std::recursive_mutex> l(mu_);
    if (st_ != State::Running) return "invalid state: no factory test running";
    if (step != step_name(plan_[idx_])) return "invalid state: the current step is " + std::string(step_name(plan_[idx_]));
    Step s = plan_[idx_];
    if (!is_prompt(s)) return "invalid state: step " + step + " needs no answer";
    answered_ = true; answer_ok_ = ok; answer_note_ = note;
    return "";
}

std::string Factory::abort()
{
    std::lock_guard<std::recursive_mutex> l(mu_);
    if (st_ != State::Running) return "";
    st_stop_t stp = {7, 0};
    head_.send_motion(ST_MSG_STOP, &stp, sizeof stp);
    head_.set_tracking(false);
    head_.intervalometer().stop();
    if (plan_[idx_] == Step::Calibration) svc_.cal_abort();
    if (plan_[idx_] == Step::LostMotion) raw_loop(axis_, false);
    if (plan_[idx_] == Step::BalanceCentre || plan_[idx_] == Step::Balance) svc_.cal_abort();
    head_.apply_settings(saved_);
    st_ = State::Aborted;
    reason_ = "aborted at step " + std::string(step_name(plan_[idx_]));
    return "";
}

// ------------------------------------------------------------------------------------------------- motion helpers
void Factory::move_to(int axis, double deg, double dps)
{
    st_power_t p = {2, 0, head_.state().power.motion_budget_mw};
    head_.send_motion(ST_MSG_POWER, &p, sizeof p);
    st_move_t m;
    memset(&m, 0, sizeof m);
    m.axis_mask = (uint8_t)(1 << axis);
    m.flags = dps > 2 ? 1 : 0;
    m.vmax_mdeg_s = (uint16_t)std::max(10.0, dps * 1000.0);
    m.amax_mdeg_s2 = dps > 2 ? 8000 : 2000;
    m.jerk_deg_s3 = 8;
    HeadState s = head_.state();
    for (int i = 0; i < ST_AXES; i++) m.target[i] = ang(s.ax[i].cmd_deg);
    m.target[axis] = ang(deg);
    head_.send_motion(ST_MSG_MOVE, &m, sizeof m);
}

bool Factory::arrived(const HeadState &s, int axis, double deg) const
{
    return std::fabs(wrap180(s.ax[axis].cmd_deg - deg)) < 0.005 && std::fabs(s.ax[axis].rate_dps) < 1e-4;
}

void Factory::raw_loop(int axis, bool raw)
{
    head_.motion_cfg(ST_CFG_SLIP_LIMIT, axis, ang(raw ? 2.0 : 0.05));
    head_.motion_cfg(ST_CFG_CORR_DEADBAND, axis, ang(raw ? 1.0 : 2.0 / 3600.0));
}

// ------------------------------------------------------------------------------------------------- steps
void Factory::begin_step(double now)
{
    t_step_ = t_phase_ = now;
    phase_ = 0; axis_ = 0;
    answered_ = false; answer_ok_ = false; answer_note_.clear();
    for (auto &b : buf_) b.clear();
    HeadState s = head_.state();
    faults0_ = s.motion_faults;
    Step st = plan_[idx_];
    if (st == Step::Shutter) {
        Intervalometer &iv = head_.intervalometer();
        iv.count = 3; iv.exposure_s = 0.5; iv.interval_s = 1.0; iv.focus_s = 0.3; iv.delay_s = 0;
        iv.start(now);
    } else if (st == Step::Display || st == Step::Led) {
        // the ESP32 build shows the pattern from its UI task when it sees this step in factory.status; nothing here
    }
}

void Factory::end_step(double now, const std::string &fail_reason)
{
    Step s = plan_[idx_];
    if (!fail_reason.empty()) {
        Result r; r.step = step_name(s); r.item = "step"; r.verdict = "fail"; r.note = fail_reason; r.lo = r.hi = NAN;
        results_.push_back(r);
    }
    step_times_.push_back({step_name(s), r2(now - t_step_)});
    idx_++;
    if (idx_ >= plan_.size()) {
        bool ok = true;
        for (auto &r : results_) if (r.verdict == "fail") { ok = false; break; }
        st_ = ok ? State::Passed : State::Failed;
        head_.apply_settings(saved_);
        if (!ok) for (auto &r : results_) if (r.verdict == "fail") { reason_ = r.step + "." + r.item + (r.note.empty() ? "" : ": " + r.note); break; }
        head_.add_fault("factory test " + std::string(ok ? "PASSED" : "FAILED") + ", serial " + serial_);
        return;
    }
    begin_step(now);
}

void Factory::tick()
{
    std::lock_guard<std::recursive_mutex> l(mu_);
    if (st_ != State::Running) return;
    double now = head_.now_s();
    HeadState s = head_.state();
    double tmax = plan_[idx_] == Step::Pec ? 2700 : 1800;
    if (now - t_step_ > tmax) { end_step(now, plan_[idx_] == Step::Pec ? "run-in took longer than 45 min" : "step took longer than 30 min"); return; }
    step_tick(now, s);
}

void Factory::step_tick(double now, const HeadState &s)
{
    Step st = plan_[idx_];
    double dt = now - t_phase_;
    auto next_phase = [&](int p) { phase_ = p; t_phase_ = now; };

    switch (st) {
    case Step::Power: {
        if (phase_ == 0) {                           // motor rail on at 10 V (drivers enabled, holding)
            st_power_t p = {1, 0, s.power.motion_budget_mw};
            head_.send_motion(ST_MSG_POWER, &p, sizeof p);
            next_phase(1);
            return;
        }
        if (dt < 1.0) return;                        // one fresh power report
        check("pack_v", s.pack_v);
        bool gauge = s.pack_cycles >= 0 && s.pack_soh_pct >= 0 && s.cell_v[0] > 0 && s.cell_v[1] > 0;
        check("gauge", gauge ? 1 : 0);
        if (gauge) check("cell_dv", std::fabs(s.cell_v[0] - s.cell_v[1]));
        check("link", s.link_ok ? 1 : 0);
        check("motion_faults", s.motion_faults);
        check("vmot_10", s.rail == 1 ? s.vmot : 0, s.rail == 1 ? "" : "rail not on");
        check("pack_temp", s.pack_temp_c);
        end_step(now);
        return;
    }
    case Step::Charge:
        if (s.ext_power) { check("detect_s", dt); end_step(now); }
        else if (dt > 60) { check("detect_s", dt, "charger not seen"); end_step(now); }
        return;
    case Step::Buttons: case Step::Display: case Step::Led: case Step::PortB: case Step::Shutter: case Step::Radio:
    case Step::Load: case Step::Shift: case Step::Unload: {
        if (answered_) {
            Result r; r.step = step_name(st); r.item = "operator"; r.value = answer_ok_ ? 1 : 0; r.lo = r.hi = 1;
            r.verdict = answer_ok_ ? "pass" : "fail"; r.note = answer_note_;
            results_.push_back(r);
            if (st == Step::Shutter) head_.intervalometer().stop();
            if (st == Step::Load || st == Step::Unload) {
                // the dummy is P3 class (D40): its envelope while it is on, the empty-head envelope again once it is off
                Settings fs = head_.settings();
                fs.payload = st == Step::Load ? 3 : 1;
                head_.apply_settings(fs);
            }
            end_step(now);
        } else if (dt > 300) {
            if (st == Step::Shutter) head_.intervalometer().stop();
            end_step(now, "no operator answer in 5 min");
        }
        return;
    }
    case Step::Encoders:
        if (dt < 1.0) return;                        // settle
        for (int i = 0; i < ST_AXES; i++) buf_[i].push_back(wrap180(s.ax[i].enc_deg - s.ax[i].cmd_deg) * 3600.0);
        if (buf_[0].size() >= 50) {                  // 5 s at 10 Hz
            bool flags = true;
            for (int i = 0; i < ST_AXES; i++) if (s.ax[i].flags & ST_AXF_ENC_BAD) flags = false;
            check("flags", flags ? 1 : 0);
            for (int i = 0; i < ST_AXES; i++) check(std::string(AX[i]) + ".noise_rms", rms_about_mean(buf_[i]));
            end_step(now);
        }
        return;
    case Step::Calibration: {
        // the Phase 6 encoder calibration on each axis in turn, at 2 deg/s, then applied and saved
        if (phase_ == 0 && axis_ == 2 && std::fabs(s.ax[1].cmd_deg) > 0.01) {   // roll after altitude: altitude back to 0 first
            move_to(1, 0.0, head_.settings().slew_dps);
            next_phase(5);
            return;
        }
        if (phase_ == 5) { if (arrived(s, 1, 0.0)) next_phase(0); return; }
        if (phase_ == 0) {
            std::string e = svc_.cal_encoder_start(axis_, 2.0);
            if (!e.empty()) { end_step(now, std::string(AX[axis_]) + ": " + e); return; }
            next_phase(1);
            return;
        }
        cJSON *c = cJSON_CreateObject();
        svc_.cal_json(c);
        cJSON *stj = cJSON_GetObjectItemCaseSensitive(c, "state");
        std::string cs = cJSON_IsString(stj) ? stj->valuestring : "";
        if (cs == "done") {
            cJSON *res = cJSON_GetObjectItemCaseSensitive(c, "result");
            auto get = [&](const char *k) { cJSON *v = res ? cJSON_GetObjectItemCaseSensitive(res, k) : nullptr; return cJSON_IsNumber(v) ? v->valuedouble : NAN; };
            check(std::string(AX[axis_]) + ".after_rms", get("after_rms_as"));
            check(std::string(AX[axis_]) + ".raw_pp", get("raw_pp_as"));
            svc_.cal_encoder_apply();
            if (++axis_ >= ST_AXES) { cJSON_Delete(c); end_step(now); return; }
            next_phase(0);
        } else if (cs == "failed" || cs == "idle") {
            cJSON *rs = cJSON_GetObjectItemCaseSensitive(c, "reason");
            std::string why = cJSON_IsString(rs) ? rs->valuestring : cs;
            cJSON_Delete(c);
            end_step(now, std::string(AX[axis_]) + " calibration " + why);
            return;
        }
        cJSON_Delete(c);
        return;
    }
    case Step::Range: {
        // home pose first (roll 0, then altitude 30), then each axis: low end, high end, back, at slew speed
        double sp = head_.settings().slew_dps;
        if (phase_ == 0) { move_to(2, 0.0, sp); next_phase(1); return; }
        if (phase_ == 1) { if (arrived(s, 2, 0.0)) { move_to(1, 30.0, sp); next_phase(2); } return; }
        if (phase_ == 2) { if (arrived(s, 1, 30.0)) next_phase(10); return; }
        int ax = axis_;
        double here = s.ax[ax].cmd_deg;
        if (phase_ == 10) {                          // pick the ends
            c_ = here;
            if (ax == 0) { a_ = here - 180.0; b_ = here + 180.0; }
            else if (ax == 1) {
                a_ = ALT_MIN + LIMIT_MARGIN_DEG; b_ = 90.0;
                std::string why;
                while (b_ > a_ + 10 && !head_.limit_ok(s.ax[0].cmd_deg, b_, s.ax[2].cmd_deg, &why)) b_ -= 1.0;
            } else head_.roll_limits_at(s.ax[1].cmd_deg, a_, b_);
            peak_[ax] = 0; sgmin_[ax] = 1e9; d_ = now; vmin_ = 1e9;
            move_to(ax, a_, sp);
            next_phase(11);
            return;
        }
        if (std::fabs(s.ax[ax].rate_dps) > 0.5) {
            peak_[ax] = std::fmax(peak_[ax], std::fabs(wrap180(s.ax[ax].enc_deg - s.ax[ax].cmd_deg)) * 3600.0);
            sgmin_[ax] = std::fmin(sgmin_[ax], (double)s.ax[ax].sg);
            if (s.rail == 2) vmin_ = std::fmin(vmin_, s.vmot);
        }
        double tgt = phase_ == 11 ? a_ : phase_ == 12 ? b_ : c_;
        if (arrived(s, ax, tgt)) {
            if (phase_ < 13) { move_to(ax, phase_ == 11 ? b_ : c_, sp); next_phase(phase_ + 1); return; }
            std::string a = AX[ax];
            check(a + ".travel", 1, "deg " + std::to_string((int)std::lround(b_ - a_)));
            check(a + ".follow_max", peak_[ax]);
            check(a + ".vmot_16", vmin_ > 1e8 ? 0 : vmin_, vmin_ > 1e8 ? "16 V rail never seen" : "");
            check(a + ".faults", (s.motion_faults & ~faults0_) ? 1 : 0, (s.motion_faults & ~faults0_) ? "fault bits 0x" + hexs(s.motion_faults & ~faults0_) : "");
            check(a + ".load_min", sgmin_[ax] > 1e8 ? 0 : sgmin_[ax]);
            check(a + ".slew_s", now - d_);
            if (++axis_ >= ST_AXES) { end_step(now); return; }
            next_phase(10);
        } else if (dt > 300) end_step(now, std::string(AX[ax]) + " did not reach its travel end");
        return;
    }
    case Step::LostMotion: {
        // raw lost motion at the home pose: approach the same angle from below and from above with the encoder
        // correction off, 3 s settle, 2 s mean of encoder minus command each time; the difference is the lost motion
        int ax = axis_;
        auto sample = [&]() { buf_[ax].push_back(wrap180(s.ax[ax].enc_deg - s.ax[ax].cmd_deg) * 3600.0); };
        switch (phase_) {
        case 0: c_ = s.ax[ax].cmd_deg; raw_loop(ax, true); move_to(ax, c_ - 1.0, 1.0); next_phase(1); return;
        case 1: if (arrived(s, ax, c_ - 1.0)) { move_to(ax, c_, 0.5); next_phase(2); } return;
        case 2: if (arrived(s, ax, c_)) { buf_[ax].clear(); next_phase(3); } return;
        case 3: if (dt >= 3.0) sample(); if (buf_[ax].size() >= 20) { a_ = mean(buf_[ax]); move_to(ax, c_ + 1.0, 1.0); next_phase(4); } return;
        case 4: if (arrived(s, ax, c_ + 1.0)) { move_to(ax, c_, 0.5); next_phase(5); } return;
        case 5: if (arrived(s, ax, c_)) { buf_[ax].clear(); next_phase(6); } return;
        case 6:
            if (dt >= 3.0) sample();
            if (buf_[ax].size() >= 20) {
                b_ = mean(buf_[ax]);
                raw_loop(ax, false);
                check(AX[ax], std::fabs(a_ - b_));
                if (++axis_ >= ST_AXES) { end_step(now); return; }
                next_phase(0);
            }
            return;
        }
        return;
    }
    case Step::BalanceCentre: case Step::Balance: {
        // D111: the customer's balance check (cal.balance, spec 2.5) at altitude 15, roll 0; first with the dummy's mass
        // centred, then (after the Shift prompt) at +30 mm. The difference must read front-heavy.
        double sp = head_.settings().slew_dps;
        switch (phase_) {
        case 0: move_to(2, 0.0, sp); next_phase(1); return;
        case 1: if (arrived(s, 2, 0.0)) { move_to(1, BAL_ALT_DEG, sp); next_phase(2); } else if (dt > 120) end_step(now, "roll did not reach the balance pose"); return;
        case 2:
            if (!arrived(s, 1, BAL_ALT_DEG)) { if (dt > 120) end_step(now, "altitude did not reach the balance pose"); return; }
            if (dt < 1.0) return;                    // settle
            { std::string e = svc_.cal_balance(BAL_SWING_DEG); if (!e.empty()) { end_step(now, "cal.balance refused: " + e); return; } }
            next_phase(3);
            return;
        case 3: {
            cJSON *c = cJSON_CreateObject();
            svc_.cal_json(c);
            cJSON *stj = cJSON_GetObjectItemCaseSensitive(c, "state");
            std::string cs = cJSON_IsString(stj) ? stj->valuestring : "";
            if (cs == "done") {
                cJSON *res = cJSON_GetObjectItemCaseSensitive(c, "result");
                cJSON *v = res ? cJSON_GetObjectItemCaseSensitive(res, "imbalance") : nullptr;
                double imb = cJSON_IsNumber(v) ? v->valuedouble : NAN;
                cJSON *vd = res ? cJSON_GetObjectItemCaseSensitive(res, "verdict") : nullptr;
                std::string verdict = cJSON_IsString(vd) ? vd->valuestring : "";
                check("imbalance", imb, verdict);
                if (st == Step::BalanceCentre) bal_centre_ = imb;
                else if (std::isnan(bal_centre_)) check("shift", NAN, "no centred reading (balance_centre skipped)");
                else check("shift", imb - bal_centre_);
                cJSON_Delete(c);
                end_step(now);
                return;
            }
            if (cs == "failed" || cs == "idle") {
                cJSON *rs = cJSON_GetObjectItemCaseSensitive(c, "reason");
                std::string why = cJSON_IsString(rs) ? rs->valuestring : cs;
                cJSON_Delete(c);
                end_step(now, "cal.balance " + why);
                return;
            }
            cJSON_Delete(c);
            if (dt > 120) { svc_.cal_abort(); end_step(now, "cal.balance took longer than 2 min"); }
            return;
        }
        }
        return;
    }
    case Step::Tracking: case Step::LoadedTracking: {
        // sidereal tracking for 60 s (loaded: 600 s) at azimuth 180, altitude 45 (any clear pose works: the head tracks the sky there)
        const size_t want = st == Step::Tracking ? 600 : (size_t)(LOADED_TRACK_S * 10);
        switch (phase_) {
        case 0: {
            std::string e = head_.goto_altaz(180.0, 45.0);
            if (!e.empty()) { end_step(now, "goto refused: " + e); return; }
            next_phase(1);
            return;
        }
        case 1: if (!s.slewing && s.activity != Activity::Slewing && dt > 1.0) { next_phase(2); } else if (dt > 120) end_step(now, "slew did not finish"); return;
        case 2: if (dt > 2.0) { head_.set_tracking(true); next_phase(3); } return;
        case 3:
            if (dt < 5.0) return;
            for (int i = 0; i < 2; i++) buf_[i].push_back(wrap180(s.ax[i].enc_deg - s.ax[i].cmd_deg) * 3600.0);
            if (buf_[0].size() >= want) {
                head_.set_tracking(false);
                check("rms_az", rms_about_mean(buf_[0]));
                check("rms_alt", rms_about_mean(buf_[1]));
                if (st == Step::LoadedTracking) {
                    uint32_t nf = s.motion_faults & ~faults0_;
                    check("faults", nf ? 1 : 0, nf ? "fault bits 0x" + hexs(nf) : "");
                }
                end_step(now);
            }
            return;
        }
        return;
    }
    case Step::Park:
        if (phase_ == 0) {
            std::string e = head_.park();
            if (!e.empty()) { end_step(now, "park refused: " + e); return; }
            next_phase(1);
        } else if (s.at_park) { check("time_s", dt); end_step(now); }
        else if (dt > 120) { check("time_s", dt, "not parked"); end_step(now); }
        return;
    case Step::Pec: {
        // the PEC run-in (D110): out of park to a clear pose, then all three axes at 15.04"/s for two wave-generator turns
        // with PEC and the encoder correction off; the encoder (mapped in step 10) sees the raw periodic error, binned by the
        // phase of each axis over 3.6 deg. Then the three tables are fitted, played, saved, and the head parks again.
        double sp = head_.settings().slew_dps;
        const double travel = PEC_PERIODS * PEC_PERIOD_DEG + PEC_LEAD_S * PEC_RATE_ASPS / 3600.0;
        switch (phase_) {
        case 0: {
            head_.unpark();
            // roll start: middle of the roll travel that is clear at altitude 0, 30 and 30 + travel, minus half the travel
            double lo = -1e9, hi = 1e9;
            for (double alt : {0.0, 30.0, 30.0 + travel}) { double l, h; head_.roll_limits_at(alt, l, h); lo = std::fmax(lo, l); hi = std::fmin(hi, h); }
            if (hi - lo < travel + 2) { end_step(now, "no clear roll travel for the run-in"); return; }
            a_ = std::round((lo + hi) / 2 - travel / 2);
            next_phase(1);
            return;
        }
        case 1: if (!s.at_park) { move_to(2, a_, sp); next_phase(2); } else if (dt > 10) end_step(now, "could not leave park"); return;
        case 2: if (arrived(s, 2, a_)) { move_to(1, 30.0, sp); next_phase(3); } else if (dt > 120) end_step(now, "roll did not reach the run-in pose"); return;
        case 3:
            if (!arrived(s, 1, 30.0)) { if (dt > 120) end_step(now, "altitude did not reach the run-in pose"); return; }
            faults0_ = s.motion_faults;
            for (int i = 0; i < ST_AXES; i++) { pec_p0_[i] = s.ax[i].cmd_deg; pec_sum_[i].assign(PEC_BINS, 0); pec_n_[i].assign(PEC_BINS, 0); }
            pec_t0_ = now;
            { st_power_t p = {2, 0, s.power.motion_budget_mw}; head_.send_motion(ST_MSG_POWER, &p, sizeof p); }
            pec_setpoint(now);
            next_phase(4);
            return;
        case 4:                                      // lead-in: the loop settles at the rate
            pec_setpoint(now);
            if (dt >= PEC_LEAD_S) next_phase(5);
            return;
        case 5: {                                    // record two wave-generator turns on all three axes
            pec_setpoint(now);
            for (int i = 0; i < ST_AXES; i++) {
                double ph = s.ax[i].cmd_deg / PEC_PERIOD_DEG;
                ph -= std::floor(ph);
                int b = std::min(PEC_BINS - 1, (int)(ph * PEC_BINS));
                pec_sum_[i][b] += wrap180(s.ax[i].enc_deg - s.ax[i].cmd_deg) * 3600.0;
                pec_n_[i][b] += 1;
            }
            if (dt * PEC_RATE_ASPS / 3600.0 < PEC_PERIODS * PEC_PERIOD_DEG) return;
            st_stop_t stp = {7, 0};
            head_.send_motion(ST_MSG_STOP, &stp, sizeof stp);
            uint32_t nf = s.motion_faults & ~faults0_;
            check("faults", nf ? 1 : 0, nf ? "fault bits 0x" + hexs(nf) : "");
            bool saved = true;
            std::string why;
            for (int i = 0; i < ST_AXES; i++) {
                double pp = 0, rms = 0, res = 0;
                std::string e = svc_.pec_install(i, pec_sum_[i], pec_n_[i], pp, rms, res);
                if (!e.empty()) { saved = false; why = std::string(AX[i]) + ": " + e; }
                check(std::string(AX[i]) + ".pp", pp);
                check(std::string(AX[i]) + ".noise_rms", res);
            }
            check("saved", saved ? 1 : 0, why);
            next_phase(6);
            return;
        }
        case 6:
            if (dt < 1.0) return;                    // let the stop finish
            { std::string e = head_.park(); if (!e.empty()) { end_step(now, "park refused: " + e); return; } }
            next_phase(7);
            return;
        case 7:
            if (s.at_park) end_step(now);
            else if (dt > 120) end_step(now, "did not park after the run-in");
            return;
        }
        return;
    }
    default:
        end_step(now, "unknown step");
    }
}

void Factory::pec_setpoint(double now)
{
    double t = now + 0.2, k = PEC_RATE_ASPS / 3600.0;         // stamped 200 ms ahead, as the Head does
    st_setpoint_t sp;
    memset(&sp, 0, sizeof sp);
    sp.t_us = (uint64_t)(t * 1e6);
    sp.valid_ms = 500;
    sp.axis_mask = 7;
    sp.flags = 0;                                              // raw: no PEC, no encoder correction
    for (int i = 0; i < ST_AXES; i++) {
        sp.ax[i].pos = ang(pec_p0_[i] + k * (t - pec_t0_));
        sp.ax[i].rate = (int64_t)(k / 360.0 * (double)ST_RATE_ONE_REV_S);
        sp.ax[i].accel = 0;
    }
    head_.send_motion(ST_MSG_SETPOINT, &sp, sizeof sp);
}

double Factory::step_progress(double now) const
{
    if (st_ != State::Running) return st_ == State::Passed || st_ == State::Failed ? 1.0 : 0.0;
    Step s = plan_[idx_];
    if (s == Step::Pec && phase_ >= 4) {
        double lead = PEC_LEAD_S, rec = PEC_PERIODS * PEC_PERIOD_DEG / (PEC_RATE_ASPS / 3600.0);
        double el = now - pec_t0_;
        return std::fmin(0.99, (60.0 + std::fmin(el, lead + rec)) / (60.0 + lead + rec + 30.0));
    }
    if (is_prompt(s)) return 0;                                // waits on the operator
    return std::fmin(0.99, (now - t_step_) / step_nominal_s(s));
}

// ------------------------------------------------------------------------------------------------- reports
void Factory::status_json(cJSON *o)
{
    std::lock_guard<std::recursive_mutex> l(mu_);
    static const char *n[] = {"idle", "running", "passed", "failed", "aborted"};
    cJSON_AddStringToObject(o, "state", n[(int)st_]);
    cJSON_AddStringToObject(o, "serial", serial_.c_str());
    double now = head_.now_s();
    if (st_ == State::Running) {
        Step s = plan_[idx_];
        cJSON_AddStringToObject(o, "step", step_name(s));
        cJSON_AddNumberToObject(o, "step_no", (double)idx_ + 1);
        cJSON_AddNumberToObject(o, "steps", (double)plan_.size());
        if (prompt_text(s)) cJSON_AddStringToObject(o, "prompt", prompt_text(s));
        else cJSON_AddNullToObject(o, "prompt");
        cJSON_AddBoolToObject(o, "needs_answer", is_prompt(s));
        cJSON_AddNumberToObject(o, "elapsed_s", r2(now - t_start_));
        cJSON_AddNumberToObject(o, "step_elapsed_s", r2(now - t_step_));
        cJSON_AddNumberToObject(o, "step_progress", r2(step_progress(now)));
        double rest = 0;                                       // nominal head time still to run (operator answers not counted)
        for (size_t k = idx_; k < plan_.size(); k++) rest += step_nominal_s(plan_[k]);
        rest -= std::fmin(now - t_step_, step_nominal_s(s));
        cJSON_AddNumberToObject(o, "remaining_s", r2(std::fmax(0, rest)));
    } else {
        cJSON_AddNullToObject(o, "step");
        cJSON_AddNullToObject(o, "prompt");
        cJSON_AddBoolToObject(o, "needs_answer", false);
        double end = 0;
        for (auto &t : step_times_) end += t.second;
        cJSON_AddNumberToObject(o, "elapsed_s", r2(end));
    }
    if (!reason_.empty()) cJSON_AddStringToObject(o, "reason", reason_.c_str());
    cJSON *tm = cJSON_AddObjectToObject(o, "step_s");
    for (auto &t : step_times_) cJSON_AddNumberToObject(tm, t.first.c_str(), t.second);
    cJSON *arr = cJSON_AddArrayToObject(o, "results");
    for (auto &r : results_) {
        cJSON *x = cJSON_CreateObject();
        cJSON_AddStringToObject(x, "step", r.step.c_str());
        cJSON_AddStringToObject(x, "item", r.item.c_str());
        cJSON_AddNumberToObject(x, "value", r.value);
        if (std::isnan(r.lo)) cJSON_AddNullToObject(x, "lo"); else cJSON_AddNumberToObject(x, "lo", r.lo);
        if (std::isnan(r.hi)) cJSON_AddNullToObject(x, "hi"); else cJSON_AddNumberToObject(x, "hi", r.hi);
        cJSON_AddStringToObject(x, "unit", r.unit.c_str());
        cJSON_AddStringToObject(x, "verdict", r.verdict.c_str());
        cJSON_AddBoolToObject(x, "pending_p1", r.pending);
        if (!r.note.empty()) cJSON_AddStringToObject(x, "note", r.note.c_str());
        cJSON_AddItemToArray(arr, x);
    }
}

void Factory::limits_json(cJSON *o)
{
    cJSON *arr = cJSON_AddArrayToObject(o, "limits");
    for (int i = 0; i < FACTORY_LIMITS_N; i++) {
        const FactoryLimit &L = FACTORY_LIMITS[i];
        cJSON *x = cJSON_CreateObject();
        cJSON_AddStringToObject(x, "key", L.key);
        if (std::isnan(L.lo)) cJSON_AddNullToObject(x, "lo"); else cJSON_AddNumberToObject(x, "lo", L.lo);
        if (std::isnan(L.hi)) cJSON_AddNullToObject(x, "hi"); else cJSON_AddNumberToObject(x, "hi", L.hi);
        cJSON_AddStringToObject(x, "unit", L.unit);
        cJSON_AddStringToObject(x, "source", L.source);
        cJSON_AddBoolToObject(x, "pending_p1", L.pending);
        cJSON_AddBoolToObject(x, "record_only", L.record_only);
        cJSON_AddItemToArray(arr, x);
    }
    cJSON *st = cJSON_AddArrayToObject(o, "steps");
    for (int i = 0; i <= (int)Step::Pec; i++) cJSON_AddItemToArray(st, cJSON_CreateString(step_name((Step)i)));   // the standard run
    cJSON *nm = cJSON_AddObjectToObject(o, "step_nominal_s");
    for (int i = 0; i < (int)Step::Count; i++) cJSON_AddNumberToObject(nm, step_name((Step)i), step_nominal_s((Step)i));
    cJSON *pr = cJSON_AddObjectToObject(o, "prompts");
    for (int i = 0; i < (int)Step::Count; i++) if (prompt_text((Step)i)) cJSON_AddStringToObject(pr, step_name((Step)i), prompt_text((Step)i));
    cJSON *ls = cJSON_AddArrayToObject(o, "loaded_steps");
    for (int i = (int)Step::Load; i <= (int)Step::Unload; i++) cJSON_AddItemToArray(ls, cJSON_CreateString(step_name((Step)i)));
}

}  // namespace st

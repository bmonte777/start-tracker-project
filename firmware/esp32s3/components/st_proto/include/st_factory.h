// Canopus — factory-test mode (Phase 8 deliverable 8): the end-of-line test run by the head itself, step by step,
// behind WebSocket API ops factory.start / factory.status / factory.confirm / factory.abort / factory.limits.
// Portable C++17 on top of Head and Services, so the ESP32 firmware and the simulator run the same code.
// The station app (a laptop at the test station) sends factory.start with the serial number, answers the operator
// prompts with factory.confirm, and saves the report from factory.status. Plan and limits:
// docs/08-production.md section "Assembly line and end-of-line test"; limits marked pending are set from P0/P1.
// Ticked at 10 Hz from WsApi (after Services). Lock order: Factory, then Services, then Head.
#pragma once
#include <cstdint>
#include <mutex>
#include <string>
#include <vector>
#include "cJSON.h"
#include "st_head.h"
#include "st_services.h"

namespace st {

struct FactoryLimit {
    const char *key;            // step.item
    double lo, hi;              // pass band (inclusive); NAN = no bound
    const char *unit;
    const char *source;         // where the number comes from
    bool pending;               // true until P0/P1 measurements set it ("pending P1")
    bool record_only;           // logged in the report, never fails the head
};
extern const FactoryLimit FACTORY_LIMITS[];
extern const int FACTORY_LIMITS_N;

class Factory {
public:
    Factory(Head &h, Services &s);
    void tick();                                  // 10 Hz
    std::string start(cJSON *args);               // {"serial":"CAN-...", "skip":["tracking",...], "loaded":false} (skip: for repairs/re-tests,
                                                  // "pec" to leave the run-in out; loaded: add the loaded sample check, D111)
    std::string confirm(const std::string &step, bool ok, const std::string &note);
    std::string abort();
    void status_json(cJSON *o);                   // state, current step, prompt, progress and the report so far
    void limits_json(cJSON *o);
    bool active();

    enum class Step { Power, Charge, Buttons, Display, Led, PortB, Shutter, Radio, Encoders, Calibration, Range, LostMotion,
                      Tracking, Park, Pec,            // Pec: the 29 min PEC run-in on all three axes (D110)
                      // loaded sample check (D111), only with "loaded":true; runs after Tracking, before Park:
                      Load, BalanceCentre, Shift, Balance, LoadedTracking, Unload, Count };
    static constexpr double PEC_RATE_ASPS = 15.0410671;   // run-in rate on every axis, arcsec/s (sidereal, as in tracking)
    static constexpr int PEC_PERIODS = 2;                 // wave-generator turns recorded (3.6 deg each: 2 x 862 s)
    static constexpr double PEC_LEAD_S = 20.0;            // run at the rate this long before recording (loop settles)
    static constexpr double BAL_ALT_DEG = 15.0;          // balance pose: altitude 15 deg, roll 0 (gravity arm cos 15 = 0.97)
    static constexpr double BAL_SWING_DEG = 5.0;         // cal.balance swing, as the customer's check (spec 2.5)
    static constexpr double LOADED_TRACK_S = 600.0;      // 10 min of sidereal tracking with the dummy at +30 mm (D111)
    static double step_nominal_s(Step s);                 // head time of each step in the simulator, for progress bars
    static const char *step_name(Step s);
    static bool is_prompt(Step s);                        // the step waits for the operator's Pass/Fail (factory.confirm)

private:
    struct Result {
        std::string step, item, unit, verdict, note;   // verdict: pass, fail, record
        double value = 0, lo = 0, hi = 0;
        bool pending = false;
    };
    enum class State { Idle, Running, Passed, Failed, Aborted };

    void begin_step(double now);
    void end_step(double now, const std::string &fail_reason = "");
    void step_tick(double now, const HeadState &s);
    void check(const std::string &item, double value, const std::string &note = "");   // against FACTORY_LIMITS
    void move_to(int axis, double deg, double dps);
    bool arrived(const HeadState &s, int axis, double deg) const;
    void raw_loop(int axis, bool raw);           // encoder correction off (lost-motion measurement) / back on
    const FactoryLimit *limit(const std::string &key) const;

    std::recursive_mutex mu_;
    Head &head_;
    Services &svc_;
    State st_ = State::Idle;
    std::string serial_, reason_;
    std::vector<Step> plan_;
    bool loaded_ = false;                        // this run includes the loaded sample check (D111)
    double bal_centre_ = 0;                      // cal.balance imbalance with the dummy's mass centred (D111)
    size_t idx_ = 0;
    int phase_ = 0, axis_ = 0;
    double t_start_ = 0, t_step_ = 0, t_phase_ = 0;
    std::vector<Result> results_;
    std::vector<std::pair<std::string, double>> step_times_;   // step -> seconds
    std::vector<double> buf_[ST_AXES];           // samples for the current measurement
    double a_ = 0, b_ = 0, c_ = 0, d_ = 0;        // scratch values of the current step
    double peak_[ST_AXES] = {0, 0, 0}, sgmin_[ST_AXES] = {0, 0, 0}, vmin_ = 0;
    uint32_t faults0_ = 0;
    bool answered_ = false, answer_ok_ = false;
    std::string answer_note_;
    Settings saved_;                             // the customer settings, put back when the test ends
    // PEC run-in (D110)
    std::vector<double> pec_sum_[ST_AXES], pec_n_[ST_AXES];
    double pec_p0_[ST_AXES] = {0, 0, 0}, pec_t0_ = 0;
    void pec_setpoint(double now);               // constant rate on all three axes, PEC and encoder correction off
    double step_progress(double now) const;      // 0..1 for the step running now (from its nominal time, PEC from travel)
};

}  // namespace st

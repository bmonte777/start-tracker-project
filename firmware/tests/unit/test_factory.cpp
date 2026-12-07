// Factory-test mode (Phase 8 deliverable 8): the end-of-line test on the simulated head, through the WebSocket API.
#include <cstring>
#include <map>
#include "sim_head.h"
#include "st_proto.h"
#include "tst.h"
using namespace st;

static Settings site()
{
    Settings s;
    s.site.lat = 38.7223; s.site.lon = -9.1393; s.site.elev_m = 50;
    s.mode = MountMode::AltAz;
    s.payload = 3;
    return s;
}
static const double T0 = 1795478400.0;

struct Station {                                 // the station app: sends ops, answers prompts, keeps the report
    sim::SimHead h{T0, site()};
    WsApi ws{h.head()};
    int id = 1;
    std::map<std::string, std::vector<int16_t>> flash;   // the head's LittleFS, for PEC tables and maps (D78)
    double dummy_nm = 1.118;                     // payload dummy ST-905 at +30 mm: 3.80 kg x 9.81 x 0.030 m (D111)
    Station()
    {
        ws.services().store = [this](const std::string &k, const std::vector<int16_t> &v) { flash[k] = v; return true; };
        ws.services().load = [this](const std::string &k, std::vector<int16_t> &v) { auto it = flash.find(k); if (it == flash.end()) return false; v = it->second; return true; };
    }
    std::string op(const std::string &name, const std::string &args = "{}")
    {
        return ws.handle("{\"v\":1,\"id\":" + std::to_string(id++) + ",\"op\":\"" + name + "\",\"args\":" + args + "}");
    }
    cJSON *status()
    {
        cJSON *r = cJSON_Parse(op("factory.status").c_str());
        cJSON *res = cJSON_DetachItemFromObject(r, "result");
        cJSON_Delete(r);
        return res;
    }
    static std::string str(cJSON *o, const char *k) { cJSON *v = cJSON_GetObjectItemCaseSensitive(o, k); return cJSON_IsString(v) ? v->valuestring : ""; }
    // run until the test ends; answer every prompt with `answer` (plug the charger when asked); returns the final status
    cJSON *run(bool answer = true, double max_s = 4800, const char *refuse_step = nullptr)
    {
        for (double t = 0; t < max_s; t += 1.0) {
            h.advance(1.0);
            cJSON *s = status();
            std::string state = str(s, "state"), step = str(s, "step");
            if (state != "running") return s;
            if (step == "charge") h.charger = true;
            // D111: the operator slides the dummy's mass to +30 mm at the Shift prompt and takes the dummy off at Unload
            h.alt_unbalance_nm = (step == "shift" || step == "balance" || step == "loaded_tracking") ? dummy_nm : 0.0;
            if (cJSON_IsTrue(cJSON_GetObjectItemCaseSensitive(s, "needs_answer")) && answer) {
                bool ok = !(refuse_step && step == refuse_step);
                op("factory.confirm", "{\"step\":\"" + step + "\",\"ok\":" + (ok ? "true" : "false") + ",\"note\":\"station test\"}");
            }
            cJSON_Delete(s);
        }
        return status();
    }
};

static int count_verdict(cJSON *st, const char *v)
{
    int n = 0; cJSON *r;
    cJSON_ArrayForEach(r, cJSON_GetObjectItemCaseSensitive(st, "results")) if (Station::str(r, "verdict") == v) n++;
    return n;
}
static double value_of(cJSON *st, const char *step, const char *item)
{
    cJSON *r;
    cJSON_ArrayForEach(r, cJSON_GetObjectItemCaseSensitive(st, "results"))
        if (Station::str(r, "step") == step && Station::str(r, "item") == item) return cJSON_GetObjectItemCaseSensitive(r, "value")->valuedouble;
    return NAN;
}

TEST(factory_full_pass_new_head)
{
    Station S;
    S.h.raw_encoders();                          // a new head: encoders not mapped yet
    S.h.advance(1.0);
    std::string r = S.op("factory.start", "{\"serial\":\"CAN-P2-0001\"}");
    CHECK(r.find("\"ok\":true") != std::string::npos);
    cJSON *st = S.run();
    std::string state = Station::str(st, "state");
    NOTE("final state %s %s", state.c_str(), Station::str(st, "reason").c_str());
    CHECK(state == "passed");
    CHECK(count_verdict(st, "fail") == 0);
    NOTE("results: %d pass, %d record", count_verdict(st, "pass"), count_verdict(st, "record"));
    cJSON *tm = cJSON_GetObjectItemCaseSensitive(st, "step_s"), *t;
    double total = 0;
    cJSON_ArrayForEach(t, tm) { NOTE("  step %-12s %7.1f s", t->string, t->valuedouble); total += t->valuedouble; }
    NOTE("  total %.1f s (%.1f min), operator prompts answered at once", total, total / 60);
    NOTE("encoder map residual az/alt/roll %.2f / %.2f / %.2f\"; raw p-p az %.0f\"", value_of(st, "calibration", "az.after_rms"),
         value_of(st, "calibration", "alt.after_rms"), value_of(st, "calibration", "roll.after_rms"), value_of(st, "calibration", "az.raw_pp"));
    NOTE("lost motion az/alt/roll %.1f / %.1f / %.1f\"; tracking RMS az %.2f\" alt %.2f\"; worst slew following az %.0f\"",
         value_of(st, "lost_motion", "az"), value_of(st, "lost_motion", "alt"), value_of(st, "lost_motion", "roll"),
         value_of(st, "tracking", "rms_az"), value_of(st, "tracking", "rms_alt"), value_of(st, "range", "az.follow_max"));
    CHECK(S.h.head().state().at_park);
    CHECK(S.h.head().state().ax[0].flags & ST_AXF_CALIBRATED);
    CHECK(S.h.head().settings().payload == 3 && !S.h.head().settings().pier_extension);   // customer settings back
    CHECK(S.flash.count("pec0") && S.flash.count("pec1") && S.flash.count("pec2"));       // D110: PEC trained at the factory
    NOTE("PEC run-in: raw periodic error p-p az/alt/roll %.1f / %.1f / %.1f\"; fit residual az %.2f\"",
         value_of(st, "pec", "az.pp"), value_of(st, "pec", "alt.pp"), value_of(st, "pec", "roll.pp"), value_of(st, "pec", "az.noise_rms"));
    cJSON_Delete(st);
    // the report stays readable after the run, and a second run can start
    CHECK(S.op("factory.status").find("\"state\":\"passed\"") != std::string::npos);
}

TEST(factory_fails_a_reducer_with_too_much_lost_motion)
{
    Station S;
    S.h.axis[1].lost_motion_as = 60.0;           // altitude reducer/belt fault: 60" wind-up instead of 12"
    S.h.advance(1.0);
    CHECK(S.op("factory.start", "{\"serial\":\"CAN-P2-0002\",\"skip\":[\"calibration\",\"tracking\",\"pec\"]}").find("\"ok\":true") != std::string::npos);
    cJSON *st = S.run();
    NOTE("final state %s, reason: %s; lost motion alt %.1f\"", Station::str(st, "state").c_str(), Station::str(st, "reason").c_str(),
         value_of(st, "lost_motion", "alt"));
    CHECK(Station::str(st, "state") == "failed");
    CHECK(Station::str(st, "reason").find("lost_motion.alt") == 0);
    CHECK(value_of(st, "lost_motion", "alt") > 20.0);
    CHECK(value_of(st, "lost_motion", "az") <= 20.0);
    cJSON_Delete(st);
}

TEST(factory_operator_says_no_and_noisy_encoder)
{
    Station S;
    S.h.axis[2].enc_noise_as = 30.0;             // roll encoder: magnet loose or board too far
    S.h.advance(1.0);
    S.op("factory.start", "{\"serial\":\"CAN-P2-0003\",\"skip\":[\"calibration\",\"range\",\"lost_motion\",\"tracking\",\"pec\"]}");
    cJSON *st = S.run(true, 600, "led");
    NOTE("final state %s, reason: %s; roll noise %.1f\"", Station::str(st, "state").c_str(), Station::str(st, "reason").c_str(),
         value_of(st, "encoders", "roll.noise_rms"));
    CHECK(Station::str(st, "state") == "failed");
    CHECK(value_of(st, "led", "operator") == 0);
    CHECK(value_of(st, "encoders", "roll.noise_rms") > 8.0);
    CHECK(value_of(st, "encoders", "az.noise_rms") < 8.0);
    cJSON_Delete(st);
}

TEST(factory_refuses_and_aborts)
{
    Station S;
    S.h.advance(1.0);
    CHECK(S.op("factory.start", "{}").find("\"code\":\"invalid\"") != std::string::npos);                  // no serial
    CHECK(S.op("factory.start", "{\"serial\":\"X\",\"skip\":[\"nonsense\"]}").find("\"ok\":false") != std::string::npos);
    CHECK(S.op("factory.confirm", "{\"step\":\"led\",\"ok\":true}").find("\"ok\":false") != std::string::npos);  // nothing running
    S.h.head().set_tracking(true);
    S.h.advance(2.0);
    CHECK(S.op("factory.start", "{\"serial\":\"CAN-P2-0004\"}").find("\"code\":\"state\"") != std::string::npos);
    S.h.head().set_tracking(false);
    S.h.advance(2.0);
    CHECK(S.op("factory.start", "{\"serial\":\"CAN-P2-0004\",\"skip\":[\"charge\",\"buttons\",\"display\",\"led\",\"port_b\",\"shutter\",\"radio\"]}").find("\"ok\":true") != std::string::npos);
    CHECK(S.op("factory.confirm", "{\"step\":\"led\",\"ok\":true}").find("\"ok\":false") != std::string::npos);  // wrong step
    for (int i = 0; i < 30; i++) S.h.advance(1.0);                    // into the calibration sweep
    cJSON *st = S.status();
    NOTE("after 30 s: step %s", Station::str(st, "step").c_str());
    CHECK(Station::str(st, "step") == "calibration");
    cJSON_Delete(st);
    CHECK(S.op("factory.abort").find("\"ok\":true") != std::string::npos);
    S.h.advance(5.0);
    st = S.status();
    CHECK(Station::str(st, "state") == "aborted");
    cJSON_Delete(st);
    CHECK(std::fabs(S.h.head().state().ax[0].rate_dps) < 1e-3);
    std::string lim = S.op("factory.limits");
    CHECK(lim.find("lost_motion.roll") != std::string::npos && lim.find("\"pending_p1\":true") != std::string::npos);
    CHECK(S.op("hello").find("factory.start") != std::string::npos);
}

// --------------------------------------------------------------------------------------------- PEC run-in (D110)
static const char *ONLY_PEC = "[\"power\",\"charge\",\"buttons\",\"display\",\"led\",\"port_b\",\"shutter\",\"radio\",\"encoders\","
                              "\"calibration\",\"range\",\"lost_motion\",\"tracking\"]";

// 10 min of sidereal tracking at az 180 / alt 45 (about one period of the reducer error on azimuth): RMS of the 1 s means of encoder minus command on azimuth and altitude
// (1 s means: the encoder's own 5.4" sample noise averages out and what is left is the drive's error, which PEC is for)
static void track_rms(Station &S, double &az, double &alt, bool corr = true)
{
    for (int i = 0; i < 2; i++)                   // encoder correction on (2" deadband, as shipped) or off (1 deg)
        S.h.head().motion_cfg(ST_CFG_CORR_DEADBAND, i, (int64_t)std::llround((corr ? 2.0 / 3600.0 : 1.0) / 360.0 * 4294967296.0));
    S.h.head().goto_altaz(180.0, 45.0);
    S.h.advance(40.0);
    S.h.head().set_tracking(true);
    S.h.advance(10.0);
    std::vector<double> m[2];
    for (int k = 0; k < 600; k++) {
        double acc[2] = {0, 0};
        for (int j = 0; j < 10; j++) {
            S.h.advance(0.1);
            HeadState s = S.h.head().state();
            for (int i = 0; i < 2; i++) {
                double d = std::fmod(s.ax[i].enc_deg - s.ax[i].cmd_deg + 540.0, 360.0) - 180.0;
                acc[i] += d * 3600.0;
            }
        }
        for (int i = 0; i < 2; i++) m[i].push_back(acc[i] / 10);
    }
    S.h.head().set_tracking(false);
    S.h.advance(2.0);
    double r[2];
    for (int i = 0; i < 2; i++) {
        double mu = 0, v = 0;
        for (double x : m[i]) mu += x;
        mu /= m[i].size();
        for (double x : m[i]) v += (x - mu) * (x - mu);
        r[i] = std::sqrt(v / m[i].size());
    }
    az = r[0]; alt = r[1];
}

TEST(factory_pec_runin_trains_all_three_axes)
{
    Station S;
    S.h.advance(1.0);
    double az0, alt0;
    double az0r, alt0r;
    track_rms(S, az0r, alt0r, false);              // the same head before the run-in, no PEC tables: encoder correction off
    track_rms(S, az0, alt0);                       // and on
    CHECK(S.op("factory.start", std::string("{\"serial\":\"CAN-P2-0005\",\"skip\":") + ONLY_PEC + "}").find("\"ok\":true") != std::string::npos);
    S.h.advance(1.0);
    cJSON *mid = S.status();
    CHECK(Station::str(mid, "step") == "park");    // park, then the run-in
    cJSON_Delete(mid);
    for (int i = 0; i < 300; i++) S.h.advance(1.0);
    mid = S.status();
    double prog = cJSON_GetObjectItemCaseSensitive(mid, "step_progress")->valuedouble;
    double rest = cJSON_GetObjectItemCaseSensitive(mid, "remaining_s")->valuedouble;
    NOTE("after 5 min: step %s, step progress %.2f, about %.0f s left", Station::str(mid, "step").c_str(), prog, rest);
    CHECK(Station::str(mid, "step") == "pec" && prog > 0.05 && prog < 0.4 && rest > 1000);
    HeadState hs = S.h.head().state();
    CHECK(std::fabs(hs.ax[0].rate_dps - 15.0410671 / 3600) < 1e-4 && std::fabs(hs.ax[1].rate_dps - 15.0410671 / 3600) < 1e-4 &&
          std::fabs(hs.ax[2].rate_dps - 15.0410671 / 3600) < 1e-4);      // all three axes at once, at the constant rate
    cJSON_Delete(mid);
    cJSON *st = S.run();
    std::string state = Station::str(st, "state");
    NOTE("final state %s %s; run-in %.0f s", state.c_str(), Station::str(st, "reason").c_str(),
         cJSON_GetObjectItemCaseSensitive(cJSON_GetObjectItemCaseSensitive(st, "step_s"), "pec")->valuedouble);
    CHECK(state == "passed");
    for (const char *a : {"az", "alt", "roll"}) {
        double pp = value_of(st, "pec", (std::string(a) + ".pp").c_str()), nz = value_of(st, "pec", (std::string(a) + ".noise_rms").c_str());
        NOTE("  %-4s raw periodic error %.1f\" p-p (simulated reducer: 40\"), fit residual %.2f\"", a, pp, nz);
        CHECK(pp > 30 && pp < 50 && nz < 8);
    }
    CHECK(value_of(st, "pec", "saved") == 1 && value_of(st, "pec", "faults") == 0);
    CHECK(S.flash.size() >= 3);
    CHECK(S.h.head().state().at_park);
    cJSON_Delete(st);
    // the trained tables play in tracking: the drive error left after the encoder loop drops
    std::string pj = S.op("pec.status");
    CHECK(pj.find("\"state\":\"playing\"") != std::string::npos);
    S.h.head().unpark();
    double az1, alt1, az1r, alt1r;
    track_rms(S, az1r, alt1r, false);
    track_rms(S, az1, alt1);
    NOTE("tracking, RMS of 1 s means, before -> after the factory PEC:");
    NOTE("  encoder correction off: az %.2f\" -> %.2f\", alt %.2f\" -> %.2f\"", az0r, az1r, alt0r, alt1r);
    NOTE("  encoder correction on:  az %.2f\" -> %.2f\", alt %.2f\" -> %.2f\"", az0, az1, alt0, alt1);
    // the table cancels the reducer's periodic error (altitude barely moves at the meridian, so it only has to reach the
    // floor that the encoder's sample noise leaves in a 1 s mean: 5.4" / sqrt(10) = 1.7")
    CHECK(az1r < az0r * 0.3 && alt1r < 2.5);
    CHECK(az1 < az0 + 0.5 && alt1 < alt0 + 0.5);       // and does not fight the encoder loop (Phase 8 motion-core fix)
    // a restart loads the saved tables (D78)
    Station R;
    R.flash = S.flash;
    R.ws.services().restore_saved();
    CHECK(R.op("pec.status").find("\"state\":\"playing\"") != std::string::npos);
}

TEST(factory_pec_runin_fails_a_rough_reducer)
{
    Station S;
    S.h.axis[2].pe_amp_as = 45.0;                  // roll reducer: +/-45" periodic error instead of +/-20"
    S.h.advance(1.0);
    CHECK(S.op("factory.start", std::string("{\"serial\":\"CAN-P2-0006\",\"skip\":") + ONLY_PEC + "}").find("\"ok\":true") != std::string::npos);
    cJSON *st = S.run();
    NOTE("final state %s, reason: %s; p-p az %.1f\" roll %.1f\"", Station::str(st, "state").c_str(), Station::str(st, "reason").c_str(),
         value_of(st, "pec", "az.pp"), value_of(st, "pec", "roll.pp"));
    CHECK(Station::str(st, "state") == "failed");
    CHECK(Station::str(st, "reason").find("pec.roll.pp") == 0);
    CHECK(value_of(st, "pec", "az.pp") <= 60.0);
    CHECK(value_of(st, "pec", "roll.pp") > 60.0);
    cJSON_Delete(st);
    // abort during the run-in stops all three axes
    Station A;
    A.h.advance(1.0);
    A.op("factory.start", std::string("{\"serial\":\"CAN-P2-0007\",\"skip\":") + ONLY_PEC + "}");
    for (int i = 0; i < 200; i++) A.h.advance(1.0);
    CHECK(A.op("factory.abort").find("\"ok\":true") != std::string::npos);
    A.h.advance(3.0);
    HeadState hs = A.h.head().state();
    CHECK(std::fabs(hs.ax[0].rate_dps) < 1e-6 && std::fabs(hs.ax[1].rate_dps) < 1e-6 && std::fabs(hs.ax[2].rate_dps) < 1e-6);
    CHECK(A.flash.empty());                         // nothing saved from a broken-off run-in
}

// --------------------------------------------------------------------------------------------- loaded sample check (D111)
// The station app's "loaded sample check" preset: power, the six loaded steps and park, after a full test passed.
static const char *LOADED_SKIP = "[\"charge\",\"buttons\",\"display\",\"led\",\"port_b\",\"shutter\",\"radio\",\"encoders\","
                                 "\"calibration\",\"range\",\"lost_motion\",\"tracking\",\"pec\"]";

TEST(factory_loaded_sample_check_passes)
{
    Station S;
    S.h.advance(1.0);
    std::string lim = S.op("factory.limits");
    CHECK(lim.find("\"loaded_steps\"") != std::string::npos && lim.find("balance.shift") != std::string::npos);
    CHECK(S.op("factory.start", "{\"serial\":\"CAN-P2-0008\",\"loaded\":1}").find("\"ok\":false") != std::string::npos);   // not a bool
    CHECK(S.op("factory.start", std::string("{\"serial\":\"CAN-P2-0008\",\"loaded\":true,\"skip\":") + LOADED_SKIP + "}").find("\"ok\":true") != std::string::npos);
    S.h.advance(2.0);
    cJSON *mid = S.status();
    NOTE("first prompt: %s -- %s", Station::str(mid, "step").c_str(), Station::str(mid, "prompt").c_str());
    CHECK(Station::str(mid, "step") == "load" && cJSON_IsTrue(cJSON_GetObjectItemCaseSensitive(mid, "needs_answer")));
    CHECK((int)cJSON_GetObjectItemCaseSensitive(mid, "steps")->valuedouble == 8);   // power, 6 loaded steps, park
    cJSON_Delete(mid);
    cJSON *st = S.run(true, 1800);
    std::string state = Station::str(st, "state");
    NOTE("final state %s %s", state.c_str(), Station::str(st, "reason").c_str());
    CHECK(state == "passed");
    double c = value_of(st, "balance_centre", "imbalance"), o = value_of(st, "balance", "imbalance"), sh = value_of(st, "balance", "shift");
    NOTE("cal.balance imbalance: centred %.3f, +30 mm %.3f, shift %.3f (limit >= 0.030, pending P1)", c, o, sh);
    CHECK(std::fabs(c) < 0.01 && sh > 0.03 && sh < 0.1);
    NOTE("loaded tracking RMS az %.2f\" alt %.2f\"", value_of(st, "loaded_tracking", "rms_az"), value_of(st, "loaded_tracking", "rms_alt"));
    CHECK(value_of(st, "loaded_tracking", "faults") == 0);
    cJSON *tm = cJSON_GetObjectItemCaseSensitive(st, "step_s"), *t;
    double total = 0;
    cJSON_ArrayForEach(t, tm) { NOTE("  step %-16s %7.1f s", t->string, t->valuedouble); total += t->valuedouble; }
    NOTE("  head time %.1f min, prompts answered at once", total / 60);
    CHECK(total < 15 * 60);
    CHECK(S.h.head().state().at_park);
    CHECK(S.h.head().settings().payload == 3 && !S.h.head().settings().pier_extension);   // customer settings back
    cJSON_Delete(st);
}

TEST(factory_loaded_check_fails_a_head_that_cannot_feel_the_load)
{
    // a head whose balance reading does not move with the load (StallGuard not tuned, or a dragging reducer that hides it)
    Station S;
    S.dummy_nm = 0.2;                             // as if only 0.2 N.m reached the reading
    S.h.advance(1.0);
    S.op("factory.start", std::string("{\"serial\":\"CAN-P2-0009\",\"loaded\":true,\"skip\":") + LOADED_SKIP + "}");
    cJSON *st = S.run(true, 1800);
    NOTE("final state %s, reason: %s; shift %.3f", Station::str(st, "state").c_str(), Station::str(st, "reason").c_str(),
         value_of(st, "balance", "shift"));
    CHECK(Station::str(st, "state") == "failed");
    CHECK(Station::str(st, "reason").find("balance.shift") == 0);
    cJSON_Delete(st);
    // operator answers Fail at the Load prompt (dummy will not seat in the clamp): the head fails at "load"
    Station F;
    F.h.advance(1.0);
    F.op("factory.start", std::string("{\"serial\":\"CAN-P2-0010\",\"loaded\":true,\"skip\":") + LOADED_SKIP + "}");
    st = F.run(true, 1800, "load");
    CHECK(Station::str(st, "state") == "failed" && Station::str(st, "reason").find("load.operator") == 0);
    cJSON_Delete(st);
}

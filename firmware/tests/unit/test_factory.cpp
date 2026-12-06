// Factory-test mode (Phase 8 deliverable 8): the end-of-line test on the simulated head, through the WebSocket API.
#include <cstring>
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
    cJSON *run(bool answer = true, double max_s = 3600, const char *refuse_step = nullptr)
    {
        for (double t = 0; t < max_s; t += 1.0) {
            h.advance(1.0);
            cJSON *s = status();
            std::string state = str(s, "state"), step = str(s, "step");
            if (state != "running") return s;
            if (step == "charge") h.charger = true;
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
    cJSON_Delete(st);
    // the report stays readable after the run, and a second run can start
    CHECK(S.op("factory.status").find("\"state\":\"passed\"") != std::string::npos);
}

TEST(factory_fails_a_reducer_with_too_much_lost_motion)
{
    Station S;
    S.h.axis[1].lost_motion_as = 60.0;           // altitude reducer/belt fault: 60" wind-up instead of 12"
    S.h.advance(1.0);
    CHECK(S.op("factory.start", "{\"serial\":\"CAN-P2-0002\",\"skip\":[\"calibration\",\"tracking\"]}").find("\"ok\":true") != std::string::npos);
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
    S.op("factory.start", "{\"serial\":\"CAN-P2-0003\",\"skip\":[\"calibration\",\"range\",\"lost_motion\",\"tracking\"]}");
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

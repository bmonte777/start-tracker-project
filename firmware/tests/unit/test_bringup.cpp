// Star Tracker — host tests for the board-test station's hooks into the bring-up and release images (Phase 8, D113):
// the motor-rail hold (RT_RAIL_HOLD, ESP32 menu item H) and the RP2354A version line on the console.
#include <fstream>
#include <regex>
#include <sstream>
#include "rail_hold.h"
#include "st_link.h"
#include "tst.h"

static std::string fw_file(const char *rel)
{
    std::string here = __FILE__;                                   // .../firmware/tests/unit/test_bringup.cpp
    std::string root = here.substr(0, here.rfind("/tests/unit/"));
    std::ifstream f(root + "/" + rel);
    std::stringstream ss;
    ss << f.rdbuf();
    return ss.str();
}

TEST(rail_hold_levels_and_time)
{
    uint8_t l = 9;
    uint32_t s = 0;
    CHECK(rail_hold_parse(10, 0, &l, &s) && l == 1 && s == RAIL_HOLD_DEFAULT_S);
    CHECK(rail_hold_parse(16, 30, &l, &s) && l == 2 && s == 30);
    CHECK(rail_hold_parse(0, 5, &l, &s) && l == 0);
    CHECK(rail_hold_parse(16, 60000, &l, &s) && s == RAIL_HOLD_MAX_S);   // never longer than 10 min
    CHECK(!rail_hold_parse(12, 0, &l, &s));
    CHECK(!rail_hold_parse(-10, 0, &l, &s));
}

TEST(rail_hold_limits_follow_the_bringup_plan_c1)
{
    char why[160];
    CHECK(rail_hold_check(1, 10.04f, 120, why, sizeof why));
    CHECK(std::string(why).find("held at 10 V") != std::string::npos);
    CHECK(!rail_hold_check(1, 9.40f, 120, why, sizeof why));
    CHECK(!rail_hold_check(1, 10.60f, 120, why, sizeof why));
    CHECK(rail_hold_check(2, 16.04f, 120, why, sizeof why));
    CHECK(!rail_hold_check(2, 14.80f, 120, why, sizeof why));
    CHECK(rail_hold_check(0, 0.10f, 0, why, sizeof why));
    CHECK(!rail_hold_check(0, 9.9f, 0, why, sizeof why));       // asked off, still up
}

TEST(rail_hold_runs_out_once)
{
    rail_hold_t h;
    rail_hold_clear(&h);
    CHECK(!rail_hold_expired(&h, 1000000000ull));                  // nothing held: never "expired"
    rail_hold_start(&h, 2, 120, 5000000ull);
    CHECK(!rail_hold_expired(&h, 5000000ull + 119999999ull));
    CHECK(rail_hold_expired(&h, 5000000ull + 120000000ull));
    rail_hold_clear(&h);
    CHECK(!rail_hold_expired(&h, 999000000000ull));
    rail_hold_start(&h, 0, 120, 0);                                // off is not a hold
    CHECK(h.level == 0 && !rail_hold_expired(&h, 999000000000ull));
}

TEST(rail_hold_menu_and_rp_agree)
{
    // the ESP32 menu sends test 16 with arg2 = volts; the RP2354A enum must say the same
    CHECK(fw_file("rp2354a/src/rp_app.h").find("RT_RAIL_HOLD = 16") != std::string::npos);
    std::string menu = fw_file("esp32s3/components/st_sys/bringup.cpp");
    CHECK(menu.find("rp_test(i, 16 /* RT_RAIL_HOLD */, 0, 0, v,") != std::string::npos);
    CHECK(menu.find("{'H', \"C1  hold motor rail") != std::string::npos);
    CHECK(menu.find("uart_read_bytes(UART_NUM_0") != std::string::npos);        // keys from J5 as well
}

TEST(version_line_format_and_station_regex)
{
    st_hello_t h = {ST_LINK_VERSION, 0, 1, 0, 0, {'M', 'O', 'T', 'R'}};
    char b[96];
    st_link_version_line(&h, b, sizeof b);
    char want[96];
    snprintf(want, sizeof want, "RP2354A firmware 0.1.0 (MOTR), link protocol %d", ST_LINK_VERSION);
    CHECK(std::string(b) == want);
    st_link_version_line(nullptr, b, sizeof b);
    CHECK(std::string(b).find("failed") != std::string::npos);  // the station's "flash rp esp" stops on "failed"

    // the station reads the version with RE_RP_VER from jig_station.py: take the pattern from there
    std::string py = fw_file("../app/windows/backend/startracker_desktop/jig_station.py");
    std::smatch m;
    CHECK(std::regex_search(py, m, std::regex("RE_RP_VER = re\\.compile\\(r\"([^\"]+)\"\\)")));
    if (m.size() > 1) {
        std::regex re(m[1].str());
        std::string log = std::string("I (312) app_init: App version:      0.1.0\nI (5200) ota: ") + want + "\n";
        std::smatch v;
        CHECK(std::regex_search(log, v, re) && v[1].str() == "0.1.0");
        std::string silent = "W (3300) ota: RP2354A silent: rewriting its last good image\nI (5200) ota: x 12.3.4\n";
        CHECK(!std::regex_search(silent, v, re));                  // no version taken from any other line
    }
}

TEST(console_on_uart0_and_usb)
{
    std::string sdk = fw_file("esp32s3/sdkconfig.defaults");
    CHECK(sdk.find("CONFIG_ESP_CONSOLE_UART_DEFAULT=y") != std::string::npos);
    CHECK(sdk.find("CONFIG_ESP_CONSOLE_SECONDARY_USB_SERIAL_JTAG=y") != std::string::npos);
    CHECK(sdk.find("CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG=y") == std::string::npos);
}

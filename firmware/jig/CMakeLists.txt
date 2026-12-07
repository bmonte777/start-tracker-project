# ST-934 jig interface board firmware (Raspberry Pi Pico 2). Build: set PICO_SDK_PATH (Pico SDK 2.2.0), then
#   cmake -S firmware/jig -B build/jig && cmake --build build/jig     ->  st934_jig.uf2
# The host test of the command layer needs no SDK: python3 firmware/jig/tests/run_tests.py
cmake_minimum_required(VERSION 3.13)
set(PICO_BOARD pico2 CACHE STRING "board")
include(pico_sdk_import.cmake)
project(st934_jig C CXX ASM)
set(CMAKE_C_STANDARD 11)
pico_sdk_init()

add_executable(st934_jig src/main.c src/cmd.c src/hal_pico.c)
target_compile_options(st934_jig PRIVATE -Wall -Wextra -Werror)
target_link_libraries(st934_jig pico_stdlib hardware_adc hardware_spi hardware_i2c hardware_gpio)
target_compile_definitions(st934_jig PRIVATE USBD_MANUFACTURER="Canopus" USBD_PRODUCT="ST-934 jig interface")
pico_enable_stdio_usb(st934_jig 1)
pico_enable_stdio_uart(st934_jig 0)
pico_set_program_name(st934_jig "ST-934 jig interface")
pico_set_program_version(st934_jig "1.0.0")
pico_add_extra_outputs(st934_jig)

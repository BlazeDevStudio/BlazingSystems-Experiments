#!/usr/bin/env python3
"""Compile-and-run host harness builders for runtime GPIO policy checks."""
from pathlib import Path
import tempfile

from firmware_lab_process import (
    COMPILE_TIMEOUT_SECONDS,
    HARNESS_TIMEOUT_SECONDS,
    run_with_timeout,
)


def harness(parse_fn: str, valid_fn: str, board: str, domain_fn: str = "") -> str:
    if board == "ESP8266":
        cases = r"""
    if (!validRuntimePins(4,5,14)) return 10;
    if (validRuntimePins(4,4,14)) return 11;
    if (validRuntimePins(4,5,5)) return 12;
    if (validRuntimePins(4,14,14)) return 13;
    if (validRuntimePins(6,5,14) || validRuntimePins(4,11,14) || validRuntimePins(4,5,10)) return 14;
    if (validRuntimePins(-1,5,14) || validRuntimePins(4,17,14) || validRuntimePins(4,5,17)) return 15;
    if (validRuntimePins(0,5,14) || validRuntimePins(2,5,14) || validRuntimePins(15,5,14)) return 17;
    if (validRuntimePins(4,0,14) || validRuntimePins(4,2,14) || validRuntimePins(4,15,14)) return 18;
    if (validRuntimePins(4,5,0) || validRuntimePins(4,5,2) || validRuntimePins(4,5,15)) return 19;
    if (validRuntimePins(16,5,14)) return 20;
    if (validRuntimePins(1,5,14) || validRuntimePins(3,5,14) ||
        validRuntimePins(4,1,14) || validRuntimePins(4,3,14) ||
        validRuntimePins(4,5,1) || validRuntimePins(4,5,3)) return 23;
    if (!validRuntimePins(4,16,14)) return 21;
    if (!validRuntimePins(4,5,16)) return 22;
"""
    else:
        cases = r"""
    if (!validRuntimePins(27,26,2)) return 10;
    if (validRuntimePins(27,27,2)) return 11;
    if (validRuntimePins(27,26,26)) return 12;
    if (validRuntimePins(2,26,2)) return 13;
    if (validRuntimePins(6,26,2) || validRuntimePins(27,11,2) || validRuntimePins(27,26,10)) return 14;
    if (validRuntimePins(-1,26,2) || validRuntimePins(34,26,2) || validRuntimePins(27,34,2) || validRuntimePins(27,26,39)) return 15;
    if (validRuntimePins(0,26,33) || validRuntimePins(2,26,33) || validRuntimePins(5,26,33) || validRuntimePins(12,26,33) || validRuntimePins(15,26,33)) return 17;
    if (validRuntimePins(27,0,33) || validRuntimePins(27,2,33) || validRuntimePins(27,5,33) || validRuntimePins(27,12,33) || validRuntimePins(27,15,33)) return 18;
    if (validRuntimePins(27,26,0) || validRuntimePins(27,26,5) || validRuntimePins(27,26,12) || validRuntimePins(27,26,15)) return 19;
    if (validRuntimePins(1,26,2) || validRuntimePins(3,26,2)) return 20;
    if (validRuntimePins(20,26,2) || validRuntimePins(24,26,2) || validRuntimePins(28,26,2) ||
        validRuntimePins(29,26,2) || validRuntimePins(30,26,2) || validRuntimePins(31,26,2)) return 27;
    if (validRuntimePins(27,20,2) || validRuntimePins(27,24,2) || validRuntimePins(27,28,2) ||
        validRuntimePins(27,29,2) || validRuntimePins(27,30,2) || validRuntimePins(27,31,2)) return 28;
    if (validRuntimePins(27,26,20) || validRuntimePins(27,26,24) || validRuntimePins(27,26,28) ||
        validRuntimePins(27,26,29) || validRuntimePins(27,26,30) || validRuntimePins(27,26,31)) return 29;
    if (!validRuntimePins(4,26,2) || !validRuntimePins(13,26,2) || !validRuntimePins(16,26,2) ||
        !validRuntimePins(21,26,2) || !validRuntimePins(25,26,2) || !validRuntimePins(32,26,2)) return 30;
    if (validRuntimePins(27,1,2) || validRuntimePins(27,3,2)) return 21;
    if (validRuntimePins(27,26,1) || validRuntimePins(27,26,3)) return 22;
"""
    return r"""
#include <iostream>
""" + parse_fn + "\n" + domain_fn + "\n" + valid_fn + r"""
int main() {
    int value=-1;
    if (!parseGpioNumber("0", 16, value) || value!=0) return 1;
    if (!parseGpioNumber("16", 16, value) || value!=16) return 2;
    if (parseGpioNumber("", 16, value)) return 3;
    if (parseGpioNumber("-1", 16, value)) return 4;
    if (parseGpioNumber("1x", 16, value)) return 5;
    if (parseGpioNumber("0/", 16, value)) return 6;
    if (parseGpioNumber("17", 16, value)) return 7;
    if (parseGpioNumber("999999999999999999999999", 16, value)) return 8;
    if (parseGpioNumber("255", 16, value)) return 23;
    if (parseGpioNumber("256", 16, value)) return 24;
    if (parseGpioNumber("2147483647", 16, value)) return 25;
    if (parseGpioNumber("-2147483648", 16, value)) return 26;
    int unchanged=77;
    if (parseGpioNumber("999999999999999999999999", 16, unchanged) || unchanged!=77) return 16;
    if (!parseGpioNumber("33", 33, value) || value!=33) return 9;
""" + cases + r"""
    std::cout << "RUNTIME_GPIO_CONFIG_PASS """ + board + r"""\\n";
    return 0;
}
"""



def configure_harness(valid_fn: str, configure_fn: str, domain_fn: str = "") -> str:
    return r"""
#include <iostream>
struct SerialStub { void println(const char *message) { (void)message; } };
SerialStub Serial;
int gpioEffects = 0;
bool runtimePinConfigValid = true;
int runCoinPin = 27, runRelayPin = 26, runLedPin = 2;
bool runLedActiveHigh = true, runRelayActiveHigh = true;
const int INPUT_PULLUP = 1, OUTPUT = 2;
void writeLogical(int pin, bool logicalOn, bool activeHigh) {
    (void)pin; (void)logicalOn; (void)activeHigh; ++gpioEffects;
}
void pinMode(int pin, int mode) { (void)pin; (void)mode; ++gpioEffects; }
void digitalWrite(int pin, int level) { (void)pin; (void)level; ++gpioEffects; }
""" + domain_fn + "\n" + valid_fn + "\n" + configure_fn + r"""
int main() {
    const int invalid[][3] = {
        {1,26,2}, {3,26,2},
        {27,1,2}, {27,3,2},
        {27,26,1}, {27,26,3},
        {20,26,2}, {24,26,2}, {28,26,2}, {29,26,2}, {30,26,2}, {31,26,2},
        {27,20,2}, {27,24,2}, {27,28,2}, {27,29,2}, {27,30,2}, {27,31,2},
        {27,26,20}, {27,26,24}, {27,26,28}, {27,26,29}, {27,26,30}, {27,26,31}
    };
    for (unsigned i = 0; i < sizeof(invalid) / sizeof(invalid[0]); ++i) {
        runtimePinConfigValid = true;
        gpioEffects = 0;
        configureRuntimePins(invalid[i][0], invalid[i][1], invalid[i][2]);
        if (runtimePinConfigValid) return 1;
        if (gpioEffects != 0) return 2;
    }
    std::cout << "RUNTIME_GPIO_NO_SIDE_EFFECT_PASS ESP32 UART0\n";
    return 0;
}
"""




def compile_and_run(code: str, expect_success: bool, label: str) -> None:
    with tempfile.TemporaryDirectory(prefix="phx-runtime-gpio-") as directory:
        cpp = Path(directory) / "runtime_gpio.cpp"
        binary = Path(directory) / "runtime_gpio"
        cpp.write_text(code, encoding="utf-8")
        compiled = run_with_timeout(
            [
                "g++", "-std=c++11", "-Wall", "-Wextra", "-Werror",
                "-fsanitize=address,undefined", "-fno-omit-frame-pointer",
                str(cpp), "-o", str(binary),
            ],
            timeout_seconds=COMPILE_TIMEOUT_SECONDS,
            label=f"{label} compile",
        )
        if compiled.returncode:
            raise AssertionError(
                f"{label}: compile failed:\n{compiled.stdout}{compiled.stderr}"
            )
        result = run_with_timeout(
            [str(binary)],
            timeout_seconds=HARNESS_TIMEOUT_SECONDS,
            label=f"{label} harness",
        )
        if expect_success and result.returncode:
            raise AssertionError(
                f"{label}: failed ({result.returncode}): {result.stdout}{result.stderr}"
            )
        if not expect_success and result.returncode == 0:
            raise AssertionError(f"{label}: unsafe mutation survived")

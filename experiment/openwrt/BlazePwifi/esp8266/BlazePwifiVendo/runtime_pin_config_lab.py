#!/usr/bin/env python3
"""Board-aware GPIO role validation for both deny-only Vendo sketches.

Host-only source extraction and failure injection. This does not probe physical
GPIO levels, board straps, relay contacts, or wiring.
"""
from pathlib import Path
import re
import subprocess
import tempfile

from firmware_source_extract import extract_braced, extract_function, mask_non_code

ROOT = Path(__file__).resolve().parents[2]
SKETCHES = {
    "ESP8266": ROOT / "esp8266/BlazePwifiVendo/BlazePwifiVendo.ino",
    "ESP32": ROOT / "esp32/BlazePwifiVendo32/BlazePwifiVendo32.ino",
}
HEADERS = {
    "ESP8266": ROOT / "esp8266/BlazePwifiVendo/CoinPulseCapture.h",
    "ESP32": ROOT / "esp32/BlazePwifiVendo32/CoinPulseCapture.h",
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def assert_source_contract(board: str, source: str, header: str) -> tuple[str, str]:
    masked_source = mask_non_code(source)
    legacy_at = masked_source.find("struct LegacyPendingRecord")
    parse_at = masked_source.find("bool parseGpioNumber(")
    require(0 <= legacy_at < parse_at,
            f"{board}: LegacyPendingRecord must precede helpers for Arduino prototype generation")
    parse_fn = extract_function(source, "bool parseGpioNumber(")
    valid_fn = extract_function(source, "bool validRuntimePins(")
    parse_code = mask_non_code(parse_fn)
    valid_code = mask_non_code(valid_fn)
    begin_code = mask_non_code(extract_function(header, "bool begin("))
    supported_pin = mask_non_code(extract_function(header, "static bool isSupportedCoinPin("))
    require("!isSupportedCoinPin(pin)" in begin_code and
            begin_code.find("!isSupportedCoinPin(pin)") < begin_code.find("digitalPinToInterrupt(pin)"),
            f"{board}: begin must reject board-invalid pins before interrupt mapping")

    require("if(!text || !*text || maximum<0) return false;" in parse_code,
            f"{board}: numeric GPIO parser must reject an empty value")
    require("if(*cursor<'0'||*cursor>'9') return false;" in parse_fn,
            f"{board}: numeric GPIO parser must reject non-decimal characters")
    require("value=parsed;" in parse_code, f"{board}: parsed GPIO result is not returned")

    for token in (
        "coinPin!=relayPin",
        "coinPin!=ledPin",
        "relayPin!=ledPin",
        "coinPin>=6&&coinPin<=11",
        "relayPin>=6&&relayPin<=11",
        "ledPin>=6&&ledPin<=11",
    ):
        require(token in valid_code, f"{board}: runtime GPIO validator missing {token!r}")

    if board == "ESP8266":
        require("coinPin>16" in valid_code and "relayPin>16" in valid_code and "ledPin>16" in valid_code,
                "ESP8266: GPIO range must remain 0..16")
        strap_guard = "coinPin==0||coinPin==2||coinPin==15||relayPin==0||relayPin==2||relayPin==15||ledPin==0||ledPin==2||ledPin==15"
        require(strap_guard in valid_code,
                "ESP8266: ROM boot-strap GPIO0/GPIO2/GPIO15 must not be assigned to runtime roles")
        require("coinPin==16" in valid_code,
                "ESP8266: coin GPIO16 must be rejected because INPUT_PULLUP is unavailable")
        uart_guard = "coinPin==1||coinPin==3||relayPin==1||relayPin==3||ledPin==1||ledPin==3"
        require(uart_guard in valid_code,
                "ESP8266: UART0 GPIO1/GPIO3 must remain reserved for every runtime role")
        require(all(token in supported_pin for token in ("pin >= 0", "pin <= 16", "pin != 15", "pin != 16")),
                "ESP8266: CoinPulseCapture.begin must reject strap/UART0/GPIO16 coin pins")
        require(re.search(r"\\bpin\\s*!=\\s*1\\b", supported_pin) is not None and
                re.search(r"\\bpin\\s*!=\\s*3\\b", supported_pin) is not None,
                "ESP8266: CoinPulseCapture.begin must reserve exact UART0 GPIO1/GPIO3 pins")
        configure = mask_non_code(extract_function(source, "void configureRuntimePins("))
        require("pinMode(runCoinPin,INPUT_PULLUP)" in "".join(configure.split()),
                "ESP8266: coin-input pull-up assumption changed; revisit GPIO16 capability guard")
        coin_max, output_max = 16, 16
        defaults = ("cfg.coinPin=4;", "cfg.insertLedPin=14;", "cfg.relayPin=5;")
    else:
        require("coinPin>33" in valid_code and "relayPin>33" in valid_code and "ledPin>33" in valid_code,
                "ESP32: GPIO roles must use pull-up-capable/output-capable GPIO 0..33")
        strap_guard = "coinPin==0||coinPin==2||coinPin==5||coinPin==12||coinPin==15||relayPin==0||relayPin==2||relayPin==5||relayPin==12||relayPin==15||ledPin==0||ledPin==5||ledPin==12||ledPin==15"
        require(strap_guard in "".join(valid_code.split()),
                "ESP32: strapping pins must be excluded from coin/relay and non-default LED roles")
        uart_guard = "coinPin==1||coinPin==3||relayPin==1||relayPin==3||ledPin==1||ledPin==3"
        require(uart_guard in "".join(valid_code.split()),
                "ESP32: UART0 GPIO1/GPIO3 must remain reserved for every runtime role")
        coin_max, output_max = 33, 33
        defaults = ("cfg.coinPin=27;", "cfg.insertLedPin=2;", "cfg.relayPin=26;")
        require(all(token in supported_pin for token in ("pin >= 0", "pin <= 33", "pin >= 6", "pin <= 11", "pin != 5", "pin != 12", "pin != 15")),
                "ESP32: CoinPulseCapture.begin must reject flash/UART0/strapping/out-of-range coin pins")
        require(re.search(r"\\bpin\\s*!=\\s*1\\b", supported_pin) is not None and
                re.search(r"\\bpin\\s*!=\\s*3\\b", supported_pin) is not None,
                "ESP32: CoinPulseCapture.begin must reserve exact UART0 GPIO1/GPIO3 pins")

    setup = mask_non_code(extract_function(source, "void setup()"))
    setup_guard = setup.find("validRuntimePins(cfg.coinPin,cfg.relayPin,cfg.insertLedPin)")
    configure_at = setup.find("configureRuntimePins(")
    require(0 <= setup_guard < configure_at,
            f"{board}: persisted GPIO config must be checked before any output pin setup")
    fallback = setup[setup_guard:configure_at]
    for token in defaults:
        require(token in fallback, f"{board}: invalid stored GPIO config lacks safe default {token!r}")
    require("runtimePinConfigValid=false;" in fallback,
            f"{board}: invalid stored GPIO config must latch fail-closed state")
    invalid_attach_guard = setup.find("if(!runtimePinConfigValid)")
    attach_at = setup.find("coinPulseCapture.begin(")
    require(0 <= invalid_attach_guard < attach_at,
            f"{board}: invalid stored GPIO config must skip ISR attachment")
    configure = mask_non_code(extract_function(source, "void configureRuntimePins("))
    configure_guard = configure.find("validRuntimePins(coinPin,relayPin,ledPin)")
    first_gpio_effect = min((p for p in (configure.find("writeLogical("), configure.find("pinMode(")) if p >= 0), default=-1)
    require(0 <= configure_guard < first_gpio_effect,
            f"{board}: configureRuntimePins must validate before GPIO writes or pinMode")
    if board == "ESP8266":
        migration = mask_non_code(extract_function(source, "void loadCfg()"))
        migration_guard = migration.find("validRuntimePins(oldCfg.coinPin,oldCfg.relayPin,oldCfg.insertLedPin)")
        migration_save = migration.find("saveCfg()")
        require(0 <= migration_guard < migration_save,
                "ESP8266: invalid legacy pin tuple must not be persisted during EEPROM migration")

    portal = extract_function(source, "void setupPortal()")
    save_marker = 'web.on("/save",HTTP_POST,[](){'
    save_at = portal.find(save_marker)
    require(save_at >= 0, f"{board}: setup save handler missing")
    save_open = portal.find("{", save_at)
    save_raw = extract_braced(portal, save_open)
    save_block = mask_non_code(save_raw)
    parse_calls = (
        f'parseGpioNumber(web.arg("coin").c_str(),{coin_max},coinPin)',
        f'parseGpioNumber(web.arg("led").c_str(),{output_max},ledPin)',
        f'parseGpioNumber(web.arg("relay").c_str(),{output_max},relayPin)',
    )
    for call in parse_calls:
        require(call in save_raw, f"{board}: setup save handler missing {call!r}")
    require(save_block.count("parseGpioNumber(") >= 3,
            f"{board}: GPIO parser calls must be executable code")
    role_guard = save_block.find("validRuntimePins(coinPin,relayPin,ledPin)")
    invalid_response = save_block.find("web.send(400,", role_guard)
    invalid_return = save_block.find("return;", invalid_response)
    wifi_verify = save_block.find("verifyWifi(")
    # Match both zero-argument EEPROM and argument-bearing Preferences persistence calls.
    persist = max(save_block.find("saveCfg("), save_block.find("saveConfig("))
    require(0 <= role_guard < invalid_response < invalid_return < wifi_verify < persist,
            f"{board}: invalid GPIO must return before Wi-Fi side effects and persistence")
    for field in ("coin", "led", "relay"):
        require(f'web.arg("{field}").toInt()' not in save_raw,
                f"{board}: pin {field} still uses permissive toInt parsing")
    if board == "ESP8266":
        persist_tokens = ("cfg.coinPin=(uint8_t)coinPin;", "cfg.insertLedPin=(uint8_t)ledPin;", "cfg.relayPin=(uint8_t)relayPin;")
    else:
        persist_tokens = ("candidate.coinPin=coinPin;", "candidate.insertLedPin=ledPin;", "candidate.relayPin=relayPin;")
    for token in persist_tokens:
        require(token in save_block, f"{board}: validated local GPIO value is not persisted: {token}")
    return parse_fn, valid_fn


def harness(parse_fn: str, valid_fn: str, board: str) -> str:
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
    if (validRuntimePins(27,1,2) || validRuntimePins(27,3,2)) return 21;
    if (validRuntimePins(27,26,1) || validRuntimePins(27,26,3)) return 22;
"""
    return r"""
#include <iostream>
""" + parse_fn + "\n" + valid_fn + r"""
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


def configure_harness(valid_fn: str, configure_fn: str) -> str:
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
""" + valid_fn + "\n" + configure_fn + r"""
int main() {
    const int invalid[][3] = {
        {1,26,2}, {3,26,2},
        {27,1,2}, {27,3,2},
        {27,26,1}, {27,26,3}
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
        compiled = subprocess.run(
            ["g++", "-std=c++11", "-Wall", "-Wextra", "-Werror",
             "-fsanitize=address,undefined", "-fno-omit-frame-pointer",
             str(cpp), "-o", str(binary)],
            text=True, capture_output=True,
        )
        if compiled.returncode:
            raise AssertionError(f"{label}: compile failed:\\n{compiled.stdout}{compiled.stderr}")
        result = subprocess.run([str(binary)], text=True, capture_output=True)
        if expect_success and result.returncode:
            raise AssertionError(f"{label}: failed ({result.returncode}): {result.stdout}{result.stderr}")
        if not expect_success and result.returncode == 0:
            raise AssertionError(f"{label}: unsafe mutation survived")


def expect_rejected(parse_fn: str, valid_fn: str, board: str, label: str, mutated: str) -> None:
    code = harness(parse_fn, mutated, board)
    compile_and_run(code, False, f"{board} {label}")
    print(f"RUNTIME_GPIO_MUTATION_REJECTED {board} {label}")


def verify_board(board: str, path: Path) -> None:
    source = path.read_text(encoding="utf-8")
    header = HEADERS[board].read_text(encoding="utf-8")
    parse_fn, valid_fn = assert_source_contract(board, source, header)

    save_marker = 'web.on("/save",HTTP_POST,[](){'
    save_at = source.find(save_marker)
    save_open = source.find("{", save_at)
    save_raw = extract_braced(source, save_open)
    role_guard_at = save_raw.find("validRuntimePins(coinPin,relayPin,ledPin)")
    invalid_response_at = save_raw.find("web.send(400,", role_guard_at)
    invalid_return_at = save_raw.find("return;", invalid_response_at)
    require(0 <= role_guard_at < invalid_response_at < invalid_return_at,
            f"{board}: GPIO invalid-return mutation anchor missing")
    missing_invalid_return = (
        save_raw[:invalid_return_at] + save_raw[invalid_return_at + len("return;"):]
    )
    mutated_source = source.replace(save_raw, missing_invalid_return, 1)
    try:
        assert_source_contract(board, mutated_source, header)
    except AssertionError:
        print(f"RUNTIME_GPIO_MUTATION_REJECTED {board} invalid-config-return-removed")
    else:
        raise AssertionError(f"{board}: invalid GPIO handler can fall through into Wi-Fi/persistence")

    persistence_call = "saveCfg()" if board == "ESP8266" else "saveConfig(candidate)"
    missing_persistence = save_raw.replace(persistence_call, "persistConfigRemoved()", 1)
    require(missing_persistence != save_raw,
            f"{board}: persistence-call mutation anchor missing")
    mutated_source = source.replace(save_raw, missing_persistence, 1)
    try:
        assert_source_contract(board, mutated_source, header)
    except AssertionError:
        print(f"RUNTIME_GPIO_MUTATION_REJECTED {board} persistence-call-removed")
    else:
        raise AssertionError(f"{board}: setup save handler can omit persistence without detection")

    compile_and_run(harness(parse_fn, valid_fn, board), True, f"{board} runtime GPIO policy")
    print(f"RUNTIME_GPIO_POLICY_PASS {board}")
    if board == "ESP32":
        configure_fn = extract_function(source, "void configureRuntimePins(")
        compile_and_run(configure_harness(valid_fn, configure_fn), True,
                        "ESP32 UART0 invalid-role no-side-effect contract")

    if board in ("ESP8266", "ESP32"):
        uart_guard = "if(coinPin==1||coinPin==3||relayPin==1||relayPin==3||ledPin==1||ledPin==3) return false;"
        uart_mutation = valid_fn.replace(uart_guard, "", 1)
        require(uart_mutation != valid_fn, f"{board}: UART0 mutation anchor missing")
        expect_rejected(parse_fn, valid_fn, board, "UART0-role-guard-removed", uart_mutation)

    duplicate_mutation = valid_fn.replace("coinPin!=relayPin && ", "", 1)
    require(duplicate_mutation != valid_fn, f"{board}: duplicate-pin mutation anchor missing")
    expect_rejected(parse_fn, valid_fn, board, "duplicate-role-guard-removed", duplicate_mutation)

    flash_mutation = valid_fn.replace(
        "if((coinPin>=6&&coinPin<=11)||(relayPin>=6&&relayPin<=11)||(ledPin>=6&&ledPin<=11)) return false;",
        "",
        1,
    )
    require(flash_mutation != valid_fn, f"{board}: flash-pin mutation anchor missing")
    expect_rejected(parse_fn, valid_fn, board, "flash-pin-guard-removed", flash_mutation)

    if board == "ESP8266":
        strap_guard = "if(coinPin==0||coinPin==2||coinPin==15||relayPin==0||relayPin==2||relayPin==15||ledPin==0||ledPin==2||ledPin==15) return false;"
        strap_mutation = valid_fn.replace(strap_guard, "", 1)
        require(strap_mutation != valid_fn, "ESP8266: boot-strap mutation anchor missing")
        expect_rejected(parse_fn, valid_fn, board, "boot-strap-guard-removed", strap_mutation)
        pullup_mutation = valid_fn.replace("if(coinPin==16) return false;", "", 1)
        require(pullup_mutation != valid_fn, "ESP8266: GPIO16 INPUT_PULLUP mutation anchor missing")
        expect_rejected(parse_fn, valid_fn, board, "GPIO16-INPUT_PULLUP-guard-removed", pullup_mutation)
        print("RUNTIME_GPIO_CAPABILITY_PASS ESP8266 coin16=DENY relay16=ALLOW led16=ALLOW")

    digit_mutation = parse_fn.replace("if(*cursor<'0'||*cursor>'9') return false;", "if(false) return false;", 1)
    require(digit_mutation != parse_fn, f"{board}: digit-parser mutation anchor missing")
    compile_and_run(harness(digit_mutation, valid_fn, board), False, f"{board} nonnumeric-parser mutation")

    overflow_guard = "if(parsed>maximum/10 || (parsed==maximum/10 && digit>maximum%10)) return false;"
    overflow_mutation = parse_fn.replace(overflow_guard, "if(false && maximum<0) return false;", 1)
    require(overflow_mutation != parse_fn, f"{board}: decimal-overflow mutation anchor missing")
    compile_and_run(harness(overflow_mutation, valid_fn, board), False, f"{board} decimal-overflow mutation")
    print(f"RUNTIME_GPIO_MUTATION_REJECTED {board} decimal-overflow-guard-removed")

    header_begin = extract_function(header, "static bool isSupportedCoinPin(")
    if board == "ESP8266":
        widened = header_begin.replace("pin <= 16", "pin <= 255", 1)
    else:
        widened = header_begin.replace("pin <= 33", "pin <= 255", 1)
    require(widened != header_begin, f"{board}: begin pin-width mutation anchor missing")
    mutated_header = header.replace(header_begin, widened, 1)
    try:
        assert_source_contract(board, source, mutated_header)
    except AssertionError:
        print(f"RUNTIME_GPIO_MUTATION_REJECTED {board} begin-pin-domain-widened")
    else:
        raise AssertionError(f"{board}: begin accepted a widened pin domain")

    if board == "ESP32":
        strap_guard = (
            "  if(coinPin==0||coinPin==2||coinPin==5||coinPin==12||coinPin==15||\n"
            "     relayPin==0||relayPin==2||relayPin==5||relayPin==12||relayPin==15||\n"
            "     ledPin==0||ledPin==5||ledPin==12||ledPin==15) return false;\n"
        )
        strap_mutation = valid_fn.replace(strap_guard, "", 1)
        require(strap_mutation != valid_fn, "ESP32: boot-strap mutation anchor missing")
        expect_rejected(parse_fn, valid_fn, board, "boot-strap-guard-removed", strap_mutation)
        output_mutation = valid_fn.replace("relayPin>33", "relayPin>39", 1)
        require(output_mutation != valid_fn, "ESP32: output-capability mutation anchor missing")
        expect_rejected(parse_fn, valid_fn, board, "input-only-relay-guard-removed", output_mutation)

    print(f"RUNTIME_GPIO_FAILURE_INJECTION_PASS {board}")


def main() -> None:
    for board, path in SKETCHES.items():
        if not path.is_file():
            raise SystemExit(f"missing sketch: {path}")
        verify_board(board, path)
    print("RUNTIME_GPIO_CONFIG_SIMULATED_ONLY=1")
    print("PHYSICAL_GPIO_OR_RELAY_ACCEPTANCE=0")


if __name__ == "__main__":
    main()

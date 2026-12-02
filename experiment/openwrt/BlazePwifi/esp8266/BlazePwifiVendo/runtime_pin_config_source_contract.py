#!/usr/bin/env python3
"""Source-linked GPIO policy checks for the ESP8266 and ESP32 Vendo sketches."""
import re

from firmware_source_extract import extract_braced, extract_function, mask_non_code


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
        require(re.search(r"\bpin\s*!=\s*1\b", supported_pin) is not None and
                re.search(r"\bpin\s*!=\s*3\b", supported_pin) is not None,
                "ESP8266: CoinPulseCapture.begin must reserve exact UART0 GPIO1/GPIO3 pins")
        configure = mask_non_code(extract_function(source, "void configureRuntimePins("))
        require("pinMode(runCoinPin,INPUT_PULLUP)" in "".join(configure.split()),
                "ESP8266: coin-input pull-up assumption changed; revisit GPIO16 capability guard")
        coin_max, output_max = 16, 16
        defaults = ("cfg.coinPin=4;", "cfg.insertLedPin=14;", "cfg.relayPin=5;")
    else:
        domain_fn = mask_non_code(extract_function(source, "bool isOriginalEsp32Gpio("))
        domain_code = "".join(domain_fn.split())
        require(all(token in domain_code for token in (
                    "pin<=19", "pin>=21&&pin<=23",
                    "pin>=25&&pin<=27", "pin>=32&&pin<=33")),
                "ESP32: runtime GPIO domain must exclude unbonded package numbers and input-only pins")
        require(all(token in valid_code for token in (
                    "!isOriginalEsp32Gpio(coinPin)", "!isOriginalEsp32Gpio(relayPin)",
                    "!isOriginalEsp32Gpio(ledPin)")),
                "ESP32: every runtime GPIO role must pass the bonded output-capable domain")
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
        supported_code = "".join(supported_pin.split())
        require(all(token in supported_code for token in (
                    "pin<=19", "pin>=21&&pin<=23", "pin>=25&&pin<=27", "pin>=32&&pin<=33")),
                "ESP32: coin capture must use the standard bonded GPIO set, excluding package holes")
        require(re.search(r"\bpin\s*!=\s*1\b", supported_pin) is not None and
                re.search(r"\bpin\s*!=\s*3\b", supported_pin) is not None,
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


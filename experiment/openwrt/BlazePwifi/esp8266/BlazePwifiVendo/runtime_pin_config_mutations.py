#!/usr/bin/env python3
"""Board-by-board runtime GPIO failure-injection orchestration."""
from pathlib import Path

from firmware_source_extract import extract_braced, extract_function
from runtime_pin_config_source_contract import assert_source_contract, require
from runtime_pin_config_host_harness import harness, configure_harness, compile_and_run


def expect_rejected(parse_fn: str, valid_fn: str, board: str, label: str, mutated: str, domain_fn: str = "") -> None:
    code = harness(parse_fn, mutated, board, domain_fn)
    compile_and_run(code, False, f"{board} {label}")
    print(f"RUNTIME_GPIO_MUTATION_REJECTED {board} {label}")



def verify_board(board: str, path: Path, header_path: Path) -> None:
    source = path.read_text(encoding="utf-8")
    header = header_path.read_text(encoding="utf-8")
    parse_fn, valid_fn = assert_source_contract(board, source, header)
    domain_fn = extract_function(source, "bool isOriginalEsp32Gpio(") if board == "ESP32" else ""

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

    compile_and_run(harness(parse_fn, valid_fn, board, domain_fn), True, f"{board} runtime GPIO policy")
    print(f"RUNTIME_GPIO_POLICY_PASS {board}")
    if board == "ESP32":
        configure_fn = extract_function(source, "void configureRuntimePins(")
        compile_and_run(configure_harness(valid_fn, configure_fn, domain_fn), True,
                        "ESP32 UART0 invalid-role no-side-effect contract")

    if board in ("ESP8266", "ESP32"):
        uart_guard = "if(coinPin==1||coinPin==3||relayPin==1||relayPin==3||ledPin==1||ledPin==3) return false;"
        uart_mutation = valid_fn.replace(uart_guard, "", 1)
        require(uart_mutation != valid_fn, f"{board}: UART0 mutation anchor missing")
        expect_rejected(parse_fn, valid_fn, board, "UART0-role-guard-removed", uart_mutation, domain_fn)

    duplicate_mutation = valid_fn.replace("coinPin!=relayPin && ", "", 1)
    require(duplicate_mutation != valid_fn, f"{board}: duplicate-pin mutation anchor missing")
    expect_rejected(parse_fn, valid_fn, board, "duplicate-role-guard-removed", duplicate_mutation, domain_fn)

    flash_mutation = valid_fn.replace(
        "if((coinPin>=6&&coinPin<=11)||(relayPin>=6&&relayPin<=11)||(ledPin>=6&&ledPin<=11)) return false;",
        "",
        1,
    )
    require(flash_mutation != valid_fn, f"{board}: flash-pin mutation anchor missing")
    expect_rejected(parse_fn, valid_fn, board, "flash-pin-guard-removed", flash_mutation, domain_fn)

    if board == "ESP8266":
        strap_guard = "if(coinPin==0||coinPin==2||coinPin==15||relayPin==0||relayPin==2||relayPin==15||ledPin==0||ledPin==2||ledPin==15) return false;"
        strap_mutation = valid_fn.replace(strap_guard, "", 1)
        require(strap_mutation != valid_fn, "ESP8266: boot-strap mutation anchor missing")
        expect_rejected(parse_fn, valid_fn, board, "boot-strap-guard-removed", strap_mutation, domain_fn)
        pullup_mutation = valid_fn.replace("if(coinPin==16) return false;", "", 1)
        require(pullup_mutation != valid_fn, "ESP8266: GPIO16 INPUT_PULLUP mutation anchor missing")
        expect_rejected(parse_fn, valid_fn, board, "GPIO16-INPUT_PULLUP-guard-removed", pullup_mutation, domain_fn)
        print("RUNTIME_GPIO_CAPABILITY_PASS ESP8266 coin16=DENY relay16=ALLOW led16=ALLOW")

    digit_mutation = parse_fn.replace("if(*cursor<'0'||*cursor>'9') return false;", "if(false) return false;", 1)
    require(digit_mutation != parse_fn, f"{board}: digit-parser mutation anchor missing")
    compile_and_run(harness(digit_mutation, valid_fn, board, domain_fn), False, f"{board} nonnumeric-parser mutation")

    overflow_guard = "if(parsed>maximum/10 || (parsed==maximum/10 && digit>maximum%10)) return false;"
    overflow_mutation = parse_fn.replace(overflow_guard, "if(false && maximum<0) return false;", 1)
    require(overflow_mutation != parse_fn, f"{board}: decimal-overflow mutation anchor missing")
    compile_and_run(harness(overflow_mutation, valid_fn, board, domain_fn), False, f"{board} decimal-overflow mutation")
    print(f"RUNTIME_GPIO_MUTATION_REJECTED {board} decimal-overflow-guard-removed")

    header_begin = extract_function(header, "static bool isSupportedCoinPin(")
    if board == "ESP8266":
        widened = header_begin.replace("pin <= 16", "pin <= 255", 1)
    else:
        widened = header_begin.replace("pin <= 23", "pin <= 24", 1)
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
        expect_rejected(parse_fn, valid_fn, board, "boot-strap-guard-removed", strap_mutation, domain_fn)
        output_domain_mutation = domain_fn.replace("pin>=32&&pin<=33", "pin>=32&&pin<=39", 1)
        require(output_domain_mutation != domain_fn, "ESP32: output-capability mutation anchor missing")
        compile_and_run(harness(parse_fn, valid_fn, board, output_domain_mutation), False,
                        "ESP32 input-only-relay-guard-removed")
        print("RUNTIME_GPIO_MUTATION_REJECTED ESP32 input-only-relay-guard-removed")
        for label, needle, widened in (
            ("package-hole-20-accepted", "pin>=0&&pin<=19", "pin>=0&&pin<=20"),
            ("package-hole-24-accepted", "pin>=21&&pin<=23", "pin>=21&&pin<=24"),
            ("package-holes-28-31-accepted", "pin>=25&&pin<=27", "pin>=25&&pin<=31"),
        ):
            mutated_domain = domain_fn.replace(needle, widened, 1)
            require(mutated_domain != domain_fn, f"ESP32: {label} mutation anchor missing")
            compile_and_run(harness(parse_fn, valid_fn, board, mutated_domain), False,
                            f"ESP32 {label}")
            print(f"RUNTIME_GPIO_MUTATION_REJECTED ESP32 {label}")

    print(f"RUNTIME_GPIO_FAILURE_INJECTION_PASS {board}")


#!/usr/bin/env python3
"""Source-linked regression for ESP32 persisted pulse-timing preferences.

Preferences returns uint32_t, while Config stores uint16_t. Validate the
persisted values before narrowing so corrupt/oversized values cannot wrap into
unsafe debounce or pulse-group intervals. This is a host lab, not device proof.
"""
from pathlib import Path
import re

from firmware_source_extract import extract_function, mask_non_code
from firmware_lab_process import compile_and_run


ROOT = Path(__file__).resolve().parents[2]
SKETCH = ROOT / "esp32/BlazePwifiVendo32/BlazePwifiVendo32.ino"


def validate_source(source: str) -> str:
    try:
        helper = extract_function(source, "uint16_t boundedTimingMs(")
        load_config = extract_function(source, "void loadConfig()")
    except AssertionError as exc:
        raise AssertionError(f"ESP32_TIMING_BOUNDS_FAIL: {exc}") from exc

    code = mask_non_code(load_config)
    # mask_non_code() blanks literals but preserves offsets. Use the matched
    # span to verify the Preferences key against the original extracted source.
    expected_call_sites = (
        (
            "persisted debounce",
            r'\bcfg\.coinDebounceMs\s*=\s*boundedTimingMs\s*'
            r'\(\s*prefs\.getUInt\s*\(\s*[^,()]*\s*,\s*40\s*\)'
            r'\s*,\s*1\s*,\s*2000\s*\)\s*;',
            '"debounce"',
        ),
        (
            "persisted pulse grouping",
            r'\bcfg\.pulseGroupMs\s*=\s*boundedTimingMs\s*'
            r'\(\s*prefs\.getUInt\s*\(\s*[^,()]*\s*,\s*400\s*\)'
            r'\s*,\s*10\s*,\s*10000\s*\)\s*;',
            '"groupms"',
        ),
    )
    for label, pattern, expected_key in expected_call_sites:
        matches = list(re.finditer(pattern, code))
        if len(matches) != 1:
            raise AssertionError(
                f"ESP32_TIMING_BOUNDS_FAIL: {label} must use its approved default and exact clamp bounds before narrowing"
            )
        call_site = load_config[matches[0].start():matches[0].end()]
        if expected_key not in call_site:
            raise AssertionError(
                f"ESP32_TIMING_BOUNDS_FAIL: {label} must read the expected Preferences key"
            )
    if re.search(r"\(\s*uint16_t\s*\)\s*prefs\.getUInt", code):
        raise AssertionError(
            "ESP32_TIMING_BOUNDS_FAIL: direct uint32-to-uint16 preference cast remains"
        )

    helper_code = mask_non_code(helper)
    required = (
        r"if\s*\(\s*raw\s*<\s*minimum\s*\)\s*return\s+minimum\s*;",
        r"if\s*\(\s*raw\s*>\s*maximum\s*\)\s*return\s+maximum\s*;",
        r"return\s*\(\s*uint16_t\s*\)\s*raw\s*;",
    )
    for pattern in required:
        if not re.search(pattern, helper_code):
            raise AssertionError(
                "ESP32_TIMING_BOUNDS_FAIL: helper must clamp both bounds before narrowing"
            )
    return helper


def expect_rejected(callback, label: str) -> None:
    try:
        callback()
    except AssertionError:
        print(f"ESP32_TIMING_BOUNDS_{label}_MUTATION_REJECTED")
        return
    raise AssertionError(
        f"ESP32_TIMING_BOUNDS_FAIL: {label} mutation was not rejected"
    )


def make_harness(helper: str) -> str:
    return r"""
#include <cassert>
#include <cstdint>
#include <limits>
""" + helper + r"""

int main() {
    const uint32_t max = std::numeric_limits<uint32_t>::max();

    assert(boundedTimingMs(0, 1, 2000) == 1);
    assert(boundedTimingMs(1, 1, 2000) == 1);
    assert(boundedTimingMs(40, 1, 2000) == 40);
    assert(boundedTimingMs(2000, 1, 2000) == 2000);
    assert(boundedTimingMs(2001, 1, 2000) == 2000);
    assert(boundedTimingMs(max, 1, 2000) == 2000);

    assert(boundedTimingMs(0, 10, 10000) == 10);
    assert(boundedTimingMs(10, 10, 10000) == 10);
    assert(boundedTimingMs(400, 10, 10000) == 400);
    assert(boundedTimingMs(10000, 10, 10000) == 10000);
    assert(boundedTimingMs(10001, 10, 10000) == 10000);
    assert(boundedTimingMs(max, 10, 10000) == 10000);
    return 0;
}
"""



def validate_form_contract(source: str) -> str:
    try:
        parser = extract_function(source, "bool parseBoundedTimingMs(")
        setup_portal = extract_function(source, "void setupPortal()")
    except AssertionError as exc:
        raise AssertionError(f"ESP32_TIMING_FORM_FAIL: {exc}") from exc

    required_parser_fragments = (
        "if (text == nullptr || result == nullptr || minimum > maximum || *text == '\\0') return false;",
        "for (const char *cursor = text; *cursor != '\\0'; ++cursor) {",
        "if (*cursor < '0' || *cursor > '9') return false;",
        "const uint32_t digit = static_cast<uint32_t>(*cursor - '0');",
        "if (value > (0xFFFFFFFFUL - digit) / 10UL) return false;",
        "value = value * 10UL + digit;",
        "if (value < minimum || value > maximum) return false;",
        "*result = static_cast<uint16_t>(value);",
        "return true;",
    )
    for fragment in required_parser_fragments:
        if fragment not in parser:
            raise AssertionError(
                "ESP32_TIMING_FORM_FAIL: strict decimal parser is missing "
                f"required guard: {fragment}"
            )

    range_check = parser.find("if (value < minimum || value > maximum) return false;")
    assignment = parser.find("*result = static_cast<uint16_t>(value);")
    if range_check < 0 or assignment < 0 or assignment < range_check:
        raise AssertionError(
            "ESP32_TIMING_FORM_FAIL: output must be assigned only after range validation"
        )

    # Locate the sole POST handler in masked code so comments cannot impersonate it.
    portal_code = mask_non_code(setup_portal)
    post_handlers = list(re.finditer(r"\bweb\.on\s*\(\s*[^,]*,\s*HTTP_POST\b", portal_code))
    if len(post_handlers) != 1:
        raise AssertionError("ESP32_TIMING_FORM_FAIL: expected exactly one setup POST handler")
    save_handler = setup_portal[post_handlers[0].start():]
    save_code = mask_non_code(save_handler)

    expected_calls = (
        ("debounce", "parseBoundedTimingMs(debounceText.c_str(), 1, 2000, &newDebounceMs)"),
        ("pulse-group", "parseBoundedTimingMs(pulseGroupText.c_str(), 10, 10000, &newPulseGroupMs)"),
    )
    call_positions = {}
    for label, call in expected_calls:
        position = save_code.find(call)
        if position < 0 or save_code.find(call, position + len(call)) >= 0:
            raise AssertionError(
                f"ESP32_TIMING_FORM_FAIL: {label} parser call must occur exactly once in executable code"
            )
        call_positions[label] = position

    verify_position = save_code.find("verifyWifi(newSsid,newPass)")
    mutate_position = save_code.find("Config candidate=cfg;")
    persist_position = save_code.find("saveConfig(candidate)")
    if not (
        0 <= call_positions["debounce"] < verify_position
        and 0 <= call_positions["pulse-group"] < verify_position
        and verify_position < mutate_position < persist_position
    ):
        raise AssertionError(
            "ESP32_TIMING_FORM_FAIL: both timing parsers must precede Wi-Fi verification, "
            "configuration mutation and persistence"
        )

    expected_fields = (
        ("debounce", '"db"'),
        ("pulse-group", '"pg"'),
    )
    form_field_positions = {}
    executable_arg_calls = list(re.finditer(r"\bweb\.arg\s*\([^)]*\)", save_code))
    for label, expected_key in expected_fields:
        matches = []
        for match in executable_arg_calls:
            original_call = save_handler[match.start():match.end()]
            if re.search(
                r"\bweb\.arg\s*\(\s*" + re.escape(expected_key) + r"\s*\)",
                original_call,
            ):
                matches.append(match)
        if len(matches) != 1:
            raise AssertionError(
                f"ESP32_TIMING_FORM_FAIL: {label} field must be read exactly once in executable code"
            )
        field_call = matches[0]
        if re.match(r"\s*\.toInt\s*\(", save_code[field_call.end():]):
            raise AssertionError(
                f"ESP32_TIMING_FORM_FAIL: {label} field must not use permissive String.toInt conversion"
            )
        form_field_positions[label] = field_call.start()

    if not (
        form_field_positions["debounce"] < call_positions["debounce"]
        and form_field_positions["pulse-group"] < call_positions["pulse-group"]
    ):
        raise AssertionError(
            "ESP32_TIMING_FORM_FAIL: both timing form fields must be read before their parser calls"
        )

    failure_path = save_code[min(call_positions.values()):verify_position]
    if "web.send(400" not in failure_path or "return;" not in failure_path:
        raise AssertionError(
            "ESP32_TIMING_FORM_FAIL: invalid timing input must return HTTP 400 before side effects"
        )
    if "candidate.coinDebounceMs=newDebounceMs;" not in save_code:
        raise AssertionError(
            "ESP32_TIMING_FORM_FAIL: validated debounce value is not staged in the candidate config"
        )
    if "candidate.pulseGroupMs=newPulseGroupMs;" not in save_code:
        raise AssertionError(
            "ESP32_TIMING_FORM_FAIL: validated pulse-group value is not staged in the candidate config"
        )
    return parser


def make_parser_harness(parser: str) -> str:
    return r"""
#include <cassert>
#include <cstdint>
""" + parser + r"""

int main() {
    uint16_t value = 777;

    assert(parseBoundedTimingMs("1", 1, 2000, &value) && value == 1);
    assert(parseBoundedTimingMs("40", 1, 2000, &value) && value == 40);
    assert(parseBoundedTimingMs("2000", 1, 2000, &value) && value == 2000);
    assert(parseBoundedTimingMs("00040", 1, 2000, &value) && value == 40);
    assert(parseBoundedTimingMs("10", 10, 10000, &value) && value == 10);
    assert(parseBoundedTimingMs("400", 10, 10000, &value) && value == 400);
    assert(parseBoundedTimingMs("10000", 10, 10000, &value) && value == 10000);

    value = 777;
    assert(!parseBoundedTimingMs("", 1, 2000, &value) && value == 777);
    assert(!parseBoundedTimingMs("0", 1, 2000, &value) && value == 777);
    assert(!parseBoundedTimingMs("2001", 1, 2000, &value) && value == 777);
    assert(!parseBoundedTimingMs("9", 10, 10000, &value) && value == 777);
    assert(!parseBoundedTimingMs("10001", 10, 10000, &value) && value == 777);
    assert(!parseBoundedTimingMs("-1", 1, 2000, &value) && value == 777);
    assert(!parseBoundedTimingMs("+1", 1, 2000, &value) && value == 777);
    assert(!parseBoundedTimingMs(" 40", 1, 2000, &value) && value == 777);
    assert(!parseBoundedTimingMs("40 ", 1, 2000, &value) && value == 777);
    assert(!parseBoundedTimingMs("40ms", 1, 2000, &value) && value == 777);
    // Colon maps to digit 10 if the decimal-only guard is removed; this makes the mutation observable.
    assert(!parseBoundedTimingMs("10:", 10, 10000, &value) && value == 777);
    assert(!parseBoundedTimingMs("40.0", 1, 2000, &value) && value == 777);
    assert(!parseBoundedTimingMs("4294967295", 1, 2000, &value) && value == 777);
    assert(!parseBoundedTimingMs("4294967296", 1, 2000, &value) && value == 777);
    assert(!parseBoundedTimingMs("4294967297", 1, 2000, &value) && value == 777);
    assert(!parseBoundedTimingMs("999999999999999999999999999999", 1, 2000, &value) && value == 777);
    assert(!parseBoundedTimingMs(nullptr, 1, 2000, &value) && value == 777);
    assert(!parseBoundedTimingMs("40", 1, 2000, nullptr));
    assert(!parseBoundedTimingMs("40", 2000, 1, &value) && value == 777);
    return 0;
}
"""



def validate_boot_fail_closed_contract(source: str) -> str:
    """Keep partial-NVS boot fail-closed before portal or network activity."""
    try:
        setup = extract_function(source, "void setup()")
        deny = extract_function(source, "void denyRemoteControl()")
    except AssertionError as exc:
        raise AssertionError(f"ESP32_BOOT_DENY_FAIL: {exc}") from exc

    setup_code = mask_non_code(setup)
    deny_code = mask_non_code(deny)
    ordered_calls = (
        ("loadConfig", r"\bloadConfig\s*\(\s*\)\s*;"),
        (
            "configureRuntimePins",
            r"\bconfigureRuntimePins\s*\(\s*runCoinPin\s*,\s*runRelayPin\s*,\s*runLedPin\s*\)\s*;",
        ),
        ("denyRemoteControl", r"\bdenyRemoteControl\s*\(\s*\)\s*;"),
        ("setupPortal", r"\bsetupPortal\s*\(\s*\)\s*;"),
        ("connectSta", r"\bconnectSta\s*\(\s*\)\s*;"),
    )
    positions = []
    for label, pattern in ordered_calls:
        matches = list(re.finditer(pattern, setup_code))
        if len(matches) != 1:
            raise AssertionError(
                f"ESP32_BOOT_DENY_FAIL: setup must call {label} exactly once"
            )
        positions.append(matches[0].start())
    if positions != sorted(positions):
        raise AssertionError(
            "ESP32_BOOT_DENY_FAIL: deny must follow safe pin configuration and precede portal/network work"
        )

    deny_requirements = (
        (r"\bcontrollerEnabled\s*=\s*false\s*;", "controller"),
        (r"\bcoinEnabled\s*=\s*false\s*;", "coin"),
        (r"\brelayEnabled\s*=\s*false\s*;", "relay"),
        (r"\bledEnabled\s*=\s*false\s*;", "LED"),
        (r"\binsertMode\s*=\s*false\s*;", "insert mode"),
        (r"\bactiveTarget\s*=\s*;", "active target"),
        (r"\bapplyOutputs\s*\(\s*\)\s*;", "physical outputs"),
    )
    for pattern, label in deny_requirements:
        if not re.search(pattern, deny_code):
            raise AssertionError(
                f"ESP32_BOOT_DENY_FAIL: denyRemoteControl must clear {label}"
            )

    deny_position = positions[2]
    before_deny = setup_code[:deny_position]
    if re.search(
        r"\b(?:controllerEnabled|coinEnabled|relayEnabled|ledEnabled|insertMode)\s*=\s*true\b",
        before_deny,
    ):
        raise AssertionError(
            "ESP32_BOOT_DENY_FAIL: setup enables a controller/output flag before deny"
        )
    if re.search(r"\bpost\s*\(", before_deny):
        raise AssertionError(
            "ESP32_BOOT_DENY_FAIL: network request occurs before startup deny"
        )
    return setup


def main() -> None:
    source = SKETCH.read_text(encoding="utf-8")
    helper = validate_source(source)
    parser = validate_form_contract(source)

    # Prove form-field reads cannot be satisfied by comment-only decoys.
    missing_field_reads = source.replace(
        '    const String debounceText=web.arg("db");\n    const String pulseGroupText=web.arg("pg");',
        '    const String debounceText="40";\n    const String pulseGroupText="400";',
        1,
    )
    if missing_field_reads == source:
        raise AssertionError("ESP32_TIMING_FORM_FAIL: form-field mutation anchor missing")
    missing_field_reads = missing_field_reads.replace(
        "    if(!verifyWifi(newSsid,newPass)){",
        '    // web.arg("db"); web.arg("pg");\n    if(!verifyWifi(newSsid,newPass)){',
        1,
    )
    expect_rejected(
        lambda: validate_form_contract(missing_field_reads),
        "FORM_FIELD_COMMENT_DECOY",
    )

    required_debounce = (
        'cfg.coinDebounceMs=boundedTimingMs(prefs.getUInt("debounce",40),1,2000);'
    )
    load_config = extract_function(source, "void loadConfig()")
    direct_cast_mutation = load_config.replace(
        required_debounce,
        'cfg.coinDebounceMs=(uint16_t)prefs.getUInt("debounce",40);',
        1,
    )
    if direct_cast_mutation == load_config:
        raise AssertionError(
            "ESP32_TIMING_BOUNDS_FAIL: direct-cast mutation anchor missing"
        )
    mutated_source = source.replace(load_config, direct_cast_mutation, 1)
    expect_rejected(
        lambda: validate_source(mutated_source),
        "DIRECT_NARROWING",
    )

    required_group = (
        'cfg.pulseGroupMs=boundedTimingMs(prefs.getUInt("groupms",400),10,10000);'
    )
    callsite_mutations = (
        (
            "DEBOUNCE_MIN_POLICY",
            required_debounce,
            required_debounce.replace(",1,2000)", ",0,2000)"),
        ),
        (
            "DEBOUNCE_MAX_POLICY",
            required_debounce,
            required_debounce.replace(",1,2000)", ",1,65535)"),
        ),
        (
            "GROUP_MIN_POLICY",
            required_group,
            required_group.replace(",10,10000)", ",0,10000)"),
        ),
        (
            "GROUP_MAX_POLICY",
            required_group,
            required_group.replace(",10,10000)", ",10,65535)"),
        ),
        (
            "DEBOUNCE_DEFAULT_POLICY",
            required_debounce,
            required_debounce.replace('"debounce",40', '"debounce",0'),
        ),
        (
            "GROUP_DEFAULT_POLICY",
            required_group,
            required_group.replace('"groupms",400', '"groupms",0'),
        ),
    )
    for label, original, mutated_call in callsite_mutations:
        if original not in load_config or mutated_call == original:
            raise AssertionError(
                f"ESP32_TIMING_BOUNDS_FAIL: {label} mutation anchor missing"
            )
        mutated_load_config = load_config.replace(original, mutated_call, 1)
        mutated_source = source.replace(load_config, mutated_load_config, 1)
        expect_rejected(
            lambda candidate=mutated_source: validate_source(candidate),
            label,
        )

    compile_and_run(
        make_harness(helper),
        True,
        "ESP32 persisted timing bounds",
    )

    upper_mutation = helper.replace(
        "if(raw>maximum) return maximum;",
        "if(raw>maximum) return (uint16_t)raw;",
        1,
    )
    if upper_mutation == helper:
        raise AssertionError(
            "ESP32_TIMING_BOUNDS_FAIL: upper-clamp mutation anchor missing"
        )
    compile_and_run(
        make_harness(upper_mutation),
        False,
        "ESP32 upper-overflow clamp mutation",
    )
    print("ESP32_TIMING_BOUNDS_UPPER_OVERFLOW_MUTATION_REJECTED")

    lower_mutation = helper.replace(
        "if(raw<minimum) return minimum;",
        "if(raw<minimum) return (uint16_t)raw;",
        1,
    )
    if lower_mutation == helper:
        raise AssertionError(
            "ESP32_TIMING_BOUNDS_FAIL: lower-clamp mutation anchor missing"
        )
    compile_and_run(
        make_harness(lower_mutation),
        False,
        "ESP32 lower-underflow clamp mutation",
    )
    print("ESP32_TIMING_BOUNDS_LOWER_UNDERFLOW_MUTATION_REJECTED")

    digit_guard = "if (*cursor < '0' || *cursor > '9') return false;"
    digit_mutation = parser.replace(digit_guard, "/* missing decimal-only guard */", 1)
    if digit_mutation == parser:
        raise AssertionError("ESP32_TIMING_FORM_FAIL: digit-guard mutation anchor missing")
    digit_source = source.replace(parser, digit_mutation, 1)
    expect_rejected(
        lambda: validate_form_contract(digit_source),
        "NON_DECIMAL_INPUT",
    )
    compile_and_run(
        make_parser_harness(digit_mutation),
        False,
        "ESP32 timing parser non-decimal mutation",
    )
    print("ESP32_TIMING_FORM_NON_DECIMAL_MUTATION_REJECTED")

    overflow_guard = "if (value > (0xFFFFFFFFUL - digit) / 10UL) return false;"
    overflow_mutation = parser.replace(overflow_guard, "/* missing uint32 overflow guard */", 1)
    if overflow_mutation == parser:
        raise AssertionError("ESP32_TIMING_FORM_FAIL: overflow-guard mutation anchor missing")
    overflow_source = source.replace(parser, overflow_mutation, 1)
    expect_rejected(
        lambda: validate_form_contract(overflow_source),
        "UINT32_OVERFLOW",
    )
    compile_and_run(
        make_parser_harness(overflow_mutation),
        False,
        "ESP32 timing parser uint32 overflow mutation",
    )
    print("ESP32_TIMING_FORM_UINT32_OVERFLOW_MUTATION_REJECTED")

    null_guard = "if (text == nullptr || result == nullptr || minimum > maximum || *text == '\\0') return false;"
    missing_text_guard = parser.replace(
        null_guard,
        "if (result == nullptr || minimum > maximum || *text == '\\0') return false;",
        1,
    )
    if missing_text_guard == parser:
        raise AssertionError("ESP32_TIMING_FORM_FAIL: null-text guard mutation anchor missing")
    missing_text_source = source.replace(parser, missing_text_guard, 1)
    expect_rejected(
        lambda: validate_form_contract(missing_text_source),
        "NULL_TEXT_GUARD",
    )
    compile_and_run(
        make_parser_harness(missing_text_guard),
        False,
        "ESP32 timing parser null-text guard mutation",
    )
    print("ESP32_TIMING_FORM_NULL_TEXT_GUARD_MUTATION_REJECTED")

    missing_result_guard = parser.replace(
        null_guard,
        "if (text == nullptr || minimum > maximum || *text == '\\0') return false;",
        1,
    )
    if missing_result_guard == parser:
        raise AssertionError("ESP32_TIMING_FORM_FAIL: null-result guard mutation anchor missing")
    missing_result_source = source.replace(parser, missing_result_guard, 1)
    expect_rejected(
        lambda: validate_form_contract(missing_result_source),
        "NULL_RESULT_GUARD",
    )
    compile_and_run(
        make_parser_harness(missing_result_guard),
        False,
        "ESP32 timing parser null-result guard mutation",
    )
    print("ESP32_TIMING_FORM_NULL_RESULT_GUARD_MUTATION_REJECTED")

    unsafe_minimum = source.replace(
        "parseBoundedTimingMs(debounceText.c_str(), 1, 2000, &newDebounceMs)",
        "parseBoundedTimingMs(debounceText.c_str(), 0, 2000, &newDebounceMs)",
        1,
    )
    expect_rejected(
        lambda: validate_form_contract(unsafe_minimum),
        "DEBOUNCE_FORM_MINIMUM",
    )

    # Regress a late pulse-group parser hidden by a comment decoy before Wi-Fi verification.
    late_pulse_source = source.replace(
        " ||\n        !parseBoundedTimingMs(pulseGroupText.c_str(), 10, 10000, &newPulseGroupMs)",
        "",
        1,
    )
    if late_pulse_source == source:
        raise AssertionError("ESP32_TIMING_FORM_FAIL: late pulse parser mutation anchor missing")
    late_pulse_source = late_pulse_source.replace(
        "if(!verifyWifi(newSsid,newPass)){",
        "// parseBoundedTimingMs(pulseGroupText.c_str(), 10, 10000, &newPulseGroupMs)\n    if(!verifyWifi(newSsid,newPass)){",
        1,
    )
    late_pulse_source = late_pulse_source.replace(
        "    Config candidate=cfg;",
        "    if (!parseBoundedTimingMs(pulseGroupText.c_str(), 10, 10000, &newPulseGroupMs)) { web.send(400,\"text/plain\",\"invalid\"); return; }\n    Config candidate=cfg;",
        1,
    )
    expect_rejected(
        lambda: validate_form_contract(late_pulse_source),
        "PULSE_GROUP_VALIDATION_AFTER_WIFI",
    )
    print("ESP32_TIMING_FORM_PULSE_VALIDATION_ORDER_MUTATION_REJECTED")
    compile_and_run(make_parser_harness(parser), True, "ESP32 timing form parser")
    print("ESP32_TIMING_FORM_PARSER_PASS strict decimal, range and overflow cases")
    print("ESP32_TIMING_BOUNDS_PASS 12 boundary/overflow cases")

    save_function = validate_save_config_contract(source)
    compile_and_run(
        make_save_config_harness(save_function),
        True,
        "ESP32 Preferences save failure handling",
    )
    print("ESP32_CONFIG_SAVE_FAILURE_INJECTION_PASS 13 NVS write failure points")

    validate_boot_fail_closed_contract(source)
    setup = extract_function(source, "void setup()")
    deny_anchor = re.compile(
        r"  denyRemoteControl\(\);\r?\n"
        r"(?P<capture>  if\s*\(\s*!runtimePinConfigValid\s*\)\s*\{\r?\n"
        r"    failClosedCoinCapture\([^)]*\);\r?\n"
        r"  \}\s*else if\s*\(\s*!coinPulseCapture\.begin\([^;]*\)\s*\)\s*\{\r?\n"
        r"    failClosedCoinCapture\([^)]*\);\r?\n"
        r"  \}\r?\n)?"
        r"  setupPortal\(\); connectSta\(\);"
    )
    removed_deny, removed_count = deny_anchor.subn(
        lambda match: f"{match.group('capture') or ''}  setupPortal(); connectSta();",
        setup,
        count=1,
    )
    if removed_count != 1:
        raise AssertionError("ESP32_BOOT_DENY_FAIL: removal mutation anchor missing")
    expect_rejected(
        lambda: validate_boot_fail_closed_contract(source.replace(setup, removed_deny, 1)),
        "BOOT_DENY_REMOVED",
    )
    late_deny, late_count = deny_anchor.subn(
        lambda match: f"{match.group('capture') or ''}  setupPortal(); connectSta();\n  denyRemoteControl();",
        setup,
        count=1,
    )
    if late_count != 1:
        raise AssertionError("ESP32_BOOT_DENY_FAIL: late-deny mutation anchor missing")
    expect_rejected(
        lambda: validate_boot_fail_closed_contract(source.replace(setup, late_deny, 1)),
        "BOOT_DENY_AFTER_NETWORK",
    )
    deny = extract_function(source, "void denyRemoteControl()")
    unsafe_deny = deny.replace("  coinEnabled=false;", "  coinEnabled=true;", 1)
    if unsafe_deny == deny:
        raise AssertionError("ESP32_BOOT_DENY_FAIL: coin-enable mutation anchor missing")
    expect_rejected(
        lambda: validate_boot_fail_closed_contract(source.replace(deny, unsafe_deny, 1)),
        "BOOT_COIN_REENABLE",
    )
    print("ESP32_BOOT_FAIL_CLOSED_PARTIAL_NVS_MUTATIONS_REJECTED 3/3")


def validate_save_config_contract(source: str) -> str:
    try:
        save = extract_function(source, "bool saveConfig(const Config &candidate)")
        setup_portal = extract_function(source, "void setupPortal()")
    except AssertionError as exc:
        raise AssertionError(f"ESP32_CONFIG_SAVE_FAIL: {exc}") from exc

    save_code = mask_non_code(save)
    if "cfg." in save_code:
        raise AssertionError(
            "ESP32_CONFIG_SAVE_FAIL: persistence must read only the staged candidate, never mutate active cfg"
        )
    expected_writes = (
        ("ssid", "putString", "candidate.ssid"),
        ("pass", "putString", "candidate.pass"),
        ("server", "putString", "candidate.server"),
        ("key", "putString", "candidate.key"),
        ("id", "putString", "candidate.id"),
        ("coinpin", "putInt", "candidate.coinPin"),
        ("ledpin", "putInt", "candidate.insertLedPin"),
        ("relaypin", "putInt", "candidate.relayPin"),
        ("coinlow", "putBool", "candidate.coinActiveLow"),
        ("relayhi", "putBool", "candidate.relayActiveHigh"),
        ("ledhi", "putBool", "candidate.ledActiveHigh"),
        ("debounce", "putUInt", "candidate.coinDebounceMs"),
        ("groupms", "putUInt", "candidate.pulseGroupMs"),
    )
    positions = []
    for key, method, field in expected_writes:
        pattern = (
            rf"if\s*\(\s*prefs\.{method}\s*\(\s*[^,]+,\s*"
            rf"{re.escape(field)}\s*\)\s*==\s*0\s*\)\s*return\s+false\s*;"
        )
        matches = list(re.finditer(pattern, save_code))
        if len(matches) != 1:
            raise AssertionError(
                f"ESP32_CONFIG_SAVE_FAIL: {key} NVS write must fail closed on a zero-byte result"
            )
        snippet = save[matches[0].start():matches[0].end()]
        if f'"{key}"' not in snippet:
            raise AssertionError(
                f"ESP32_CONFIG_SAVE_FAIL: {key} write must retain its exact Preferences key"
            )
        positions.append(matches[0].start())

    all_writes = list(re.finditer(r"\bprefs\.put(?:String|Int|Bool|UInt)\s*\(", save_code))
    if len(all_writes) != len(expected_writes):
        raise AssertionError(
            "ESP32_CONFIG_SAVE_FAIL: saveConfig must contain exactly the 13 reviewed NVS writes"
        )
    success = re.search(r"\breturn\s+true\s*;", save_code)
    if success is None or success.start() <= max(positions):
        raise AssertionError(
            "ESP32_CONFIG_SAVE_FAIL: success may be returned only after every checked NVS write"
        )

    portal_code = mask_non_code(setup_portal)
    post_handlers = list(
        re.finditer(r"\bweb\.on\s*\(\s*[^,]*,\s*HTTP_POST\b", portal_code)
    )
    if len(post_handlers) != 1:
        raise AssertionError(
            "ESP32_CONFIG_SAVE_FAIL: expected exactly one setup POST handler"
        )
    save_handler = setup_portal[post_handlers[0].start():]
    handler_code = mask_non_code(save_handler)
    guarded_calls = list(
        re.finditer(r"\bif\s*\(\s*!\s*saveConfig\s*\(\s*candidate\s*\)\s*\)\s*\{", handler_code)
    )
    if len(guarded_calls) != 1 or len(re.findall(r"\bsaveConfig\s*\(\s*candidate\s*\)", handler_code)) != 1:
        raise AssertionError(
            "ESP32_CONFIG_SAVE_FAIL: setup POST must have one guarded candidate save call"
        )
    guard_start = guarded_calls[0].start()
    error_send = handler_code.find("web.send(500", guard_start)
    error_return = handler_code.find("return;", error_send)
    success_send = handler_code.find("web.send(200", error_return)
    restart = handler_code.find("ESP.restart()", success_send)
    if not (guard_start < error_send < error_return < success_send < restart):
        raise AssertionError(
            "ESP32_CONFIG_SAVE_FAIL: failed NVS save must return HTTP 500 before success or reboot"
        )
    failure_branch = save_handler[guard_start:error_return + len("return;")]
    if "NVS write failed" not in failure_branch or "partially updated" not in failure_branch:
        raise AssertionError(
            "ESP32_CONFIG_SAVE_FAIL: error response must disclose possible partial NVS writes"
        )
    if "ESP.restart" in failure_branch or "cfg=candidate;" in failure_branch:
        raise AssertionError(
            "ESP32_CONFIG_SAVE_FAIL: failed NVS save must not reboot or activate the candidate config"
        )
    for required in (
        "denyRemoteControl();",
        "WiFi.disconnect();",
        "WiFi.begin(cfg.ssid.c_str(),cfg.pass.c_str());",
        "startSetupAp();",
        "Previous in-memory settings were retained",
        "partially updated",
    ):
        if required not in failure_branch:
            raise AssertionError(
                "ESP32_CONFIG_SAVE_FAIL: failure must retain active cfg, reassert deny, and restore the previous network/AP"
            )
    candidate_commit = handler_code.find("cfg=candidate;", error_return)
    if not (error_return < candidate_commit < success_send):
        raise AssertionError(
            "ESP32_CONFIG_SAVE_FAIL: candidate config may become active only after persistence succeeds"
        )
    if len(re.findall(r"\bcfg\s*=\s*candidate\s*;", handler_code)) != 1:
        raise AssertionError(
            "ESP32_CONFIG_SAVE_FAIL: setup POST must activate the candidate exactly once after save success"
        )
    return save


def make_save_config_harness(save: str) -> str:
    return r"""
#include <cassert>
#include <cstddef>
#include <cstdint>
#include <string>

using String = std::string;

struct Config {
    String ssid = "ssid";
    String pass = "pass";
    String server = "10.0.0.1";
    String key = "key";
    String id = "vendo-01";
    int coinPin = 27;
    int insertLedPin = 2;
    int relayPin = 26;
    bool coinActiveLow = true;
    bool relayActiveHigh = true;
    bool ledActiveHigh = true;
    uint16_t coinDebounceMs = 40;
    uint16_t pulseGroupMs = 400;
};

struct MockPreferences {
    int failAt;
    int calls;
    explicit MockPreferences(int fail_at = -1) : failAt(fail_at), calls(0) {}
    std::size_t result() {
        const int index = calls++;
        return index == failAt ? 0U : 1U;
    }
    std::size_t putString(const char *, const String &) { return result(); }
    std::size_t putInt(const char *, int) { return result(); }
    std::size_t putBool(const char *, bool) { return result(); }
    std::size_t putUInt(const char *, uint32_t) { return result(); }
};

Config cfg;
Config candidate;
MockPreferences prefs;

void assertActiveConfigUnchanged() {
    assert(cfg.ssid == "ssid");
    assert(cfg.pass == "pass");
    assert(cfg.server == "10.0.0.1");
    assert(cfg.key == "key");
    assert(cfg.id == "vendo-01");
    assert(cfg.coinPin == 27);
    assert(cfg.insertLedPin == 2);
    assert(cfg.relayPin == 26);
    assert(cfg.coinActiveLow);
    assert(cfg.relayActiveHigh);
    assert(cfg.ledActiveHigh);
    assert(cfg.coinDebounceMs == 40);
    assert(cfg.pulseGroupMs == 400);
}
""" + save + r"""

int main() {
    candidate.ssid = "candidate-ssid";
    candidate.pass = "candidate-pass";
    candidate.server = "192.0.2.10";
    candidate.key = "candidate-key";
    candidate.id = "candidate-vendo";
    candidate.coinPin = 33;
    candidate.insertLedPin = 4;
    candidate.relayPin = 25;
    candidate.coinActiveLow = false;
    candidate.relayActiveHigh = false;
    candidate.ledActiveHigh = false;
    candidate.coinDebounceMs = 100;
    candidate.pulseGroupMs = 800;

    for (int failure = 0; failure < 13; ++failure) {
        prefs = MockPreferences(failure);
        assert(!saveConfig(candidate));
        assert(prefs.calls == failure + 1);
        assertActiveConfigUnchanged();
    }

    prefs = MockPreferences(-1);
    assert(saveConfig(candidate));
    assert(prefs.calls == 13);
    assertActiveConfigUnchanged();
    return 0;
}
"""

if __name__ == "__main__":
    main()

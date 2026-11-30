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


def main() -> None:
    source = SKETCH.read_text(encoding="utf-8")
    helper = validate_source(source)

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
    print("ESP32_TIMING_BOUNDS_PASS 12 boundary/overflow cases")


if __name__ == "__main__":
    main()

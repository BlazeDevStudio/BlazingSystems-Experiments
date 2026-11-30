#!/usr/bin/env python3
"""Source-linked model of ESP32 Preferences multi-key partial commits.

This is deliberately a host-only hazard model. It reads the actual saveConfig()
and loadConfig() bodies, then models each successful Preferences key write as
individually durable before the next call. It does NOT emulate ESP-IDF NVS flash
internals, prove torn-write behavior, or claim hardware power-cut acceptance.

The purpose is to make the current 13-key, sequential configuration save
semantics explicit before any storage-schema change is proposed or integrated.
"""

from pathlib import Path
import re

from firmware_source_extract import extract_function, mask_non_code


ROOT = Path(__file__).resolve().parents[2]
SKETCH = ROOT / "esp32/BlazePwifiVendo32/BlazePwifiVendo32.ino"

SAVE_WRITE = re.compile(
    r"\bif\s*\(\s*prefs\.(?P<method>putString|putInt|putBool|putUInt)"
    r"\s*\(\s*[^,]*,\s*candidate\.(?P<field>[A-Za-z_]\w*)\s*\)"
    r"\s*==\s*0\s*\)\s*return\s+false\s*;"
)
ALL_PUTS = re.compile(r"\bprefs\.put(?:String|Int|Bool|UInt)\s*\(")
LOAD_READ = re.compile(
    r"\bprefs\.(?P<method>getString|getInt|getBool|getUInt)\s*"
    r"\(\s*[^,]*,"
)
GET_FOR_PUT = {
    "putString": "getString",
    "putInt": "getInt",
    "putBool": "getBool",
    "putUInt": "getUInt",
}


def reject(message: str) -> None:
    raise AssertionError(f"ESP32_NVS_PARTIAL_COMMIT_FAIL: {message}")


def parse_save_writes(save_config: str):
    masked = mask_non_code(save_config)
    matches = list(SAVE_WRITE.finditer(masked))
    all_puts = list(ALL_PUTS.finditer(masked))
    if len(matches) != 13 or len(all_puts) != 13:
        reject(
            "expected exactly 13 independently checked Preferences writes; "
            f"guarded={len(matches)} all_puts={len(all_puts)}"
        )

    writes = []
    for match in matches:
        original_span = save_config[match.start():match.end()]
        key_match = re.search(r'"([^"]+)"', original_span)
        if not key_match:
            reject("a Preferences write key could not be recovered from its source span")
        writes.append(
            {
                "method": match.group("method"),
                "key": key_match.group(1),
                "field": match.group("field"),
            }
        )

    keys = [write["key"] for write in writes]
    fields = [write["field"] for write in writes]
    if len(set(keys)) != len(keys):
        reject("saveConfig writes a key more than once")
    if len(set(fields)) != len(fields):
        reject("saveConfig writes a candidate field more than once")
    return writes


def parse_load_reads(load_config: str):
    masked = mask_non_code(load_config)
    reads = {}
    for match in LOAD_READ.finditer(masked):
        original_span = load_config[match.start():]
        key_match = re.search(r'"([^"]+)"', original_span)
        if not key_match:
            reject("a Preferences read key could not be recovered from its source span")
        key = key_match.group(1)
        if key in reads:
            reject(f"loadConfig reads key {key!r} more than once")
        reads[key] = match.group("method")
    return reads


def validate_source(source: str):
    try:
        save_config = extract_function(
            source, "bool saveConfig(const Config &candidate)"
        )
        load_config = extract_function(source, "void loadConfig()")
    except AssertionError as exc:
        reject(str(exc))

    writes = parse_save_writes(save_config)
    reads = parse_load_reads(load_config)
    for write in writes:
        expected_getter = GET_FOR_PUT[write["method"]]
        actual_getter = reads.get(write["key"])
        if actual_getter != expected_getter:
            reject(
                f"key {write['key']!r} must be read by {expected_getter}; "
                f"found {actual_getter!r}"
            )
    return writes


def classify(values, old_values, new_values):
    old_count = sum(values[key] == old_values[key] for key in old_values)
    new_count = sum(values[key] == new_values[key] for key in new_values)
    if old_count == len(values):
        return "old"
    if new_count == len(values):
        return "new"
    if old_count and new_count:
        return "mixed"
    return "unexpected"


def simulate_reboot_after(writes, completed_writes, old_values, new_values):
    """Model a reboot after N individually durable key writes."""
    persisted = dict(old_values)
    for write in writes[:completed_writes]:
        key = write["key"]
        persisted[key] = new_values[key]
    # loadConfig reads the persisted key set after reboot.
    return {write["key"]: persisted[write["key"]] for write in writes}


def expect_rejected(callback, label: str) -> None:
    try:
        callback()
    except AssertionError:
        print(f"ESP32_NVS_{label}_MUTATION_REJECTED")
        return
    reject(f"{label} mutation was accepted")


def main() -> None:
    source = SKETCH.read_text(encoding="utf-8")
    writes = validate_source(source)
    keys = [write["key"] for write in writes]

    old_values = {write["key"]: f"old:{write['field']}" for write in writes}
    new_values = {write["key"]: f"new:{write['field']}" for write in writes}

    # A failure at write index 0 leaves the old record untouched. A failure
    # after any of the first 12 successful writes leaves a mixed key set.
    mixed_failures = 0
    for failed_write in range(len(writes)):
        rebooted = simulate_reboot_after(
            writes, failed_write, old_values, new_values
        )
        state = classify(rebooted, old_values, new_values)
        if failed_write == 0 and state != "old":
            reject("failure before the first write must preserve the old model")
        elif 0 < failed_write < len(writes):
            if state != "mixed":
                reject(
                    f"failure at write {failed_write + 1} did not expose mixed state"
                )
            mixed_failures += 1

    before = simulate_reboot_after(writes, 0, old_values, new_values)
    after = simulate_reboot_after(writes, len(writes), old_values, new_values)
    if classify(before, old_values, new_values) != "old":
        reject("pre-save reboot must load the old model")
    if classify(after, old_values, new_values) != "new":
        reject("successful save must load the complete candidate model")
    if mixed_failures != len(writes) - 1:
        reject(
            f"expected {len(writes) - 1} mixed interruption states; "
            f"found {mixed_failures}"
        )

    # Lexical negative controls: comments cannot add fake writes, and removing
    # one real write must invalidate the source contract.
    save_config = extract_function(
        source, "bool saveConfig(const Config &candidate)"
    )
    comment_decoy = save_config.replace(
        "{",
        '{\n  // prefs.putString("decoy",candidate.decoy)==0) return false;\n',
        1,
    )
    decoy_source = source.replace(save_config, comment_decoy, 1)
    if validate_source(decoy_source) != writes:
        reject("comment-only Preferences decoy changed the parsed write set")

    missing_write, removed_count = re.subn(
        r'(?m)^[ \t]*if\(prefs\.putString\("id",candidate\.id\)==0\) return false;\r?\n',
        "",
        save_config,
        count=1,
    )
    if removed_count != 1:
        reject("missing-write mutation anchor was not found")
    missing_source = source.replace(save_config, missing_write, 1)
    expect_rejected(lambda: validate_source(missing_source), "MISSING_WRITE")

    # A dynamic read key must not be inferred from a later default string.
    load_config = extract_function(source, "void loadConfig()")
    nonliteral_load, replaced = re.subn(
        r'(?m)^(\\s*cfg\\.ssid\\s*=\\s*)prefs\\.getString\\("ssid",""\\);',
        r'\\1prefs.getString(configKey,"ssid");',
        load_config,
        count=1,
    )
    if replaced != 1:
        reject("nonliteral-read-key mutation anchor was not found")
    nonliteral_source = source.replace(load_config, nonliteral_load, 1)
    expect_rejected(lambda: validate_source(nonliteral_source), "NONLITERAL_READ_KEY")

    print(f"ESP32_NVS_CONFIG_SOURCE_CONTRACT_PASS keys={len(keys)}")
    print(
        "ESP32_NVS_PARTIAL_COMMIT_MODEL_REPRODUCED "
        f"writes={len(writes)} failure_points={len(writes)} "
        f"mixed_reboots={mixed_failures}"
    )
    print("ESP32_NVS_COMMENT_DECOY_IGNORED")
    print("ESP32_NVS_LAB_PASS MODEL_ONLY=1 HARDWARE_ACCEPTANCE=NOT_TESTED")


if __name__ == "__main__":
    main()

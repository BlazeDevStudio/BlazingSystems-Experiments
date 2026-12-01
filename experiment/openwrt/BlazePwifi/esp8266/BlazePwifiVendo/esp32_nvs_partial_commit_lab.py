#!/usr/bin/env python3
"""Source-linked host model of ESP32 Preferences partial commits.

This runner owns board-source discovery, deterministic scenarios, mutation
injection, and concise reporting. Parsing and model rules live in the adjacent
contract module so maintainers can debug each concern independently.

Host-only: not ESP-IDF NVS emulation and not physical power-cut evidence.
"""
from pathlib import Path
import re

from firmware_source_extract import extract_function
from esp32_nvs_partial_commit_contract import (
    classify,
    expect_rejected,
    reject,
    simulate_reboot_after,
    validate_boot_config_persistence,
    validate_source,
)


ROOT = Path(__file__).resolve().parents[2]
SKETCH = ROOT / "esp32/BlazePwifiVendo32/BlazePwifiVendo32.ino"


def main() -> None:
    source = SKETCH.read_text(encoding="utf-8")
    writes = validate_source(source)
    load_config = extract_function(source, "bool loadConfig()")
    validate_boot_config_persistence(source, load_config)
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

    # A nonliteral first argument must not be inferred from a later default
    # string. The old parser incorrectly treated the default "ssid" as the key.
    load_config = extract_function(source, "void loadConfig()")
    old_read = 'cfg.ssid=prefs.getString("ssid","");'
    new_read = 'cfg.ssid=prefs.getString(configKey,"ssid");'
    if old_read not in load_config:
        reject("nonliteral-read-key mutation anchor was not found")
    nonliteral_load = load_config.replace(old_read, new_read, 1)
    nonliteral_source = source.replace(load_config, nonliteral_load, 1)
    expect_rejected(
        lambda: validate_source(nonliteral_source),
        "NONLITERAL_READ_KEY",
    )

    # Boot-time NVS failure injection: neither an unavailable namespace nor an
    # unpersisted generated AP credential may start the setup network.
    load_config = extract_function(source, "bool loadConfig()")
    unchecked_begin = load_config.replace(
        'if(!prefs.begin("blazevendo",false)) return false;',
        'prefs.begin("blazevendo",false);',
        1,
    )
    if unchecked_begin == load_config:
        reject("Preferences.begin failure mutation anchor was not found")
    expect_rejected(
        lambda: validate_source(source.replace(load_config, unchecked_begin, 1)),
        "BEGIN_FAILURE_IGNORED",
    )

    unchecked_ap_write = load_config.replace(
        'if(prefs.putString("appass",cfg.apPass)!=cfg.apPass.length()){',
        'if(false){',
        1,
    )
    if unchecked_ap_write == load_config:
        reject("AP-password persistence mutation anchor was not found")
    expect_rejected(
        lambda: validate_source(source.replace(load_config, unchecked_ap_write, 1)),
        "AP_PASSWORD_WRITE_IGNORED",
    )

    start_ap = extract_function(source, "void startSetupAp()")
    no_ap_guard = start_ap.replace(
        'if(!configStorageReady || cfg.apPass.length()<8) return;',
        '(void)0;',
        1,
    )
    if no_ap_guard == start_ap:
        reject("setup AP readiness guard mutation anchor was not found")
    expect_rejected(
        lambda: validate_source(source.replace(start_ap, no_ap_guard, 1)),
        "SETUP_AP_WITHOUT_DURABLE_CREDENTIAL",
    )

    loop = extract_function(source, "void loop()")
    no_loop_guard = loop.replace(
        'if(!configStorageReady){ delay(2); return; }',
        '(void)0;',
        1,
    )
    if no_loop_guard == loop:
        reject("loop readiness guard mutation anchor was not found")
    expect_rejected(
        lambda: validate_source(source.replace(loop, no_loop_guard, 1)),
        "LOOP_WITHOUT_CONFIG_STORAGE",
    )

    print("ESP32_NVS_BOOT_CONFIG_PERSISTENCE_GUARD_PASS")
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

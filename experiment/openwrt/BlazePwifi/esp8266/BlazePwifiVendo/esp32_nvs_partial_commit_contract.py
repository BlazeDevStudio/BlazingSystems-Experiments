"""Source contract and deterministic reboot model for ESP32 Preferences.

Kept separate from the CLI runner so the source rules and state model can be
reviewed independently from filesystem discovery and reporting.
"""
import re

from firmware_source_extract import extract_function, mask_non_code


SAVE_WRITE = re.compile(
    r"\bif\s*\(\s*prefs\.(?P<method>putString|putInt|putBool|putUInt)"
    r"\s*\((?P<key_expr>[^,]*),\s*candidate\.(?P<field>[A-Za-z_]\w*)\s*\)"
    r"\s*==\s*0\s*\)\s*return\s+false\s*;"
)
ALL_PUTS = re.compile(r"\bprefs\.put(?:String|Int|Bool|UInt)\s*\(")
LOAD_READ = re.compile(
    r"\bprefs\.(?P<method>getString|getInt|getBool|getUInt)\s*"
    r"\((?P<key_expr>[^,]*),"
)
GET_FOR_PUT = {
    "putString": "getString",
    "putInt": "getInt",
    "putBool": "getBool",
    "putUInt": "getUInt",
}


def reject(message: str) -> None:
    raise AssertionError(f"ESP32_NVS_PARTIAL_COMMIT_FAIL: {message}")


def literal_key(expression: str, context: str) -> str:
    """Require the first Preferences argument to be a plain string literal."""
    match = re.fullmatch(r'\s*"([^"\\]*)"\s*', expression)
    if not match or not match.group(1):
        reject(f"{context} Preferences key must be a non-empty string literal")
    return match.group(1)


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
        key_expression = save_config[match.start("key_expr"):match.end("key_expr")]
        key = literal_key(key_expression, "saveConfig")
        writes.append(
            {
                "method": match.group("method"),
                "key": key,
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
        key_expression = load_config[match.start("key_expr"):match.end("key_expr")]
        key = literal_key(key_expression, "loadConfig")
        if key in reads:
            reject(f"loadConfig reads key {key!r} more than once")
        reads[key] = match.group("method")
    return reads


def validate_boot_config_persistence(source: str, load_config: str) -> None:
    """Require boot-time NVS setup credentials to be durably available or denied."""
    load_masked = mask_non_code(load_config)
    if not re.search(
        r"if\s*\(\s*!\s*prefs\.begin\s*\([^)]*\)\s*\)\s*return\s+false\s*;",
        load_masked,
    ):
        reject("loadConfig must fail closed when Preferences.begin fails")

    if not re.search(
        r"if\s*\(\s*prefs\.putString\s*\([^)]*\)\s*!=\s*cfg\.apPass\.length\s*\(\s*\)\s*\)"
        r"\s*\{[^}]*prefs\.end\s*\(\s*\)\s*;[^}]*return\s+false\s*;[^}]*\}",
        load_masked,
        re.S,
    ):
        reject("generated AP password must be fully persisted or loadConfig must fail")

    source_masked = mask_non_code(source)
    if not re.search(r"\bbool\s+configStorageReady\s*=\s*false\s*;", source_masked):
        reject("configuration storage readiness must default to false")

    for signature, label, guard in (
        (
            "void startSetupAp()",
            "startSetupAp",
            r"if\s*\(\s*!\s*configStorageReady\s*\|\|\s*cfg\.apPass\.length\s*\(\s*\)\s*<\s*8\s*\)\s*return\s*;",
        ),
        (
            "void setupPortal()",
            "setupPortal",
            r"if\s*\(\s*!\s*configStorageReady\s*\|\|\s*cfg\.apPass\.length\s*\(\s*\)\s*<\s*8\s*\)\s*return\s*;",
        ),
        (
            "void connectSta()",
            "connectSta",
            r"if\s*\(\s*!\s*configStorageReady\s*\|\|\s*cfg\.ssid\.isEmpty\s*\(\s*\)\s*\)\s*return\s*;",
        ),
    ):
        try:
            body = mask_non_code(extract_function(source, signature))
        except AssertionError as exc:
            reject(str(exc))
        if not re.search(r"\{\s*" + guard, body):
            reject(f"{label} must deny startup when configuration storage is unavailable")

    try:
        setup = mask_non_code(extract_function(source, "void setup()"))
        loop = mask_non_code(extract_function(source, "void loop()"))
    except AssertionError as exc:
        reject(str(exc))

    if not re.search(r"configStorageReady\s*=\s*loadConfig\s*\(\s*\)\s*;", setup):
        reject("setup must retain the loadConfig result")
    if not re.search(
        r"denyRemoteControl\s*\(\s*\)\s*;\s*"
        r"if\s*\(\s*!\s*configStorageReady\s*\)\s*\{[^}]*return\s*;\s*\}\s*"
        r"[\s\S]*?setupPortal\s*\(\s*\)\s*;\s*connectSta\s*\(\s*\)\s*;",
        setup,
        re.S,
    ):
        reject("setup must deny outputs and stop before AP/STA startup on NVS failure")
    if not re.search(
        r"\{\s*if\s*\(\s*!\s*configStorageReady\s*\)\s*\{\s*"
        r"delay\s*\(\s*2\s*\)\s*;\s*return\s*;\s*\}\s*",
        loop,
        re.S,
    ):
        reject("loop must remain inert while boot configuration storage is unavailable")


def validate_source(source: str):
    try:
        save_config = extract_function(
            source, "bool saveConfig(const Config &candidate)"
        )
        load_config = extract_function(source, "bool loadConfig()")
    except AssertionError as exc:
        reject(str(exc))

    validate_boot_config_persistence(source, load_config)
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

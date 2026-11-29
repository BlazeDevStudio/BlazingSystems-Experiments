"""Board-specific remote-config deny cases and suite orchestration."""
from pathlib import Path
import re

from firmware_source_extract import extract_function, has_empty_string_assignment, mask_non_code
from remote_config_deny_lab_contract import assert_source_contract
from remote_config_deny_lab_harness import compile_and_run, harness

BLAZEPWIFI = Path(__file__).resolve().parents[2]
SKETCHES = {
    "ESP8266": BLAZEPWIFI / "esp8266/BlazePwifiVendo/BlazePwifiVendo.ino",
    "ESP32": BLAZEPWIFI / "esp32/BlazePwifiVendo32/BlazePwifiVendo32.ino",
}


def verify_board(board: str, path: Path) -> None:
    source = path.read_text(encoding="utf-8")
    assert_source_contract(source, board)
    write_fn = extract_function(source, "void writeLogical(")
    outputs_fn = extract_function(source, "void applyOutputs()")
    deny_fn = extract_function(source, "void denyRemoteControl()")
    apply_fn = extract_function(source, "void applyRemoteConfig(")

    required = (
        "controllerEnabled=false;",
        "coinEnabled=false;",
        "relayEnabled=false;",
        "ledEnabled=false;",
        "insertMode=false;",
        "applyOutputs();",
    )
    compact_deny = re.sub(r"\s+", "", mask_non_code(deny_fn))
    for token in required:
        if token not in compact_deny:
            raise AssertionError(f"{board}: deny function missing {token}")
    if not has_empty_string_assignment(deny_fn, "activeTarget"):
        raise AssertionError(f"{board}: active target is not cleared")

    safe = harness(write_fn, outputs_fn, deny_fn, apply_fn)
    compile_and_run(safe, True, f"{board} deny-only response handling")
    masked_apply = mask_non_code(apply_fn)
    mutation_at = masked_apply.find("denyRemoteControl();")
    if mutation_at < 0:
        raise AssertionError(f"{board}: deny-call mutation anchor missing")
    mutated_apply = apply_fn[:mutation_at] + "(void)response;" + apply_fn[mutation_at + len("denyRemoteControl();"):]
    mutated = harness(write_fn, outputs_fn, deny_fn, mutated_apply)
    compile_and_run(mutated, False, f"{board} missing-deny mutation")
    print(f"REMOTE_CONFIG_DENY_PASS {board}")
    print(f"REMOTE_CONFIG_MISSING_DENY_MUTATION_REJECTED {board}")


def main() -> None:
    for board, path in SKETCHES.items():
        if not path.is_file():
            raise SystemExit(f"missing sketch: {path}")
        verify_board(board, path)
    print("REMOTE_CONFIG_DENY_SIMULATED_ONLY=1")
    print("PHYSICAL_RELAY_ACCEPTANCE=0")
    print("PHYSICAL_POWER_CUT_ACCEPTANCE=0")

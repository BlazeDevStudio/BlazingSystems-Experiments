#!/usr/bin/env python3
"""Hardware-owned deny-only controller transport and pending-disposition contract."""
from pathlib import Path
import re

from firmware_source_extract import extract_function, has_empty_string_assignment, mask_non_code

BLAZEPWIFI = Path(__file__).resolve().parents[2]
SKETCHES = {
    "ESP8266": BLAZEPWIFI / "esp8266/BlazePwifiVendo/BlazePwifiVendo.ino",
    "ESP32": BLAZEPWIFI / "esp32/BlazePwifiVendo32/BlazePwifiVendo32.ino",
}


def extract_block(source: str, open_at: int) -> str:
    depth = 0
    for position in range(open_at, len(source)):
        if source[position] == "{":
            depth += 1
        elif source[position] == "}":
            depth -= 1
            if depth == 0:
                return source[open_at:position + 1]
    raise AssertionError("unclosed source block")


def replace_function(source: str, signature: str, old: str, new: str, board: str, label: str) -> str:
    original = extract_function(source, signature)
    if old not in original:
        raise AssertionError(f"{board}: mutation anchor missing for {label}")
    changed = original.replace(old, new, 1)
    if changed == original:
        raise AssertionError(f"{board}: mutation did not change {label}")
    return source.replace(original, changed, 1)


def assert_deny_only_controller(source: str, board: str) -> None:
    code = mask_non_code(source)
    if not re.search(r"\bstatic\s+constexpr\s+bool\s+kControllerReceiptDispositionEnabled\s*=\s*false\s*;", code):
        raise AssertionError(f"{board}: receipt/disposition authority must remain compile-time false")

    post_raw = extract_function(source, "String post(")
    post_code = mask_non_code(post_raw)
    allow = re.search(
        r'if\s*\(\s*strcmp\s*\(\s*action\.c_str\(\)\s*,\s*"register"\s*\)\s*!=\s*0\s*&&\s*strcmp\s*\(\s*action\.c_str\(\)\s*,\s*"poll"\s*\)\s*!=\s*0\s*\)\s*\{',
        post_raw,
    )
    if allow is None or post_code[allow.start():allow.start() + 2] != "if":
        raise AssertionError(f"{board}: controller transport must allow register/poll only")
    allow_end = post_code.find("}", allow.start())
    if allow_end < 0 or not re.search(r"\breturn\s*;", post_code[allow.start():allow_end]):
        raise AssertionError(f"{board}: disallowed action must return before HTTP")
    network = (post_code.find("WiFi.status()"), post_code.find("h.begin("), post_code.find("h.POST("))
    if not (allow.start() < network[0] < network[1] < network[2]):
        raise AssertionError(f"{board}: action allowlist must precede network side effects")

    clear_raw = extract_function(source, "bool clearPending(")
    clear_code = mask_non_code(clear_raw)
    clear_gate = re.search(r"if\s*\(\s*!\s*kControllerReceiptDispositionEnabled\s*\)\s*\{", clear_code)
    if clear_gate is None:
        raise AssertionError(f"{board}: pending clear helper must fail closed before commit/abandon")
    clear_end = clear_code.find("}", clear_gate.start())
    if clear_end < 0 or not re.search(r"\breturn\s+false\s*;", clear_code[clear_gate.start():clear_end]):
        raise AssertionError(f"{board}: pending clear helper must return false while authority is disabled")
    guard_body = clear_code[clear_gate.end():clear_end]
    if re.sub(r"\s+", "", guard_body) != "returnfalse;":
        raise AssertionError(f"{board}: disabled pending-clear guard must have no sequence or persistence side effects")
    for token in ("bp_pending_sequence_commit", "bp_pending_sequence_abandon"):
        if token not in clear_code[clear_end:]:
            raise AssertionError(f"{board}: pending sequence primitive missing after hold gate")

    loop_raw = extract_function(source, "void loop()")
    loop_code = mask_non_code(loop_raw)
    coin_call = re.search(r'\bpost\s*\(\s*"coin"\s*,', loop_raw)
    if coin_call is None or loop_code[coin_call.start():coin_call.start() + 4] != "post":
        raise AssertionError(f"{board}: expected one guarded coin callsite for source-level deny verification")
    branch = re.search(r"if\s*\(\s*kControllerReceiptDispositionEnabled\s*&&", loop_code)
    if branch is None:
        raise AssertionError(f"{board}: pending coin branch must be gated by disabled receipt authority")
    open_brace = loop_code.find("{", branch.end())
    if open_brace < 0:
        raise AssertionError(f"{board}: pending coin branch body missing")
    branch_block = extract_block(loop_code, open_brace)
    if not (open_brace <= coin_call.start() < open_brace + len(branch_block)):
        raise AssertionError(f"{board}: coin callsite is outside the compile-time-disabled branch")
    clear_calls = [
        m for m in re.finditer(r"\bclearPending\s*\(\s*(?:true|false)\s*\)", loop_raw)
        if loop_code[m.start():m.start() + len("clearPending")] == "clearPending"
    ]
    if len(clear_calls) != 2 or any(not (open_brace <= m.start() < open_brace + len(branch_block)) for m in clear_calls):
        raise AssertionError(f"{board}: both clear dispositions must remain inside the disabled branch")
    if len(re.findall(r"\bclearPending\s*\(", code)) != 3:
        raise AssertionError(f"{board}: unexpected pending-clear callsite outside helper/disabled branch")

    action_calls = []
    for match in re.finditer(r'\bpost\s*\(\s*"([^"]+)"', source):
        if code[match.start():match.start() + 4] == "post":
            action_calls.append(match.group(1))
    if sorted(action_calls) != ["coin", "poll", "register"]:
        raise AssertionError(f"{board}: unexpected controller action callsites: {action_calls}")

    deny_raw = extract_function(source, "void denyRemoteControl()")
    deny = mask_non_code(deny_raw)
    for flag in ("controllerEnabled", "coinEnabled", "relayEnabled", "ledEnabled", "insertMode"):
        if not re.search(rf"\b{flag}\s*=\s*false\s*;", deny):
            raise AssertionError(f"{board}: denyRemoteControl must force {flag}=false")
    if not has_empty_string_assignment(deny_raw, "activeTarget") or "applyOutputs();" not in deny:
        raise AssertionError(f"{board}: denyRemoteControl must clear target and apply outputs")

    apply_remote = mask_non_code(extract_function(source, "void applyRemoteConfig("))
    if "denyRemoteControl();" not in apply_remote:
        raise AssertionError(f"{board}: remote config must remain deny-only")
    if re.search(r"\b(?:jsonInt|jsonBool|cfg\.|controllerEnabled\s*=|coinEnabled\s*=|relayEnabled\s*=|ledEnabled\s*=|insertMode\s*=)", apply_remote):
        raise AssertionError(f"{board}: remote response must not change admission/configuration")
    if len(re.findall(r"\bapplyRemoteConfig\s*\(", code)) != 1:
        raise AssertionError(f"{board}: register/poll must not apply remote configuration")

    connect_raw = extract_function(source, "void connectSta()")
    connect_code = mask_non_code(connect_raw)
    register = re.search(r'\bpost\s*\(\s*"register"\s*\)', connect_raw)
    if register is None or connect_code[register.start():register.start() + 4] != "post":
        raise AssertionError(f"{board}: register discovery call missing")
    if connect_code.find("denyRemoteControl();", register.end()) < 0:
        raise AssertionError(f"{board}: registration must leave outputs denied")

    poll = re.search(r'\bpost\s*\(\s*"poll"\s*\)', loop_raw)
    if poll is None or loop_code[poll.start():poll.start() + 4] != "post":
        raise AssertionError(f"{board}: deny-only poll missing")
    pre = loop_code.rfind("denyRemoteControl();", 0, poll.start())
    post = loop_code.find("denyRemoteControl();", poll.end())
    drain = loop_code.find("processCapturedCoinPulses();", post + 1)
    if not (0 <= pre < poll.start() < post < drain):
        raise AssertionError(f"{board}: poll must be bracketed by denial and followed by pulse drain")
    if re.search(r"\bapplyRemoteConfig\s*\(", loop_code):
        raise AssertionError(f"{board}: poll response must not authorize configuration")


def expect_rejected(label: str, mutant: str, board: str) -> None:
    try:
        assert_deny_only_controller(mutant, board)
    except AssertionError:
        print(f"CONTROLLER_DENY_MUTATION_REJECTED {board} {label}")
        return
    raise AssertionError(f"{board}: unsafe mutation was accepted: {label}")


def verify_mutations(source: str, board: str) -> int:
    expect_rejected("receipt-disposition-enabled", source.replace("kControllerReceiptDispositionEnabled=false;", "kControllerReceiptDispositionEnabled=true;", 1), board)
    expect_rejected("coin-branch-gate-removed", source.replace("if(kControllerReceiptDispositionEnabled && controllerEnabled", "if(controllerEnabled", 1), board)
    expect_rejected("clear-helper-gate-removed", replace_function(source, "bool clearPending(", "if(!kControllerReceiptDispositionEnabled){", "if(false){", board, "clear-helper-gate-removed"), board)
    expect_rejected("clear-helper-side-effect-before-deny-return", replace_function(source, "bool clearPending(", "if(!kControllerReceiptDispositionEnabled){", "if(!kControllerReceiptDispositionEnabled){bp_pending_sequence_abandon(&pendingSequenceState);", board, "clear-helper-side-effect-before-deny-return"), board)
    expect_rejected("clear-helper-deny-return-weakened", replace_function(source, "bool clearPending(", "return false;", "return true;", board, "clear-helper-deny-return-weakened"), board)
    expect_rejected("transport-coin-allowed", replace_function(source, "String post(", 'strcmp(action.c_str(),"poll")!=0', 'strcmp(action.c_str(),"poll")!=0 && strcmp(action.c_str(),"coin")!=0', board, "transport-coin-allowed"), board)
    expect_rejected("transport-allowlist-removed", replace_function(source, "String post(", 'if(strcmp(action.c_str(),"register")!=0 && strcmp(action.c_str(),"poll")!=0){', "if(false){", board, "transport-allowlist-removed"), board)
    expect_rejected("deny-coin-enabled", replace_function(source, "void denyRemoteControl()", "coinEnabled=false;", "coinEnabled=true;", board, "deny-coin-enabled"), board)
    expect_rejected("deny-relay-enabled", replace_function(source, "void denyRemoteControl()", "relayEnabled=false;", "relayEnabled=true;", board, "deny-relay-enabled"), board)
    expect_rejected("deny-target-not-cleared", replace_function(source, "void denyRemoteControl()", 'activeTarget="";', "activeTarget=activeTarget;", board, "deny-target-not-cleared"), board)
    expect_rejected("deny-target-comment-spoof", replace_function(source, "void denyRemoteControl()", 'activeTarget="";', '// activeTarget="";', board, "deny-target-comment-spoof"), board)
    expect_rejected("remote-config-no-deny", replace_function(source, "void applyRemoteConfig(", "denyRemoteControl();", "(void)0;", board, "remote-config-no-deny"), board)
    loop = extract_function(source, "void loop()")
    expect_rejected("poll-response-applied", source.replace(loop, loop.replace('(void)post("poll");', '(void)post("poll");\n      applyRemoteConfig(String());', 1), 1), board)
    expect_rejected("clear-call-outside-disabled-branch", source.replace(loop, loop.replace("if(setupApOn", "clearPending(true);\n  if(setupApOn", 1), 1), board)
    return 14


def main() -> int:
    count = 0
    for board, path in SKETCHES.items():
        source = path.read_text(encoding="utf-8")
        assert_deny_only_controller(source, board)
        count += verify_mutations(source, board)
    print("CONTROLLER_DENY_SOURCE_PASS boards=2 receipt_disposition=DISABLED transport=register,poll-only pending_clear=GUARDED")
    print(f"CONTROLLER_DENY_MUTATIONS_REJECTED cases={count}")
    print("COIN_DISPATCH_AUTHORITY_HOLD_PASS MODEL_ONLY=1 HARDWARE_ACCEPTANCE=NOT_TESTED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

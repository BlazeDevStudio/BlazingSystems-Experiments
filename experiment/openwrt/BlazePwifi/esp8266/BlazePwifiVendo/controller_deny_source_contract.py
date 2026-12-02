#!/usr/bin/env python3
"""Source-linked Hardware contract for deny-only controller dispatch.

This is a firmware-owned host lab. It does not authorize positive poll,
configuration, coin receipt, retry, credit, relay, or journal-clear behavior.
"""
from pathlib import Path
import re

from firmware_source_extract import extract_function, mask_non_code

BLAZEPWIFI = Path(__file__).resolve().parents[2]
SKETCHES = {
    "ESP8266": BLAZEPWIFI / "esp8266/BlazePwifiVendo/BlazePwifiVendo.ino",
    "ESP32": BLAZEPWIFI / "esp32/BlazePwifiVendo32/BlazePwifiVendo32.ino",
}


def _replace_function(source: str, signature: str, old: str, new: str, board: str, label: str) -> str:
    original = extract_function(source, signature)
    if old not in original:
        raise AssertionError(f"{board}: mutation anchor missing for {label}")
    mutated = original.replace(old, new, 1)
    if mutated == original:
        raise AssertionError(f"{board}: mutation did not change {label}")
    return source.replace(original, mutated, 1)


def assert_deny_only_controller(source: str, board: str) -> None:
    source_mask = mask_non_code(source)

    post = extract_function(source, "String post(")
    post_mask = mask_non_code(post)
    guard = re.search(
        r'if\s*\(\s*action\s*!=\s*"register"\s*&&\s*action\s*!=\s*"poll"\s*\)\s*\{',
        post,
    )
    if guard is None or post_mask[guard.start():guard.start() + 2] != "if":
        raise AssertionError(f"{board}: transport must allow only register and poll actions")
    guard_end = post_mask.find("}", guard.start())
    if guard_end < 0 or not re.search(r"\breturn\s*;", post_mask[guard.start():guard_end]):
        raise AssertionError(f"{board}: disallowed controller actions must return before network dispatch")
    network_positions = (
        post_mask.find("WiFi.status()"),
        post_mask.find("h.begin("),
        post_mask.find("h.POST("),
    )
    if not (guard.start() < network_positions[0] < network_positions[1] < network_positions[2]):
        raise AssertionError(f"{board}: action allowlist must precede Wi-Fi, HTTP setup and POST")

    action_calls = []
    for match in re.finditer(r'\bpost\s*\(\s*"([^"]+)"', source):
        if source_mask[match.start():match.start() + 4] == "post":
            action_calls.append(match.group(1))
    if sorted(action_calls) != ["poll", "register"]:
        raise AssertionError(f"{board}: only discovery register and deny-only poll calls are allowed; got {action_calls}")

    if re.search(r"\bclearPending\s*\(", source_mask):
        raise AssertionError(f"{board}: no response path may clear or abandon pending evidence")
    if re.search(r"\blastSend\b", source_mask):
        raise AssertionError(f"{board}: automatic coin retry state must remain absent")

    deny_raw = extract_function(source, "void denyRemoteControl()")
    deny = mask_non_code(deny_raw)
    for flag in ("controllerEnabled", "coinEnabled", "relayEnabled", "ledEnabled", "insertMode"):
        if not re.search(rf"\b{flag}\s*=\s*false\s*;", deny):
            raise AssertionError(f"{board}: denyRemoteControl must force {flag}=false")
    if not re.search(r'\bactiveTarget\s*=\s*""\s*;', deny_raw):
        raise AssertionError(f"{board}: denyRemoteControl must clear the active target")
    if "applyOutputs();" not in deny:
        raise AssertionError(f"{board}: denyRemoteControl must immediately apply logical outputs")

    apply_remote = mask_non_code(extract_function(source, "void applyRemoteConfig("))
    if "denyRemoteControl();" not in apply_remote:
        raise AssertionError(f"{board}: unapproved remote configuration must remain deny-only")
    if re.search(
        r"\b(?:jsonInt|jsonBool|cfg\.|controllerEnabled\s*=|coinEnabled\s*=|relayEnabled\s*=|ledEnabled\s*=|insertMode\s*=)",
        apply_remote,
    ):
        raise AssertionError(f"{board}: remote response must not mutate controller configuration or admission")
    if len(re.findall(r"\bapplyRemoteConfig\s*\(", source_mask)) != 1:
        raise AssertionError(f"{board}: register/poll must not invoke the remote-config helper")

    connect = extract_function(source, "void connectSta()")
    connect_mask = mask_non_code(connect)
    register = re.search(r'\bpost\s*\(\s*"register"\s*\)', connect)
    if register is None or connect_mask[register.start():register.start() + 4] != "post":
        raise AssertionError(f"{board}: STA registration must remain discovery-only")
    if connect_mask.find("denyRemoteControl();", register.end()) < 0:
        raise AssertionError(f"{board}: registration must leave controller outputs denied")

    loop = extract_function(source, "void loop()")
    loop_mask = mask_non_code(loop)
    poll = re.search(r'\bpost\s*\(\s*"poll"\s*\)', loop)
    if poll is None or loop_mask[poll.start():poll.start() + 4] != "post":
        raise AssertionError(f"{board}: idle loop must retain only the deny-only poll")
    pre_deny = loop_mask.rfind("denyRemoteControl();", 0, poll.start())
    post_deny = loop_mask.find("denyRemoteControl();", poll.end())
    process_after = loop_mask.find("processCapturedCoinPulses();", post_deny + 1)
    if not (0 <= pre_deny < poll.start() < post_deny < process_after):
        raise AssertionError(f"{board}: poll must be bracketed by output denial and followed by pulse processing")
    if re.search(r"\bapplyRemoteConfig\s*\(", loop_mask):
        raise AssertionError(f"{board}: poll response must not authorize remote configuration")


def expect_rejected(label: str, mutant: str, board: str) -> None:
    try:
        assert_deny_only_controller(mutant, board)
    except AssertionError:
        print(f"CONTROLLER_DENY_MUTATION_REJECTED {board} {label}")
        return
    raise AssertionError(f"{board}: unsafe controller mutation was accepted: {label}")


def verify_mutations(source: str, board: str) -> int:
    allow_coin = _replace_function(
        source,
        "String post(",
        'action!="register" && action!="poll"',
        'action!="register" && action!="poll" && action!="coin"',
        board,
        "post-allowlist-adds-coin",
    )
    expect_rejected("post-allowlist-adds-coin", allow_coin, board)

    remove_allowlist = _replace_function(
        source,
        "String post(",
        'if(action!="register" && action!="poll"){',
        "if(false){",
        board,
        "post-allowlist-removed",
    )
    expect_rejected("post-allowlist-removed", remove_allowlist, board)

    loop = extract_function(source, "void loop()")
    if "if(setupApOn" not in loop:
        raise AssertionError(f"{board}: coin-dispatch mutation anchor missing")
    coin_post = loop.replace('if(setupApOn', '(void)post("coin");\n  if(setupApOn', 1)
    expect_rejected("coin-post-restored", source.replace(loop, coin_post, 1), board)

    clear_helper = source.replace(
        "void applyOutputs(){",
        "void clearPending(){ return; }\n\nvoid applyOutputs(){",
        1,
    )
    if clear_helper == source:
        raise AssertionError(f"{board}: pending-clear helper mutation anchor missing")
    expect_rejected("pending-clear-helper-restored", clear_helper, board)

    expect_rejected(
        "deny-coin-enabled",
        _replace_function(source, "void denyRemoteControl()", "coinEnabled=false;", "coinEnabled=true;", board, "deny-coin-enabled"),
        board,
    )
    expect_rejected(
        "deny-relay-enabled",
        _replace_function(source, "void denyRemoteControl()", "relayEnabled=false;", "relayEnabled=true;", board, "deny-relay-enabled"),
        board,
    )
    expect_rejected(
        "deny-target-not-cleared",
        _replace_function(source, "void denyRemoteControl()", 'activeTarget="";', "activeTarget=activeTarget;", board, "deny-target-not-cleared"),
        board,
    )
    expect_rejected(
        "remote-config-no-deny",
        _replace_function(source, "void applyRemoteConfig(", "denyRemoteControl();", "(void)0;", board, "remote-config-no-deny"),
        board,
    )

    poll_response = loop.replace('(void)post("poll");', '(void)post("poll");\n      applyRemoteConfig(String());', 1)
    expect_rejected("poll-response-applied", source.replace(loop, poll_response, 1), board)

    raw_clear = loop.replace('(void)post("poll");', '(void)post("poll");\n      clearPending();', 1)
    expect_rejected("raw-response-clear-restored", source.replace(loop, raw_clear, 1), board)
    return 10


def main() -> int:
    mutation_count = 0
    for board, path in SKETCHES.items():
        source = path.read_text(encoding="utf-8")
        assert_deny_only_controller(source, board)
        mutation_count += verify_mutations(source, board)
    print("CONTROLLER_DENY_SOURCE_PASS boards=2 transport=register,poll coin_post=DENIED pending_clear=ABSENT")
    print(f"CONTROLLER_DENY_MUTATIONS_REJECTED cases={mutation_count}")
    print("COIN_DISPATCH_AUTHORITY_HOLD_PASS MODEL_ONLY=1 HARDWARE_ACCEPTANCE=NOT_TESTED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

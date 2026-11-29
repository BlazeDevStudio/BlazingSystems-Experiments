"""Board-specific poll-intake cases and mutation suite orchestration."""
from pathlib import Path
import re

from firmware_source_extract import extract_function, has_empty_string_assignment, mask_non_code
from poll_preflight_inhibit_lab_contract import (
    _coin_post_matches,
    _poll_call_matches,
    poll_guard_locations,
    startup_guard_location,
)
from poll_preflight_inhibit_lab_harness import compile_and_run, compile_blocking_poll_and_run


BLAZEPWIFI = Path(__file__).resolve().parents[2]
SKETCHES = {
    "ESP8266": BLAZEPWIFI / "esp8266/BlazePwifiVendo/BlazePwifiVendo.ino",
    "ESP32": BLAZEPWIFI / "esp32/BlazePwifiVendo32/BlazePwifiVendo32.ino",
}


def remove_first_code_token(source: str, token: str) -> str:
    masked = mask_non_code(source)
    start = masked.find(token)
    if start < 0:
        raise AssertionError(f"missing code token for mutation: {token}")
    return source[:start] + source[start + len(token):]

def expect_poll_guard_mutation_rejected(
    name: str,
    loop: str,
    pattern: str,
    replacement: str,
    label: str,
    expected_fragment: str,
):
    mutated, count = re.subn(pattern, replacement, loop, count=1)
    if count != 1:
        raise AssertionError(f"{name}: could not create {label} mutation")
    try:
        poll_guard_locations(mutated)
    except AssertionError as exc:
        if expected_fragment not in str(exc):
            raise AssertionError(
                f"{name}: {label} mutation failed for an unexpected reason: {exc}"
            ) from exc
    else:
        raise AssertionError(f"{name}: {label} mutation was not rejected")
    print(f"POLL_GUARD_CONTROL_FLOW_MUTATION_REJECTED {name} {label}")

def verify_board(name: str, path: Path):
    source = path.read_text(encoding="utf-8")
    masked_source = mask_non_code(source)
    if len(re.findall(r"clearPending\s*\(", masked_source)) != 1:
        raise AssertionError(f"{name}: clearPending must remain definition-only until authenticated receipt approval")
    if _coin_post_matches(source):
        raise AssertionError(f"{name}: automatic coin POST must remain absent from firmware")
    loop, poll_block, pre_guard, poll_at, post_guard = poll_guard_locations(source)
    if not (pre_guard < poll_at < post_guard):
        raise AssertionError(f"{name}: invalid poll guard order")

    startup_guard_location(source)
    print(f"STARTUP_DENY_ORDER_PASS {name}")

    setup = extract_function(source, "void setup()")
    startup_without_deny = setup.replace("denyRemoteControl();", "", 1)
    if startup_without_deny == setup:
        raise AssertionError(f"{name}: startup deny mutation anchor missing")
    startup_without_deny_source = source.replace(setup, startup_without_deny, 1)
    try:
        startup_guard_location(startup_without_deny_source)
    except AssertionError as exc:
        if "startup:" not in str(exc):
            raise AssertionError(
                f"{name}: missing startup deny mutation failed unexpectedly: {exc}"
            ) from exc
    else:
        raise AssertionError(f"{name}: missing startup deny mutation was not rejected")
    print(f"STARTUP_DENY_MISSING_MUTATION_REJECTED {name}")

    startup_conditional = setup.replace(
        "denyRemoteControl();",
        "if (WiFi.status() == WL_CONNECTED) denyRemoteControl();",
        1,
    )
    if startup_conditional == setup:
        raise AssertionError(f"{name}: conditional startup deny mutation anchor missing")
    startup_conditional_source = source.replace(setup, startup_conditional, 1)
    try:
        startup_guard_location(startup_conditional_source)
    except AssertionError as exc:
        if "unconditional standalone statement" not in str(exc):
            raise AssertionError(
                f"{name}: conditional startup deny mutation failed unexpectedly: {exc}"
            ) from exc
    else:
        raise AssertionError(f"{name}: conditional startup deny mutation was not rejected")
    print(f"STARTUP_DENY_CONDITIONAL_MUTATION_REJECTED {name}")

    startup_late = setup.replace("denyRemoteControl();", "", 1)
    startup_late = startup_late.replace(
        "connectSta();", "connectSta(); denyRemoteControl();", 1
    )
    if startup_late == setup:
        raise AssertionError(f"{name}: late startup deny mutation anchor missing")
    startup_late_source = source.replace(setup, startup_late, 1)
    try:
        startup_guard_location(startup_late_source)
    except AssertionError as exc:
        if "deny must follow pin configuration" not in str(exc):
            raise AssertionError(
                f"{name}: late startup deny mutation failed unexpectedly: {exc}"
            ) from exc
    else:
        raise AssertionError(f"{name}: late startup deny mutation was not rejected")
    print(f"STARTUP_DENY_LATE_MUTATION_REJECTED {name}")

    apply_fn = extract_function(source, "void applyOutputs()")
    deny_fn = extract_function(source, "void denyRemoteControl()")

    # A function-like macro inserted after the deny function but before loop()
    # rewrites both deny callsites to a no-op after preprocessing. The source
    # contract must reject this even though the lexical call tokens remain.
    macro_mutated_source = source.replace(
        "void loop()",
        "#define denyRemoteControl() ((void)0)\nvoid loop()",
        1,
    )
    if macro_mutated_source == source:
        raise AssertionError(f"{name}: deny macro mutation anchor missing")
    try:
        poll_guard_locations(macro_mutated_source)
    except AssertionError as exc:
        if "denyRemoteControl must not be macro-defined or undefined" not in str(exc):
            raise AssertionError(
                f"{name}: deny macro mutation failed for an unexpected reason: {exc}"
            ) from exc
    else:
        raise AssertionError(
            f"{name}: denyRemoteControl macro override mutation was not rejected"
        )
    print(f"POLL_GUARD_MACRO_OVERRIDE_MUTATION_REJECTED {name}")

    # RED fixture: a function-like applyOutputs macro defined after the real
    # function body but before denyRemoteControl() rewrites its OFF call to a
    # no-op. The source contract must reject this on both boards.
    apply_macro_mutated_source = source.replace(
        "void denyRemoteControl(){",
        "#define applyOutputs() ((void)0)\nvoid denyRemoteControl(){",
        1,
    )
    if apply_macro_mutated_source == source:
        raise AssertionError(f"{name}: applyOutputs macro mutation anchor missing")
    try:
        poll_guard_locations(apply_macro_mutated_source)
    except AssertionError as exc:
        if "applyOutputs" not in str(exc):
            raise AssertionError(
                f"{name}: applyOutputs macro mutation failed for an unexpected reason: {exc}"
            ) from exc
    else:
        raise AssertionError(
            f"{name}: applyOutputs macro override mutation was not rejected"
        )
    print(f"POLL_GUARD_APPLY_OUTPUTS_MACRO_MUTATION_REJECTED {name}")

    # RED fixture: a function-like digitalRead macro can turn every active-low
    # coin sample into HIGH, silently hiding a physical pulse while the lexical
    # digitalRead(runCoinPin) call remains present in loop().
    digital_read_macro_mutated_source = source.replace(
        "void loop()",
        "#define digitalRead(pin) HIGH\nvoid loop()",
        1,
    )
    if digital_read_macro_mutated_source == source:
        raise AssertionError(f"{name}: digitalRead macro mutation anchor missing")
    try:
        poll_guard_locations(digital_read_macro_mutated_source)
    except AssertionError as exc:
        if "digitalRead" not in str(exc):
            raise AssertionError(
                f"{name}: digitalRead macro mutation failed for an unexpected reason: {exc}"
            ) from exc
    else:
        raise AssertionError(
            f"{name}: digitalRead macro override mutation was not rejected"
        )
    print(f"POLL_GUARD_DIGITALREAD_MACRO_OVERRIDE_MUTATION_REJECTED {name}")

    # Compile the extracted functions with applyOutputs neutralized only while
    # denyRemoteControl() is defined, then restore the real function for main().
    macro_neutralized_deny_fn = (
        "#define applyOutputs() ((void)0)\n"
        + deny_fn
        + "\n#undef applyOutputs\n"
    )
    compile_blocking_poll_and_run(
        apply_fn,
        macro_neutralized_deny_fn,
        poll_block,
        False,
        f"{name} macro-neutralized applyOutputs during blocking wait",
        expected_exit_code=19,
    )

    # Independently prove that the same preprocessor override leaves the
    # source-extracted relay/admission state unsafe during the blocking wait.
    macro_mutated_poll_block = poll_block.replace(
        "denyRemoteControl();",
        "#define denyRemoteControl() ((void)0)\n        denyRemoteControl();",
        1,
    )
    if macro_mutated_poll_block == poll_block:
        raise AssertionError(f"{name}: runtime deny macro mutation anchor missing")
    compile_blocking_poll_and_run(
        apply_fn, deny_fn, macro_mutated_poll_block, False,
        f"{name} macro-neutralized deny during blocking wait",
        expected_exit_code=19,
    )
    deny_code = mask_non_code(deny_fn)
    apply_code = mask_non_code(apply_fn)
    required = (
        "controllerEnabled=false;",
        "coinEnabled=false;",
        "relayEnabled=false;",
        "insertMode=false;",
        "applyOutputs();",
    )
    for token in required:
        if token not in deny_code:
            raise AssertionError(f"{name}: denyRemoteControl missing {token!r}")
    if not has_empty_string_assignment(deny_fn, "activeTarget"):
        raise AssertionError(f"{name}: denyRemoteControl does not clear active target")
    if "bool accepting=controllerEnabled && coinEnabled && insertMode && fsReady && !pendingReady;" not in apply_code:
        raise AssertionError(f"{name}: relay acceptance predicate changed unexpectedly")
    if "if(relayEnabled)" not in apply_code or "writeLogical(runRelayPin,false,runRelayActiveHigh)" not in apply_code:
        raise AssertionError(f"{name}: relay-off GPIO branch is not explicit")

    compile_and_run(apply_fn, deny_fn, True, f"{name} safe pre-poll state")
    compile_blocking_poll_and_run(
        apply_fn, deny_fn, poll_block, True, f"{name} actual blocking poll wait"
    )

    # Failure injection: removing the pre-poll deny must leave an energized
    # relay visible to the 3500 ms wait model and be rejected.
    mutated_poll_block = poll_block.replace("denyRemoteControl();", "", 1)
    if mutated_poll_block == poll_block:
        raise AssertionError(f"{name}: pre-poll deny mutation anchor missing")
    compile_blocking_poll_and_run(
        apply_fn, deny_fn, mutated_poll_block, False,
        f"{name} missing pre-poll deny during blocking wait",
        expected_exit_code=19,
    )

    # Failure injection: the relay OFF branch must use relay polarity even
    # when the LED has the opposite active level.
    mutated_apply = apply_fn.replace(
        "writeLogical(runRelayPin,false,runRelayActiveHigh)",
        "writeLogical(runRelayPin,false,runLedActiveHigh)",
        1,
    )
    if mutated_apply == apply_fn:
        raise AssertionError(f"{name}: relay OFF polarity mutation anchor missing")
    compile_blocking_poll_and_run(
        mutated_apply, deny_fn, poll_block, False,
        f"{name} relay OFF borrows LED polarity during blocking wait",
        expected_exit_code=19,
    )

    # Repeat the relay-polarity mutation against the startup/safe-state harness.
    # The blocking harness above checks the same defect during the 3500 ms poll;
    # this simpler case pins the pre-poll OFF-state failure independently.
    mutated_relay_polarity = apply_fn.replace(
        "writeLogical(runRelayPin,false,runRelayActiveHigh)",
        "writeLogical(runRelayPin,false,runLedActiveHigh)",
        1,
    )
    if mutated_relay_polarity == apply_fn:
        raise AssertionError(f"{name}: relay OFF polarity mutation anchor missing")
    compile_and_run(
        mutated_relay_polarity, deny_fn, False,
        f"{name} relay OFF incorrectly borrows LED polarity",
        expected_exit_code=12,
    )

    # The status LED is independent too; its OFF write must not borrow relay polarity.
    mutated_led_polarity = apply_fn.replace(
        "writeLogical(runLedPin,false,runLedActiveHigh)",
        "writeLogical(runLedPin,false,runRelayActiveHigh)",
        1,
    )
    if mutated_led_polarity == apply_fn:
        raise AssertionError(f"{name}: LED OFF polarity mutation anchor missing")
    compile_and_run(
        mutated_led_polarity, deny_fn, False,
        f"{name} LED OFF incorrectly borrows relay polarity",
        expected_exit_code=12,
    )

    # Failure injection: remove all four actuation-deny assignments. The
    # source-extracted GPIO model must detect that the relay stays energized.
    mutated_deny = deny_fn
    for token in ("controllerEnabled=false;", "coinEnabled=false;",
                  "relayEnabled=false;", "insertMode=false;"):
        mutated_deny = remove_first_code_token(mutated_deny, token)
    compile_and_run(
        apply_fn, mutated_deny, False, f"{name} deny-state mutation",
        expected_exit_code=11,
    )

    # Failure injection: remove the pre-poll guard while retaining the
    # post-poll guard. The source-order assertion must reject this regression.
    mutated_loop = loop
    loop_start = mutated_loop.find("void loop()")
    pre_guard_global = loop_start + mask_non_code(mutated_loop[loop_start:]).find("denyRemoteControl();")
    if pre_guard_global < loop_start:
        raise AssertionError(f"{name}: pre-poll guard not found for mutation")
    mutated_loop = mutated_loop[:pre_guard_global] + mutated_loop[pre_guard_global + len("denyRemoteControl();"):]
    try:
        poll_guard_locations(mutated_loop)
    except AssertionError:
        pass
    else:
        raise AssertionError(f"{name}: missing pre-poll guard mutation was not rejected")


    # Failure injection: a deny call nested under a false condition must not
    # satisfy the pre-poll guard requirement.
    expect_poll_guard_mutation_rejected(
        name, loop,
        r"denyRemoteControl\(\);\s*\(void\)post\(\"poll\"\);",
        'if (false) { denyRemoteControl(); }\n    (void)post("poll");',
        "braced conditional pre-poll guard",
        "pre-poll: deny guard must be an unconditional standalone statement",
    )
    expect_poll_guard_mutation_rejected(
        name, loop,
        r"denyRemoteControl\(\);\s*\(void\)post\(\"poll\"\);",
        'if (false) denyRemoteControl();\n    (void)post("poll");',
        "unbraced conditional pre-poll guard",
        "pre-poll: deny guard must be an unconditional standalone statement",
    )
    # Failure injection: a conditional post-poll deny or an early return must
    # not allow the blocking poll to bypass the final fail-closed state.
    expect_poll_guard_mutation_rejected(
        name, loop,
        r"\(void\)post\(\"poll\"\);\s*denyRemoteControl\(\);",
        '(void)post("poll");\n    if (false) { denyRemoteControl(); }',
        "braced conditional post-poll guard",
        "post-poll: deny guard must be an unconditional standalone statement",
    )
    expect_poll_guard_mutation_rejected(
        name, loop,
        r"\(void\)post\(\"poll\"\);\s*denyRemoteControl\(\);",
        '(void)post("poll");\n    if (false) denyRemoteControl();',
        "unbraced conditional post-poll guard",
        "post-poll: deny guard must be an unconditional standalone statement",
    )
    expect_poll_guard_mutation_rejected(
        name, loop,
        r"\(void\)post\(\"poll\"\);\s*denyRemoteControl\(\);",
        '(void)post("poll");\n    return;\n    denyRemoteControl();',
        "early return before post-poll guard",
        "post-poll: control transfer can bypass deny guard",
    )

    # Failure injection: no executable statement may reopen admission after
    # the pre-poll deny or before the post-poll deny. These mutations model a
    # transient actuation window even when the response itself is discarded.
    expect_poll_guard_mutation_rejected(
        name, loop,
        r'denyRemoteControl\(\);\s*\(void\)post\("poll"\);',
        'denyRemoteControl();\n    controllerEnabled=true;\n    coinEnabled=true;\n    relayEnabled=true;\n    insertMode=true;\n    applyOutputs();\n    (void)post("poll");',
        "pre-poll admission re-enable before blocking request",
        "pre-poll: executable statement found between deny guard and blocking poll",
    )
    expect_poll_guard_mutation_rejected(
        name, loop,
        r'\(void\)post\("poll"\);\s*denyRemoteControl\(\);',
        '(void)post("poll");\n    controllerEnabled=true;\n    coinEnabled=true;\n    relayEnabled=true;\n    insertMode=true;\n    applyOutputs();\n    denyRemoteControl();',
        "post-poll admission re-enable before deny",
        "post-poll: executable statement found between response and deny guard",
    )
    # Failure injection: a poll request outside the bounded guarded block
    # must be rejected, not hidden by the first guarded site.
    poll_matches = _poll_call_matches(loop)
    poll_at = poll_matches[0].start() if poll_matches else -1
    sample_at = mask_non_code(loop).find("digitalRead(runCoinPin)", poll_at)
    if poll_at < 0 or sample_at < 0:
        raise AssertionError(f"{name}: cannot place unguarded second-poll mutation")
    mutated_loop = loop[:sample_at] + '    post("poll");\n    ' + loop[sample_at:]
    try:
        poll_guard_locations(mutated_loop)
    except AssertionError:
        pass
    else:
        raise AssertionError(f"{name}: unguarded second-poll mutation was not rejected")

    # Failure injection: poll response bytes must never be captured or consumed
    # before CORE publishes the authenticated controller-response contract.
    expect_poll_guard_mutation_rejected(
        name, loop,
        r'\(void\)post\("poll"\);',
        'String pollResponse = post("poll");',
        "poll response captured before authentication",
        "poll response must be explicitly discarded",
    )
    expect_poll_guard_mutation_rejected(
        name, loop,
        r'\(void\)post\("poll"\);',
        'applyRemoteConfig(post("poll"));',
        "poll response passed to remote config before authentication",
        "poll response must be explicitly discarded",
    )
    expect_poll_guard_mutation_rejected(
        name, loop,
        r'\(void\)post\("poll"\);',
        'if (post("poll").length()) insertMode = true;',
        "poll response used as an unauthenticated admission condition",
        "poll response must be explicitly discarded",
    )

    # Failure injection: reintroducing an automatic coin POST must be rejected.
    mutated_loop = loop.replace("delay(2);", 'post("coin");\n    delay(2);', 1)
    try:
        poll_guard_locations(mutated_loop)
    except AssertionError:
        pass
    else:
        raise AssertionError(f"{name}: automatic coin POST mutation was not rejected")

    # Failure injection: clearing a pending event without an authenticated
    # receipt/disposition contract must be rejected.
    mutated_loop = loop.replace("delay(2);", "clearPending();\n    delay(2);", 1)
    try:
        poll_guard_locations(mutated_loop)
    except AssertionError:
        pass
    else:
        raise AssertionError(f"{name}: pending clear mutation was not rejected")

    print(f"POLL_INTAKE_GUARD_PASS {name}")
    print(f"PENDING_COIN_POST_MUTATION_REJECTED {name}")
    print(f"PENDING_CLEAR_MUTATION_REJECTED {name}")
    print(f"POLL_INTAKE_DENY_MUTATION_REJECTED {name}")
    print(f"POLL_PREPOLL_ORDER_MUTATION_REJECTED {name}")

def verify_source_extractor_decoy_regressions():
    # A source guard must select real definitions, not comments or literals.
    cases = {
        "block-comment decoy": (
            "/* void loop() { fake_poll(); } */\\n"
            "void loop() { actual_poll(); }\\n"
        ),
        "string-literal decoy": (
            'const char *note = "void loop() { quoted_decoy(); }";\\n'
            "void loop() { actual_poll(); }\\n"
        ),
        "raw-string brace": (
            'void loop() { const char *payload = R"tag( } " // /* { )tag"; '
            "actual_poll(); }\\n"
        ),
    }
    for label, source in cases.items():
        try:
            extracted = extract_function(source, "void loop()")
        except AssertionError as exc:
            raise AssertionError(f"{label}: source extractor failed: {exc}") from exc
        if "actual_poll();" not in extracted:
            raise AssertionError(
                f"{label}: source extractor selected a non-code decoy or truncated the function"
            )


    poll_source = r'''
void loop() {
    // post("poll"); denyRemoteControl(); post("coin"); clearPending(true);
    const char *note = "post(\"poll\"); post(\"coin\"); clearPending(true);";
    if (WiFi.status() == WL_CONNECTED && millis() - lastPoll > 1500) {
        denyRemoteControl();
        (void)post("poll");
        denyRemoteControl();
    }
    digitalRead(runCoinPin);
}
'''
    poll_guard_locations(poll_source)
    # Failure injection: both response consumption and independent remote-config
    # application must be rejected until the authenticated contract is approved.
    unsafe_poll_source = poll_source.replace(
        '        (void)post("poll");',
        '        String response = post("poll");\n        applyRemoteConfig(response);',
    )
    try:
        poll_guard_locations(unsafe_poll_source)
    except AssertionError:
        pass
    else:
        raise AssertionError("poll-response consumption mutation was not rejected")
    unsafe_config_source = poll_source.replace(
        '        (void)post("poll");',
        '        (void)post("poll");\n        applyRemoteConfig(staleResponse);',
    )
    try:
        poll_guard_locations(unsafe_config_source)
    except AssertionError:
        pass
    else:
        raise AssertionError("remote-config application mutation was not rejected")
    print("POLL_RESPONSE_USE_MUTATION_REJECTED")
    print("POLL_REMOTE_CONFIG_MUTATION_REJECTED")
    if not has_empty_string_assignment('void f() { activeTarget = ""; }', "activeTarget"):
        raise AssertionError("empty-target assignment was not recognized")
    if has_empty_string_assignment('void f() { /* activeTarget = ""; */ }', "activeTarget"):
        raise AssertionError("comment-only empty-target decoy was accepted")

def main():
    verify_source_extractor_decoy_regressions()
    for name, path in SKETCHES.items():
        if not path.is_file():
            raise SystemExit(f"missing sketch: {path}")
        verify_board(name, path)
    print("POLL_INTAKE_GUARD_SIMULATED_ONLY=1")
    print("PHYSICAL_COIN_RELAY_ACCEPTANCE=0")
    print("PHYSICAL_POWER_CUT_ACCEPTANCE=0")

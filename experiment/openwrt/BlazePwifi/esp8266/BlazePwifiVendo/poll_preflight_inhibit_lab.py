#!/usr/bin/env python3
"""Source-extracted regression for fail-closed coin-intake inhibition before blocking poll.

This is a host simulation. It compiles the actual writeLogical(), applyOutputs(), and
denyRemoteControl() bodies from both sketches against a tiny digitalWrite boundary,
checks both relay polarities, and rejects unsafe source-order/state mutations.
It does not claim electrical or physical hardware acceptance.
"""
from pathlib import Path
import re
import tempfile

from firmware_source_extract import extract_braced, extract_function, has_empty_string_assignment, mask_non_code
from firmware_lab_process import compile_and_run
from firmware_lab_process_regressions import verify_subprocess_timeout_regressions


BLAZEPWIFI = Path(__file__).resolve().parents[2]
SKETCHES = {
    "ESP8266": BLAZEPWIFI / "esp8266/BlazePwifiVendo/BlazePwifiVendo.ino",
    "ESP32": BLAZEPWIFI / "esp32/BlazePwifiVendo32/BlazePwifiVendo32.ino",
}


def _poll_call_matches(source: str):
    # Match the literal argument in source, but accept it only when the call
    # identifier itself is code rather than a comment/string decoy.
    pattern = re.compile(r'\bpost\s*\(\s*"poll"\s*\)')
    masked = mask_non_code(source)
    return [
        match for match in pattern.finditer(source)
        if masked[match.start():match.start() + 4] == "post"
    ]


def _preprocessor_conditional_spans(source: str):
    """Return source ranges enclosed by #if/#ifdef/#ifndef through matching #endif."""
    masked = mask_non_code(source)
    stack = []
    spans = []
    directive = re.compile(r"(?m)^[ \t]*#[ \t]*(if|ifdef|ifndef|endif)\b")
    for match in directive.finditer(masked):
        kind = match.group(1)
        if kind in ("if", "ifdef", "ifndef"):
            stack.append(match.start())
        elif stack:
            spans.append((stack.pop(), match.end()))
    spans.extend((start, len(masked)) for start in stack)
    return spans


def assert_deny_calls_unconditional(source: str, signature: str):
    """Reject deny callsites hidden inside any preprocessor conditional."""
    function = extract_function(source, signature)
    # Locate the extracted code in the masked source so an earlier comment/string
    # containing a byte-for-byte function copy cannot shadow its real offset.
    masked_source = mask_non_code(source)
    masked_function = mask_non_code(function)
    function_offset = masked_source.find(masked_function)
    if function_offset < 0:
        raise AssertionError(f"cannot locate extracted function in masked source: {signature}")
    calls = list(re.finditer(r"\bdenyRemoteControl\s*\(\s*\)\s*;", masked_function))
    if not calls:
        raise AssertionError(f"{signature} is missing denyRemoteControl call")
    conditional_spans = _preprocessor_conditional_spans(source)
    for call in calls:
        absolute = function_offset + call.start()
        if any(start <= absolute < end for start, end in conditional_spans):
            raise AssertionError(
                "denyRemoteControl callsite must not be preprocessor-conditional"
            )


def poll_guard_locations(source: str):
    # A function-like preprocessor macro can preserve every visible callsite
    # while replacing the deny operation with a no-op before C++ compilation.
    # Reject both definitions and undefinitions, including continued directives.
    masked_source = mask_non_code(source)
    logical_preprocessor = re.sub(r"\\\r?\n", "", masked_source)
    if re.search(
        r"(?m)^[ \t]*#[ \t]*(?:define|undef)[ \t]+denyRemoteControl\b",
        logical_preprocessor,
    ):
        raise AssertionError(
            "denyRemoteControl must not be macro-defined or undefined"
        )
    loop = extract_function(source, "void loop()")
    assert_deny_calls_unconditional(source, "void loop()")
    masked_loop = mask_non_code(loop)
    condition = re.search(
        r"if\s*\(\s*WiFi\.status\(\)\s*==\s*WL_CONNECTED\s*&&\s*"
        r"millis\(\)\s*-\s*lastPoll\s*>\s*1500\s*\)",
        masked_loop,
    )
    if not condition:
        raise AssertionError("missing bounded synchronous poll condition")
    brace = masked_loop.find("{", condition.end())
    poll_block = extract_braced(loop, brace)
    masked_poll_block = mask_non_code(poll_block)
    loop_poll_matches = _poll_call_matches(loop)
    poll_matches = _poll_call_matches(poll_block)
    if len(loop_poll_matches) != len(poll_matches):
        raise AssertionError("synchronous poll request exists outside the bounded guarded block")
    if not poll_matches:
        raise AssertionError("missing synchronous poll request")

    # Until CORE publishes an authenticated poll/configuration contract, the
    # response must be explicitly discarded and no remote config may be applied
    # anywhere in this loop. This closes a transient relay-enable window between
    # the pre-poll and post-poll deny calls.
    for match in poll_matches:
        prefix = masked_poll_block[max(0, match.start() - 32):match.start()]
        suffix = masked_poll_block[match.end():]
        if not re.search(r"\(\s*void\s*\)\s*$", prefix):
            raise AssertionError("poll response must be explicitly discarded until authenticated contract approval")
        if not re.match(r"\s*;", suffix):
            raise AssertionError("poll response must not be consumed before post-poll deny")
    if re.search(r"\bapplyRemoteConfig\s*\(", masked_loop):
        raise AssertionError("remote configuration must remain unapplied until authenticated contract approval")

    first_pre_guard = -1
    last_post_guard = -1
    for index, match in enumerate(poll_matches):
        previous_end = 0 if index == 0 else poll_matches[index - 1].end()
        next_start = (
            poll_matches[index + 1].start()
            if index + 1 < len(poll_matches)
            else len(poll_block)
        )
        pre_guard = masked_poll_block.rfind(
            "denyRemoteControl();", previous_end, match.start()
        )
        if pre_guard < 0:
            raise AssertionError(
                f"coin intake is not denied before blocking poll request {index + 1}"
            )
        post_guard = masked_poll_block.find(
            "denyRemoteControl();", match.end(), next_start
        )
        if post_guard < 0:
            raise AssertionError(
                f"post-poll deny guard is missing for request {index + 1}"
            )
        if index == 0:
            first_pre_guard = pre_guard
        last_post_guard = post_guard

    global_last_poll = brace + poll_matches[-1].start()
    global_last_post_guard = brace + last_post_guard
    sample = masked_loop.find("digitalRead(runCoinPin)")
    if sample >= 0:
        if sample <= global_last_poll:
            raise AssertionError(
                "coin input sampling moved before/inside the blocking poll sequence"
            )
    else:
        # ISR-capture sketches replace the old loop digitalRead with a bounded
        # loop-side drain. Require that drain after the post-poll deny; the
        # separate capture contract verifies setup registration, ISR and queue.
        capture_drain = masked_loop.find("processCapturedCoinPulses()", global_last_poll)
        if capture_drain < 0 or capture_drain <= global_last_post_guard:
            raise AssertionError(
                "captured coin pulse drain is missing after the blocking poll and post-poll deny"
            )
    return loop, first_pre_guard, poll_matches[0].start(), last_post_guard

def make_harness(write_fn: str, apply_fn: str, deny_fn: str) -> str:
    return r"""
#include <string>
#include <iostream>

bool controllerEnabled = true;
bool coinEnabled = true;
bool relayEnabled = true;
bool ledEnabled = true;
bool insertMode = true;
bool fsReady = true;
bool pendingReady = false;
int pendingPulses = 1;
bool runRelayActiveHigh = true;
bool runLedActiveHigh = true;
int runRelayPin = 4;
int runLedPin = 5;
bool relayLevelHigh = false;
bool ledLevelHigh = false;
std::string activeTarget = "target-12345678";

constexpr int HIGH = 1;
constexpr int LOW = 0;

void digitalWrite(int pin, int level) {
    const bool levelHigh = (level == HIGH);
    if (pin == runRelayPin) relayLevelHigh = levelHigh;
    if (pin == runLedPin) ledLevelHigh = levelHigh;
}

""" + write_fn + "\n" + apply_fn + "\n" + deny_fn + "\n" + r"""

int main() {
    for (int polarity = 0; polarity < 2; ++polarity) {
        controllerEnabled = true;
        coinEnabled = true;
        relayEnabled = true;
        ledEnabled = true;
        insertMode = true;
        fsReady = true;
        pendingReady = false;
        runRelayActiveHigh = (polarity != 0);
        runLedActiveHigh = (polarity != 0);

        applyOutputs();
        if (relayLevelHigh != runRelayActiveHigh) return 10;
        if (ledLevelHigh != runLedActiveHigh) return 22;

        denyRemoteControl();
        if (controllerEnabled || coinEnabled || relayEnabled ||
            ledEnabled || insertMode || !activeTarget.empty()) return 11;

        // Hold the state through a simulated 3500 ms synchronous HTTP wait.
        if (relayLevelHigh == runRelayActiveHigh ||
            ledLevelHigh == runLedActiveHigh) return 12;

        // Simulate 80 samples during the 3.5-second synchronous wait.
        // The acceptor relay is already de-energized, so no pulse is admitted.
        int acceptedDuringWait = 0;
        for (int tick = 0; tick < 80; ++tick) {
            const bool pulse = (tick >= 36 && tick < 38);
            const bool relayEnergized = (relayLevelHigh == runRelayActiveHigh);
            if (pulse && relayEnergized) ++acceptedDuringWait;
        }
        if (acceptedDuringWait != 0) return 13;

        // Pending evidence remains held while every controller output is denied.
        pendingPulses = 1;
        pendingReady = true;
        denyRemoteControl();
        if (pendingPulses != 1 || !pendingReady) return 14;
        if (controllerEnabled || coinEnabled || relayEnabled || ledEnabled || insertMode ||
            !activeTarget.empty()) return 15;
        if (relayLevelHigh == runRelayActiveHigh || ledLevelHigh == runLedActiveHigh) return 16;
        std::cout << "PENDING_EVIDENCE_HELD_NO_DISPATCH_PASS\\n";
        std::cout << "SIMULATED_WAIT_TICKS=80 COIN_ACCEPTED=0\n";
    }
    std::cout << "POLL_INTAKE_GPIO_POLARITY_PASS 2/2\n";
    return 0;
}
"""


def remove_first_code_token(source: str, token: str) -> str:
    masked = mask_non_code(source)
    start = masked.find(token)
    if start < 0:
        raise AssertionError(f"missing code token for mutation: {token}")
    return source[:start] + source[start + len(token):]


def verify_deny_macro_override_mutations(name: str, source: str):
    expected = "denyRemoteControl must not be macro-defined or undefined"
    mutations = (
        ("function-like", "#define denyRemoteControl() ((void)0)\n"),
        ("continued", "#define denyRemoteControl() \\\n    ((void)0)\n"),
        ("undef", "#undef denyRemoteControl\n"),
    )
    for label, directive in mutations:
        mutated = source.replace("void loop()", directive + "void loop()", 1)
        if mutated == source:
            raise AssertionError(f"{name}: deny macro mutation anchor missing")
        try:
            poll_guard_locations(mutated)
        except AssertionError as exc:
            if expected not in str(exc):
                raise AssertionError(
                    f"{name}: {label} deny macro mutation failed for an unexpected reason: {exc}"
                ) from exc
        else:
            raise AssertionError(
                f"{name}: {label} deny macro mutation was not rejected"
            )
        print(f"DENY_PREPROCESSOR_{label.upper()}_MUTATION_REJECTED {name}")


def verify_deny_preprocessor_conditional_mutations(name: str, source: str):
    loop = extract_function(source, "void loop()")
    masked_loop = mask_non_code(loop)
    call = re.search(r"\bdenyRemoteControl\s*\(\s*\)\s*;", masked_loop)
    if not call:
        raise AssertionError(f"{name}: cannot locate poll-loop deny call for conditional mutation")
    token = loop[call.start():call.end()]
    mutations = (
        ("if-zero", f"#if 0\n{token}\n#endif"),
        ("ifdef", f"#ifdef PHX_TEST_DISABLE_DENY\n{token}\n#endif"),
        ("continued-if", "#if " + "\\" + "\n  0\n" + token + "\n#endif"),
    )
    for label, wrapped in mutations:
        mutated_loop = loop[:call.start()] + wrapped + loop[call.end():]
        mutated_source = source.replace(loop, mutated_loop, 1)
        if mutated_source == source:
            raise AssertionError(f"{name}: {label} conditional mutation anchor missing")
        try:
            poll_guard_locations(mutated_source)
        except AssertionError as exc:
            if "preprocessor-conditional" not in str(exc):
                raise AssertionError(
                    f"{name}: {label} conditional mutation failed for an unexpected reason: {exc}"
                ) from exc
        else:
            raise AssertionError(
                f"{name}: {label} conditional deny mutation was not rejected"
            )
        print(f"DENY_PREPROCESSOR_{label.upper()}_MUTATION_REJECTED {name}")

    # A #if-looking string/comment is not a directive and must not cause a false positive.
    decoy = '    const char *phxPreprocessorDecoy = "#if 0"; // #ifdef PHX_TEST_DISABLE_DENY\n'
    decoy_loop = loop[:call.start()] + decoy + loop[call.start():]
    decoy_source = source.replace(loop, decoy_loop, 1)
    poll_guard_locations(decoy_source)
    print(f"DENY_PREPROCESSOR_DECOYS_IGNORED {name}")

    # A commented copy must not shadow the real function's source offset.
    guarded_loop = loop[:call.start()] + mutations[0][1] + loop[call.end():]
    guarded_source = source.replace(loop, guarded_loop, 1)
    commented_decoy_source = "/*\\n" + guarded_loop + "\\n*/\\n" + guarded_source
    try:
        poll_guard_locations(commented_decoy_source)
    except AssertionError as exc:
        if "preprocessor-conditional" not in str(exc):
            raise AssertionError(
                f"{name}: commented-function offset regression failed unexpectedly: {exc}"
            ) from exc
    else:
        raise AssertionError(
            f"{name}: commented function decoy hid a preprocessor-conditional deny call"
        )
    print(f"DENY_PREPROCESSOR_COMMENT_DECOY_OFFSET_REJECTED {name}")


def verify_capture_drain_after_poll_mutation(name: str, source: str) -> None:
    """The ISR path must still drain captured edges after the blocking poll deny."""
    loop = extract_function(source, "void loop()")
    masked_loop = mask_non_code(loop)
    if "processCapturedCoinPulses" not in masked_loop:
        return  # Legacy loop-sampling sketches retain the digitalRead check above.

    poll_matches = _poll_call_matches(loop)
    if len(poll_matches) != 1:
        raise AssertionError(f"{name}: cannot locate the unique executable poll call for capture-drain mutation")
    poll = poll_matches[0]
    drain = re.search(
        r"\bprocessCapturedCoinPulses\s*\(\s*\)\s*;",
        masked_loop[poll.end():],
    )
    if drain is None:
        raise AssertionError(f"{name}: post-poll capture drain mutation anchor missing")

    start = poll.end() + drain.start()
    end = poll.end() + drain.end()
    mutated_loop = loop[:start] + loop[end:]
    mutated_source = source.replace(loop, mutated_loop, 1)
    if mutated_source == source:
        raise AssertionError(f"{name}: capture-drain mutation did not change the loop")
    try:
        poll_guard_locations(mutated_source)
    except AssertionError as exc:
        if "captured coin pulse drain" not in str(exc):
            raise AssertionError(
                f"{name}: missing post-poll drain failed for an unexpected reason: {exc}"
            ) from exc
    else:
        raise AssertionError(f"{name}: missing post-poll capture drain was accepted")
    print(f"CAPTURE_POST_POLL_DRAIN_MUTATION_REJECTED {name}")


def verify_board(name: str, path: Path):
    source = path.read_text(encoding="utf-8")
    verify_deny_macro_override_mutations(name, source)
    verify_deny_preprocessor_conditional_mutations(name, source)
    loop, pre_guard, poll_at, post_guard = poll_guard_locations(source)
    verify_capture_drain_after_poll_mutation(name, source)
    if not (pre_guard < poll_at < post_guard):
        raise AssertionError(f"{name}: invalid poll guard order")

    write_fn = extract_function(source, "void writeLogical(")
    apply_fn = extract_function(source, "void applyOutputs()")
    deny_fn = extract_function(source, "void denyRemoteControl()")
    write_code = mask_non_code(write_fn)
    deny_code = mask_non_code(deny_fn)
    apply_code = mask_non_code(apply_fn)
    if len(re.findall(r"\bdigitalWrite\s*\(", write_code)) != 1:
        raise AssertionError(f"{name}: writeLogical must own exactly one digitalWrite call")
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
    assert_deny_preserves_pending(deny_fn)
    assert_pending_authority_hold(source)
    verify_pending_authority_mutations(name, source)
    mutated_pending_deny = deny_fn.replace("applyOutputs();", "pendingPulses=0; applyOutputs();", 1)
    expect_rejected(lambda: assert_deny_preserves_pending(mutated_pending_deny),
                    f"{name} pending journal mutation")
    if "bool accepting=controllerEnabled && coinEnabled && insertMode && fsReady && !pendingReady;" not in apply_code:
        raise AssertionError(f"{name}: relay acceptance predicate changed unexpectedly")
    if "if(relayEnabled)" not in apply_code or "writeLogical(runRelayPin,false,runRelayActiveHigh)" not in apply_code:
        raise AssertionError(f"{name}: relay-off GPIO branch is not explicit")

    safe = make_harness(write_fn, apply_fn, deny_fn)
    compile_and_run(safe, True, f"{name} safe pre-poll state")

    # Reproduce the actual preprocessor bypass: the function body remains
    # intact, but a macro defined before loop() turns its callsite into a no-op.
    macro_mutated_harness = safe.replace(
        "int main() {",
        "#define denyRemoteControl() ((void)0)\nint main() {",
        1,
    )
    if macro_mutated_harness == safe:
        raise AssertionError(f"{name}: macro-neutralized harness anchor missing")
    compile_and_run(
        macro_mutated_harness,
        False,
        f"{name} macro-neutralized deny callsite",
    )
    print(f"DENY_MACRO_NEUTRALIZED_HARNESS_REJECTED {name}")
    conditional_mutated_harness = safe.replace(
        "        denyRemoteControl();",
        "#if 0\n        denyRemoteControl();\n#endif",
        1,
    )
    if conditional_mutated_harness == safe:
        raise AssertionError(f"{name}: conditional-disabled harness anchor missing")
    compile_and_run(
        conditional_mutated_harness,
        False,
        f"{name} preprocessor-disabled deny callsite",
    )
    print(f"DENY_PREPROCESSOR_DISABLED_HARNESS_REJECTED {name}")
    mutated_write = write_fn.replace("(on==activeHigh)", "(on!=activeHigh)", 1)
    if mutated_write == write_fn:
        raise AssertionError(f"{name}: cannot create GPIO writer polarity mutation")
    mutated_writer = make_harness(mutated_write, apply_fn, deny_fn)
    compile_and_run(mutated_writer, False, f"{name} inverted GPIO writer polarity mutation")
    print(f"GPIO_WRITER_SOURCE_BODY_PASS {name}")
    print(f"GPIO_WRITER_POLARITY_MUTATION_REJECTED {name}")

    # Failure injection: remove all four actuation-deny assignments. The
    # source-extracted GPIO model must detect that the relay stays energized.
    mutated_deny = deny_fn
    for token in ("controllerEnabled=false;", "coinEnabled=false;",
                  "relayEnabled=false;", "insertMode=false;"):
        mutated_deny = remove_first_code_token(mutated_deny, token)
    mutated_deny_harness = make_harness(write_fn, apply_fn, mutated_deny)
    compile_and_run(mutated_deny_harness, False, f"{name} deny-state mutation")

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

    # Failure injection: removing the post-poll deny must also be rejected.
    masked_loop = mask_non_code(loop)
    poll_match = _poll_call_matches(loop)[0]
    post_guard = masked_loop.find("denyRemoteControl();", poll_match.end())
    if post_guard < 0:
        raise AssertionError(f"{name}: post-poll guard not found for mutation")
    mutated_loop = loop[:post_guard] + loop[post_guard + len("denyRemoteControl();"):]
    try:
        poll_guard_locations(mutated_loop)
    except AssertionError:
        pass
    else:
        raise AssertionError(f"{name}: missing post-poll guard mutation was not rejected")

    # Failure injection: a poll request outside the bounded guarded block
    # must be rejected, not hidden by the first guarded site.
    poll_matches = _poll_call_matches(loop)
    poll_at = poll_matches[0].start() if poll_matches else -1
    masked_loop = mask_non_code(loop)
    after_poll_anchor = masked_loop.find("digitalRead(runCoinPin)", poll_at)
    if after_poll_anchor < 0 and poll_at >= 0:
        # ISR-capture sketches have no loop digitalRead. Place the unguarded
        # request after the guarded poll block and before pending processing.
        pending_match = re.search(r"\bif\s*\(\s*pendingPulses\s*&&", masked_loop[poll_at:])
        if pending_match is not None:
            after_poll_anchor = poll_at + pending_match.start()
    if poll_at < 0 or after_poll_anchor < 0:
        raise AssertionError(f"{name}: cannot place unguarded second-poll mutation")
    mutated_loop = loop[:after_poll_anchor] + '    post("poll");\n    ' + loop[after_poll_anchor:]
    try:
        poll_guard_locations(mutated_loop)
    except AssertionError:
        pass
    else:
        raise AssertionError(f"{name}: unguarded second-poll mutation was not rejected")

    print(f"POLL_INTAKE_GUARD_PASS {name}")
    print(f"POLL_INTAKE_DENY_MUTATION_REJECTED {name}")
    print(f"POLL_PREPOLL_ORDER_MUTATION_REJECTED {name}")
    print(f"PENDING_AUTHORITY_HOLD_MUTATIONS_REJECTED {name} 5/5")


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
    // post("poll"); denyRemoteControl();
    const char *note = "post(\"poll\");";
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


def assert_deny_preserves_pending(deny_fn: str):
    code = mask_non_code(deny_fn)
    if re.search(r"\b(pendingPulses|pendingReady|pendingNonce|pendingTarget|pendingSequenceState)\s*=", code):
        raise AssertionError("denyRemoteControl must preserve pending journal state")
    if re.search(r"\b(clearPending|persistPendingSequence|savePending)\s*\(", code):
        raise AssertionError("denyRemoteControl must not dispose or rewrite pending evidence")


def assert_pending_authority_hold(source: str) -> None:
    """Require the pending-disposition and transport gates to remain disabled."""
    code = mask_non_code(source)
    if not re.search(r"\bstatic\s+constexpr\s+bool\s+kControllerReceiptDispositionEnabled\s*=\s*false\s*;", code):
        raise AssertionError("receipt/disposition authority must remain compile-time false")

    post = extract_function(source, "String post(")
    post_code = mask_non_code(post)
    allow = re.search(
        r'if\s*\(\s*strcmp\s*\(\s*action\.c_str\(\)\s*,\s*"register"\s*\)\s*!=\s*0\s*&&\s*strcmp\s*\(\s*action\.c_str\(\)\s*,\s*"poll"\s*\)\s*!=\s*0\s*\)\s*\{',
        post,
    )
    if allow is None or post_code[allow.start():allow.start() + 2] != "if":
        raise AssertionError("controller transport must allow register/poll only")
    allow_end = post_code.find("}", allow.start())
    if allow_end < 0 or not re.search(r"\breturn\s*;", post_code[allow.start():allow_end]):
        raise AssertionError("disallowed action must return before HTTP dispatch")

    clear_fn = extract_function(source, "bool clearPending(")
    clear_code = mask_non_code(clear_fn)
    clear_gate = re.search(r"if\s*\(\s*!\s*kControllerReceiptDispositionEnabled\s*\)\s*\{", clear_code)
    if clear_gate is None:
        raise AssertionError("pending clear helper must retain the disabled receipt gate")
    gate_end = clear_code.find("}", clear_gate.start())
    if gate_end < 0 or not re.search(r"\breturn\s+false\s*;", clear_code[clear_gate.start():gate_end]):
        raise AssertionError("pending clear helper must return false while authority is disabled")

    loop = extract_function(source, "void loop()")
    loop_code = mask_non_code(loop)
    branch = re.search(r"if\s*\(\s*kControllerReceiptDispositionEnabled\s*&&", loop_code)
    if branch is None:
        raise AssertionError("coin dispatch branch must remain behind the disabled authority gate")
    open_brace = loop_code.find("{", branch.end())
    if open_brace < 0:
        raise AssertionError("disabled coin branch body missing")
    block = extract_braced(loop, open_brace)
    coin_calls = [
        m for m in re.finditer(r'\bpost\s*\(\s*"coin"\s*,', loop)
        if loop_code[m.start():m.start() + 4] == "post"
    ]
    if len(coin_calls) != 1 or not (open_brace <= coin_calls[0].start() < open_brace + len(block)):
        raise AssertionError("coin POST must remain only inside the disabled authority branch")
    clear_calls = [
        m for m in re.finditer(r"\bclearPending\s*\(\s*(?:true|false)\s*\)", loop)
        if loop_code[m.start():m.start() + len("clearPending")] == "clearPending"
    ]
    if len(clear_calls) != 2 or any(not (open_brace <= m.start() < open_brace + len(block)) for m in clear_calls):
        raise AssertionError("pending clear dispositions must remain inside the disabled authority branch")
    if len(re.findall(r"\bclearPending\s*\(", code)) != 3:
        raise AssertionError("unexpected pending clear callsite outside the helper/disabled branch")


def verify_pending_authority_mutations(name: str, source: str) -> None:
    mutations = (
        ("receipt-disposition-enabled", source.replace("kControllerReceiptDispositionEnabled=false;", "kControllerReceiptDispositionEnabled=true;", 1)),
        ("coin-branch-gate-removed", source.replace("if(kControllerReceiptDispositionEnabled && controllerEnabled", "if(controllerEnabled", 1)),
        ("clear-helper-gate-removed", source.replace("if(!kControllerReceiptDispositionEnabled){", "if(false){", 1)),
        ("transport-coin-allowed", source.replace('strcmp(action.c_str(),"poll")!=0', 'strcmp(action.c_str(),"poll")!=0 && strcmp(action.c_str(),"coin")!=0', 1)),
        ("transport-allowlist-removed", source.replace('if(strcmp(action.c_str(),"register")!=0 && strcmp(action.c_str(),"poll")!=0){', "if(false){", 1)),
    )
    for label, mutant in mutations:
        if mutant == source:
            raise AssertionError(f"{name}: {label} mutation anchor missing")
        try:
            assert_pending_authority_hold(mutant)
        except AssertionError:
            print(f"PENDING_AUTHORITY_MUTATION_REJECTED {name} {label}")
        else:
            raise AssertionError(f"{name}: unsafe pending-authority mutation accepted: {label}")





def assert_startup_guard(source: str):
    setup = extract_function(source, "void setup()")
    assert_deny_calls_unconditional(source, "void setup()")
    code = mask_non_code(setup)
    required = re.compile(
        r"configureRuntimePins\s*\([^;]*\)\s*;\s*"
        r"denyRemoteControl\s*\(\s*\)\s*;\s*"
        r"if\s*\(\s*!\s*runtimePinConfigValid\s*\)\s*\{\s*"
        r"failClosedCoinCapture\s*\([^;]*\)\s*;\s*\}\s*"
        r"else\s+if\s*\(\s*!\s*coinPulseCapture\s*\.\s*begin\s*\([^;]*\)\s*\)\s*\{\s*"
        r"failClosedCoinCapture\s*\([^;]*\)\s*;\s*\}\s*"
        r"setupPortal\s*\(\s*\)\s*;\s*"
        r"connectSta\s*\(\s*\)\s*;"
    )
    if not required.search(code):
        raise AssertionError("setup must configure pins, deny outputs, then start portal/network")


def assert_register_discard(source: str):
    connect = extract_function(source, "void connectSta()")
    masked = mask_non_code(connect)
    match = re.search(r"\(\s*void\s*\)\s*post\s*\(", masked)
    if not match or not re.match(r'\(\s*void\s*\)\s*post\s*\(\s*"register"\s*\)\s*;', connect[match.start():]):
        raise AssertionError("register response must be explicitly discarded")
    if re.search(r"\bapplyRemoteConfig\s*\(", masked):
        raise AssertionError("register response must not be applied as remote configuration")
    deny = masked.find("denyRemoteControl();", match.end())
    if deny < 0:
        raise AssertionError("register discovery must leave controller denied")


def assert_remote_config_deny(source: str):
    apply = extract_function(source, "void applyRemoteConfig(")
    masked = mask_non_code(apply)
    if not re.search(r"\(\s*void\s*\)\s*response\s*;", masked):
        raise AssertionError("remote configuration response must be discarded")
    if not re.search(r"\bdenyRemoteControl\s*\(\s*\)\s*;", masked):
        raise AssertionError("remote configuration compatibility stub must deny")
    if re.search(r"\bjson(?:String|True|Int)\s*\(", masked):
        raise AssertionError("unauthenticated remote configuration parser remains active")
    if re.search(r"\b(controllerEnabled|coinEnabled|relayEnabled|ledEnabled)\s*=\s*(?:true|1)\b", masked):
        raise AssertionError("remote configuration stub can re-enable actuation")


def expect_rejected(check, label: str):
    try:
        check()
    except AssertionError:
        return
    raise AssertionError(f"{label}: unsafe mutation was not rejected")


def verify_startup_and_registration_mutations(name: str, source: str):
    assert_startup_guard(source)
    assert_register_discard(source)
    assert_remote_config_deny(source)

    setup = extract_function(source, "void setup()")
    expect_rejected(
        lambda: assert_startup_guard(source.replace(setup, setup.replace("denyRemoteControl();", "", 1), 1)),
        f"{name} missing startup deny",
    )
    expect_rejected(
        lambda: assert_startup_guard(source.replace(
            setup, setup.replace("denyRemoteControl();", "if(WiFi.status()==WL_CONNECTED) denyRemoteControl();", 1), 1
        )),
        f"{name} conditional startup deny",
    )
    expect_rejected(
        lambda: assert_startup_guard(source.replace(
            setup,
            setup.replace("denyRemoteControl();", "", 1).replace("connectSta();", "connectSta(); denyRemoteControl();", 1),
            1
        )),
        f"{name} late startup deny",
    )
    expect_rejected(
        lambda: assert_startup_guard(source.replace(
            setup, setup.replace("if(!runtimePinConfigValid){", "if(false){", 1), 1
        )),
        f"{name} missing invalid-pin attach guard",
    )
    disabled_setup = setup.replace(
        "denyRemoteControl();",
        "#if 0\n  denyRemoteControl();\n#endif",
        1,
    )
    expect_rejected(
        lambda: assert_startup_guard(source.replace(setup, disabled_setup, 1)),
        f"{name} preprocessor-disabled startup deny",
    )

    connect = extract_function(source, "void connectSta()")
    expect_rejected(
        lambda: assert_register_discard(source.replace(
            connect, connect.replace('(void)post("register");', 'String response=post("register"); applyRemoteConfig(response);', 1), 1
        )),
        f"{name} consumed register response",
    )

    apply = extract_function(source, "void applyRemoteConfig(")
    expect_rejected(
        lambda: assert_remote_config_deny(source.replace(apply, apply.replace("denyRemoteControl();", "", 1), 1)),
        f"{name} missing remote-config deny",
    )
    expect_rejected(
        lambda: assert_remote_config_deny(source.replace(apply, apply.replace("(void)response;", "(void)response; controllerEnabled=true;", 1), 1)),
        f"{name} remote-config actuation enable",
    )
    print(f"STARTUP_DENY_AND_REGISTER_DISCARD_PASS {name}")
    print(f"STARTUP_AND_CONFIG_MUTATIONS_REJECTED {name} 8/8")



def verify_gpio_writer_handover():
    marker = "PHX-HARDWARE UTC14 GPIO WRITER SOURCE-BODY REGRESSION"
    required = (
        BLAZEPWIFI / "PROJECT_HANDOVER.md",
        BLAZEPWIFI / "docs/handover/CURRENT_STATE.md",
        BLAZEPWIFI / "docs/handover/CHANGE_LEDGER.md",
        BLAZEPWIFI / "docs/handover/2026-11-29-hw-poll-harness-real-gpio-writer-utc14.md",
    )
    for path in required:
        content = path.read_text(encoding="utf-8")
        if marker not in content:
            raise AssertionError(f"missing GPIO writer source-body checkpoint: {path}")
        if not re.search(r"source/test SHA:.*[0-9a-f]{40}", content, re.IGNORECASE):
            raise AssertionError(f"GPIO writer handover lacks exact source/test SHA: {path}")
        if "pull/382" not in content:
            raise AssertionError(f"GPIO writer handover lacks PR #382 reference: {path}")
    print("GPIO_WRITER_HANDOVER_SYNC_PASS PROJECT_HANDOVER CURRENT_STATE CHANGE_LEDGER")


def verify_handover_record():
    marker = "PHX-HARDWARE UTC13 PENDING DISPATCH DENY"
    required = (
        BLAZEPWIFI / "PROJECT_HANDOVER.md",
        BLAZEPWIFI / "docs/handover/CURRENT_STATE.md",
        BLAZEPWIFI / "docs/handover/CHANGE_LEDGER.md",
        BLAZEPWIFI / "docs/handover/2026-11-29-hw-pending-dispatch-deny-utc13.md",
    )
    for path in required:
        content = path.read_text(encoding="utf-8")
        if marker not in content:
            raise AssertionError(f"missing post-source handover checkpoint: {path}")
        if not re.search(r"source/test SHA:.*[0-9a-f]{40}", content, re.IGNORECASE):
            raise AssertionError(f"handover lacks exact source/test SHA: {path}")
        if "pull/382" not in content:
            raise AssertionError(f"handover lacks PR reference: {path}")
    print("HANDOVER_SYNC_PASS PROJECT_HANDOVER CURRENT_STATE CHANGE_LEDGER")



def main():
    verify_subprocess_timeout_regressions()
    verify_source_extractor_decoy_regressions()
    verify_handover_record()
    verify_gpio_writer_handover()
    for name, path in SKETCHES.items():
        if not path.is_file():
            raise SystemExit(f"missing sketch: {path}")
        verify_board(name, path)
        verify_startup_and_registration_mutations(name, source=path.read_text(encoding="utf-8"))
    print("POLL_INTAKE_GUARD_SIMULATED_ONLY=1")
    print("PHYSICAL_COIN_RELAY_ACCEPTANCE=0")
    print("PHYSICAL_POWER_CUT_ACCEPTANCE=0")


if __name__ == "__main__":
    main()

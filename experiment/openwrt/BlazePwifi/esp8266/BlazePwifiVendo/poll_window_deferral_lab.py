#!/usr/bin/env python3
"""Source-linked guard for deferring the blocking poll outside coin/pending windows.

This host lab verifies both real loop bodies and injects missing-guard mutations.
The 2 ms / 40 ms schedule is synthetic; it is not GPIO timing or hardware acceptance.
"""
from pathlib import Path
import re

from firmware_source_extract import extract_braced, extract_function, mask_non_code


BLAZEPWIFI = Path(__file__).resolve().parents[2]
SKETCHES = {
    "ESP8266": BLAZEPWIFI / "esp8266/BlazePwifiVendo/BlazePwifiVendo.ino",
    "ESP32": BLAZEPWIFI / "esp32/BlazePwifiVendo32/BlazePwifiVendo32.ino",
}


INTERRUPT_CAPTURE_CALL = re.compile(
    r"\b(?:attachInterruptArg|attachInterrupt|gpio_isr_handler_add)\s*\("
)


def _matching_paren(source: str, opening: int) -> int:
    depth = 0
    for index in range(opening, len(source)):
        if source[index] == "(":
            depth += 1
        elif source[index] == ")":
            depth -= 1
            if depth == 0:
                return index
    raise AssertionError("unbalanced if condition")


def _call_arguments(source: str, call_start: int) -> list[str]:
    """Split a masked C/C++ call at top-level commas."""
    opening = source.find("(", call_start)
    if opening < 0:
        raise AssertionError("interrupt call has no opening parenthesis")
    closing = _matching_paren(source, opening)
    arguments = []
    start = opening + 1
    depth = 0
    for index in range(opening + 1, closing):
        char = source[index]
        if char in "([{":
            depth += 1
        elif char in ")]}":
            depth -= 1
        elif char == "," and depth == 0:
            arguments.append(source[start:index].strip())
            start = index + 1
    tail = source[start:closing].strip()
    if tail or arguments:
        arguments.append(tail)
    return arguments


def _extract_callback_body(masked_source: str, callback_expression: str):
    """Find a named callback definition; prototypes and calls are not bodies."""
    callback = re.fullmatch(r"\s*&?\s*([A-Za-z_]\w*)\s*", callback_expression)
    if callback is None:
        return None
    name = callback.group(1)
    pattern = re.compile(rf"\b{re.escape(name)}\s*\(")
    for match in pattern.finditer(masked_source):
        opening = masked_source.find("(", match.start())
        closing = _matching_paren(masked_source, opening)
        cursor = closing + 1
        while cursor < len(masked_source) and masked_source[cursor].isspace():
            cursor += 1
        brace = masked_source.find("{", cursor)
        semicolon = masked_source.find(";", cursor)
        if brace >= 0 and (semicolon < 0 or brace < semicolon):
            return extract_braced(masked_source, brace)
    return None


# Deliberately scalar-only: in `volatile T *p`, volatile qualifies the pointee,
# not the pointer object. Pointer declarators must not satisfy this ISR-state guard.
_VOLATILE_SCALAR_DECL = re.compile(
    r"(?:\b(?:static|extern|inline)\s+)*\bvolatile\s+"
    r"(?:(?:unsigned|signed)\s+)?"
    r"(?:bool|char|short|int|long|uint(?:8|16|32|64)_t|int(?:8|16|32|64)_t)"
    r"\s+([A-Za-z_]\w*)\b"
)


def _top_level_volatile_state_names(masked_source: str) -> set[str]:
    """Collect simple global volatile scalar state, not locals inside functions."""
    names = set()
    depth = 0
    index = 0
    while index < len(masked_source):
        if depth == 0:
            declaration = _VOLATILE_SCALAR_DECL.match(masked_source, index)
            if declaration:
                names.add(declaration.group(1))
                index = declaration.end()
                continue
        char = masked_source[index]
        if char == "{":
            depth += 1
        elif char == "}":
            depth = max(0, depth - 1)
        index += 1
    return names


def _insert_setup_statement(source: str, statement: str) -> str:
    """Insert one fixture statement into the executable setup() body."""
    setup = extract_function(source, "void setup()")
    updated = setup.replace("{", "{\n  " + statement + "\n", 1)
    if updated == setup:
        raise AssertionError("setup fixture could not accept the statement")
    return source.replace(setup, updated, 1)


def _has_coin_interrupt_capture(masked_source: str) -> bool:
    """Require a coin-pin ISR to publish volatile state that loop() consumes.

    Registration alone is insufficient: an empty ISR, an output-only callback,
    a non-volatile counter, a prototype, or an unconsumed flag does not close
    the first-sample gap. This conservative host guard recognizes direct
    writes to simple global volatile scalar state; the loop must observe that
    state in a control-flow condition and clear/consume it in the same branch.
    Diagnostic-only reads do not close the first-pulse gap. Indirect helper or
    atomic implementations remain conservatively unrecognized until tested.
    """
    coin_pin = re.compile(r"\b(?:runCoinPin|cfg\s*\.\s*coinPin)\b")
    volatile_names = _top_level_volatile_state_names(masked_source)
    if not volatile_names:
        return False
    loop = extract_function(masked_source, "void loop()")
    masked_loop = mask_non_code(loop)
    # Only setup() registrations establish an active runtime path. A dead
    # helper/probe elsewhere in the translation unit is not wired up.
    setup = extract_function(masked_source, "void setup()")
    for call in INTERRUPT_CAPTURE_CALL.finditer(setup):
        arguments = _call_arguments(setup, call.start())
        if len(arguments) < 2 or not coin_pin.search(arguments[0]):
            continue
        callback_body = _extract_callback_body(masked_source, arguments[1])
        if callback_body is None:
            continue
        masked_callback = mask_non_code(callback_body)
        for name in volatile_names:
            write = re.search(
                rf"(?:\+\+\s*{re.escape(name)}\b|\b{re.escape(name)}\s*\+\+|"
                rf"\b{re.escape(name)}\s*\+=\s*(?!(?:0+(?:[uUlL]*)|0[xX]0+(?:[uUlL]*)|"
                rf"0[bB]0+(?:[uUlL]*)|false|LOW)\b)|"
                rf"\b{re.escape(name)}\s*\|=\s*(?!(?:0+(?:[uUlL]*)|0[xX]0+(?:[uUlL]*)|"
                rf"0[bB]0+(?:[uUlL]*)|false|LOW)\b)|"
                rf"\b{re.escape(name)}\s*=\s*(?!(?:0+(?:[uUlL]*)|0[xX]0+(?:[uUlL]*)|"
                rf"0[bB]0+(?:[uUlL]*)|false|LOW)\b))",
                masked_callback,
            )
            if write and _loop_consumes_volatile_state(masked_loop, name):
                return True
    return False



def _if_blocks(loop: str):
    masked = mask_non_code(loop)
    for match in re.finditer(r"\bif\s*\(", masked):
        opening = masked.find("(", match.start())
        closing = _matching_paren(masked, opening)
        brace = masked.find("{", closing + 1)
        if brace < 0:
            continue
        block = extract_braced(loop, brace)
        yield masked[opening + 1:closing], brace, brace + len(block), block


def _top_level_statements(block: str):
    """Yield statements directly in a braced block, not nested control bodies."""
    if len(block) < 2 or block[0] != "{" or block[-1] != "}":
        return

    body = block[1:-1]
    brace_depth = 0
    paren_depth = 0
    bracket_depth = 0
    start = 0
    for index, char in enumerate(body):
        if char == "(":
            paren_depth += 1
        elif char == ")":
            paren_depth = max(0, paren_depth - 1)
        elif char == "[":
            bracket_depth += 1
        elif char == "]":
            bracket_depth = max(0, bracket_depth - 1)
        elif char == "{":
            brace_depth += 1
        elif char == "}":
            brace_depth = max(0, brace_depth - 1)
            if brace_depth == 0 and paren_depth == 0 and bracket_depth == 0:
                statement = body[start:index + 1].strip()
                if statement:
                    yield statement
                start = index + 1
        elif char == ";" and brace_depth == 0 and paren_depth == 0 and bracket_depth == 0:
            statement = body[start:index + 1].strip()
            if statement:
                yield statement
            start = index + 1

    tail = body[start:].strip()
    if tail:
        yield tail


def _has_unconditional_scalar_clear(block: str, name: str) -> bool:
    """Accept only a direct clear statement, not one nested under another condition."""
    escaped = re.escape(name)
    clear = re.compile(
        rf"\\s*{escaped}\\s*=\\s*(?:0+(?:[uUlL]*)|0[xX]0+(?:[uUlL]*)|"
        rf"0[bB]0+(?:[uUlL]*)|false|LOW)\\s*;\\s*"
    )
    return any(clear.fullmatch(statement) for statement in _top_level_statements(block))


def _loop_consumes_volatile_state(masked_loop: str, name: str) -> bool:
    """Require a control-flow read and unconditional scalar clear in one branch.

    Diagnostic-only reads, nested conditional clears, and conditions that merely
    observe a pulse without consuming the captured state are rejected. Atomic or
    helper-based consumers remain fail-closed until separately modeled.
    """
    for condition, _, _, block in _if_blocks(masked_loop):
        if not re.search(rf"\\b{re.escape(name)}\\b", condition):
            continue
        if _has_unconditional_scalar_clear(block, name):
            return True
    return False

def _poll_calls(loop: str):
    masked = mask_non_code(loop)
    pattern = re.compile(r'\bpost\s*\(\s*"poll"\s*\)')
    return [
        match for match in pattern.finditer(loop)
        if masked[match.start():match.start() + 4] == "post"
    ]


def assert_poll_window_guard(source: str, board: str) -> None:
    masked_source = mask_non_code(source)
    if not re.search(r"\buint32_t\s+lastPoll\s*=", masked_source):
        raise AssertionError(f"{board}: lastPoll must remain uint32_t for millis rollover")
    loop = extract_function(source, "void loop()")
    calls = _poll_calls(loop)
    if len(calls) != 1:
        raise AssertionError(f"{board}: expected exactly one executable post(\"poll\") call")
    poll = calls[0]
    enclosing = [
        (condition, end - start, block)
        for condition, start, end, block in _if_blocks(loop)
        if start <= poll.start() < end
    ]
    if not enclosing:
        raise AssertionError(f"{board}: poll is not inside a braced if block")
    condition, _, poll_block = min(enclosing, key=lambda item: item[1])
    checks = (
        (r"!\s*insertMode\b", "insertMode must be inactive"),
        (r"\bpendingPulses\s*==\s*0\b", "pendingPulses must be zero"),
        (r"!\s*pendingReady\b", "pendingReady must be false"),
    )
    for pattern, message in checks:
        if not re.search(pattern, condition):
            raise AssertionError(f"{board}: poll deferral guard missing: {message}")

    masked_poll_block = mask_non_code(poll_block)
    poll_block_calls = _poll_calls(poll_block)
    if len(poll_block_calls) != 1:
        raise AssertionError(f"{board}: guarded poll block must contain exactly one poll request")
    deadline_updates = list(re.finditer(
        r"\blastPoll\s*=\s*millis\s*\(\s*\)\s*;",
        masked_poll_block,
    ))
    if len(deadline_updates) != 1 or deadline_updates[0].start() <= poll_block_calls[0].end():
        raise AssertionError(
            f"{board}: poll deadline must be refreshed once after synchronous poll returns"
        )

    masked_loop = mask_non_code(loop)
    interval = re.search(r"\bmillis\s*\(\s*\)\s*-\s*lastPoll\s*>\s*1500\b", masked_loop)
    if not interval:
        raise AssertionError(f"{board}: poll must retain the exact >1500 ms due boundary")
    sample = re.search(r"\bdigitalRead\s*\(\s*runCoinPin\s*\)", masked_loop)
    if not sample or sample.start() <= poll.end():
        raise AssertionError(f"{board}: coin sample must remain after the guarded poll block")
    if not re.search(r"\bdelay\s*\(\s*2\s*\)", masked_loop):
        raise AssertionError(f"{board}: expected existing 2 ms loop yield is missing")


def expect_rejected(label: str, mutant: str, board: str) -> None:
    try:
        assert_poll_window_guard(mutant, board)
    except AssertionError:
        return
    raise AssertionError(f"{board}: unsafe mutation accepted: {label}")


def verify_mutations(source: str, board: str) -> int:
    guard = "if(!insertMode && pendingPulses==0 && !pendingReady){"
    mutations = (
        ("missing-insertMode-guard", source.replace(guard, "if(pendingPulses==0 && !pendingReady){", 1)),
        ("missing-pendingPulses-guard", source.replace(guard, "if(!insertMode && pendingPulses>=0 && !pendingReady){", 1)),
        ("missing-pendingReady-guard", source.replace(guard, "if(!insertMode && pendingPulses==0 && pendingReady){", 1)),
        ("comment-decoy-guard", source.replace(
            guard,
            "if(true){\n      // !insertMode && pendingPulses==0 && !pendingReady",
            1,
        )),
        ("inclusive-poll-due-boundary", source.replace(
            "millis()-lastPoll>1500", "millis()-lastPoll>=1500", 1
        )),
        ("shifted-poll-due-boundary", source.replace(
            "millis()-lastPoll>1500", "millis()-lastPoll>1501", 1
        )),
        ("signed-lastPoll-type", source.replace(
            "uint32_t lastPoll=0", "int32_t lastPoll=0", 1
        )),
    )
    for label, mutant in mutations:
        if mutant == source:
            raise AssertionError(f"{board}: mutation setup failed: {label}")
        expect_rejected(label, mutant, board)
    return len(mutations)



def verify_poll_deadline_refresh_mutations(source: str, board: str) -> int:
    """Reject poll loops that fail to restart the deadline after blocking HTTP."""
    loop = extract_function(source, "void loop()")
    polls = _poll_calls(loop)
    if len(polls) != 1:
        raise AssertionError(f"{board}: expected one poll call for deadline mutation setup")

    masked_loop = mask_non_code(loop)
    update_pattern = re.compile(r"\blastPoll\s*=\s*millis\s*\(\s*\)\s*;")
    updates = [
        match for match in update_pattern.finditer(masked_loop)
        if match.start() > polls[0].end()
    ]
    if len(updates) != 1:
        raise AssertionError(
            f"{board}: expected exactly one post-poll lastPoll refresh for mutation setup"
        )

    update = updates[0]
    without_refresh = loop[:update.start()] + loop[update.end():]
    missing_refresh = source.replace(loop, without_refresh, 1)
    refreshed_before_poll = (
        without_refresh[:polls[0].start()]
        + "lastPoll=millis();\n"
        + without_refresh[polls[0].start():]
    )
    early_refresh = source.replace(loop, refreshed_before_poll, 1)

    mutations = (
        ("missing-post-poll-deadline-refresh", missing_refresh),
        ("deadline-refreshed-before-blocking-poll", early_refresh),
    )
    for label, mutant in mutations:
        if mutant == source:
            raise AssertionError(f"{board}: deadline mutation setup did not change source: {label}")
        try:
            assert_poll_window_guard(mutant, board)
        except AssertionError:
            continue
        raise AssertionError(
            f"{board}: unsafe poll deadline mutation accepted: {label}"
        )
    return len(mutations)


def should_poll(connected: bool, due: bool, insert_mode: bool,
                pending_pulses: int, pending_ready: bool) -> bool:
    return (
        connected and due and not insert_mode
        and pending_pulses == 0 and not pending_ready
    )


def poll_due(now_ms: int, last_poll_ms: int) -> bool:
    # ESP8266/ESP32 millis() and lastPoll are uint32_t; subtraction wraps.
    elapsed_ms = (now_ms - last_poll_ms) & 0xFFFFFFFF
    return elapsed_ms > 1500


def simulate_loop_schedule(poll_guard, *, connected: bool, insert_mode: bool,
                            pending_pulses: int, pending_ready: bool,
                            pulse_start_ms: int, pulse_width_ms: int,
                            duration_ms: int, period_ms: int,
                            poll_block_ms: int) -> tuple[int, int]:
    """Model the 2 ms loop and the 3.5 s synchronous poll as one schedule.

    The pulse is deliberately placed after the poll becomes due. A guard
    bypass therefore blocks the loop before the pulse can be sampled.
    """
    now_ms = 0
    last_poll_ms = 0
    observed_samples = 0
    poll_count = 0
    while now_ms < duration_ms:
        due = poll_due(now_ms, last_poll_ms)
        if poll_guard(connected, due, insert_mode, pending_pulses, pending_ready):
            poll_count += 1
            now_ms += poll_block_ms
            last_poll_ms = now_ms
            continue
        if pulse_start_ms <= now_ms < pulse_start_ms + pulse_width_ms:
            observed_samples += 1
        now_ms += period_ms
    return observed_samples, poll_count




def _with_coin_capture_probe(source: str, registration: str,
                             *, active_setup_registration: bool = True) -> str:
    """Build a source-only fixture with a loop-consumed counter and registration."""
    prepared = "volatile uint32_t coinPulseCount=0;\n" + source
    loop = extract_function(prepared, "void loop()")
    loop_with_read = loop.replace(
        "{",
        "{\n  if (coinPulseCount > 0) { coinPulseCount = 0; }\n",
        1,
    )
    if loop_with_read == loop:
        raise AssertionError("coin capture fixture could not add loop-visible state")
    prepared = prepared.replace(loop, loop_with_read, 1)
    if active_setup_registration:
        prepared = _insert_setup_statement(prepared, registration)
    else:
        prepared += "\nvoid phxProbe() { " + registration + " }\n"
    return prepared + "\nvoid coinIsr() { coinPulseCount++; }\n"


def verify_interrupt_capture_marker_mutations(source: str, board: str) -> tuple[int, int]:
    """Recognize only active setup registrations for valid coin capture."""
    probes = (
        ("attachInterrupt-space", "attachInterrupt (digitalPinToInterrupt(runCoinPin), coinIsr, CHANGE);"),
        ("attachInterruptArg-newline", "attachInterruptArg\n(digitalPinToInterrupt(runCoinPin), coinIsr, nullptr, CHANGE);"),
        ("gpio-isr-newline", "gpio_isr_handler_add\n((gpio_num_t)runCoinPin, coinIsr, nullptr);"),
    )
    for label, registration in probes:
        mutant = _with_coin_capture_probe(source, registration)
        try:
            assert_first_pulse_gap_source(mutant, board)
        except AssertionError as error:
            if "coin interrupt capture path changed" not in str(error):
                raise
        else:
            raise AssertionError(f"{board}: valid coin capture mutation not recognized: {label}")

    # A registration for another pin, even inside setup(), is not coin capture.
    non_coin_decoys = (
        ("status-pin-attachInterrupt", "attachInterrupt(digitalPinToInterrupt(statusPin), statusIsr, CHANGE);"),
        ("status-pin-attachInterruptArg", "attachInterruptArg(digitalPinToInterrupt(statusPin), statusIsr, nullptr, CHANGE);"),
        ("status-pin-gpio-isr", "gpio_isr_handler_add((gpio_num_t)statusPin, statusIsr, nullptr);"),
    )
    for label, probe in non_coin_decoys:
        decoy = _insert_setup_statement(source, probe)
        try:
            assert_first_pulse_gap_source(decoy, board)
        except AssertionError as error:
            raise AssertionError(
                f"{board}: non-coin interrupt was misclassified as coin capture: {label}"
            ) from error

    # Comments and string literals are not executable capture paths.
    decoy = source + '\n// attachInterrupt (digitalPinToInterrupt(runCoinPin), coinIsr, CHANGE);\n'
    decoy += 'const char *note = "gpio_isr_handler_add ((gpio_num_t)runCoinPin";\n'
    assert_first_pulse_gap_source(decoy, board)
    return len(probes), len(non_coin_decoys)


def assert_first_pulse_gap_source(source: str, board: str) -> None:
    """Confirm the idle blocking-poll path still precedes the first coin sample.

    This is a gap characterization, not an acceptance assertion: no interrupt
    is attached to the configured coin input, so a pulse beginning while the
    synchronous poll blocks cannot be sampled by loop(). Unrelated pin ISRs do
    not satisfy coin capture.
    """
    masked_source = mask_non_code(source)
    if _has_coin_interrupt_capture(masked_source):
        raise AssertionError(
            f"{board}: coin interrupt capture path changed; re-evaluate first-pulse model"
        )

    loop = extract_function(source, "void loop()")
    calls = _poll_calls(loop)
    masked_loop = mask_non_code(loop)
    sample_position = masked_loop.find("digitalRead(runCoinPin)")
    if len(calls) != 1 or sample_position < 0 or sample_position <= calls[0].end():
        raise AssertionError(
            f"{board}: expected the synchronous poll to precede the first loop coin sample"
        )



def assert_deny_only_poll_preflight(source: str, board: str) -> None:
    """Bind the idle-poll schedule model to the current deny-only relay gate.

    The raw GPIO sample gap is not evidence of a credited coin loss while the
    candidate keeps coin admission denied. Require logical relay OFF before
    the blocking poll and after it; physical polarity remains unverified.
    """
    loop = extract_function(source, "void loop()")
    masked_loop = mask_non_code(loop)
    polls = _poll_calls(loop)
    if len(polls) != 1:
        raise AssertionError(f"{board}: expected one bounded synchronous poll call")

    poll = polls[0]
    pre_guard = masked_loop.rfind("denyRemoteControl();", 0, poll.start())
    post_guard = masked_loop.find("denyRemoteControl();", poll.end())
    if pre_guard < 0 or poll.start() - pre_guard > 80:
        raise AssertionError(f"{board}: logical coin deny must immediately precede blocking poll")
    if post_guard < 0 or post_guard - poll.end() > 80:
        raise AssertionError(f"{board}: logical coin deny must immediately follow blocking poll")

    deny = mask_non_code(extract_function(source, "void denyRemoteControl()"))
    for name in ("controllerEnabled", "coinEnabled", "relayEnabled", "insertMode"):
        if not re.search(rf"\b{name}\s*=\s*false\s*;", deny):
            raise AssertionError(f"{board}: denyRemoteControl must clear {name}")
    if not re.search(r"\bapplyOutputs\s*\(\s*\)\s*;", deny):
        raise AssertionError(f"{board}: denyRemoteControl must apply output state")
    if re.search(r"\brelayEnabled\s*=\s*(?:true|1)\b", deny):
        raise AssertionError(f"{board}: denyRemoteControl must not enable relay")

    apply = mask_non_code(extract_function(source, "void applyOutputs()"))
    relay_off = re.compile(
        r"if\s*\(\s*relayEnabled\s*\)\s*"
        r"writeLogical\s*\(\s*runRelayPin\s*,\s*accepting\s*,\s*runRelayActiveHigh\s*\)\s*;\s*"
        r"else\s*writeLogical\s*\(\s*runRelayPin\s*,\s*false\s*,\s*runRelayActiveHigh\s*\)\s*;"
    )
    if not relay_off.search(apply):
        raise AssertionError(f"{board}: relay-disabled branch must write logical OFF")
    print(f"POLL_DENY_ONLY_LOGICAL_RELAY_OFF_SOURCE_PASS {board} PHYSICAL_POLARITY=NOT_TESTED")


def verify_deny_only_poll_mutations(source: str, board: str) -> int:
    def replace_function(signature: str, old: str, new: str) -> str:
        original = extract_function(source, signature)
        if old not in original:
            raise AssertionError(f"{board}: mutation setup missing {old!r} in {signature}")
        mutated = original.replace(old, new, 1)
        return source.replace(original, mutated, 1)

    loop = extract_function(source, "void loop()")
    masked_loop = mask_non_code(loop)
    poll = _poll_calls(loop)[0]
    pre_guard = masked_loop.rfind("denyRemoteControl();", 0, poll.start())
    if pre_guard < 0:
        raise AssertionError(f"{board}: cannot locate pre-poll deny for mutation setup")
    no_pre_poll_deny = loop[:pre_guard] + loop[pre_guard + len("denyRemoteControl();"):]
    mutations = (
        ("missing-pre-poll-deny", source.replace(loop, no_pre_poll_deny, 1)),
        ("deny-enables-relay", replace_function(
            "void denyRemoteControl()", "relayEnabled=false;", "relayEnabled=true;"
        )),
        ("deny-skips-output-apply", replace_function(
            "void denyRemoteControl()", "applyOutputs();", "(void)0;"
        )),
        ("relay-disabled-branch-enables-output", replace_function(
            "void applyOutputs()",
            "writeLogical(runRelayPin,false,runRelayActiveHigh)",
            "writeLogical(runRelayPin,true,runRelayActiveHigh)",
        )),
    )
    for label, mutant in mutations:
        if mutant == source:
            raise AssertionError(f"{board}: mutation setup did not change source: {label}")
        try:
            assert_deny_only_poll_preflight(mutant, board)
        except AssertionError:
            continue
        raise AssertionError(
            f"{board} {label}: unsafe mutation was not rejected"
        )
    return len(mutations)

def verify_idle_poll_pulse_boundary_matrix() -> int:
    """Characterize pulse sampling around one idle synchronous poll.

    This is a deterministic host schedule model only. It does not assert
    electrical pulse acceptance, coin credit, relay polarity, or hardware
    behavior. The candidate remains deny-only.
    """
    pulse_width_ms = 40
    period_ms = 2
    duration_ms = 6000
    poll_block_ms = 3500
    cases = (
        ("just-before-poll", 1499, 1),
        ("poll-start", 1502, 0),
        ("inside-early", 2000, 0),
        ("inside-late", 4500, 0),
        ("one-loop-before-return", 5000, 19),
        ("poll-return", 5002, 20),
    )

    for label, pulse_start_ms, expected_samples in cases:
        observed_samples, poll_count = simulate_loop_schedule(
            should_poll,
            connected=True,
            insert_mode=False,
            pending_pulses=0,
            pending_ready=False,
            pulse_start_ms=pulse_start_ms,
            pulse_width_ms=pulse_width_ms,
            duration_ms=duration_ms,
            period_ms=period_ms,
            poll_block_ms=poll_block_ms,
        )
        if poll_count != 1 or observed_samples != expected_samples:
            raise AssertionError(
                f"idle poll boundary {label}: expected "
                f"samples={expected_samples} polls=1, got "
                f"samples={observed_samples} polls={poll_count}"
            )

        reference_samples, reference_polls = simulate_loop_schedule(
            lambda *_state: False,
            connected=True,
            insert_mode=False,
            pending_pulses=0,
            pending_ready=False,
            pulse_start_ms=pulse_start_ms,
            pulse_width_ms=pulse_width_ms,
            duration_ms=duration_ms,
            period_ms=period_ms,
            poll_block_ms=poll_block_ms,
        )
        expected_reference_samples = pulse_width_ms // period_ms
        if reference_polls != 0 or reference_samples != expected_reference_samples:
            raise AssertionError(
                f"idle poll boundary {label}: nonblocking reference must "
                f"sample {expected_reference_samples}/"
                f"{expected_reference_samples}, got {reference_samples}/"
                f"{expected_reference_samples} polls={reference_polls}"
            )

    print(
        "P0_IDLE_POLL_PULSE_BOUNDARY_MATRIX_PASS "
        "cases=6 samples=1,0,0,0,19,20 nonblocking_reference=20_each "
        "MODEL_ONLY=1 COIN_ADMISSION=DENIED"
    )
    return len(cases)


def verify_schedule_model() -> tuple[int, int]:
    if not should_poll(True, True, False, 0, False):
        raise AssertionError("idle connected device should be allowed to poll")
    if should_poll(True, True, True, 0, False):
        raise AssertionError("poll must defer during an active coin window")
    if should_poll(True, True, False, 1, False):
        raise AssertionError("poll must defer while pending pulses exist")
    if should_poll(True, True, False, 0, True):
        raise AssertionError("poll must defer while pending journal is ready")
    if should_poll(False, True, False, 0, False):
        raise AssertionError("disconnected device must not poll")
    if should_poll(True, False, False, 0, False):
        raise AssertionError("not-yet-due poll must remain deferred")

    if poll_due(1500, 0):
        raise AssertionError("poll must not become due at exactly 1500 ms")
    if not poll_due(1502, 0):
        raise AssertionError("poll must become due after the 1500 ms threshold")
    wrap_last_poll = 0xFFFFFF00
    if poll_due(0x4DC, wrap_last_poll):
        raise AssertionError("poll must not become due at 1500 ms across uint32 rollover")
    if not poll_due(0x4DE, wrap_last_poll):
        raise AssertionError("poll must become due at 1502 ms across uint32 rollover")

    period_ms = 2
    pulse_start_ms = 2000  # after the 1500 ms poll-due threshold
    pulse_width_ms = 40
    duration_ms = 3500
    poll_block_ms = 3500

    def active_window_is_safe(poll_guard) -> bool:
        observed, polls = simulate_loop_schedule(
            poll_guard,
            connected=True,
            insert_mode=True,
            pending_pulses=0,
            pending_ready=False,
            pulse_start_ms=pulse_start_ms,
            pulse_width_ms=pulse_width_ms,
            duration_ms=duration_ms,
            period_ms=period_ms,
            poll_block_ms=poll_block_ms,
        )
        return polls == 0 and observed == pulse_width_ms // period_ms

    if not active_window_is_safe(should_poll):
        raise AssertionError("active-window guard did not preserve all pulse samples")

    def always_poll(connected: bool, due: bool, *_state) -> bool:
        return connected and due

    unsafe_samples, unsafe_polls = simulate_loop_schedule(
        always_poll,
        connected=True,
        insert_mode=True,
        pending_pulses=0,
        pending_ready=False,
        pulse_start_ms=pulse_start_ms,
        pulse_width_ms=pulse_width_ms,
        duration_ms=duration_ms,
        period_ms=period_ms,
        poll_block_ms=poll_block_ms,
    )
    if unsafe_polls != 1 or unsafe_samples != 0 or active_window_is_safe(always_poll):
        raise AssertionError("always-poll mutation was not rejected by the schedule model")

    pending_cases = ((False, 1, False), (False, 0, True))
    for insert_mode, pending_pulses, pending_ready in pending_cases:
        _, polls = simulate_loop_schedule(
            should_poll,
            connected=True,
            insert_mode=insert_mode,
            pending_pulses=pending_pulses,
            pending_ready=pending_ready,
            pulse_start_ms=0,
            pulse_width_ms=0,
            duration_ms=duration_ms,
            period_ms=period_ms,
            poll_block_ms=poll_block_ms,
        )
        if polls != 0:
            raise AssertionError("poll must defer while durable pending evidence exists")

    idle_samples, idle_polls = simulate_loop_schedule(
        should_poll,
        connected=True,
        insert_mode=False,
        pending_pulses=0,
        pending_ready=False,
        pulse_start_ms=pulse_start_ms,
        pulse_width_ms=pulse_width_ms,
        duration_ms=duration_ms,
        period_ms=period_ms,
        poll_block_ms=poll_block_ms,
    )
    if idle_polls != 1 or idle_samples != 0:
        raise AssertionError("idle poll must retain the modeled synchronous block")
    verify_idle_poll_pulse_boundary_matrix()
    print(
        "P0_FIRST_PULSE_IDLE_RAW_SAMPLE_GAP_REPRODUCED "
        "pulse_start_ms=2000 pulse_width_ms=40 poll_block_ms=3500 "
        "samples=0 polls=1 MODEL_ONLY=1 COIN_ADMISSION=DENIED"
    )

    reference_samples, reference_polls = simulate_loop_schedule(
        lambda *_state: False,
        connected=True,
        insert_mode=False,
        pending_pulses=0,
        pending_ready=False,
        pulse_start_ms=pulse_start_ms,
        pulse_width_ms=pulse_width_ms,
        duration_ms=duration_ms,
        period_ms=period_ms,
        poll_block_ms=poll_block_ms,
    )
    if reference_polls != 0 or reference_samples != pulse_width_ms // period_ms:
        raise AssertionError("nonblocking reference must preserve all first-pulse samples")
    print(
        "P0_NONBLOCKING_POLL_REFERENCE_MODEL_PASS "
        f"samples={reference_samples} polls={reference_polls} MODEL_ONLY=1"
    )

    cadence_samples, cadence_polls = simulate_loop_schedule(
        should_poll,
        connected=True,
        insert_mode=False,
        pending_pulses=0,
        pending_ready=False,
        pulse_start_ms=0,
        pulse_width_ms=0,
        duration_ms=7000,
        period_ms=period_ms,
        poll_block_ms=poll_block_ms,
    )
    if cadence_polls != 2 or cadence_samples != 0:
        raise AssertionError("poll deadline must restart after each synchronous poll")

    print("POLL_WINDOW_DUE_BOUNDARY_PASS at_1500=not_due at_1502=due")
    print("POLL_WINDOW_UINT32_ROLLOVER_PASS at_1500=not_due at_1502=due")
    print("POLL_WINDOW_POST_BLOCK_REPOLL_CADENCE_PASS polls=2 samples=0")
    print("POLL_WINDOW_ALWAYS_POLL_MUTATION_REJECTED samples=0 polls=1")
    print("POLL_WINDOW_PENDING_EVIDENCE_DEFER_MODEL_PASS cases=2")
    print("POLL_WINDOW_IDLE_POLL_BLOCK_MODEL_PASS polls=1 samples=0")
    return pulse_width_ms // period_ms, duration_ms // period_ms


def verify_inert_coin_interrupt_decoys(source: str, board: str) -> int:
    """A setup registration counts only when its callback captures consumed state.

    Negative fixtures cover empty/output-only handlers, non-volatile or
    unconsumed counters, diagnostic-only reads, declaration-only prototypes,
    reset-only writes, pointer-only state, and unreachable helper registration.
    """
    registration = "attachInterrupt(digitalPinToInterrupt(runCoinPin), coinIsr, CHANGE);"
    probes = (
        ("empty-handler", "void coinIsr() {}"),
        ("status-output-only", "void coinIsr() { digitalWrite(statusPin, HIGH); }"),
        ("nonvolatile-counter", "uint32_t coinPulseCount=0; void coinIsr() { coinPulseCount++; }"),
        ("volatile-counter-not-consumed", "volatile uint32_t coinPulseCount=0; void coinIsr() { coinPulseCount++; }"),
        ("prototype-only", "void coinIsr();"),
    )
    for label, handler in probes:
        mutant = _insert_setup_statement(source, registration) + "\n" + handler + "\n"
        try:
            assert_first_pulse_gap_source(mutant, board)
        except AssertionError as error:
            if "coin interrupt capture path changed" in str(error):
                raise AssertionError(
                    f"{board}: inert coin-pin ISR was misclassified as capture: {label}"
                ) from error
            raise

    reset_only_probes = (
        ("counter-reset-only", "volatile uint32_t coinPulseCount=0;",
         "void coinIsr() { coinPulseCount=0; }", "coinPulseCount > 0"),
        ("flag-cleared-only", "volatile bool coinPulsePending=false;",
         "void coinIsr() { coinPulsePending=false; }", "coinPulsePending"),
    )
    for label, declaration, handler, loop_condition in reset_only_probes:
        prepared = declaration + "\n" + source
        loop = extract_function(prepared, "void loop()")
        loop_with_read = loop.replace(
            "{",
            "{\n  if (" + loop_condition + ") { }\n",
            1,
        )
        if loop_with_read == loop:
            raise AssertionError(f"{board}: reset-only fixture could not add loop read: {label}")
        prepared = prepared.replace(loop, loop_with_read, 1)
        mutant = _insert_setup_statement(prepared, registration) + "\n" + handler + "\n"
        try:
            assert_first_pulse_gap_source(mutant, board)
        except AssertionError as error:
            if "coin interrupt capture path changed" in str(error):
                raise AssertionError(
                    f"{board}: reset-only coin-pin ISR was misclassified as capture: {label}"
                ) from error
            raise

    # A diagnostic read is not event consumption. The loop must make a
    # control-flow decision and clear/consume the captured state in that branch.
    consumption_decoys = (
        ("diagnostic-only-read", "Serial.println(coinPulseCount);"),
        ("condition-without-disposition",
         'if (coinPulseCount > 0) { Serial.println("coin pulse observed"); }'),
        # A nested clear is conditional on storage readiness; the outer
        # pulse condition alone does not guarantee that the captured state
        # is consumed on every path.
        ("nested-braced-conditional-clear",
         "if (coinPulseCount > 0) { if (storageReady) { coinPulseCount = 0; } }"),
        ("nested-unbraced-conditional-clear",
         "if (coinPulseCount > 0) { if (storageReady) coinPulseCount = 0; }"),
    )
    for label, loop_statement in consumption_decoys:
        prepared = "volatile uint32_t coinPulseCount=0;\n" + source
        loop = extract_function(prepared, "void loop()")
        loop_with_decoy = loop.replace(
            "{",
            "{\n  " + loop_statement + "\n",
            1,
        )
        if loop_with_decoy == loop:
            raise AssertionError(f"{board}: consumption decoy could not add loop read: {label}")
        prepared = prepared.replace(loop, loop_with_decoy, 1)
        mutant = (
            _insert_setup_statement(prepared, registration)
            + "\nvoid coinIsr() { coinPulseCount++; }\n"
        )
        try:
            assert_first_pulse_gap_source(mutant, board)
        except AssertionError as error:
            if "coin interrupt capture path changed" in str(error):
                raise AssertionError(
                    f"{board}: non-consuming coin ISR read was misclassified as capture: {label}"
                ) from error
            raise

    # A pointer-to-volatile declaration does not make the pointer object volatile.
    # It must not be mistaken for a scalar ISR counter by the source guard.
    pointer_prepared = (
        "uint32_t sampleValue=0;\n"
        "volatile uint32_t *coinPulsePtr=nullptr;\n"
        + source
    )
    pointer_loop = extract_function(pointer_prepared, "void loop()")
    pointer_loop_with_read = pointer_loop.replace(
        "{",
        "{\n  if (coinPulsePtr != nullptr) { sampleValue = *coinPulsePtr; }\n",
        1,
    )
    if pointer_loop_with_read == pointer_loop:
        raise AssertionError(f"{board}: pointer decoy could not add loop read")
    pointer_prepared = pointer_prepared.replace(pointer_loop, pointer_loop_with_read, 1)
    pointer_decoy = (
        _insert_setup_statement(pointer_prepared, registration)
        + "\nvoid coinIsr() { coinPulsePtr = &sampleValue; }\n"
    )
    try:
        assert_first_pulse_gap_source(pointer_decoy, board)
    except AssertionError as error:
        if "coin interrupt capture path changed" in str(error):
            raise AssertionError(
                f"{board}: pointer-to-volatile decoy was misclassified as scalar coin capture"
            ) from error
        raise

    # A fully valid ISR registered only in an unreachable helper is not active.
    dead_helper = _with_coin_capture_probe(
        source, registration, active_setup_registration=False
    )
    try:
        assert_first_pulse_gap_source(dead_helper, board)
    except AssertionError as error:
        if "coin interrupt capture path changed" in str(error):
            raise AssertionError(
                f"{board}: unreachable helper registration was misclassified as active capture"
            ) from error
        raise

    total = len(probes) + len(reset_only_probes) + len(consumption_decoys) + 2
    print(f"FIRST_PULSE_INERT_COIN_ISR_DECOYS_IGNORED {board} cases={total}")
    return total


def main() -> int:
    mutation_count = 0
    deny_mutation_count = 0
    interrupt_mutation_count = 0
    non_coin_interrupt_decoy_count = 0
    inert_coin_isr_decoy_count = 0
    deadline_mutation_count = 0
    for board, path in SKETCHES.items():
        source = path.read_text(encoding="utf-8")
        assert_poll_window_guard(source, board)
        assert_first_pulse_gap_source(source, board)
        rejected, ignored = verify_interrupt_capture_marker_mutations(source, board)
        interrupt_mutation_count += rejected
        non_coin_interrupt_decoy_count += ignored
        inert_coin_isr_decoy_count += verify_inert_coin_interrupt_decoys(source, board)
        deadline_mutation_count += verify_poll_deadline_refresh_mutations(source, board)
        assert_deny_only_poll_preflight(source, board)
        mutation_count += verify_mutations(source, board)
        deny_mutation_count += verify_deny_only_poll_mutations(source, board)

    print("P0_FIRST_PULSE_GAP_SOURCE_CONFIRMED boards=2 sample_after_poll=1 interrupt_capture=absent")
    print(f"FIRST_PULSE_INTERRUPT_MARKER_MUTATIONS_REJECTED cases={interrupt_mutation_count}")
    print(f"FIRST_PULSE_NON_COIN_INTERRUPT_DECOYS_IGNORED cases={non_coin_interrupt_decoy_count}")
    print(f"FIRST_PULSE_INERT_COIN_ISR_DECOYS_IGNORED cases={inert_coin_isr_decoy_count}")
    print(f"POLL_DEADLINE_REFRESH_MUTATIONS_REJECTED cases={deadline_mutation_count}")
    observed, loop_ticks = verify_schedule_model()
    print("POLL_WINDOW_DEFERRAL_SOURCE_PASS boards=2")
    print("POLL_DENY_ONLY_PREFLIGHT_SOURCE_PASS boards=2")
    print(f"POLL_DENY_ONLY_PREFLIGHT_MUTATIONS_REJECTED cases={deny_mutation_count}")
    print(f"POLL_WINDOW_DEFERRAL_MUTATIONS_REJECTED cases={mutation_count}")
    print(f"POLL_WINDOW_ACTIVE_SAMPLE_MODEL_PASS period_ms=2 pulse_ms=40 observed_samples={observed} loop_ticks={loop_ticks}")
    print("POLL_WINDOW_PENDING_EVIDENCE_DEFERS_POLL_PASS cases=2")
    print("POLL_WINDOW_DEFERRAL_LAB_PASS MODEL_ONLY=1 HARDWARE_ACCEPTANCE=NOT_TESTED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

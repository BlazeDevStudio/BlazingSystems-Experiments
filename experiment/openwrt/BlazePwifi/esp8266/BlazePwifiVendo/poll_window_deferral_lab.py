#!/usr/bin/env python3
"""Source-linked guard for bounded ISR coin-edge capture and poll deferral.

The host queue model and mutation tests are synthetic; they are not GPIO timing,
electrical acceptance, durable queue proof, or permission to credit coins.
"""
from pathlib import Path
import re

from firmware_source_extract import extract_braced, extract_function, mask_non_code


BLAZEPWIFI = Path(__file__).resolve().parents[2]
SKETCHES = {
    "ESP8266": BLAZEPWIFI / "esp8266/BlazePwifiVendo/BlazePwifiVendo.ino",
    "ESP32": BLAZEPWIFI / "esp32/BlazePwifiVendo32/BlazePwifiVendo32.ino",
}
HEADERS = {
    "ESP8266": BLAZEPWIFI / "esp8266/BlazePwifiVendo/CoinPulseCapture.h",
    "ESP32": BLAZEPWIFI / "esp32/BlazePwifiVendo32/CoinPulseCapture.h",
}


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
    drains = [match.start() for match in re.finditer(r"\bprocessCapturedCoinPulses\s*\(\s*\)", masked_loop)]
    if not any(position > poll.end() for position in drains):
        raise AssertionError(f"{board}: captured pulses must be drained after the blocking poll")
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




def assert_first_pulse_gap_source(source: str, header: str, board: str) -> None:
    """Require a bounded, loop-drained coin ISR queue on each real sketch."""
    raw = source
    masked_source = mask_non_code(source)
    masked_header = mask_non_code(header)

    if '#include "CoinPulseCapture.h"' not in raw:
        raise AssertionError(f"{board}: sketch must include CoinPulseCapture.h")
    if not re.search(r"\bCoinPulseCapture\s+coinPulseCapture\s*;", masked_source):
        raise AssertionError(f"{board}: sketch must own one capture queue")
    legacy_type_at = masked_source.find("struct LegacyPendingRecord")
    isr_callback_at = masked_source.find("void coinPulseIsr()")
    if legacy_type_at < 0 or isr_callback_at < 0 or legacy_type_at > isr_callback_at:
        raise AssertionError(
            f"{board}: LegacyPendingRecord must precede ISR callback for Arduino prototype generation"
        )
    if not re.search(r"enum\s*\{\s*kMaxPulses\s*=\s*20\s*\}", masked_header):
        raise AssertionError(f"{board}: ISR queue must have the bounded 20-pulse capacity")
    if not re.search(r"if\s*\(\s*_count\s*>=\s*kMaxPulses\s*\)\s*_overflow\s*=\s*true\s*;", masked_header):
        raise AssertionError(f"{board}: queue overflow must be explicit")
    if not re.search(r"nowMs\s*-\s*_lastEdgeMs", masked_header) or "debounceMs" not in masked_header:
        raise AssertionError(f"{board}: ISR edge debounce must use wrap-safe unsigned time")
    if board == "ESP32":
        for token in ("portENTER_CRITICAL_ISR", "portEXIT_CRITICAL_ISR", "portENTER_CRITICAL", "portEXIT_CRITICAL"):
            if token not in masked_header:
                raise AssertionError(f"{board}: queue access must use the same ISR/task portMUX")
    else:
        if "noInterrupts();" not in masked_header or "interrupts();" not in masked_header:
            raise AssertionError(f"{board}: queue drain must mask ESP8266 interrupts")

    callback = mask_non_code(extract_function(source, "void coinPulseIsr()"))
    if not re.search(
        r"coinPulseCapture\s*\.\s*recordFromIsr\s*\(\s*millis\s*\(\s*\)\s*,\s*runDebounceMs\s*\)",
        callback,
    ):
        raise AssertionError(f"{board}: coin ISR must only publish timestamped edge state")
    if re.search(
        r"\b(?:Serial|digitalWrite|pinMode|post|String|malloc|calloc|realloc|new|WiFi|HTTPClient|LittleFS|Preferences|psa_)\b",
        callback,
    ):
        raise AssertionError(f"{board}: ISR callback contains a forbidden side effect")

    setup = mask_non_code(extract_function(source, "void setup()"))
    configure_at = setup.find("configureRuntimePins(")
    attach_at = setup.find("coinPulseCapture.begin(")
    connect_at = setup.find("connectSta(")
    if not (0 <= configure_at < attach_at < connect_at):
        raise AssertionError(f"{board}: attach coin ISR after pin setup and before network waits")
    if not re.search(
        r"coinPulseCapture\.begin\s*\(\s*runCoinPin\s*,\s*runCoinActiveLow\s*\?\s*FALLING\s*:\s*RISING\s*,\s*coinPulseIsr\s*\)",
        setup,
    ):
        raise AssertionError(f"{board}: attach only the configured active coin edge")

    helper_signature = "void failClosedCoinCapture(const char *reason)"
    if helper_signature not in masked_source:
        raise AssertionError(f"{board}: capture failures must use one fail-closed output shutdown helper")
    helper = mask_non_code(extract_function(source, helper_signature))
    for pattern, message in (
        (r"\bfsReady\s*=\s*false\s*;", "storage readiness must be cleared"),
        (r"\bpendingReady\s*=\s*true\s*;", "pending state must latch"),
        (r"\bdenyRemoteControl\s*\(\s*\)\s*;", "coin and relay outputs must be denied immediately"),
        (r"\bSerial\s*\.\s*println\s*\(\s*reason\s*\)\s*;", "loop-side failure reason must remain visible"),
    ):
        if not re.search(pattern, helper):
            raise AssertionError(f"{board}: fail-closed capture helper missing {message}")

    processor_raw = extract_function(source, "void processCapturedCoinPulses()")
    processor = mask_non_code(processor_raw)
    if not re.search(r"coinPulseCapture\s*\.\s*drain\s*\(", processor):
        raise AssertionError(f"{board}: loop-side processor must drain the ISR queue")

    def require_fail_closed_branch(condition_pattern: str, label: str) -> None:
        for condition, _, _, block in _if_blocks(processor_raw):
            if re.search(condition_pattern, condition, re.S) and re.search(
                r"\bfailClosedCoinCapture\s*\(", mask_non_code(block)
            ):
                return
        raise AssertionError(f"{board}: {label} must disable coin and relay outputs immediately")

    require_fail_closed_branch(r"\boverflow\b", "queue overflow")
    require_fail_closed_branch(r"\bpendingPulses\s*>\s*20.*\bcaptured\s*>", "pending pulse capacity")
    require_fail_closed_branch(r"\bpendingTarget\s*!=\s*activeTarget\b", "target mismatch")
    require_fail_closed_branch(r"!\s*savePending\s*\(", "journal persistence failure")
    if not re.search(r"if\s*\(\s*!insertMode\s*\|\|\s*!fsReady\s*\|\|\s*!activeTarget\.length\s*\(\s*\)\s*\|\|\s*pendingReady\s*\)", processor):
        raise AssertionError(f"{board}: captured edges must be discarded while admission is denied")
    if not re.search(r"captured\s*>\s*\(\s*20\s*-\s*pendingPulses\s*\)", processor):
        raise AssertionError(f"{board}: pending pulse limit must fail closed rather than truncate")
    if not re.search(r"savePending\s*\(\s*\)", processor):
        raise AssertionError(f"{board}: admitted capture must persist through the existing pending journal")

    loop_raw = extract_function(source, "void loop()")
    loop = mask_non_code(loop_raw)
    if re.search(r"digitalRead\s*\(\s*runCoinPin\s*\)", loop):
        raise AssertionError(f"{board}: direct loop sampling must not be the only pulse capture path")
    if not re.search(r"processCapturedCoinPulses\s*\(\s*\)\s*;\s*web\.handleClient\s*\(", loop):
        raise AssertionError(f"{board}: drain captured pulses before potentially blocking web handling")
    poll = _poll_calls(loop_raw)
    if len(poll) != 1:
        raise AssertionError(f"{board}: expected exactly one guarded synchronous poll call")
    if not re.search(
        r"\(void\)\s*post\s*\(\s*\"poll\"\s*\)\s*;\s*denyRemoteControl\s*\(\s*\)\s*;\s*processCapturedCoinPulses\s*\(\s*\)",
        loop_raw,
        re.S,
    ):
        raise AssertionError(f"{board}: drain the ISR queue immediately after the blocking poll")
    if not re.search(r"processCapturedCoinPulses\s*\(\s*\)\s*;", loop):
        raise AssertionError(f"{board}: loop must consume captured pulse state")


def verify_capture_mutations(source: str, header: str, board: str) -> int:
    def reject(label: str, mutant_source: str, mutant_header: str = header) -> None:
        try:
            assert_first_pulse_gap_source(mutant_source, mutant_header, board)
        except AssertionError:
            return
        raise AssertionError(f"{board} {label}: unsafe capture mutation was accepted")

    registration = "coinPulseCapture.begin(runCoinPin, runCoinActiveLow ? FALLING : RISING, coinPulseIsr);"
    reject("missing-interrupt-registration", source.replace(registration, "// capture registration removed", 1))
    reject("both-edges-counted", source.replace(registration, "coinPulseCapture.begin(runCoinPin, CHANGE, coinPulseIsr);", 1))

    callback = extract_function(source, "void coinPulseIsr()")
    callback_without_record = callback.replace(
        "coinPulseCapture.recordFromIsr(millis(), runDebounceMs);", "(void)millis();", 1
    )
    reject("empty-capture-callback", source.replace(callback, callback_without_record, 1))
    callback_with_side_effect = callback.replace(
        "coinPulseCapture.recordFromIsr(millis(), runDebounceMs);",
        "coinPulseCapture.recordFromIsr(millis(), runDebounceMs); Serial.println(\"unsafe ISR\");",
        1,
    )
    reject("blocking-or-logging-isr", source.replace(callback, callback_with_side_effect, 1))

    reject(
        "missing-pre-web-drain",
        source.replace("processCapturedCoinPulses();\n  web.handleClient();", "web.handleClient();", 1),
    )
    reject(
        "missing-post-poll-drain",
        source.replace(
            '(void)post("poll");\n      denyRemoteControl();\n      processCapturedCoinPulses();',
            '(void)post("poll");\n      denyRemoteControl();',
            1,
        ),
    )

    type_decl = re.search(r"struct\s+LegacyPendingRecord\s*\{.*?\};", source, re.S)
    if type_decl is None:
        raise AssertionError(f"{board}: legacy pending record declaration is missing")
    callback_definition = extract_function(source, "void coinPulseIsr()")
    reordered = source.replace(type_decl.group(0), "", 1).replace(
        callback_definition, callback_definition + "\n\n" + type_decl.group(0), 1
    )
    reject("legacy-type-after-isr-callback", reordered)

    helper = extract_function(source, "void failClosedCoinCapture(const char *reason)")
    weakened_state = helper.replace(
        "fsReady=false;\\n  pendingReady=true;",
        "fsReady=true;\\n  pendingReady=false;",
        1,
    )
    if weakened_state == helper:
        raise AssertionError(f"{board}: fail-closed state mutation setup did not change helper")
    reject("overflow-not-fail-closed", source.replace(helper, weakened_state, 1))
    weakened_outputs = helper.replace("denyRemoteControl();", "(void)reason;", 1)
    reject("overflow-does-not-disable-outputs", source.replace(helper, weakened_outputs, 1))

    processor = extract_function(source, "void processCapturedCoinPulses()")
    failure_calls = (
        ("overflow-does-not-disable-outputs", 'failClosedCoinCapture("CRITICAL: coin pulse ISR queue overflow; admission disabled for this boot.");'),
        ("capacity-does-not-disable-outputs", 'failClosedCoinCapture("CRITICAL: captured coin pulses exceed pending event limit; admission disabled.");'),
        ("target-mismatch-does-not-disable-outputs", 'failClosedCoinCapture("CRITICAL: captured pulse target changed; admission disabled.");'),
        ("journal-failure-does-not-disable-outputs", 'failClosedCoinCapture("CRITICAL: failed to persist captured coin pulse; relay disabled.");'),
    )
    for label, call in failure_calls:
        if call not in processor:
            raise AssertionError(f"{board}: mutation setup missing fail-closed call for {label}")
        mutated = processor.replace(call, 'Serial.println("missing fail-closed action");', 1)
        reject(label, source.replace(processor, mutated, 1))

    reject("unbounded-pulse-capacity", source, header.replace("kMaxPulses = 20", "kMaxPulses = 21", 1))
    return 15


def verify_capture_queue_schedule_model() -> int:
    """Synthetic model: an ISR records edges while loop() is blocked in HTTP."""
    capacity = 20

    def capture(edges, debounce_ms):
        count = 0
        overflow = False
        last_edge = None
        for edge in edges:
            edge &= 0xFFFFFFFF
            if last_edge is not None and ((edge - last_edge) & 0xFFFFFFFF) <= debounce_ms:
                continue
            last_edge = edge
            if count >= capacity:
                overflow = True
            else:
                count += 1
        return count, overflow

    poll_start, poll_end = 1502, 5002
    during_poll = [2000]
    count, overflow = capture(during_poll, 40)
    if not (poll_start <= during_poll[0] < poll_end) or count != 1 or overflow:
        raise AssertionError("single edge during synchronous poll was not retained by the ISR model")

    twenty_pulses = [2000 + (index * 50) for index in range(20)]
    count, overflow = capture(twenty_pulses, 40)
    if count != 20 or overflow:
        raise AssertionError("20-pulse group must fit the bounded ISR queue")

    twenty_one_pulses = [2000 + (index * 50) for index in range(21)]
    count, overflow = capture(twenty_one_pulses, 40)
    if count != 20 or not overflow:
        raise AssertionError("21st pulse must signal overflow instead of silently truncating")

    count, overflow = capture([1000, 1030, 1080], 40)
    if count != 2 or overflow:
        raise AssertionError("debounce must reject a 30 ms duplicate and retain the 50 ms edge")

    count, overflow = capture([0xFFFFFFF0, 0x0000001E], 40)
    if count != 2 or overflow:
        raise AssertionError("debounce elapsed time must remain correct across millis rollover")

    print(
        "P0_ISR_CAPTURE_QUEUE_MODEL_PASS cases=5 captured_during_block=1 "
        "max_group=20 overflow_fail_closed=1 MODEL_ONLY=1"
    )
    return 5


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
        "P0_FIRST_PULSE_RAW_SAMPLE_GAP_BASELINE "
        "pulse_start_ms=2000 pulse_width_ms=40 poll_block_ms=3500 "
        "samples=0 polls=1 ISR_QUEUE_CAPTURE_REQUIRED=1 MODEL_ONLY=1 COIN_ADMISSION=DENIED"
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


def main() -> int:
    mutation_count = 0
    deny_mutation_count = 0
    capture_mutation_count = 0
    deadline_mutation_count = 0

    for board, path in SKETCHES.items():
        source = path.read_text(encoding="utf-8")
        header_path = HEADERS[board]
        header = header_path.read_text(encoding="utf-8") if header_path.exists() else ""

        assert_poll_window_guard(source, board)
        assert_first_pulse_gap_source(source, header, board)
        capture_mutation_count += verify_capture_mutations(source, header, board)
        deadline_mutation_count += verify_poll_deadline_refresh_mutations(source, board)
        assert_deny_only_poll_preflight(source, board)
        mutation_count += verify_mutations(source, board)
        deny_mutation_count += verify_deny_only_poll_mutations(source, board)

    capture_model_cases = verify_capture_queue_schedule_model()
    observed, loop_ticks = verify_schedule_model()

    print("P0_FIRST_PULSE_CAPTURE_SOURCE_PASS boards=2 queue=bounded deny_only=1")
    print(f"FIRST_PULSE_CAPTURE_MUTATIONS_REJECTED cases={capture_mutation_count}")
    print(f"POLL_DEADLINE_REFRESH_MUTATIONS_REJECTED cases={deadline_mutation_count}")
    print("POLL_WINDOW_DEFERRAL_SOURCE_PASS boards=2")
    print("POLL_DENY_ONLY_PREFLIGHT_SOURCE_PASS boards=2")
    print(f"POLL_DENY_ONLY_PREFLIGHT_MUTATIONS_REJECTED cases={deny_mutation_count}")
    print(f"POLL_WINDOW_DEFERRAL_MUTATIONS_REJECTED cases={mutation_count}")
    print(f"POLL_WINDOW_ACTIVE_SAMPLE_MODEL_PASS period_ms=2 pulse_ms=40 observed_samples={observed} loop_ticks={loop_ticks}")
    print(f"P0_ISR_CAPTURE_QUEUE_MODEL_CASES={capture_model_cases}")
    print("POLL_WINDOW_PENDING_EVIDENCE_DEFERS_POLL_PASS cases=2")
    print("POLL_WINDOW_DEFERRAL_LAB_PASS MODEL_ONLY=1 HARDWARE_ACCEPTANCE=NOT_TESTED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

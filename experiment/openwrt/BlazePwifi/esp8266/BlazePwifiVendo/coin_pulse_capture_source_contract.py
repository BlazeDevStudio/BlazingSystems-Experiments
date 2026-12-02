#!/usr/bin/env python3
"""Source-linked checks for the ESP8266/ESP32 timestamped capture contract."""
import re

from firmware_source_extract import extract_function, mask_non_code


def assert_capture_source(source: str, header: str, board: str) -> None:
    masked = mask_non_code(source)
    masked_header = mask_non_code(header)
    if '#include "CoinPulseCapture.h"' not in source:
        raise AssertionError(f"{board}: sketch must include CoinPulseCapture.h")
    if not re.search(r"\bCoinPulseCapture\s+coinPulseCapture\s*;", masked):
        raise AssertionError(f"{board}: one bounded capture queue must be owned by the sketch")
    begin = mask_non_code(extract_function(header, "bool begin("))
    if not re.search(r"if\s*\(\s*!\s*isSupportedCoinPin\s*\(\s*pin\s*\)\s*\|\|\s*handler\s*==\s*nullptr\s*\)", begin):
        raise AssertionError(f"{board}: begin must reject board-invalid coin pins and null ISR handlers before mapping")
    supported_pin = mask_non_code(extract_function(header, "static bool isSupportedCoinPin("))
    if begin.find("!isSupportedCoinPin(pin)") < 0 or begin.find("!isSupportedCoinPin(pin)") > begin.find("digitalPinToInterrupt(pin)"):
        raise AssertionError(f"{board}: coin pin domain must be checked before digitalPinToInterrupt")
    if board == "ESP8266":
        if not all(token in supported_pin for token in ("pin >= 0", "pin <= 16", "pin != 15", "pin != 16")):
            raise AssertionError("ESP8266: begin must reject strap/UART0/GPIO16 coin-input pins")
        if not re.search(r"\bpin\s*!=\s*1\b", supported_pin) or not re.search(r"\bpin\s*!=\s*3\b", supported_pin):
            raise AssertionError("ESP8266: begin must reserve exact UART0 GPIO1/GPIO3 coin-input pins")
    else:
        if not all(token in supported_pin for token in ("pin >= 0", "pin <= 33", "pin >= 6", "pin <= 11", "pin != 5", "pin != 12", "pin != 15")):
            raise AssertionError("ESP32: begin must reject unsupported, flash, UART0 and strapping coin-input pins")
        if not re.search(r"\bpin\s*!=\s*1\b", supported_pin) or not re.search(r"\bpin\s*!=\s*3\b", supported_pin):
            raise AssertionError("ESP32: begin must reserve exact UART0 GPIO1/GPIO3 coin-input pins")
    if not re.search(r"const int interrupt\s*=\s*digitalPinToInterrupt\s*\(\s*pin\s*\)", begin):
        raise AssertionError(f"{board}: begin must resolve the board interrupt mapping once")
    if not re.search(r"if\s*\(\s*_attached\s*\)\s*return\s+false\s*;", begin):
        raise AssertionError(f"{board}: begin must reject a second initialization before queue reset")
    attached_guard = begin.find("if (_attached) return false;")
    pin_guard = begin.find("if (!isSupportedCoinPin(pin) || handler == nullptr)")
    mapping_at = begin.find("digitalPinToInterrupt(pin)")
    interrupt_check = begin.find("if (interrupt < 0)")
    reset_at = begin.find("_count = 0;")
    attach_at = begin.find("attachInterrupt(interrupt, handler, edgeMode);")
    if not (0 <= attached_guard < pin_guard < mapping_at < interrupt_check < reset_at < attach_at):
        raise AssertionError(f"{board}: one-shot guard and validation must precede queue reset and attachment")
    if not re.search(r"if\s*\(\s*interrupt\s*<\s*0\s*\)", begin):
        raise AssertionError(f"{board}: begin must reject unmapped interrupt IDs")
    if re.search(r"\b(?:detachIfAttached|detachInterrupt|_interrupt)\b", masked_header):
        raise AssertionError(f"{board}: one-shot capture queue must not detach/reinitialize an attached ISR")
    if not re.search(
        r"attachInterrupt\s*\(\s*interrupt\s*,\s*handler\s*,\s*edgeMode\s*\)\s*;\s*_attached\s*=\s*true\s*;\s*return\s+true\s*;",
        begin,
    ):
        raise AssertionError(f"{board}: begin may report success only after attaching the validated interrupt")
    if not re.search(r"struct\s+CoinPulseEvent\s*\{\s*uint32_t\s+atMs\s*;\s*\};", masked_header):
        raise AssertionError(f"{board}: queue event must carry the accepted edge timestamp")
    if not re.search(r"enum\s*\{\s*kMaxPulses\s*=\s*20\s*\}", masked_header):
        raise AssertionError(f"{board}: queue capacity must remain exactly 20")
    if not re.search(r"uint32_t\s+_edgeTimes\s*\[\s*kMaxPulses\s*\]", masked_header):
        raise AssertionError(f"{board}: queue must store each edge timestamp in fixed storage")
    if not re.search(
        r"void\s+drain\s*\(\s*CoinPulseEvent\s*\*\s*events\s*,\s*uint8_t\s+capacity\s*,\s*uint8_t\s*\*\s*count\s*,\s*bool\s*\*\s*overflow\s*\)",
        masked_header,
    ):
        raise AssertionError(f"{board}: drain API must return timestamped events, not only a count")

    drain = mask_non_code(extract_function(header, "void drain("))
    if not re.search(
        r"if\s*\(\s*count\s*==\s*nullptr\s*\|\|\s*overflow\s*==\s*nullptr\s*\)\s*return\s*;",
        drain,
    ):
        raise AssertionError(f"{board}: drain must reject either null status output before touching the queue")
    status_guard_at = drain.find("if (count == nullptr || overflow == nullptr) return;")
    lock_token = "portENTER_CRITICAL(&_mux);" if board == "ESP32" else "noInterrupts();"
    if not (0 <= status_guard_at < drain.find(lock_token)):
        raise AssertionError(f"{board}: null status outputs must be rejected before acquiring the queue lock")
    if not re.search(
        r"if\s*\(\s*available\s*>\s*capacity\s*\|\|\s*\(\s*available\s*>\s*0\s*&&\s*events\s*==\s*nullptr\s*\)\s*\)\s*\{\s*\*count\s*=\s*0\s*;\s*\*overflow\s*=\s*true\s*;\s*\}\s*else\s*\{",
        drain,
        re.S,
    ):
        raise AssertionError(f"{board}: invalid drain output must fail closed without consuming queued events")
    drain_else = drain.find("} else {")
    if drain_else < 0 or "_count = 0;" in drain[:drain_else] or "_overflow = false;" in drain[:drain_else]:
        raise AssertionError(f"{board}: queue reset must occur only after a complete output copy")
    if drain.find("_count = 0;", drain_else) < 0 or drain.find("_overflow = false;", drain_else) < 0:
        raise AssertionError(f"{board}: successful drain must reset queue and overflow state after copying")
    if not re.search(r"events\s*\[\s*i\s*\]\s*\.\s*atMs\s*=\s*_edgeTimes\s*\[\s*i\s*\]", masked_header):
        raise AssertionError(f"{board}: drain must copy every retained timestamp to the caller")
    if not re.search(r"_edgeTimes\s*\[\s*_count\+\+\s*\]\s*=\s*nowMs", masked_header):
        raise AssertionError(f"{board}: ISR must enqueue the timestamp for each accepted edge")
    if not re.search(
        r"if\s*\(\s*_count\s*>=\s*kMaxPulses\s*\)\s*\{\s*_overflow\s*=\s*true\s*;\s*\}\s*else\s*\{\s*_edgeTimes\s*\[\s*_count\+\+\s*\]\s*=\s*nowMs\s*;\s*\}",
        masked_header,
    ):
        raise AssertionError(f"{board}: overflow must latch rather than truncate silently")
    if not re.search(r"\(\s*uint32_t\s*\)\s*\(\s*nowMs\s*-\s*_lastAcceptedMs\s*\)", masked_header):
        raise AssertionError(f"{board}: ISR debounce must use wrap-safe unsigned elapsed time")
    if board == "ESP32":
        for token in ("portENTER_CRITICAL_ISR", "portEXIT_CRITICAL_ISR", "portENTER_CRITICAL", "portEXIT_CRITICAL"):
            if token not in masked_header:
                raise AssertionError(f"{board}: ISR/task queue access must share the portMUX")
    else:
        if "noInterrupts();" not in masked_header or "interrupts();" not in masked_header:
            raise AssertionError(f"{board}: task-side drain must mask ESP8266 interrupts")

    drain = mask_non_code(extract_function(header, "void drain("))
    copy_at = drain.find("events[i].atMs = _edgeTimes[i];")
    reset_at = drain.find("_count = 0;")
    overflow_reset_at = drain.find("_overflow = false;")
    if board == "ESP32":
        lock_at = drain.find("portENTER_CRITICAL(&_mux);")
        unlock_at = drain.find("portEXIT_CRITICAL(&_mux);")
    else:
        lock_at = drain.find("noInterrupts();")
        unlock_at = drain.find("interrupts();")
    if not (0 <= lock_at < copy_at < reset_at < overflow_reset_at < unlock_at):
        raise AssertionError(
            f"{board}: drain lock must cover timestamp copy, then queue and overflow reset, before unlock"
        )

    callback = mask_non_code(extract_function(source, "void coinPulseIsr()"))
    if not re.search(
        r"coinPulseCapture\s*\.\s*recordFromIsr\s*\(\s*millis\s*\(\s*\)\s*,\s*runDebounceMs\s*\)",
        callback,
    ):
        raise AssertionError(f"{board}: ISR must publish only a timestamped edge")
    if re.search(
        r"\b(?:Serial|digitalWrite|pinMode|post|String|malloc|calloc|realloc|new|WiFi|HTTPClient|LittleFS|Preferences|psa_)\b",
        callback,
    ):
        raise AssertionError(f"{board}: ISR callback contains a forbidden side effect")

    setup = mask_non_code(extract_function(source, "void setup()"))
    configure_at = setup.find("configureRuntimePins(")
    deny_at = setup.find("denyRemoteControl();")
    attach_at = setup.find("coinPulseCapture.begin(")
    connect_at = setup.find("connectSta(")
    if not (0 <= configure_at < deny_at < attach_at < connect_at):
        raise AssertionError(f"{board}: configure pins, deny outputs, then attach ISR before network waits")
    if not re.search(
        r"if\s*\(\s*!\s*coinPulseCapture\.begin\s*\([^;]*\)\s*\)\s*\{\s*failClosedCoinCapture\s*\(",
        setup,
        re.S,
    ):
        raise AssertionError(f"{board}: failed interrupt attachment must latch fail-closed before network waits")

    processor_raw = extract_function(source, "void processCapturedCoinPulses()")
    processor = mask_non_code(processor_raw)
    if not re.search(
        r"coinPulseCapture\s*\.\s*drain\s*\(\s*events\s*,\s*CoinPulseCapture::kMaxPulses\s*,\s*&captured\s*,\s*&overflow\s*\)",
        processor,
    ):
        raise AssertionError(f"{board}: loop-side processor must drain the timestamped event array")
    if not re.search(r"if\s*\(\s*overflow\s*\)\s*\{[^{}]*failClosedCoinCapture\s*\(", processor, re.S):
        raise AssertionError(f"{board}: queue overflow must fail closed")
    if not re.search(
        r"if\s*\(\s*groups\s*>\s*1\s*\)\s*\{[^{}]*failClosedCoinCapture\s*\(",
        processor,
        re.S,
    ):
        raise AssertionError(f"{board}: multiple pulse groups must not be merged into one pending record")
    if not re.search(
        r"if\s*\(\s*pendingReady\s*\)\s*\{[^{}]*failClosedCoinCapture\s*\(",
        processor,
        re.S,
    ):
        raise AssertionError(f"{board}: a pulse during an unresolved pending event must fail closed")
    if not re.search(
        r"if\s*\(\s*!\s*insertMode\s*\|\|\s*!\s*fsReady\s*\|\|\s*!\s*activeTarget\.length\s*\(\s*\)\s*\)\s*\{[^{}]*failClosedCoinCapture\s*\([^)]*\)\s*;\s*return\s*;\s*\}",
        processor,
        re.S,
    ):
        raise AssertionError(
            f"{board}: denied-admission pulses must fail closed and return before pending/credit processing"
        )
    if not re.search(r"events\s*\[\s*i\s*\]\s*\.\s*atMs\s*-\s*previous", processor):
        raise AssertionError(f"{board}: group boundaries must be computed from each captured timestamp")
    if not re.search(r"lastEdge\s*=\s*events\s*\[\s*i\s*\]\s*\.\s*atMs\s*;", processor):
        raise AssertionError(f"{board}: lastEdge must use the captured edge time, not loop time")
    if not re.search(r"savePending\s*\(\s*\)", processor):
        raise AssertionError(f"{board}: admitted events must use the existing pending journal")

    fail_closed_requirements = (
        (
            r"if\s*\(\s*pendingTarget\s*!=\s*activeTarget\s*\)\s*\{[^{}]*failClosedCoinCapture\s*\(",
            "target/session mismatch",
        ),
        (
            r"if\s*\(\s*!\s*savePending\s*\(\s*\)\s*\)\s*\{[^{}]*failClosedCoinCapture\s*\(",
            "pending-journal persistence failure",
        ),
        (
            r"if\s*\(\s*pendingPulses\s*>\s*20\s*\|\|\s*captured\s*>\s*\(\s*20\s*-\s*pendingPulses\s*\)\s*\)\s*\{[^{}]*failClosedCoinCapture\s*\(",
            "pending event capacity",
        ),
    )
    for pattern, label in fail_closed_requirements:
        if not re.search(pattern, processor, re.S):
            raise AssertionError(f"{board}: {label} must fail closed")

    # The fail-closed helper latches outputs but does not unwind this processor.
    # Require every guarded branch to return before later pulse-state mutations.
    fail_closed_calls = list(re.finditer(r"\bfailClosedCoinCapture\s*\(", processor))
    if not fail_closed_calls:
        raise AssertionError(f"{board}: capture processor has no fail-closed branches")
    for branch_index, call in enumerate(fail_closed_calls, start=1):
        branch_end = processor.find("}", call.end())
        if branch_end < 0:
            raise AssertionError(
                f"{board}: fail-closed capture branch {branch_index} has no closing branch"
            )
        branch = processor[call.start():branch_end]
        if not re.search(
            r"\bfailClosedCoinCapture\s*\([^;]*\)\s*;\s*return\s*;",
            branch,
            re.S,
        ):
            raise AssertionError(
                f"{board}: fail-closed capture branch {branch_index} must return immediately after latching"
            )

    helper = mask_non_code(extract_function(source, "void failClosedCoinCapture(const char *reason)"))
    for token, label in (
        ("fsReady=false;", "storage readiness"),
        ("pendingReady=true;", "pending fail-closed latch"),
        ("denyRemoteControl();", "coin and relay output denial"),
        ("Serial.println(reason);", "loop-side failure reason"),
    ):
        if token not in helper:
            raise AssertionError(f"{board}: fail-closed helper missing {label}")

    loop_source = extract_function(source, "void loop()")
    loop = mask_non_code(loop_source)
    if re.search(r"digitalRead\s*\(\s*runCoinPin\s*\)", loop):
        raise AssertionError(f"{board}: loop sampling must not remain the only capture path")
    if not re.search(
        r"processCapturedCoinPulses\s*\(\s*\)\s*;\s*web\s*\.\s*handleClient\s*\(\s*\)\s*;\s*processCapturedCoinPulses\s*\(\s*\)\s*;",
        loop,
    ):
        raise AssertionError(f"{board}: drain before and after potentially blocking web handling")
    poll_matches = [
        match for match in re.finditer(r'\bpost\s*\(\s*"poll"\s*\)', loop_source)
        if loop[match.start():match.start() + 4] == "post"
    ]
    if len(poll_matches) != 1 or not re.match(
        r'\bpost\s*\(\s*"poll"\s*\)\s*;\s*denyRemoteControl\s*\(\s*\)\s*;\s*processCapturedCoinPulses\s*\(\s*\)\s*;',
        loop_source[poll_matches[0].start():] if poll_matches else "",
        re.S,
    ):
        raise AssertionError(f"{board}: blocked-poll events must be drained only after outputs are denied")

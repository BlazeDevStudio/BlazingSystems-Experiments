"""Source-linked firmware invariants and mutation tests for coin edge capture.

This module owns source extraction and fail-closed contract checks only.
"""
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
    if not re.search(r"if\s*\(\s*pin\s*<\s*0\s*\|\|\s*handler\s*==\s*nullptr\s*\)", begin):
        raise AssertionError(f"{board}: begin must reject negative pins and null ISR handlers")
    if not re.search(r"const int interrupt\s*=\s*digitalPinToInterrupt\s*\(\s*pin\s*\)", begin):
        raise AssertionError(f"{board}: begin must resolve the board interrupt mapping once")
    if not re.search(r"_interrupt\s*=\s*interrupt\s*;", begin):
        raise AssertionError(f"{board}: begin must retain the resolved interrupt ID for safe detach")
    if not re.search(r"if\s*\(\s*interrupt\s*<\s*0\s*\)", begin):
        raise AssertionError(f"{board}: begin must reject unmapped interrupt IDs")
    if begin.count("detachIfAttached();") != 3:
        raise AssertionError(f"{board}: failed or repeated attachment must detach the prior ISR")
    if not re.search(
        r"attachInterrupt\s*\(\s*_interrupt\s*,\s*handler\s*,\s*edgeMode\s*\)\s*;\s*_attached\s*=\s*true\s*;\s*return\s+true\s*;",
        begin,
    ):
        raise AssertionError(f"{board}: begin may report success only after attaching the validated interrupt")
    detach = mask_non_code(extract_function(header, "void detachIfAttached()"))
    if not re.search(r"if\s*\(\s*_attached\s*\)\s*detachInterrupt\s*\(\s*_interrupt\s*\)", detach):
        raise AssertionError(f"{board}: detach must use the stored interrupt mapping")
    if "_interrupt = -1;" not in detach or "_attached = false;" not in detach:
        raise AssertionError(f"{board}: detach must clear attachment state")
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
    if board == "ESP32":
        lock_at = drain.find("portENTER_CRITICAL(&_mux);")
        unlock_at = drain.find("portEXIT_CRITICAL(&_mux);")
    else:
        lock_at = drain.find("noInterrupts();")
        unlock_at = drain.find("interrupts();")
    if not (0 <= lock_at < copy_at < reset_at < unlock_at):
        raise AssertionError(
            f"{board}: drain lock must cover timestamp copy and queue reset before unlock"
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
        r"if\s*\(\s*!\s*insertMode\s*\|\|\s*!\s*fsReady\s*\|\|\s*!\s*activeTarget\.length\s*\(\s*\)\s*\)\s*\{[^{}]*return\s*;",
        processor,
        re.S,
    ):
        raise AssertionError(f"{board}: events captured while admission is denied must be discarded")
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


def expect_rejected(label: str, source: str, header: str, board: str) -> None:
    try:
        assert_capture_source(source, header, board)
    except AssertionError:
        print(f"CAPTURE_MUTATION_REJECTED {board} {label}")
        return
    raise AssertionError(f"{board}: unsafe capture mutation was accepted: {label}")


def verify_mutations(source: str, header: str, board: str) -> int:
    expect_rejected(
        "begin-does-not-return-status",
        source,
        header.replace("bool begin(", "void begin(", 1),
        board,
    )
    expect_rejected(
        "begin-accepts-negative-pin",
        source,
        header.replace("if (pin < 0 || handler == nullptr)", "if (handler == nullptr)", 1),
        board,
    )
    expect_rejected(
        "begin-accepts-unmapped-interrupt",
        source,
        header.replace("if (interrupt < 0)", "if (interrupt >= 0)", 1),
        board,
    )
    expect_rejected(
        "begin-does-not-store-resolved-interrupt",
        source,
        header.replace("_interrupt = interrupt;", "_interrupt = pin;", 1),
        board,
    )
    expect_rejected(
        "begin-accepts-null-handler",
        source,
        header.replace("if (pin < 0 || handler == nullptr)", "if (pin < 0)", 1),
        board,
    )
    expect_rejected(
        "begin-does-not-detach-on-invalid-request",
        source,
        header.replace(
            "if (pin < 0 || handler == nullptr) {\n      detachIfAttached();",
            "if (pin < 0 || handler == nullptr) {",
            1,
        ),
        board,
    )
    setup_failure_block = (
        "if (!coinPulseCapture.begin(runCoinPin, runCoinActiveLow ? FALLING : RISING, coinPulseIsr)) {\n"
        "    failClosedCoinCapture(\"CRITICAL: coin interrupt pin or handler is invalid; admission disabled.\");\n"
        "  }"
    )
    if setup_failure_block not in source:
        raise AssertionError(f"{board}: interrupt attach fail-closed mutation anchor missing")
    ignored_attach_result = source.replace(
        setup_failure_block,
        "coinPulseCapture.begin(runCoinPin, runCoinActiveLow ? FALLING : RISING, coinPulseIsr);",
        1,
    )
    expect_rejected("interrupt-attach-result-ignored", ignored_attach_result, header, board)

    callback = extract_function(source, "void coinPulseIsr()")
    noisy_callback = callback.replace(
        "coinPulseCapture.recordFromIsr(millis(), runDebounceMs);",
        'coinPulseCapture.recordFromIsr(millis(), runDebounceMs); Serial.println("unsafe ISR");',
        1,
    )
    expect_rejected("ISR-side-effect", source.replace(callback, noisy_callback, 1), header, board)

    registration = (
        "denyRemoteControl();\n"
        "  if (!coinPulseCapture.begin(runCoinPin, runCoinActiveLow ? FALLING : RISING, coinPulseIsr)) {\n"
        "    failClosedCoinCapture(\"CRITICAL: coin interrupt pin or handler is invalid; admission disabled.\");\n"
        "  }"
    )
    swapped = (
        "if (!coinPulseCapture.begin(runCoinPin, runCoinActiveLow ? FALLING : RISING, coinPulseIsr)) {\n"
        "    failClosedCoinCapture(\"CRITICAL: coin interrupt pin or handler is invalid; admission disabled.\");\n"
        "  }\n"
        "  denyRemoteControl();"
    )
    expect_rejected("attach-before-deny", source.replace(registration, swapped, 1), header, board)

    drain = extract_function(header, "void drain(")
    if board == "ESP32":
        early_unlock = drain.replace(
            "    const uint8_t available = _count;",
            "    portEXIT_CRITICAL(&_mux);\n    const uint8_t available = _count;",
            1,
        )
    else:
        early_unlock = drain.replace(
            "    const uint8_t available = _count;",
            "    interrupts();\n    const uint8_t available = _count;",
            1,
        )
    if early_unlock == drain:
        raise AssertionError(f"{board}: drain-unlock mutation setup failed")
    expect_rejected(
        "drain-unlocked-before-copy",
        source,
        header.replace(drain, early_unlock, 1),
        board,
    )

    reset_marker = "    _count = 0;\n    _overflow = false;"
    early_reset_unlock = drain.replace(
        reset_marker,
        "    _overflow = false;\n#if defined(ESP32)\n    portEXIT_CRITICAL(&_mux);\n#else\n    interrupts();\n#endif\n    _count = 0;",
        1,
    )
    if early_reset_unlock == drain:
        raise AssertionError(f"{board}: drain-reset mutation setup failed")
    expect_rejected(
        "drain-unlocked-before-reset",
        source,
        header.replace(drain, early_reset_unlock, 1),
        board,
    )

    expect_rejected(
        "timestamp-copy-removed",
        source,
        header.replace("events[i].atMs = _edgeTimes[i];", "events[i].atMs = 0;", 1),
        board,
    )
    expect_rejected(
        "timestamp-not-used-for-grouping",
        source.replace("events[i].atMs - previous", "millis() - previous", 1),
        header,
        board,
    )
    expect_rejected(
        "timestamp-not-used-for-lastEdge",
        source.replace("lastEdge=events[i].atMs;", "lastEdge=millis();", 1),
        header,
        board,
    )
    expect_rejected(
        "burst-boundary-merged",
        source.replace("if (groups > 1)", "if (groups > 2)", 1),
        header,
        board,
    )
    expect_rejected(
        "overflow-truncated",
        source,
        header.replace(
            "if (_count >= kMaxPulses) {\n        _overflow = true;\n      } else {\n        _edgeTimes[_count++] = nowMs;\n      }",
            "_edgeTimes[_count++] = nowMs;",
            1,
        ),
        board,
    )
    expect_rejected(
        "unbounded-capacity",
        source,
        header.replace("kMaxPulses = 20", "kMaxPulses = 21", 1),
        board,
    )
    post_poll_sequence = (
        '(void)post("poll");\n'
        "      denyRemoteControl();\n"
        "      processCapturedCoinPulses();"
    )
    missing_post_deny = source.replace(
        post_poll_sequence,
        '(void)post("poll");\n      processCapturedCoinPulses();',
        1,
    )
    if missing_post_deny == source:
        raise AssertionError(f"{board}: blocked-poll post-deny mutation anchor missing")
    expect_rejected("blocked-poll-post-deny-removed", missing_post_deny, header, board)

    fail_closed_calls = (
        (
            "target-mismatch-not-fail-closed",
            'failClosedCoinCapture("CRITICAL: captured pulse target changed; admission disabled.");',
        ),
        (
            "journal-write-not-fail-closed",
            'failClosedCoinCapture("CRITICAL: failed to persist captured coin pulse; relay disabled.");',
        ),
        (
            "pending-capacity-not-fail-closed",
            'failClosedCoinCapture("CRITICAL: captured coin pulses exceed pending event limit; admission disabled.");',
        ),
        (
            "pending-ready-not-fail-closed",
            'failClosedCoinCapture("CRITICAL: pulse arrived while a prior coin event awaits reconciliation; admission disabled.");',
        ),
    )
    for label, call in fail_closed_calls:
        if call not in source:
            raise AssertionError(f"{board}: missing failure-injection anchor: {label}")
        mutated = source.replace(call, 'Serial.println("missing fail-closed action");', 1)
        expect_rejected(label, mutated, header, board)

    helper = extract_function(source, "void failClosedCoinCapture(const char *reason)")
    weakened = helper.replace("denyRemoteControl();", "(void)reason;", 1)
    if weakened == helper:
        raise AssertionError(f"{board}: deny-helper mutation setup failed")
    expect_rejected(
        "failure-helper-does-not-deny-outputs",
        source.replace(helper, weakened, 1),
        header,
        board,
    )
    return 23

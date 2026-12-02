#!/usr/bin/env python3
"""Failure-injection mutations for the source-linked coin capture contract."""
from firmware_source_extract import extract_function

from coin_pulse_capture_source_contract import assert_capture_source
from coin_pulse_capture_fail_closed_mutations import verify_fail_closed_return_mutations


def expect_rejected(label: str, source: str, header: str, board: str) -> None:
    try:
        assert_capture_source(source, header, board)
    except AssertionError:
        print(f"CAPTURE_MUTATION_REJECTED {board} {label}")
        return
    raise AssertionError(f"{board}: unsafe capture mutation was accepted: {label}")


def verify_mutations(source: str, header: str, board: str) -> int:
    rejected = 0

    def tracked_expect_rejected(
        label: str,
        mutated_source: str,
        mutated_header: str,
        target_board: str,
    ) -> None:
        nonlocal rejected
        expect_rejected(label, mutated_source, mutated_header, target_board)
        rejected += 1

    tracked_expect_rejected(
        "begin-does-not-return-status",
        source,
        header.replace("bool begin(", "void begin(", 1),
        board,
    )
    supported_pin_fn = extract_function(header, "static bool isSupportedCoinPin(")
    if board in ("ESP8266", "ESP32"):
        for gpio in (1, 3):
            marker = f"pin != {gpio} &&"
            uart_mutation = supported_pin_fn.replace(marker, "", 1)
            if uart_mutation == supported_pin_fn:
                raise AssertionError(f"ESP32: UART0 GPIO{gpio} capture mutation anchor missing")
            tracked_expect_rejected(
                f"begin-accepts-UART0-GPIO{gpio}",
                source,
                header.replace(supported_pin_fn, uart_mutation, 1),
                board,
            )
    negative_pin_mutation = supported_pin_fn.replace("pin >= 0", "pin >= -1", 1)
    tracked_expect_rejected(
        "begin-accepts-negative-pin",
        source,
        header.replace(supported_pin_fn, negative_pin_mutation, 1),
        board,
    )
    tracked_expect_rejected(
        "begin-accepts-unmapped-interrupt",
        source,
        header.replace("if (interrupt < 0)", "if (interrupt >= 0)", 1),
        board,
    )
    tracked_expect_rejected(
        "begin-accepts-null-handler",
        source,
        header.replace("if (!isSupportedCoinPin(pin) || handler == nullptr)", "if (!isSupportedCoinPin(pin) || false)", 1),
        board,
    )
    tracked_expect_rejected(
        "begin-allows-reinitialization",
        source,
        header.replace("if (_attached) return false;", "if (false) return false;", 1),
        board,
    )
    tracked_expect_rejected(
        "begin-resets-queue-before-reinitialization-guard",
        source,
        header.replace("if (_attached) return false;", "_count = 0;\n    if (_attached) return false;", 1),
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
    tracked_expect_rejected("interrupt-attach-result-ignored", ignored_attach_result, header, board)

    callback = extract_function(source, "void coinPulseIsr()")
    noisy_callback = callback.replace(
        "coinPulseCapture.recordFromIsr(millis(), runDebounceMs);",
        'coinPulseCapture.recordFromIsr(millis(), runDebounceMs); Serial.println("unsafe ISR");',
        1,
    )
    tracked_expect_rejected("ISR-side-effect", source.replace(callback, noisy_callback, 1), header, board)

    registration = (
        "denyRemoteControl();\n"
        "  if(!runtimePinConfigValid){\n"
        "    failClosedCoinCapture(\"CRITICAL: stored GPIO configuration invalid; coin interrupt not attached; admission disabled.\");\n"
        "  } else if (!coinPulseCapture.begin(runCoinPin, runCoinActiveLow ? FALLING : RISING, coinPulseIsr)) {\n"
        "    failClosedCoinCapture(\"CRITICAL: coin interrupt pin or handler is invalid; admission disabled.\");\n"
        "  }"
    )
    swapped = (
        "if(!runtimePinConfigValid){\n"
        "    failClosedCoinCapture(\"CRITICAL: stored GPIO configuration invalid; coin interrupt not attached; admission disabled.\");\n"
        "  } else if (!coinPulseCapture.begin(runCoinPin, runCoinActiveLow ? FALLING : RISING, coinPulseIsr)) {\n"
        "    failClosedCoinCapture(\"CRITICAL: coin interrupt pin or handler is invalid; admission disabled.\");\n"
        "  }\n"
        "  denyRemoteControl();"
    )
    tracked_expect_rejected("attach-before-deny", source.replace(registration, swapped, 1), header, board)

    drain = extract_function(header, "void drain(")
    status_guard = "if (count == nullptr || overflow == nullptr) return;"
    if status_guard not in drain:
        raise AssertionError(f"{board}: null status-pointer guard mutation anchor missing")
    tracked_expect_rejected(
        "drain-null-status-pointer-guard-removed",
        source,
        header.replace(drain, drain.replace(status_guard, "", 1), 1),
        board,
    )
    tracked_expect_rejected(
        "drain-null-status-pointer-guard-weakened",
        source,
        header.replace(
            drain,
            drain.replace(status_guard, "if (count == nullptr && overflow == nullptr) return;", 1),
            1,
        ),
        board,
    )
    output_guard = "if (available > capacity || (available > 0 && events == nullptr)) {"
    if output_guard not in drain:
        raise AssertionError(f"{board}: invalid-output preservation guard mutation anchor missing")
    tracked_expect_rejected(
        "drain-output-capacity-guard-removed",
        source,
        header.replace(drain, drain.replace(output_guard, "if (false) {", 1), 1),
        board,
    )
    invalid_output_reset = drain.replace(
        "*overflow = true;\n    } else {",
        "*overflow = true;\n      _count = 0;\n      _overflow = false;\n    } else {",
        1,
    )
    if invalid_output_reset == drain:
        raise AssertionError(f"{board}: invalid-output reset mutation setup failed")
    tracked_expect_rejected(
        "drain-consumes-queue-on-invalid-output",
        source,
        header.replace(drain, invalid_output_reset, 1),
        board,
    )
    invalid_overflow_reset = drain.replace(
        "*overflow = true;\n    } else {",
        "*overflow = true;\n      _overflow = false;\n    } else {",
        1,
    )
    if invalid_overflow_reset == drain:
        raise AssertionError(f"{board}: invalid-output overflow reset mutation setup failed")
    tracked_expect_rejected(
        "drain-clears-overflow-latch-on-invalid-output",
        source,
        header.replace(drain, invalid_overflow_reset, 1),
        board,
    )

    early_overflow_reset = drain.replace(
        "const bool failed = _overflow;",
        "const bool failed = _overflow;\n      _overflow = false;",
        1,
    )
    if early_overflow_reset == drain:
        raise AssertionError(f"{board}: early overflow reset mutation setup failed")
    tracked_expect_rejected(
        "drain-clears-overflow-before-output-copy",
        source,
        header.replace(drain, early_overflow_reset, 1),
        board,
    )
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
    tracked_expect_rejected(
        "drain-unlocked-before-copy",
        source,
        header.replace(drain, early_unlock, 1),
        board,
    )

    reset_marker = "      _count = 0;\n      _overflow = false;"
    early_reset_unlock = drain.replace(
        reset_marker,
        "      _overflow = false;\n#if defined(ESP32)\n      portEXIT_CRITICAL(&_mux);\n#else\n      interrupts();\n#endif\n      _count = 0;",
        1,
    )
    if early_reset_unlock == drain:
        raise AssertionError(f"{board}: drain-reset mutation setup failed")
    tracked_expect_rejected(
        "drain-unlocked-before-reset",
        source,
        header.replace(drain, early_reset_unlock, 1),
        board,
    )

    tracked_expect_rejected(
        "timestamp-copy-removed",
        source,
        header.replace("events[i].atMs = _edgeTimes[i];", "events[i].atMs = 0;", 1),
        board,
    )
    tracked_expect_rejected(
        "timestamp-not-used-for-grouping",
        source.replace("events[i].atMs - previous", "millis() - previous", 1),
        header,
        board,
    )
    tracked_expect_rejected(
        "timestamp-not-used-for-lastEdge",
        source.replace("lastEdge=events[i].atMs;", "lastEdge=millis();", 1),
        header,
        board,
    )
    tracked_expect_rejected(
        "burst-boundary-merged",
        source.replace("if (groups > 1)", "if (groups > 2)", 1),
        header,
        board,
    )
    tracked_expect_rejected(
        "overflow-truncated",
        source,
        header.replace(
            "if (_count >= kMaxPulses) {\n        _overflow = true;\n      } else {\n        _edgeTimes[_count++] = nowMs;\n      }",
            "_edgeTimes[_count++] = nowMs;",
            1,
        ),
        board,
    )
    tracked_expect_rejected(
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
    tracked_expect_rejected("blocked-poll-post-deny-removed", missing_post_deny, header, board)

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
        tracked_expect_rejected(label, mutated, header, board)

    helper = extract_function(source, "void failClosedCoinCapture(const char *reason)")
    weakened = helper.replace("denyRemoteControl();", "(void)reason;", 1)
    if weakened == helper:
        raise AssertionError(f"{board}: deny-helper mutation setup failed")
    tracked_expect_rejected(
        "failure-helper-does-not-deny-outputs",
        source.replace(helper, weakened, 1),
        header,
        board,
    )
    denied_pulse_latch = 'failClosedCoinCapture("CRITICAL: unexpected pulse while admission denied; no credit; manual reconciliation required.");'
    if denied_pulse_latch not in source:
        raise AssertionError(f"{board}: denied-pulse fail-closed mutation anchor missing")
    tracked_expect_rejected(
        "denied-pulse-not-fail-closed",
        source.replace(denied_pulse_latch, 'Serial.println("missing denied-pulse latch");', 1),
        header,
        board,
    )

    denied_pulse_return = (
        'failClosedCoinCapture("CRITICAL: unexpected pulse while admission denied; no credit; manual reconciliation required.");\n'
        '    return;'
    )
    if denied_pulse_return not in source:
        raise AssertionError(f"{board}: denied-pulse return mutation anchor missing")
    denied_pulse_fallthrough = source.replace(
        denied_pulse_return,
        'failClosedCoinCapture("CRITICAL: unexpected pulse while admission denied; no credit; manual reconciliation required.");',
        1,
    )
    tracked_expect_rejected(
        "denied-pulse-fallthrough-after-fail-closed",
        denied_pulse_fallthrough,
        header,
        board,
    )

    fail_closed_return_mutations = verify_fail_closed_return_mutations(
        source, header, board, tracked_expect_rejected
    )
    return rejected

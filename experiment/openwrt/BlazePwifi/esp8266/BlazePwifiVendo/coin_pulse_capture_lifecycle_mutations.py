#!/usr/bin/env python3
"""Failure injections for pin validation, one-shot attachment, and ISR setup."""

from firmware_source_extract import extract_function


def verify_lifecycle_mutations(source: str, header: str, board: str, tracked_expect_rejected) -> None:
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
    missing_attach = source.replace(setup_failure_block, "", 1)
    if missing_attach == source:
        raise AssertionError(f"{board}: interrupt attachment removal mutation setup failed")
    tracked_expect_rejected(
        "interrupt-attach-removed",
        missing_attach,
        header,
        board,
    )

    callback = extract_function(source, "void coinPulseIsr()")
    missing_isr_enqueue = callback.replace(
        "coinPulseCapture.recordFromIsr(millis(), runDebounceMs);",
        "(void)millis();",
        1,
    )
    if missing_isr_enqueue == callback:
        raise AssertionError(f"{board}: ISR enqueue mutation anchor missing")
    tracked_expect_rejected(
        "ISR-edge-not-enqueued",
        source.replace(callback, missing_isr_enqueue, 1),
        header,
        board,
    )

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

#!/usr/bin/env python3
"""Failure injections for poll deferral, admission denial, and fail-closed behavior."""

from firmware_source_extract import extract_function
from coin_pulse_capture_fail_closed_mutations import verify_fail_closed_return_mutations


def verify_admission_mutations(source: str, header: str, board: str, tracked_expect_rejected) -> None:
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

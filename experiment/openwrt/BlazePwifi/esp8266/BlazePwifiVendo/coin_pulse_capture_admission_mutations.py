#!/usr/bin/env python3
"""Failure injections for poll deferral, quarantine-before-ack, and deny-only behavior."""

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
        ("overflow-not-fail-closed", 'failClosedCoinCapture("CRITICAL: ISR queue overflow recorded in quarantine; coin admission disabled for manual reconciliation.");'),
        ("pending-ready-not-fail-closed", 'failClosedCoinCapture("CRITICAL: pulse arrived while a prior event awaits reconciliation; new edges quarantined; no credit.");'),
        ("denied-pulse-not-fail-closed", 'failClosedCoinCapture("CRITICAL: unexpected pulse while admission denied; local diagnostic record written; no credit.");'),
        ("multiple-groups-not-fail-closed", 'failClosedCoinCapture("CRITICAL: multiple pulse groups arrived before reconciliation; all captured edges quarantined.");'),
        ("pending-capacity-not-fail-closed", 'failClosedCoinCapture("CRITICAL: captured pulses exceed pending capacity; quarantine recorded; no credit.");'),
        ("target-mismatch-not-fail-closed", 'failClosedCoinCapture("CRITICAL: captured pulse target changed; quarantine recorded; admission disabled.");'),
        ("journal-write-not-fail-closed", 'failClosedCoinCapture("CRITICAL: pending journal write failed; captured edges quarantined; manual reconciliation required.");'),
        ("queue-ack-not-fail-closed", 'failClosedCoinCapture("CRITICAL: pending journal write returned success but ISR queue acknowledgement failed; no dispatch; manual reconciliation required.");'),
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

    storage_helper = extract_function(source, "void failClosedCoinCaptureStorage(")
    for label, old, new in (
        ("storage-fault-does-not-disable-fs", "fsReady=false;", "fsReady=true;"),
        ("storage-fault-does-not-latch-processor", "coinCapturePersistenceFault=true;", "coinCapturePersistenceFault=false;"),
    ):
        weakened_storage = storage_helper.replace(old, new, 1)
        if weakened_storage == storage_helper:
            raise AssertionError(f"{board}: storage fail-closed mutation setup failed: {label}")
        tracked_expect_rejected(
            label,
            source.replace(storage_helper, weakened_storage, 1),
            header,
            board,
        )

    return_mutations = verify_fail_closed_return_mutations(source, header, board, tracked_expect_rejected)
    if return_mutations < 18:
        raise AssertionError(f"{board}: expected snapshot/ack, seven disposition branches, seven quarantine-result inversions, and two persistence mutations, got {return_mutations}")

#!/usr/bin/env python3
"""Failure injections for bounded queue drain and timestamp preservation."""

from firmware_source_extract import extract_function


def verify_drain_mutations(source: str, header: str, board: str, tracked_expect_rejected) -> None:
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

    snapshot = extract_function(header, "bool snapshot(")
    snapshot_copy = "events[i].atMs = _edgeTimes[i];"
    if snapshot_copy not in snapshot:
        raise AssertionError(f"{board}: snapshot timestamp-copy mutation anchor missing")
    tracked_expect_rejected(
        "snapshot-timestamp-copy-removed",
        source,
        header.replace(snapshot, snapshot.replace(snapshot_copy, "events[i].atMs = 0;", 1), 1),
        board,
    )
    tracked_expect_rejected(
        "drain-timestamp-copy-removed",
        source,
        header.replace(drain, drain.replace("events[i].atMs = _edgeTimes[i];", "events[i].atMs = 0;", 1), 1),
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
        source.replace("lastEdge=events[captured-1].atMs;", "lastEdge=millis();", 1),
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
            "if (_count >= kMaxPulses) {\n        _overflow = true;\n        ++_overflowEpoch;\n      } else {\n        _edgeTimes[_count++] = nowMs;\n      }",
            "_edgeTimes[_count++] = nowMs;",
            1,
        ),
        board,
    )

    tracked_expect_rejected(
        "overflow-epoch-increment-removed",
        source,
        header.replace("++_overflowEpoch;", "", 1),
        board,
    )
    tracked_expect_rejected(
        "overflow-epoch-ack-unconditional-clear",
        source,
        header.replace(
            "if (_overflowEpoch == observedOverflowEpoch) _overflow = false;",
            "_overflow = false;",
            1,
        ),
        board,
    )
    snapshot = extract_function(header, "bool snapshot(")
    tracked_expect_rejected(
        "snapshot-consumes-queue-before-persist",
        source,
        header.replace(snapshot, snapshot.replace("return true;", "_count = 0;\n    return true;", 1), 1),
        board,
    )
    tracked_expect_rejected(
        "unbounded-capacity",
        source,
        header.replace("kMaxPulses = 20", "kMaxPulses = 21", 1),
        board,
    )

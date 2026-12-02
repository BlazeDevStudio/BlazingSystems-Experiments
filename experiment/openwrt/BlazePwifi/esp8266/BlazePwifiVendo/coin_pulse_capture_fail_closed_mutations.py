#!/usr/bin/env python3
"""Failure injections for fail-closed returns and quarantine-result handling."""

from firmware_source_extract import extract_function


QUARANTINE_BRANCHES = (
    ("if (overflow)", "true", "QUEUE_OVERFLOW"),
    ("if (pendingReady)", "false", "PENDING_AWAITING_DISPOSITION"),
    ("if (!insertMode || !fsReady || !activeTarget.length())", "false", "ADMISSION_DENIED"),
    ("if (groups > 1)", "false", "MULTIPLE_GROUPS"),
    ("if (pendingPulses > 20 || captured > (20 - pendingPulses))", "false", "PENDING_CAPACITY"),
    ("if (pendingTarget != activeTarget)", "false", "TARGET_CHANGED"),
    ("if (!savePending())", "false", "PENDING_WRITE_FAILED"),
)


BRANCH_MARKERS = (
    "if (!coinPulseCapture.snapshot(",
    "if (overflow)",
    "if (pendingReady)",
    "if (!insertMode || !fsReady || !activeTarget.length())",
    "if (groups > 1)",
    "if (pendingPulses > 20 || captured > (20 - pendingPulses))",
    "if (pendingTarget != activeTarget)",
    "if (!savePending())",
    "if (!coinPulseCapture.acknowledge(",
)


def block_after(text: str, marker: str, board: str) -> str:
    start = text.find(marker)
    if start < 0:
        raise AssertionError(f"{board}: fail-closed return marker missing: {marker}")
    opening = text.find("{", start)
    if opening < 0:
        raise AssertionError(f"{board}: fail-closed branch body missing: {marker}")
    depth = 0
    for index in range(opening, len(text)):
        if text[index] == "{":
            depth += 1
        elif text[index] == "}":
            depth -= 1
            if depth == 0:
                return text[opening + 1:index]
    raise AssertionError(f"{board}: fail-closed branch is unterminated: {marker}")


def verify_fail_closed_return_mutations(source: str, header: str, board: str, expect_rejected) -> int:
    processor = extract_function(source, "void processCapturedCoinPulses()")
    rejected = 0
    for index, marker in enumerate(BRANCH_MARKERS, start=1):
        branch = block_after(processor, marker, board)
        return_at = branch.find("return;")
        if return_at < 0:
            raise AssertionError(f"{board}: branch {index} has no fail-closed return: {marker}")
        mutated_branch = branch[:return_at] + "/* removed fail-closed return */" + branch[return_at + len("return;"):]
        mutated_processor = processor.replace(branch, mutated_branch, 1)
        mutated_source = source.replace(processor, mutated_processor, 1)
        expect_rejected(
            f"fail-closed-return-removed-{index}",
            mutated_source,
            header,
            board,
        )
        rejected += 1

    # Every disposition branch must treat a false quarantine result as failure.
    # Invert each one independently so the source contract cannot accept a
    # successful-append failure path or a failed-append success path.
    for marker, overflow_value, reason in QUARANTINE_BRANCHES:
        branch = block_after(processor, marker, board)
        call = f'persistCapturedCoinQuarantine(events, captured, {overflow_value}, overflowEpoch, "{reason}")'
        condition = f"if (!{call})"
        if condition not in branch:
            raise AssertionError(f"{board}: {reason} quarantine result condition anchor missing")
        inverted = branch.replace(condition, f"if ({call})", 1)
        if inverted == branch:
            raise AssertionError(f"{board}: {reason} quarantine result inversion setup failed")
        mutated_processor = processor.replace(branch, inverted, 1)
        expect_rejected(
            f"quarantine-result-inverted-{reason.lower()}",
            source.replace(processor, mutated_processor, 1),
            header,
            board,
        )
        rejected += 1

    # Quarantine persistence is a two-step local diagnostic transaction: a failed
    # append must retain the ISR queue, and a failed acknowledgement must propagate.
    persist = extract_function(source, "bool persistCapturedCoinQuarantine(")
    append_guard = "if (!blaze_coin_quarantine::append("
    if append_guard not in persist or "reason)) return false;" not in persist:
        raise AssertionError(f"{board}: quarantine append-failure guard mutation anchor missing")
    ignored_append = persist.replace(append_guard, "blaze_coin_quarantine::append(", 1)
    ignored_append = ignored_append.replace("reason)) return false;", "reason);", 1)
    if ignored_append == persist:
        raise AssertionError(f"{board}: quarantine append-failure mutation setup failed")
    expect_rejected(
        "quarantine-append-failure-not-propagated",
        source.replace(persist, ignored_append, 1),
        header,
        board,
    )
    rejected += 1

    ack_return = "return coinPulseCapture.acknowledge(captured, overflowEpoch);"
    ignored_ack = persist.replace(
        ack_return,
        "coinPulseCapture.acknowledge(captured, overflowEpoch);\n  return true;",
        1,
    )
    if ignored_ack == persist:
        raise AssertionError(f"{board}: quarantine acknowledgement-result mutation setup failed")
    expect_rejected(
        "quarantine-acknowledgement-result-ignored",
        source.replace(persist, ignored_ack, 1),
        header,
        board,
    )
    rejected += 1

    return rejected

#!/usr/bin/env python3
"""Thin coordinator for focused coin-pulse capture mutation modules."""

from coin_pulse_capture_source_contract import assert_capture_source
from coin_pulse_capture_lifecycle_mutations import verify_lifecycle_mutations
from coin_pulse_capture_drain_mutations import verify_drain_mutations
from coin_pulse_capture_admission_mutations import verify_admission_mutations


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

    verify_lifecycle_mutations(source, header, board, tracked_expect_rejected)
    verify_drain_mutations(source, header, board, tracked_expect_rejected)
    verify_admission_mutations(source, header, board, tracked_expect_rejected)
    return rejected

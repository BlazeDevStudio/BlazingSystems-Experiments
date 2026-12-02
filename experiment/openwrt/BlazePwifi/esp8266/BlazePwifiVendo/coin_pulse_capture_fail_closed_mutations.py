#!/usr/bin/env python3
"""Focused failure injections for fail-closed capture-branch returns.

Keep this group separate from pin, ISR, queue, and timestamp mutations so a
failure points directly to the control-flow invariant that was violated.
"""
import re
from typing import Callable

from firmware_source_extract import extract_function


RejectMutation = Callable[[str, str, str, str], None]


def verify_fail_closed_return_mutations(
    source: str,
    header: str,
    board: str,
    expect_rejected: RejectMutation,
) -> int:
    """Reject removal of each immediate return after a fail-closed latch."""
    processor = extract_function(source, "void processCapturedCoinPulses()")
    fail_closed_reasons = re.findall(
        r'failClosedCoinCapture\("([^"]+)"\);',
        processor,
    )
    if not fail_closed_reasons:
        raise AssertionError(f"{board}: no fail-closed capture branches were found")

    for index, reason in enumerate(fail_closed_reasons, start=1):
        call = f'failClosedCoinCapture("{reason}");'
        mutated, count = re.subn(
            re.escape(call) + r"(\s*)return\s*;",
            call,
            source,
            count=1,
        )
        if count != 1:
            raise AssertionError(
                f"{board}: fail-closed branch {index} has no removable immediate return"
            )
        expect_rejected(
            f"fail-closed-return-removed-{index}",
            mutated,
            header,
            board,
        )

    return len(fail_closed_reasons)

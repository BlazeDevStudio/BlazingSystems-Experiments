#!/usr/bin/env python3
"""Source-linked guard for deferring the blocking poll outside coin/pending windows.

This host lab verifies both real loop bodies and injects missing-guard mutations.
The 2 ms / 40 ms schedule is synthetic; it is not GPIO timing or hardware acceptance.
"""
from pathlib import Path
import re

from firmware_source_extract import extract_braced, extract_function, mask_non_code


BLAZEPWIFI = Path(__file__).resolve().parents[2]
SKETCHES = {
    "ESP8266": BLAZEPWIFI / "esp8266/BlazePwifiVendo/BlazePwifiVendo.ino",
    "ESP32": BLAZEPWIFI / "esp32/BlazePwifiVendo32/BlazePwifiVendo32.ino",
}


def _matching_paren(source: str, opening: int) -> int:
    depth = 0
    for index in range(opening, len(source)):
        if source[index] == "(":
            depth += 1
        elif source[index] == ")":
            depth -= 1
            if depth == 0:
                return index
    raise AssertionError("unbalanced if condition")


def _if_blocks(loop: str):
    masked = mask_non_code(loop)
    for match in re.finditer(r"\bif\s*\(", masked):
        opening = masked.find("(", match.start())
        closing = _matching_paren(masked, opening)
        brace = masked.find("{", closing + 1)
        if brace < 0:
            continue
        block = extract_braced(loop, brace)
        yield masked[opening + 1:closing], brace, brace + len(block), block


def _poll_calls(loop: str):
    masked = mask_non_code(loop)
    pattern = re.compile(r'\bpost\s*\(\s*"poll"\s*\)')
    return [
        match for match in pattern.finditer(loop)
        if masked[match.start():match.start() + 4] == "post"
    ]


def assert_poll_window_guard(source: str, board: str) -> None:
    loop = extract_function(source, "void loop()")
    calls = _poll_calls(loop)
    if len(calls) != 1:
        raise AssertionError(f"{board}: expected exactly one executable post(\"poll\") call")
    poll = calls[0]
    enclosing = [
        (condition, end - start, block)
        for condition, start, end, block in _if_blocks(loop)
        if start <= poll.start() < end
    ]
    if not enclosing:
        raise AssertionError(f"{board}: poll is not inside a braced if block")
    condition, _, _ = min(enclosing, key=lambda item: item[1])
    checks = (
        (r"!\s*insertMode\b", "insertMode must be inactive"),
        (r"\bpendingPulses\s*==\s*0\b", "pendingPulses must be zero"),
        (r"!\s*pendingReady\b", "pendingReady must be false"),
    )
    for pattern, message in checks:
        if not re.search(pattern, condition):
            raise AssertionError(f"{board}: poll deferral guard missing: {message}")

    masked_loop = mask_non_code(loop)
    sample = re.search(r"\bdigitalRead\s*\(\s*runCoinPin\s*\)", masked_loop)
    if not sample or sample.start() <= poll.end():
        raise AssertionError(f"{board}: coin sample must remain after the guarded poll block")
    if not re.search(r"\bdelay\s*\(\s*2\s*\)", masked_loop):
        raise AssertionError(f"{board}: expected existing 2 ms loop yield is missing")


def expect_rejected(label: str, mutant: str, board: str) -> None:
    try:
        assert_poll_window_guard(mutant, board)
    except AssertionError:
        return
    raise AssertionError(f"{board}: unsafe mutation accepted: {label}")


def verify_mutations(source: str, board: str) -> int:
    guard = "if(!insertMode && pendingPulses==0 && !pendingReady){"
    mutations = (
        ("missing-insertMode-guard", source.replace(guard, "if(pendingPulses==0 && !pendingReady){", 1)),
        ("missing-pendingPulses-guard", source.replace(guard, "if(!insertMode && pendingPulses>=0 && !pendingReady){", 1)),
        ("missing-pendingReady-guard", source.replace(guard, "if(!insertMode && pendingPulses==0 && pendingReady){", 1)),
        ("comment-decoy-guard", source.replace(
            guard,
            "if(true){\n      // !insertMode && pendingPulses==0 && !pendingReady",
            1,
        )),
    )
    for label, mutant in mutations:
        if mutant == source:
            raise AssertionError(f"{board}: mutation setup failed: {label}")
        expect_rejected(label, mutant, board)
    return len(mutations)


def should_poll(connected: bool, due: bool, insert_mode: bool,
                pending_pulses: int, pending_ready: bool) -> bool:
    return (
        connected and due and not insert_mode
        and pending_pulses == 0 and not pending_ready
    )


def verify_schedule_model() -> tuple[int, int]:
    if not should_poll(True, True, False, 0, False):
        raise AssertionError("idle connected device should be allowed to poll")
    if should_poll(True, True, True, 0, False):
        raise AssertionError("poll must defer during an active coin window")
    if should_poll(True, True, False, 1, False):
        raise AssertionError("poll must defer while pending pulses exist")
    if should_poll(True, True, False, 0, True):
        raise AssertionError("poll must defer while pending journal is ready")
    if should_poll(False, True, False, 0, False):
        raise AssertionError("disconnected device must not poll")
    if should_poll(True, False, False, 0, False):
        raise AssertionError("not-yet-due poll must remain deferred")

    period_ms = 2
    pulse_start_ms = 2000
    pulse_width_ms = 40
    duration_ms = 3500
    observed, polls = simulate_loop_schedule(
        should_poll,
        connected=True,
        insert_mode=True,
        pending_pulses=0,
        pending_ready=False,
        pulse_start_ms=pulse_start_ms,
        pulse_width_ms=pulse_width_ms,
        duration_ms=duration_ms,
        period_ms=period_ms,
        poll_block_ms=3500,
    )
    if polls != 0:
        raise AssertionError(f"active coin window must defer poll: polls={polls}")
    if observed != pulse_width_ms // period_ms:
        raise AssertionError(f"synthetic pulse sampling mismatch: observed={observed}")
    return observed, duration_ms // period_ms


def main() -> int:
    mutation_count = 0
    for board, path in SKETCHES.items():
        source = path.read_text(encoding="utf-8")
        assert_poll_window_guard(source, board)
        mutation_count += verify_mutations(source, board)

    observed, loop_ticks = verify_schedule_model()
    print("POLL_WINDOW_DEFERRAL_SOURCE_PASS boards=2")
    print(f"POLL_WINDOW_DEFERRAL_MUTATIONS_REJECTED cases={mutation_count}")
    print(f"POLL_WINDOW_ACTIVE_SAMPLE_MODEL_PASS period_ms=2 pulse_ms=40 observed_samples={observed} loop_ticks={loop_ticks}")
    print("POLL_WINDOW_PENDING_EVIDENCE_DEFERS_POLL_PASS cases=2")
    print("POLL_WINDOW_DEFERRAL_LAB_PASS MODEL_ONLY=1 HARDWARE_ACCEPTANCE=NOT_TESTED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

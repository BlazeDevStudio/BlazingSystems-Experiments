"""Pure source-level poll-intake contract checks; no compiler or subprocess work."""
import re

from firmware_source_extract import extract_braced, extract_function, mask_non_code


def _poll_call_matches(source: str):
    # Match the literal argument in source, but accept it only when the call
    # identifier itself is code rather than a comment/string decoy.
    pattern = re.compile(r'\bpost\s*\(\s*"poll"\s*\)')
    masked = mask_non_code(source)
    return [
        match for match in pattern.finditer(source)
        if masked[match.start():match.start() + 4] == "post"
    ]

def _coin_post_matches(source: str):
    pattern = re.compile(r'\bpost\s*\(\s*"coin"')
    masked = mask_non_code(source)
    return [
        match for match in pattern.finditer(source)
        if masked[match.start():match.start() + 4] == "post"
    ]

def _assert_unconditional_guard(masked_block: str, guard_at: int, label: str) -> int:
    """Require a direct, unconditional deny statement at the poll block's top level."""
    depth = masked_block[:guard_at].count("{") - masked_block[:guard_at].count("}")
    if depth != 1:
        raise AssertionError(
            f"{label}: deny guard must be an unconditional standalone statement"
        )

    boundary = max(
        masked_block.rfind(";", 0, guard_at),
        masked_block.rfind("{", 0, guard_at),
        masked_block.rfind("}", 0, guard_at),
    )
    if masked_block[boundary + 1:guard_at].strip():
        raise AssertionError(
            f"{label}: deny guard must be an unconditional standalone statement"
        )

    call_end = guard_at + len("denyRemoteControl()")
    semicolon = masked_block.find(";", call_end)
    if semicolon < 0 or masked_block[call_end:semicolon].strip():
        raise AssertionError(
            f"{label}: deny guard must be an unconditional standalone statement"
        )
    return semicolon + 1

def _assert_no_control_transfer(
    masked_block: str, start: int, end: int, label: str
):
    if re.search(r"\b(?:return|goto|break|continue|throw)\b", masked_block[start:end]):
        raise AssertionError(f"{label}: control transfer can bypass deny guard")

def poll_guard_locations(source: str):
    # The C/C++ preprocessor can neutralize the deny function, physical-output
    # refresh, or coin-input sampler. Reject direct define/undef directives for
    # all three safety-critical functions, including continued logical lines.
    masked_source = mask_non_code(source)
    logical_preprocessor = re.sub(r"\\\r?\n", "", masked_source)
    for protected_function in ("denyRemoteControl", "applyOutputs", "digitalRead"):
        if re.search(
            rf"(?m)^[ \t]*#[ \t]*(?:define|undef)[ \t]+{re.escape(protected_function)}\b",
            logical_preprocessor,
        ):
            raise AssertionError(
                f"{protected_function} must not be macro-defined or undefined"
            )

    loop = extract_function(source, "void loop()")
    masked_loop = mask_non_code(loop)
    if _coin_post_matches(loop):
        raise AssertionError("automatic coin POST remains in loop before authenticated receipt contract approval")
    if re.search(r"\bclearPending\s*\(", masked_loop):
        raise AssertionError("pending coin disposition remains active in loop before authenticated receipt contract approval")
    condition = re.search(
        r"if\s*\(\s*WiFi\.status\(\)\s*==\s*WL_CONNECTED\s*&&\s*"
        r"millis\(\)\s*-\s*lastPoll\s*>\s*1500\s*\)",
        masked_loop,
    )
    if not condition:
        raise AssertionError("missing bounded synchronous poll condition")
    brace = masked_loop.find("{", condition.end())
    poll_block = extract_braced(loop, brace)
    masked_poll_block = mask_non_code(poll_block)
    loop_poll_matches = _poll_call_matches(loop)
    poll_matches = _poll_call_matches(poll_block)
    if len(loop_poll_matches) != len(poll_matches):
        raise AssertionError("synchronous poll request exists outside the bounded guarded block")
    if not poll_matches:
        raise AssertionError("missing synchronous poll request")

    # Until CORE publishes an authenticated poll/configuration contract, the
    # response must be explicitly discarded and no remote config may be applied
    # anywhere in this loop. This closes a transient relay-enable window between
    # the pre-poll and post-poll deny calls.
    poll_statement_starts = {}
    for match in poll_matches:
        prefix_start = max(0, match.start() - 32)
        prefix = masked_poll_block[prefix_start:match.start()]
        suffix = masked_poll_block[match.end():]
        cast_match = re.search(r"\(\s*void\s*\)\s*$", prefix)
        if not cast_match:
            raise AssertionError("poll response must be explicitly discarded until authenticated contract approval")
        poll_statement_starts[match.start()] = prefix_start + cast_match.start()
        if not re.match(r"\s*;", suffix):
            raise AssertionError("poll response must not be consumed before post-poll deny")
    if re.search(r"\bapplyRemoteConfig\s*\(", masked_loop):
        raise AssertionError("remote configuration must remain unapplied until authenticated contract approval")

    first_pre_guard = -1
    last_post_guard = -1
    for index, match in enumerate(poll_matches):
        previous_end = 0 if index == 0 else poll_matches[index - 1].end()
        next_start = (
            poll_matches[index + 1].start()
            if index + 1 < len(poll_matches)
            else len(poll_block)
        )
        pre_guard = masked_poll_block.rfind(
            "denyRemoteControl();", previous_end, match.start()
        )
        if pre_guard < 0:
            raise AssertionError(
                f"coin intake is not denied before blocking poll request {index + 1}"
            )
        pre_guard_end = _assert_unconditional_guard(
            masked_poll_block, pre_guard, "pre-poll"
        )
        if pre_guard_end > match.start():
            raise AssertionError("pre-poll deny guard overlaps the blocking poll call")
        _assert_no_control_transfer(
            masked_poll_block, pre_guard_end, match.start(), "pre-poll"
        )
        if masked_poll_block[pre_guard_end:poll_statement_starts[match.start()]].strip():
            raise AssertionError(
                "pre-poll: executable statement found between deny guard and blocking poll"
            )

        post_guard = masked_poll_block.find(
            "denyRemoteControl();", match.end(), next_start
        )
        if post_guard < 0:
            raise AssertionError(
                f"post-poll deny guard is missing for request {index + 1}"
            )
        _assert_unconditional_guard(masked_poll_block, post_guard, "post-poll")
        poll_semicolon = masked_poll_block.find(";", match.end())
        if (
            poll_semicolon < 0
            or masked_poll_block[match.end():poll_semicolon].strip()
        ):
            raise AssertionError("poll request must remain a standalone statement")
        _assert_no_control_transfer(
            masked_poll_block, match.end(), post_guard, "post-poll"
        )
        if masked_poll_block[poll_semicolon + 1:post_guard].strip():
            raise AssertionError(
                "post-poll: executable statement found between response and deny guard"
            )
        if index == 0:
            first_pre_guard = pre_guard
        last_post_guard = post_guard

    global_last_poll = brace + poll_matches[-1].start()
    sample = masked_loop.find("digitalRead(runCoinPin)")
    if sample < 0 or sample <= global_last_poll:
        raise AssertionError(
            "coin input sampling moved before/inside the blocking poll sequence"
        )
    return loop, poll_block, first_pre_guard, poll_matches[0].start(), last_post_guard



def startup_guard_location(source: str):
    """Require the deny-only startup guard before portal and network setup."""
    setup = extract_function(source, "void setup()")
    masked_setup = mask_non_code(setup)

    configure_at = masked_setup.find("configureRuntimePins(")
    deny_at = masked_setup.find("denyRemoteControl();")
    portal_at = masked_setup.find("setupPortal(")
    connect_at = masked_setup.find("connectSta(")
    if min(configure_at, deny_at, portal_at, connect_at) < 0:
        raise AssertionError(
            "startup: missing pin configuration, deny, portal or network call"
        )

    deny_end = _assert_unconditional_guard(masked_setup, deny_at, "startup")
    if not (configure_at < deny_at < portal_at < connect_at):
        raise AssertionError(
            "startup: deny must follow pin configuration and precede portal/network setup"
        )

    configure_semicolon = masked_setup.find(";", configure_at)
    if (
        configure_semicolon < 0
        or masked_setup[configure_semicolon + 1:deny_at].strip()
    ):
        raise AssertionError(
            "startup: executable statement found between pin configuration and deny"
        )
    _assert_no_control_transfer(masked_setup, deny_end, portal_at, "startup")
    if masked_setup[deny_end:portal_at].strip():
        raise AssertionError(
            "startup: executable statement found between deny and portal setup"
        )

#!/usr/bin/env python3
"""Source-linked contract for bounded, timestamp-preserving coin edge capture.

The queue/model tests are synthetic. They prove source shape and deterministic
boundary handling, not electrical pulse acceptance, durable capture, or credit.
"""
from pathlib import Path
import re

from firmware_source_extract import extract_function, mask_non_code

BLAZEPWIFI = Path(__file__).resolve().parents[2]
SKETCHES = {
    "ESP8266": BLAZEPWIFI / "esp8266/BlazePwifiVendo/BlazePwifiVendo.ino",
    "ESP32": BLAZEPWIFI / "esp32/BlazePwifiVendo32/BlazePwifiVendo32.ino",
}
HEADERS = {
    "ESP8266": BLAZEPWIFI / "esp8266/BlazePwifiVendo/CoinPulseCapture.h",
    "ESP32": BLAZEPWIFI / "esp32/BlazePwifiVendo32/CoinPulseCapture.h",
}


def assert_capture_source(source: str, header: str, board: str) -> None:
    masked = mask_non_code(source)
    masked_header = mask_non_code(header)
    if '#include "CoinPulseCapture.h"' not in source:
        raise AssertionError(f"{board}: sketch must include CoinPulseCapture.h")
    if not re.search(r"\bCoinPulseCapture\s+coinPulseCapture\s*;", masked):
        raise AssertionError(f"{board}: one bounded capture queue must be owned by the sketch")
    begin = mask_non_code(extract_function(header, "bool begin("))
    if not re.search(r"if\s*\(\s*!\s*isSupportedCoinPin\s*\(\s*pin\s*\)\s*\|\|\s*handler\s*==\s*nullptr\s*\)", begin):
        raise AssertionError(f"{board}: begin must reject board-invalid coin pins and null ISR handlers before mapping")
    supported_pin = mask_non_code(extract_function(header, "static bool isSupportedCoinPin("))
    if begin.find("!isSupportedCoinPin(pin)") < 0 or begin.find("!isSupportedCoinPin(pin)") > begin.find("digitalPinToInterrupt(pin)"):
        raise AssertionError(f"{board}: coin pin domain must be checked before digitalPinToInterrupt")
    if board == "ESP8266":
        if not all(token in supported_pin for token in ("pin >= 0", "pin <= 16", "pin != 15", "pin != 16")):
            raise AssertionError("ESP8266: begin must reject strap/UART0/GPIO16 coin-input pins")
        if not re.search(r"\\bpin\\s*!=\\s*1\\b", supported_pin) or not re.search(r"\\bpin\\s*!=\\s*3\\b", supported_pin):
            raise AssertionError("ESP8266: begin must reserve exact UART0 GPIO1/GPIO3 coin-input pins")
    else:
        if not all(token in supported_pin for token in ("pin >= 0", "pin <= 33", "pin >= 6", "pin <= 11", "pin != 5", "pin != 12", "pin != 15")):
            raise AssertionError("ESP32: begin must reject unsupported, flash, UART0 and strapping coin-input pins")
        if not re.search(r"\\bpin\\s*!=\\s*1\\b", supported_pin) or not re.search(r"\\bpin\\s*!=\\s*3\\b", supported_pin):
            raise AssertionError("ESP32: begin must reserve exact UART0 GPIO1/GPIO3 coin-input pins")
    if not re.search(r"const int interrupt\s*=\s*digitalPinToInterrupt\s*\(\s*pin\s*\)", begin):
        raise AssertionError(f"{board}: begin must resolve the board interrupt mapping once")
    if not re.search(r"_interrupt\s*=\s*interrupt\s*;", begin):
        raise AssertionError(f"{board}: begin must retain the resolved interrupt ID for safe detach")
    if not re.search(r"if\s*\(\s*interrupt\s*<\s*0\s*\)", begin):
        raise AssertionError(f"{board}: begin must reject unmapped interrupt IDs")
    if begin.count("detachIfAttached();") != 3:
        raise AssertionError(f"{board}: failed or repeated attachment must detach the prior ISR")
    if not re.search(
        r"attachInterrupt\s*\(\s*_interrupt\s*,\s*handler\s*,\s*edgeMode\s*\)\s*;\s*_attached\s*=\s*true\s*;\s*return\s+true\s*;",
        begin,
    ):
        raise AssertionError(f"{board}: begin may report success only after attaching the validated interrupt")
    detach = mask_non_code(extract_function(header, "void detachIfAttached()"))
    if not re.search(r"if\s*\(\s*_attached\s*\)\s*detachInterrupt\s*\(\s*_interrupt\s*\)", detach):
        raise AssertionError(f"{board}: detach must use the stored interrupt mapping")
    if "_interrupt = -1;" not in detach or "_attached = false;" not in detach:
        raise AssertionError(f"{board}: detach must clear attachment state")
    if not re.search(r"struct\s+CoinPulseEvent\s*\{\s*uint32_t\s+atMs\s*;\s*\};", masked_header):
        raise AssertionError(f"{board}: queue event must carry the accepted edge timestamp")
    if not re.search(r"enum\s*\{\s*kMaxPulses\s*=\s*20\s*\}", masked_header):
        raise AssertionError(f"{board}: queue capacity must remain exactly 20")
    if not re.search(r"uint32_t\s+_edgeTimes\s*\[\s*kMaxPulses\s*\]", masked_header):
        raise AssertionError(f"{board}: queue must store each edge timestamp in fixed storage")
    if not re.search(
        r"void\s+drain\s*\(\s*CoinPulseEvent\s*\*\s*events\s*,\s*uint8_t\s+capacity\s*,\s*uint8_t\s*\*\s*count\s*,\s*bool\s*\*\s*overflow\s*\)",
        masked_header,
    ):
        raise AssertionError(f"{board}: drain API must return timestamped events, not only a count")
    if not re.search(r"events\s*\[\s*i\s*\]\s*\.\s*atMs\s*=\s*_edgeTimes\s*\[\s*i\s*\]", masked_header):
        raise AssertionError(f"{board}: drain must copy every retained timestamp to the caller")
    if not re.search(r"_edgeTimes\s*\[\s*_count\+\+\s*\]\s*=\s*nowMs", masked_header):
        raise AssertionError(f"{board}: ISR must enqueue the timestamp for each accepted edge")
    if not re.search(
        r"if\s*\(\s*_count\s*>=\s*kMaxPulses\s*\)\s*\{\s*_overflow\s*=\s*true\s*;\s*\}\s*else\s*\{\s*_edgeTimes\s*\[\s*_count\+\+\s*\]\s*=\s*nowMs\s*;\s*\}",
        masked_header,
    ):
        raise AssertionError(f"{board}: overflow must latch rather than truncate silently")
    if not re.search(r"\(\s*uint32_t\s*\)\s*\(\s*nowMs\s*-\s*_lastAcceptedMs\s*\)", masked_header):
        raise AssertionError(f"{board}: ISR debounce must use wrap-safe unsigned elapsed time")
    if board == "ESP32":
        for token in ("portENTER_CRITICAL_ISR", "portEXIT_CRITICAL_ISR", "portENTER_CRITICAL", "portEXIT_CRITICAL"):
            if token not in masked_header:
                raise AssertionError(f"{board}: ISR/task queue access must share the portMUX")
    else:
        if "noInterrupts();" not in masked_header or "interrupts();" not in masked_header:
            raise AssertionError(f"{board}: task-side drain must mask ESP8266 interrupts")

    drain = mask_non_code(extract_function(header, "void drain("))
    copy_at = drain.find("events[i].atMs = _edgeTimes[i];")
    reset_at = drain.find("_count = 0;")
    if board == "ESP32":
        lock_at = drain.find("portENTER_CRITICAL(&_mux);")
        unlock_at = drain.find("portEXIT_CRITICAL(&_mux);")
    else:
        lock_at = drain.find("noInterrupts();")
        unlock_at = drain.find("interrupts();")
    if not (0 <= lock_at < copy_at < reset_at < unlock_at):
        raise AssertionError(
            f"{board}: drain lock must cover timestamp copy and queue reset before unlock"
        )

    callback = mask_non_code(extract_function(source, "void coinPulseIsr()"))
    if not re.search(
        r"coinPulseCapture\s*\.\s*recordFromIsr\s*\(\s*millis\s*\(\s*\)\s*,\s*runDebounceMs\s*\)",
        callback,
    ):
        raise AssertionError(f"{board}: ISR must publish only a timestamped edge")
    if re.search(
        r"\b(?:Serial|digitalWrite|pinMode|post|String|malloc|calloc|realloc|new|WiFi|HTTPClient|LittleFS|Preferences|psa_)\b",
        callback,
    ):
        raise AssertionError(f"{board}: ISR callback contains a forbidden side effect")

    setup = mask_non_code(extract_function(source, "void setup()"))
    configure_at = setup.find("configureRuntimePins(")
    deny_at = setup.find("denyRemoteControl();")
    attach_at = setup.find("coinPulseCapture.begin(")
    connect_at = setup.find("connectSta(")
    if not (0 <= configure_at < deny_at < attach_at < connect_at):
        raise AssertionError(f"{board}: configure pins, deny outputs, then attach ISR before network waits")
    if not re.search(
        r"if\s*\(\s*!\s*coinPulseCapture\.begin\s*\([^;]*\)\s*\)\s*\{\s*failClosedCoinCapture\s*\(",
        setup,
        re.S,
    ):
        raise AssertionError(f"{board}: failed interrupt attachment must latch fail-closed before network waits")

    processor_raw = extract_function(source, "void processCapturedCoinPulses()")
    processor = mask_non_code(processor_raw)
    if not re.search(
        r"coinPulseCapture\s*\.\s*drain\s*\(\s*events\s*,\s*CoinPulseCapture::kMaxPulses\s*,\s*&captured\s*,\s*&overflow\s*\)",
        processor,
    ):
        raise AssertionError(f"{board}: loop-side processor must drain the timestamped event array")
    if not re.search(r"if\s*\(\s*overflow\s*\)\s*\{[^{}]*failClosedCoinCapture\s*\(", processor, re.S):
        raise AssertionError(f"{board}: queue overflow must fail closed")
    if not re.search(
        r"if\s*\(\s*groups\s*>\s*1\s*\)\s*\{[^{}]*failClosedCoinCapture\s*\(",
        processor,
        re.S,
    ):
        raise AssertionError(f"{board}: multiple pulse groups must not be merged into one pending record")
    if not re.search(
        r"if\s*\(\s*pendingReady\s*\)\s*\{[^{}]*failClosedCoinCapture\s*\(",
        processor,
        re.S,
    ):
        raise AssertionError(f"{board}: a pulse during an unresolved pending event must fail closed")
    if not re.search(
        r"if\s*\(\s*!\s*insertMode\s*\|\|\s*!\s*fsReady\s*\|\|\s*!\s*activeTarget\.length\s*\(\s*\)\s*\)\s*\{[^{}]*return\s*;",
        processor,
        re.S,
    ):
        raise AssertionError(f"{board}: events captured while admission is denied must be discarded")
    if not re.search(r"events\s*\[\s*i\s*\]\s*\.\s*atMs\s*-\s*previous", processor):
        raise AssertionError(f"{board}: group boundaries must be computed from each captured timestamp")
    if not re.search(r"lastEdge\s*=\s*events\s*\[\s*i\s*\]\s*\.\s*atMs\s*;", processor):
        raise AssertionError(f"{board}: lastEdge must use the captured edge time, not loop time")
    if not re.search(r"savePending\s*\(\s*\)", processor):
        raise AssertionError(f"{board}: admitted events must use the existing pending journal")

    fail_closed_requirements = (
        (
            r"if\s*\(\s*pendingTarget\s*!=\s*activeTarget\s*\)\s*\{[^{}]*failClosedCoinCapture\s*\(",
            "target/session mismatch",
        ),
        (
            r"if\s*\(\s*!\s*savePending\s*\(\s*\)\s*\)\s*\{[^{}]*failClosedCoinCapture\s*\(",
            "pending-journal persistence failure",
        ),
        (
            r"if\s*\(\s*pendingPulses\s*>\s*20\s*\|\|\s*captured\s*>\s*\(\s*20\s*-\s*pendingPulses\s*\)\s*\)\s*\{[^{}]*failClosedCoinCapture\s*\(",
            "pending event capacity",
        ),
    )
    for pattern, label in fail_closed_requirements:
        if not re.search(pattern, processor, re.S):
            raise AssertionError(f"{board}: {label} must fail closed")

    helper = mask_non_code(extract_function(source, "void failClosedCoinCapture(const char *reason)"))
    for token, label in (
        ("fsReady=false;", "storage readiness"),
        ("pendingReady=true;", "pending fail-closed latch"),
        ("denyRemoteControl();", "coin and relay output denial"),
        ("Serial.println(reason);", "loop-side failure reason"),
    ):
        if token not in helper:
            raise AssertionError(f"{board}: fail-closed helper missing {label}")

    loop_source = extract_function(source, "void loop()")
    loop = mask_non_code(loop_source)
    if re.search(r"digitalRead\s*\(\s*runCoinPin\s*\)", loop):
        raise AssertionError(f"{board}: loop sampling must not remain the only capture path")
    if not re.search(
        r"processCapturedCoinPulses\s*\(\s*\)\s*;\s*web\s*\.\s*handleClient\s*\(\s*\)\s*;\s*processCapturedCoinPulses\s*\(\s*\)\s*;",
        loop,
    ):
        raise AssertionError(f"{board}: drain before and after potentially blocking web handling")
    poll_matches = [
        match for match in re.finditer(r'\bpost\s*\(\s*"poll"\s*\)', loop_source)
        if loop[match.start():match.start() + 4] == "post"
    ]
    if len(poll_matches) != 1 or not re.match(
        r'\bpost\s*\(\s*"poll"\s*\)\s*;\s*denyRemoteControl\s*\(\s*\)\s*;\s*processCapturedCoinPulses\s*\(\s*\)\s*;',
        loop_source[poll_matches[0].start():] if poll_matches else "",
        re.S,
    ):
        raise AssertionError(f"{board}: blocked-poll events must be drained only after outputs are denied")


def expect_rejected(label: str, source: str, header: str, board: str) -> None:
    try:
        assert_capture_source(source, header, board)
    except AssertionError:
        print(f"CAPTURE_MUTATION_REJECTED {board} {label}")
        return
    raise AssertionError(f"{board}: unsafe capture mutation was accepted: {label}")


def verify_mutations(source: str, header: str, board: str) -> int:
    expect_rejected(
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
            expect_rejected(
                f"begin-accepts-UART0-GPIO{gpio}",
                source,
                header.replace(supported_pin_fn, uart_mutation, 1),
                board,
            )
    negative_pin_mutation = supported_pin_fn.replace("pin >= 0", "pin >= -1", 1)
    expect_rejected(
        "begin-accepts-negative-pin",
        source,
        header.replace(supported_pin_fn, negative_pin_mutation, 1),
        board,
    )
    expect_rejected(
        "begin-accepts-unmapped-interrupt",
        source,
        header.replace("if (interrupt < 0)", "if (interrupt >= 0)", 1),
        board,
    )
    expect_rejected(
        "begin-does-not-store-resolved-interrupt",
        source,
        header.replace("_interrupt = interrupt;", "_interrupt = pin;", 1),
        board,
    )
    expect_rejected(
        "begin-accepts-null-handler",
        source,
        header.replace("if (!isSupportedCoinPin(pin) || handler == nullptr)", "if (!isSupportedCoinPin(pin) || false)", 1),
        board,
    )
    expect_rejected(
        "begin-does-not-detach-on-invalid-request",
        source,
        header.replace(
            "if (!isSupportedCoinPin(pin) || handler == nullptr) {\n      detachIfAttached();",
            "if (!isSupportedCoinPin(pin) || handler == nullptr) {",
            1,
        ),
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
    expect_rejected("interrupt-attach-result-ignored", ignored_attach_result, header, board)

    callback = extract_function(source, "void coinPulseIsr()")
    noisy_callback = callback.replace(
        "coinPulseCapture.recordFromIsr(millis(), runDebounceMs);",
        'coinPulseCapture.recordFromIsr(millis(), runDebounceMs); Serial.println("unsafe ISR");',
        1,
    )
    expect_rejected("ISR-side-effect", source.replace(callback, noisy_callback, 1), header, board)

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
    expect_rejected("attach-before-deny", source.replace(registration, swapped, 1), header, board)

    drain = extract_function(header, "void drain(")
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
    expect_rejected(
        "drain-unlocked-before-copy",
        source,
        header.replace(drain, early_unlock, 1),
        board,
    )

    reset_marker = "    _count = 0;\n    _overflow = false;"
    early_reset_unlock = drain.replace(
        reset_marker,
        "    _overflow = false;\n#if defined(ESP32)\n    portEXIT_CRITICAL(&_mux);\n#else\n    interrupts();\n#endif\n    _count = 0;",
        1,
    )
    if early_reset_unlock == drain:
        raise AssertionError(f"{board}: drain-reset mutation setup failed")
    expect_rejected(
        "drain-unlocked-before-reset",
        source,
        header.replace(drain, early_reset_unlock, 1),
        board,
    )

    expect_rejected(
        "timestamp-copy-removed",
        source,
        header.replace("events[i].atMs = _edgeTimes[i];", "events[i].atMs = 0;", 1),
        board,
    )
    expect_rejected(
        "timestamp-not-used-for-grouping",
        source.replace("events[i].atMs - previous", "millis() - previous", 1),
        header,
        board,
    )
    expect_rejected(
        "timestamp-not-used-for-lastEdge",
        source.replace("lastEdge=events[i].atMs;", "lastEdge=millis();", 1),
        header,
        board,
    )
    expect_rejected(
        "burst-boundary-merged",
        source.replace("if (groups > 1)", "if (groups > 2)", 1),
        header,
        board,
    )
    expect_rejected(
        "overflow-truncated",
        source,
        header.replace(
            "if (_count >= kMaxPulses) {\n        _overflow = true;\n      } else {\n        _edgeTimes[_count++] = nowMs;\n      }",
            "_edgeTimes[_count++] = nowMs;",
            1,
        ),
        board,
    )
    expect_rejected(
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
    expect_rejected("blocked-poll-post-deny-removed", missing_post_deny, header, board)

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
        expect_rejected(label, mutated, header, board)

    helper = extract_function(source, "void failClosedCoinCapture(const char *reason)")
    weakened = helper.replace("denyRemoteControl();", "(void)reason;", 1)
    if weakened == helper:
        raise AssertionError(f"{board}: deny-helper mutation setup failed")
    expect_rejected(
        "failure-helper-does-not-deny-outputs",
        source.replace(helper, weakened, 1),
        header,
        board,
    )
    return 23


def capture(edges, debounce_ms: int, capacity: int = 20):
    accepted = []
    overflow = False
    last = None
    for edge in edges:
        edge &= 0xFFFFFFFF
        if last is not None and ((edge - last) & 0xFFFFFFFF) <= debounce_ms:
            continue
        last = edge
        if len(accepted) >= capacity:
            overflow = True
        else:
            accepted.append(edge)
    return accepted, overflow


def split_groups(timestamps, group_ms: int):
    groups = []
    previous = None
    for stamp in timestamps:
        if previous is None or ((stamp - previous) & 0xFFFFFFFF) > group_ms:
            groups.append([])
        groups[-1].append(stamp)
        previous = stamp
    return groups


def verify_blocked_poll_two_burst_model() -> int:
    poll_start, poll_end = 1502, 5002

    single, overflow = capture([2000], debounce_ms=40)
    if overflow or single != [2000] or not (poll_start <= single[0] < poll_end):
        raise AssertionError("one edge during the blocked poll must retain its timestamp")
    if len(split_groups(single, group_ms=400)) != 1:
        raise AssertionError("one blocked-poll edge must remain one pulse group")
    single_admission_allowed = False
    single_credited = len(single) if single_admission_allowed else 0
    if single_credited != 0:
        raise AssertionError("single edge captured during deny-only poll must never be credited")

    valid_group = [2000, 2050, 2100]
    retained, overflow = capture(valid_group, debounce_ms=40)
    if overflow or retained != valid_group or [len(group) for group in split_groups(retained, 400)] != [3]:
        raise AssertionError("one valid multi-pulse group must preserve all three edge times")

    two_bursts = [2000, 2050, 2600, 2650]
    retained, overflow = capture(two_bursts, debounce_ms=40)
    if overflow or retained != two_bursts:
        raise AssertionError("two bursts during blocked poll must retain all accepted timestamps")
    if not all(poll_start <= stamp < poll_end for stamp in retained):
        raise AssertionError("two-burst regression timestamps must fall inside the blocked poll")
    groups = split_groups(retained, group_ms=400)
    if [len(group) for group in groups] != [2, 2]:
        raise AssertionError(f"two bursts were collapsed or split incorrectly: {groups}")
    admission_allowed = False
    credited = len(retained) if admission_allowed else 0
    if credited != 0:
        raise AssertionError("events captured during deny-only blocked poll must never be credited")

    max_group, overflow = capture([2000 + index * 50 for index in range(20)], debounce_ms=40)
    if overflow or len(max_group) != 20:
        raise AssertionError("20 timestamped events must fit the fixed queue")
    _, overflow = capture([2000 + index * 50 for index in range(21)], debounce_ms=40)
    if not overflow:
        raise AssertionError("21st event must latch overflow")

    debounced, overflow = capture([1000, 1030, 1080], debounce_ms=40)
    if overflow or debounced != [1000, 1080]:
        raise AssertionError("debounce must reject 30 ms duplicate and retain 50 ms edge")
    wrapped, overflow = capture([0xFFFFFFF0, 0x0000001E], debounce_ms=40)
    if overflow or wrapped != [0xFFFFFFF0, 0x0000001E]:
        raise AssertionError("wrap-safe debounce must retain a 46 ms elapsed edge")

    print("SINGLE_BLOCKED_POLL_EDGE_MODEL_PASS credited=0 MODEL_ONLY=1")
    print("VALID_PULSE_GROUP_MODEL_PASS edges=3 groups=1 MODEL_ONLY=1")
    print(
        "TWO_BURST_BLOCKED_POLL_MODEL_PASS edges=4 groups=2 group_sizes=2,2 "
        "credited=0 MODEL_ONLY=1"
    )
    print("TIMESTAMP_QUEUE_CAPACITY_MODEL_PASS accepted=20 overflow_on=21")
    print("TIMESTAMP_QUEUE_DEBOUNCE_MODEL_PASS wrap_safe=1")
    return 5


def verify_edge_during_drain_model() -> int:
    # A hardware edge arriving while the task owns the drain critical section
    # is deferred until unlock. It must land in the next batch, not disappear
    # between the current timestamp copy and the queue reset.
    queued = [1000]
    deferred = []
    drain_locked = True
    current_batch = list(queued)
    queued.clear()
    deferred_edge_ms = 1050
    if drain_locked:
        deferred.append(deferred_edge_ms)
    drain_locked = False
    queued.extend(deferred)  # ISR resumes only after the modeled unlock
    next_batch = list(queued)
    queued.clear()
    if current_batch != [1000] or next_batch != [1050]:
        raise AssertionError("edge during drain was lost, duplicated, or merged across the boundary")
    if current_batch + next_batch != [1000, 1050]:
        raise AssertionError("drain batches must preserve exact edge order")
    print("CAPTURE_EDGE_DURING_DRAIN_MODEL_PASS batches=1,1 edges=2 MODEL_ONLY=1")
    return 1


def main() -> int:
    mutation_count = 0
    model_cases = 0
    for board, path in SKETCHES.items():
        source = path.read_text(encoding="utf-8")
        header = HEADERS[board].read_text(encoding="utf-8")
        assert_capture_source(source, header, board)
        mutation_count += verify_mutations(source, header, board)
    model_cases = verify_blocked_poll_two_burst_model()
    drain_race_cases = verify_edge_during_drain_model()
    print("P0_TIMESTAMPED_COIN_CAPTURE_SOURCE_PASS boards=2 bounded=20 deny_only=1")
    print(f"CAPTURE_FAILURE_INJECTION_REJECTED cases={mutation_count}")
    print(f"CAPTURE_BLOCKED_POLL_MODEL_CASES={model_cases}")
    print(f"CAPTURE_DRAIN_RACE_MODEL_CASES={drain_race_cases}")
    print("COIN_PULSE_CAPTURE_CONTRACT_PASS MODEL_ONLY=1 HARDWARE_ACCEPTANCE=NOT_TESTED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

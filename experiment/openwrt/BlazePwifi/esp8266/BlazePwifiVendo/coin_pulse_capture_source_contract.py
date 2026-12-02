#!/usr/bin/env python3
"""Source-linked checks for the ESP8266/ESP32 timestamped capture contract."""
import re

from firmware_source_extract import extract_function, mask_non_code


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
        if not re.search(r"\bpin\s*!=\s*1\b", supported_pin) or not re.search(r"\bpin\s*!=\s*3\b", supported_pin):
            raise AssertionError("ESP8266: begin must reserve exact UART0 GPIO1/GPIO3 coin-input pins")
    else:
        if not all(token in supported_pin for token in ("pin >= 0", "pin <= 33", "pin >= 6", "pin <= 11", "pin != 5", "pin != 12", "pin != 15")):
            raise AssertionError("ESP32: begin must reject unsupported, flash, UART0 and strapping coin-input pins")
        if not re.search(r"\bpin\s*!=\s*1\b", supported_pin) or not re.search(r"\bpin\s*!=\s*3\b", supported_pin):
            raise AssertionError("ESP32: begin must reserve exact UART0 GPIO1/GPIO3 coin-input pins")
    if not re.search(r"const int interrupt\s*=\s*digitalPinToInterrupt\s*\(\s*pin\s*\)", begin):
        raise AssertionError(f"{board}: begin must resolve the board interrupt mapping once")
    if not re.search(r"if\s*\(\s*_attached\s*\)\s*return\s+false\s*;", begin):
        raise AssertionError(f"{board}: begin must reject a second initialization before queue reset")
    attached_guard = begin.find("if (_attached) return false;")
    pin_guard = begin.find("if (!isSupportedCoinPin(pin) || handler == nullptr)")
    mapping_at = begin.find("digitalPinToInterrupt(pin)")
    interrupt_check = begin.find("if (interrupt < 0)")
    reset_at = begin.find("_count = 0;")
    attach_at = begin.find("attachInterrupt(interrupt, handler, edgeMode);")
    if not (0 <= attached_guard < pin_guard < mapping_at < interrupt_check < reset_at < attach_at):
        raise AssertionError(f"{board}: one-shot guard and validation must precede queue reset and attachment")
    if not re.search(r"if\s*\(\s*interrupt\s*<\s*0\s*\)", begin):
        raise AssertionError(f"{board}: begin must reject unmapped interrupt IDs")
    if re.search(r"\b(?:detachIfAttached|detachInterrupt|_interrupt)\b", masked_header):
        raise AssertionError(f"{board}: one-shot capture queue must not detach/reinitialize an attached ISR")
    if not re.search(
        r"attachInterrupt\s*\(\s*interrupt\s*,\s*handler\s*,\s*edgeMode\s*\)\s*;\s*_attached\s*=\s*true\s*;\s*return\s+true\s*;",
        begin,
    ):
        raise AssertionError(f"{board}: begin may report success only after attaching the validated interrupt")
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

    drain = mask_non_code(extract_function(header, "void drain("))
    if not re.search(
        r"if\s*\(\s*count\s*==\s*nullptr\s*\|\|\s*overflow\s*==\s*nullptr\s*\)\s*return\s*;",
        drain,
    ):
        raise AssertionError(f"{board}: drain must reject either null status output before touching the queue")
    status_guard_at = drain.find("if (count == nullptr || overflow == nullptr) return;")
    lock_token = "portENTER_CRITICAL(&_mux);" if board == "ESP32" else "noInterrupts();"
    if not (0 <= status_guard_at < drain.find(lock_token)):
        raise AssertionError(f"{board}: null status outputs must be rejected before acquiring the queue lock")
    if not re.search(
        r"if\s*\(\s*available\s*>\s*capacity\s*\|\|\s*\(\s*available\s*>\s*0\s*&&\s*events\s*==\s*nullptr\s*\)\s*\)\s*\{\s*\*count\s*=\s*0\s*;\s*\*overflow\s*=\s*true\s*;\s*\}\s*else\s*\{",
        drain,
        re.S,
    ):
        raise AssertionError(f"{board}: invalid drain output must fail closed without consuming queued events")
    drain_else = drain.find("} else {")
    if drain_else < 0 or "_count = 0;" in drain[:drain_else] or "_overflow = false;" in drain[:drain_else]:
        raise AssertionError(f"{board}: queue reset must occur only after a complete output copy")
    if drain.find("_count = 0;", drain_else) < 0 or drain.find("_overflow = false;", drain_else) < 0:
        raise AssertionError(f"{board}: successful drain must reset queue and overflow state after copying")
    if not re.search(r"events\s*\[\s*i\s*\]\s*\.\s*atMs\s*=\s*_edgeTimes\s*\[\s*i\s*\]", masked_header):
        raise AssertionError(f"{board}: drain must copy every retained timestamp to the caller")
    if not re.search(r"_edgeTimes\s*\[\s*_count\+\+\s*\]\s*=\s*nowMs", masked_header):
        raise AssertionError(f"{board}: ISR must enqueue the timestamp for each accepted edge")
    if not re.search(
        r"if\s*\(\s*_count\s*>=\s*kMaxPulses\s*\)\s*\{\s*_overflow\s*=\s*true\s*;\s*\+\+_overflowEpoch\s*;\s*\}\s*else\s*\{\s*_edgeTimes\s*\[\s*_count\+\+\s*\]\s*=\s*nowMs\s*;\s*\}",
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
    overflow_reset_at = drain.find("_overflow = false;")
    if board == "ESP32":
        lock_at = drain.find("portENTER_CRITICAL(&_mux);")
        unlock_at = drain.find("portEXIT_CRITICAL(&_mux);")
    else:
        lock_at = drain.find("noInterrupts();")
        unlock_at = drain.find("interrupts();")
    if not (0 <= lock_at < copy_at < reset_at < overflow_reset_at < unlock_at):
        raise AssertionError(
            f"{board}: drain lock must cover timestamp copy, then queue and overflow reset, before unlock"
        )

    snapshot = mask_non_code(extract_function(header, "bool snapshot("))
    acknowledge = mask_non_code(extract_function(header, "bool acknowledge("))
    if "_count = 0;" in snapshot or "_overflow = false;" in snapshot:
        raise AssertionError(f"{board}: snapshot must not consume queue state before persistence")
    if not re.search(
        r"for\s*\(\s*uint8_t\s+i\s*=\s*0\s*;\s*i\s*<\s*available\s*;\s*\+\+i\s*\)\s*events\s*\[\s*i\s*\]\s*\.\s*atMs\s*=\s*_edgeTimes\s*\[\s*i\s*\]\s*;",
        snapshot,
    ):
        raise AssertionError(f"{board}: snapshot must copy every retained timestamp before persistence")
    snapshot_copy_at = snapshot.find("events[i].atMs = _edgeTimes[i];")
    snapshot_lock_at = snapshot.find(lock_token)
    unlock_token = "portEXIT_CRITICAL(&_mux);" if board == "ESP32" else "interrupts();"
    snapshot_unlock_at = snapshot.rfind(unlock_token)
    if not (0 <= snapshot_lock_at < snapshot_copy_at < snapshot_unlock_at):
        raise AssertionError(f"{board}: snapshot lock must cover timestamp copy before returning to persistence")
    if not re.search(r"if\s*\(\s*_overflowEpoch\s*==\s*observedOverflowEpoch\s*\)\s*_overflow\s*=\s*false\s*;", acknowledge):
        raise AssertionError(f"{board}: acknowledge must preserve a newer overflow epoch")
    if not re.search(r"_edgeTimes\s*\[\s*i\s*-\s*count\s*\]\s*=\s*_edgeTimes\s*\[\s*i\s*\]", acknowledge):
        raise AssertionError(f"{board}: acknowledge must retain edges appended after the snapshot")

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
        r"coinPulseCapture\s*\.\s*snapshot\s*\(\s*events\s*,\s*CoinPulseCapture::kMaxPulses\s*,\s*&captured\s*,\s*&overflow\s*,\s*&overflowEpoch\s*\)",
        processor,
    ):
        raise AssertionError(f"{board}: loop-side processor must take a non-destructive timestamp snapshot")
    if "coinPulseCapture.drain(" in processor:
        raise AssertionError(f"{board}: runtime must not consume volatile queue before persistence checks complete")
    if "if (coinCapturePersistenceFault) return;" not in processor:
        raise AssertionError(f"{board}: persistence failure must latch the processor off")
    if not re.search(r"events\s*\[\s*i\s*\]\s*\.\s*atMs\s*-\s*previous", processor):
        raise AssertionError(f"{board}: group boundaries must be computed from each captured timestamp")
    if not re.search(r"lastEdge\s*=\s*events\s*\[\s*captured\s*-\s*1\s*\]\s*\.\s*atMs\s*;", processor):
        raise AssertionError(f"{board}: lastEdge must use the final captured edge timestamp")
    if not re.search(r"savePending\s*\(\s*\)", processor):
        raise AssertionError(f"{board}: admitted events must use the existing pending journal")
    if not re.search(r"savePending\s*\(\s*\)[\s\S]*coinPulseCapture\.acknowledge\s*\(", processor):
        raise AssertionError(f"{board}: normal queue acknowledgement must follow pending-journal persistence")
    if "clearPending(" in processor:
        raise AssertionError(f"{board}: capture/quarantine must not acknowledge financial disposition")

    def block_after(text: str, marker: str) -> str:
        start = text.find(marker)
        if start < 0:
            raise AssertionError(f"{board}: missing branch {marker}")
        opening = text.find("{", start)
        if opening < 0:
            raise AssertionError(f"{board}: missing branch body {marker}")
        depth = 0
        for index in range(opening, len(text)):
            if text[index] == "{":
                depth += 1
            elif text[index] == "}":
                depth -= 1
                if depth == 0:
                    return text[opening + 1:index]
        raise AssertionError(f"{board}: unterminated branch {marker}")

    branches = (
        ("if (overflow)", "true", "QUEUE_OVERFLOW"),
        ("if (pendingReady)", "false", "PENDING_AWAITING_DISPOSITION"),
        ("if (!insertMode || !fsReady || !activeTarget.length())", "false", "ADMISSION_DENIED"),
        ("if (groups > 1)", "false", "MULTIPLE_GROUPS"),
        ("if (pendingPulses > 20 || captured > (20 - pendingPulses))", "false", "PENDING_CAPACITY"),
        ("if (pendingTarget != activeTarget)", "false", "TARGET_CHANGED"),
        ("if (!savePending())", "false", "PENDING_WRITE_FAILED"),
    )
    for marker, overflow_value, reason in branches:
        branch = block_after(processor_raw, marker)
        call = f'persistCapturedCoinQuarantine(events, captured, {overflow_value}, overflowEpoch, "{reason}")'
        if call not in branch:
            raise AssertionError(f"{board}: {reason} must persist raw timestamps before fail-closed")

        # The boolean result is part of the fail-closed contract. A false result
        # means the local diagnostic append or queue acknowledgement failed, so
        # the storage-fault path must run. Only a true result may use the
        # successful-local-diagnostic path; neither path authorizes coin credit.
        condition = f"if (!{call})"
        if condition not in branch:
            raise AssertionError(f"{board}: {reason} must branch on a false quarantine result")
        failure_block = block_after(branch, condition)
        if "failClosedCoinCaptureStorage(" not in failure_block:
            raise AssertionError(f"{board}: {reason} false quarantine result must latch the storage fault")
        else_at = branch.find("else", branch.find(condition) + len(condition))
        if else_at < 0:
            raise AssertionError(f"{board}: {reason} must distinguish successful local diagnostic append")
        success_block = block_after(branch[else_at:], "else")
        if "failClosedCoinCapture(" not in success_block:
            raise AssertionError(f"{board}: {reason} successful local diagnostic path must remain coin-denied")
        fail_closed_at = branch.find("failClosedCoinCaptureStorage(")
        if fail_closed_at < 0:
            raise AssertionError(f"{board}: {reason} must fail closed after quarantine")
        if branch.index(call) > fail_closed_at:
            raise AssertionError(f"{board}: {reason} must append quarantine before latching fail-closed")
        if "return;" not in branch:
            raise AssertionError(f"{board}: {reason} branch must return without credit processing")

    for marker in ("if (!coinPulseCapture.snapshot(", "if (!coinPulseCapture.acknowledge("):
        branch = block_after(processor_raw, marker)
        if "failClosedCoinCapture(" not in branch or "return;" not in branch:
            raise AssertionError(f"{board}: queue snapshot/acknowledgement errors must fail closed and return")

    # Failed local append must preserve the ISR snapshot; ack failure must reach the caller.
    persist = mask_non_code(extract_function(source, "bool persistCapturedCoinQuarantine("))
    fs_ready_guard = re.search(r"if\s*\(\s*!fsReady\s*\)\s*return\s+false\s*;", persist)
    append_failure_guard = re.search(
        r"if\s*\(\s*!blaze_coin_quarantine::append\s*\(\s*LittleFS\s*,\s*events\s*,\s*captured\s*,\s*overflow\s*,\s*coinQuarantineDeviceId\s*\(\s*\)\s*,\s*reason\s*\)\s*\)\s*return\s+false\s*;",
        persist,
        re.S,
    )
    acknowledgement_return = re.search(
        r"return\s+coinPulseCapture\.acknowledge\s*\(\s*captured\s*,\s*overflowEpoch\s*\)\s*;",
        persist,
    )
    if fs_ready_guard is None:
        raise AssertionError(f"{board}: quarantine persistence must reject unavailable filesystem before append")
    if append_failure_guard is None:
        raise AssertionError(f"{board}: failed quarantine append must return false before queue acknowledgement")
    if acknowledgement_return is None:
        raise AssertionError(f"{board}: quarantine persistence must propagate queue acknowledgement failure")
    if not (fs_ready_guard.start() < append_failure_guard.start() < acknowledgement_return.start()):
        raise AssertionError(f"{board}: filesystem guard, append failure guard and queue acknowledgement must remain ordered")
    fail_closed = mask_non_code(extract_function(source, "void failClosedCoinCapture(const char *reason)"))
    for token, label in (
        ("pendingReady=true;", "pending fail-closed latch"),
        ("denyRemoteControl();", "coin and relay output denial"),
        ("Serial.println(reason);", "loop-side failure reason"),
    ):
        if token not in fail_closed:
            raise AssertionError(f"{board}: fail-closed helper missing {label}")
    if "fsReady=false;" in fail_closed:
        raise AssertionError(f"{board}: healthy LittleFS must remain readable after a successful quarantine append")
    storage_fault = mask_non_code(extract_function(source, "void failClosedCoinCaptureStorage("))
    if "fsReady=false;" not in storage_fault or "coinCapturePersistenceFault=true;" not in storage_fault:
        raise AssertionError(f"{board}: failed persistence must disable filesystem use and latch intake off")

    if not re.search(r"kControllerReceiptDispositionEnabled\s*=\s*false", masked):
        raise AssertionError(f"{board}: controller receipt disposition must remain disabled")

    loop_source = extract_function(source, "void loop()")
    loop = mask_non_code(loop_source)
    if re.search(r"digitalRead\s*\(\s*runCoinPin\s*\)", loop):
        raise AssertionError(f"{board}: loop sampling must not remain the only capture path")
    if not re.search(
        r"processCapturedCoinPulses\s*\(\s*\)\s*;\s*web\s*\.\s*handleClient\s*\(\s*\)\s*;\s*processCapturedCoinPulses\s*\(\s*\)\s*;",
        loop,
    ):
        raise AssertionError(f"{board}: capture processor must run before and after potentially blocking web handling")
    poll_matches = [
        match for match in re.finditer(r'\bpost\s*\(\s*"poll"\s*\)', loop_source)
        if loop[match.start():match.start() + 4] == "post"
    ]
    if len(poll_matches) != 1 or not re.match(
        r'\bpost\s*\(\s*"poll"\s*\)\s*;\s*denyRemoteControl\s*\(\s*\)\s*;\s*processCapturedCoinPulses\s*\(\s*\)\s*;',
        loop_source[poll_matches[0].start():] if poll_matches else "",
        re.S,
    ):
        raise AssertionError(f"{board}: blocked-poll events must be processed only after outputs are denied")

#!/usr/bin/env python3
"""Source contract for bounded local, fail-closed denied-pulse quarantine."""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
WORKFLOW_PATH = ROOT.parents[2] / ".github/workflows/phx-hw-poll-preflight-inhibit.yml"
EXPECTED_WORKFLOW_STEP = "Verify bounded local diagnostic append/readback and queue acknowledgement ordering"
LEGACY_WORKFLOW_STEP = "Verify durable denied-pulse quarantine and queue acknowledgement ordering"


BOARD_FILES = (
    (
        ROOT / "esp8266/BlazePwifiVendo/BlazePwifiVendo.ino",
        ROOT / "esp8266/BlazePwifiVendo/CoinPulseCapture.h",
        ROOT / "esp8266/BlazePwifiVendo/CoinPulseQuarantine.h",
    ),
    (
        ROOT / "esp32/BlazePwifiVendo32/BlazePwifiVendo32.ino",
        ROOT / "esp32/BlazePwifiVendo32/CoinPulseCapture.h",
        ROOT / "esp32/BlazePwifiVendo32/CoinPulseQuarantine.h",
    ),
)


def function_body(source: str, signature: str) -> str:
    start = source.find(signature)
    assert start >= 0, f"missing function: {signature}"
    opening = source.find("{", start)
    assert opening >= 0, f"missing function body: {signature}"
    depth = 0
    for index in range(opening, len(source)):
        if source[index] == "{":
            depth += 1
        elif source[index] == "}":
            depth -= 1
            if depth == 0:
                return source[opening + 1:index]
    raise AssertionError(f"unterminated function: {signature}")


def verify_one(sketch: str, capture_header: str, quarantine_header: str) -> None:
    assert '#include "CoinPulseQuarantine.h"' in sketch
    process = function_body(sketch, "void processCapturedCoinPulses()")
    persist = function_body(sketch, "bool persistCapturedCoinQuarantine(")
    fail_closed = function_body(sketch, "void failClosedCoinCapture(")
    storage_fault = function_body(sketch, "void failClosedCoinCaptureStorage(")

    assert "if (coinCapturePersistenceFault) return;" in process
    assert "coinPulseCapture.snapshot(" in process
    assert "coinPulseCapture.drain(" not in process
    assert "coinPulseCapture.acknowledge(" in process
    assert "savePending()" in process
    assert process.rfind("savePending()") < process.rfind("coinPulseCapture.acknowledge(")
    assert "clearPending(" not in process

    for reason in (
        "QUEUE_OVERFLOW",
        "PENDING_AWAITING_DISPOSITION",
        "ADMISSION_DENIED",
        "MULTIPLE_GROUPS",
        "PENDING_CAPACITY",
        "TARGET_CHANGED",
        "PENDING_WRITE_FAILED",
    ):
        call = f'persistCapturedCoinQuarantine(events, captured, '
        assert reason in process, f"missing quarantine reason: {reason}"
        assert call in process, "missing quarantine persistence call"
        exact_call = f'persistCapturedCoinQuarantine(events, captured, {"true" if reason == "QUEUE_OVERFLOW" else "false"}, overflowEpoch, "{reason}")'
        assert exact_call in process, f"missing exact quarantine call: {reason}"
        assert process.index(exact_call) < process.index("failClosedCoinCapture(", process.index(exact_call)), f"fail-closed before quarantine: {reason}"

    assert persist.index("blaze_coin_quarantine::append(") < persist.index(
        "coinPulseCapture.acknowledge("
    ), "queue acknowledgement must follow successful verified local diagnostic append/readback"
    assert "if (!fsReady) return false;" in persist

    for false_claim in (
        "durably quarantined",
        "durable quarantine recorded",
        "durable pending journal committed",
    ):
        assert false_claim not in sketch.lower(), f"false durability claim: {false_claim}"
    assert "bounded local diagnostic log" in process
    assert "local diagnostic record written" in process
    assert "pending journal write returned success" in sketch
    assert "pendingReady=true;" in fail_closed
    assert "denyRemoteControl();" in fail_closed
    assert "fsReady=false;" not in fail_closed
    assert "fsReady=false;" in storage_fault
    assert "coinCapturePersistenceFault=true;" in storage_fault

    assert "bool snapshot(" in capture_header
    assert "bool acknowledge(" in capture_header
    assert "_overflowEpoch" in capture_header
    assert "if (_overflowEpoch == observedOverflowEpoch) _overflow = false;" in capture_header

    assert '"/coin-pulse-quarantine-v1.log"' in quarantine_header
    assert '"/quarantine.log"' not in quarantine_header
    assert "fingerprintPrefix(" in quarantine_header
    assert "verifyAppend(" in quarantine_header
    assert "kMaxLogBytes" in quarantine_header
    assert "last != '\\n'" in quarantine_header
    assert "output.write(" in quarantine_header
    assert "return verifyAppend(" in quarantine_header

    prefix = function_body(quarantine_header, "bool fingerprintPrefix(")
    verify = function_body(quarantine_header, "bool verifyAppend(")
    append = function_body(quarantine_header, "bool append(")
    assert "prior.available()==0" in prefix
    assert "last !=" in prefix, "existing torn tails must be refused"
    assert "if ((~crc) != beforeFingerprint)" in verify
    assert "static_cast<uint8_t>(value) != static_cast<uint8_t>(record[i])" in verify
    assert "verify.available()==0" in verify
    assert "if (written != length) return false;" in append
    append_order = (
        append.index("output.write("),
        append.index("output.flush();"),
        append.index("output.close();"),
        append.index("if (written != length) return false;"),
        append.index("return verifyAppend("),
    )
    assert append_order == tuple(sorted(append_order)), "append must close and check its write before readback"


def verify_workflow_wording(workflow: str) -> None:
    assert workflow.count(EXPECTED_WORKFLOW_STEP) == 1, "workflow step must describe bounded local diagnostic append/readback"
    assert LEGACY_WORKFLOW_STEP not in workflow, "workflow must not claim durable denied-pulse quarantine"


def must_reject_workflow(label: str, workflow: str) -> None:
    try:
        verify_workflow_wording(workflow)
    except AssertionError:
        return
    raise AssertionError(f"workflow failure injection escaped: {label}")


def must_reject(label: str, sketch: str, capture_header: str, quarantine_header: str) -> None:
    try:
        verify_one(sketch, capture_header, quarantine_header)
    except AssertionError:
        return
    raise AssertionError(f"failure injection escaped: {label}")


def main() -> None:
    loaded = []
    for sketch_path, capture_path, quarantine_path in BOARD_FILES:
        sketch = sketch_path.read_text(encoding="utf-8")
        capture = capture_path.read_text(encoding="utf-8")
        quarantine = quarantine_path.read_text(encoding="utf-8")
        verify_one(sketch, capture, quarantine)
        loaded.append((sketch, capture, quarantine))

    assert loaded[0][2] == loaded[1][2], "board quarantine helpers drifted"

    workflow = WORKFLOW_PATH.read_text(encoding="utf-8")
    verify_workflow_wording(workflow)
    mutated_workflow = workflow.replace(EXPECTED_WORKFLOW_STEP, LEGACY_WORKFLOW_STEP, 1)
    must_reject_workflow("durable workflow label restored", mutated_workflow)

    sketch, capture, quarantine = loaded[0]
    missing_append = sketch.replace(
        'persistCapturedCoinQuarantine(events, captured, false, overflowEpoch, "ADMISSION_DENIED")',
        'false',
        1,
    )
    must_reject("denied-pulse append removed", missing_append, capture, quarantine)

    early_ack = sketch.replace(
        "if (!blaze_coin_quarantine::append(LittleFS, events, captured, overflow,\n"
        "                                     coinQuarantineDeviceId(), reason)) return false;\n"
        "  return coinPulseCapture.acknowledge(captured, overflowEpoch);",
        "return coinPulseCapture.acknowledge(captured, overflowEpoch);\n"
        "  if (!blaze_coin_quarantine::append(LittleFS, events, captured, overflow,\n"
        "                                     coinQuarantineDeviceId(), reason)) return false;",
        1,
    )
    must_reject("queue acknowledgement moved before append", early_ack, capture, quarantine)


    torn_tail = function_body(quarantine, "bool fingerprintPrefix(").replace("last !=", "last ==", 1)
    must_reject(
        "existing torn-tail guard removed",
        sketch,
        capture,
        quarantine.replace(function_body(quarantine, "bool fingerprintPrefix("), torn_tail, 1),
    )

    short_write_guard = "if (written != length) return false;"
    must_reject(
        "short-write return guard removed",
        sketch,
        capture,
        quarantine.replace(short_write_guard, "", 1),
    )

    readback_compare = "static_cast<uint8_t>(value) != static_cast<uint8_t>(record[i])"
    must_reject(
        "readback byte comparison removed",
        sketch,
        capture,
        quarantine.replace(readback_compare, "false", 1),
    )

    prefix_compare = "if ((~crc) != beforeFingerprint) { verify.close(); return false; }"
    must_reject(
        "existing prefix fingerprint check removed",
        sketch,
        capture,
        quarantine.replace(prefix_compare, "if (false) { verify.close(); return false; }", 1),
    )

    false_quarantine_claim = sketch.replace(
        "local diagnostic record written", "durable quarantine recorded", 1
    )
    must_reject("local diagnostic mislabelled as durable", false_quarantine_claim, capture, quarantine)

    false_pending_claim = sketch.replace(
        "pending journal write returned success", "durable pending journal committed", 1
    )
    must_reject("pending journal write mislabelled as durable", false_pending_claim, capture, quarantine)

    print("COIN_PULSE_QUARANTINE_CONTRACT_PASS boards=2 mutations=9")


if __name__ == "__main__":
    main()

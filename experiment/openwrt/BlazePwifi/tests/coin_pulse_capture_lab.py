#!/usr/bin/env python3
"""Source-linked host lab for ISR coin-pulse capture across blocking HTTP polls."""
from pathlib import Path
import re
import subprocess
import sys
import tempfile

BLAZE = Path(__file__).resolve().parents[1]
ESP8266 = BLAZE / "esp8266" / "BlazePwifiVendo"
ESP32 = BLAZE / "esp32" / "BlazePwifiVendo32"
HEADER = BLAZE / "esp" / "libraries" / "BlazeCoinPulseCapture" / "src" / "BlazeCoinPulseCapture.h"
CPP_FIXTURE = Path(__file__).with_name("coin_pulse_capture_lab_cpp.py")

sys.path.insert(0, str(ESP8266))
from firmware_source_extract import extract_function, mask_non_code


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def verify_board(name, sketch_path):
    source = sketch_path.read_text(encoding="utf-8")
    masked = mask_non_code(source)
    require('#include <BlazeCoinPulseCapture.h>' in source,
            f"{name}: shared pulse-capture header is not included")

    isr = extract_function(source, "coinPulseISR()")
    isr_code = mask_non_code(isr)
    require("coinPulseCapture.pushFromISR(micros()" in isr_code,
            f"{name}: ISR does not enqueue a timestamp")
    require("runDebounceMs" in isr_code and "1000UL" in isr_code,
            f"{name}: ISR does not apply the configured debounce interval")
    for forbidden in ("Serial.", "String", "post(", "delay(", "digitalWrite(", "savePending("):
        require(forbidden not in isr_code, f"{name}: ISR contains forbidden operation {forbidden}")

    attach = extract_function(source, "bool attachCoinPulseInterrupt()")
    attach_code = mask_non_code(attach)
    require("digitalPinToInterrupt(runCoinPin)" in attach_code,
            f"{name}: interrupt mapping is not checked")
    require("interruptPin < 0" in attach_code and "interruptPin == 0xFF" in attach_code,
            f"{name}: unsupported interrupt mapping is not rejected")
    require("attachInterrupt(" in attach_code,
            f"{name}: GPIO interrupt is not attached")
    require("runCoinActiveLow ? FALLING : RISING" in attach_code,
            f"{name}: interrupt edge does not follow configured polarity")

    process = extract_function(source, "void processCapturedCoinPulses()")
    process_code = mask_non_code(process)
    require("coinPulseCapture.overflowed()" in process_code,
            f"{name}: queue overflow is not checked")
    require("denyRemoteControl()" in process_code,
            f"{name}: overflow does not fail closed")
    require("coinPulseCapture.pop(&pulseAtUs)" in process_code,
            f"{name}: main loop does not drain the ISR queue")
    for token in ("!controllerEnabled", "!coinEnabled", "!insertMode", "!fsReady", "pendingReady"):
        require(token in process_code, f"{name}: queued pulse lacks {token} admission guard")
    require("savePending()" in process_code,
            f"{name}: authorized pulse persistence path is missing")
    require('post("coin"' not in process_code,
            f"{name}: capture helper must not submit or credit a coin")

    apply_outputs = extract_function(source, "void applyOutputs()")
    require("coinPulseCaptureReady" in mask_non_code(apply_outputs),
            f"{name}: output enable does not require working pulse capture")

    setup = extract_function(source, "void setup()")
    setup_code = mask_non_code(setup)
    order = [
        setup_code.find("configureRuntimePins("),
        setup_code.find("denyRemoteControl();"),
        setup_code.find("coinPulseCaptureReady=attachCoinPulseInterrupt();"),
        setup_code.find("setupPortal();"),
        setup_code.find("connectSta();"),
    ]
    require(all(pos >= 0 for pos in order) and order == sorted(order),
            f"{name}: capture interrupt is not installed before blocking network setup")

    loop = extract_function(source, "void loop()")
    loop_code = mask_non_code(loop)
    require("digitalRead(runCoinPin)" not in loop_code,
            f"{name}: main-loop polling still samples the coin pin")
    require(loop_code.count("processCapturedCoinPulses();") >= 2,
            f"{name}: capture queue must be drained before and after the synchronous poll")

    post_calls = list(re.finditer(r"\bpost\s*\(", loop_code))
    poll_calls = [
        match for match in post_calls
        if re.match(r'\s*"poll"\s*', loop[match.end():])
    ]
    require(len(poll_calls) == 1, f"{name}: expected exactly one synchronous poll call")
    poll_at = poll_calls[0].start()
    pre_guard = loop_code.rfind("denyRemoteControl();", 0, poll_at)
    post_guard = loop_code.find("denyRemoteControl();", poll_at)
    pre_drain = loop_code.find("processCapturedCoinPulses();")
    post_drain = loop_code.find("processCapturedCoinPulses();", post_guard)
    require(pre_guard >= 0 and pre_guard < poll_at,
            f"{name}: pre-poll deny guard is missing")
    require(post_guard > poll_at and post_drain > post_guard,
            f"{name}: post-poll deny and capture drain order is missing")
    require(pre_drain >= 0 and pre_drain < poll_at,
            f"{name}: queued pulses are not drained before polling")

    print(f"COIN_PULSE_ISR_SOURCE_CONTRACT_PASS {name}")


def main():
    require(HEADER.is_file(), "COIN_PULSE_CAPTURE_HEADER_MISSING")
    require(CPP_FIXTURE.is_file(), "COIN_PULSE_CAPTURE_CPP_FIXTURE_MISSING")
    fixture_namespace = {}
    exec(CPP_FIXTURE.read_text(encoding="utf-8"), fixture_namespace)
    cpp = fixture_namespace.get("CPP")
    require(isinstance(cpp, str) and cpp.strip(),
            "COIN_PULSE_CAPTURE_CPP_FIXTURE_EMPTY")
    for name, sketch in (("ESP8266", ESP8266 / "BlazePwifiVendo.ino"),
                         ("ESP32", ESP32 / "BlazePwifiVendo32.ino")):
        verify_board(name, sketch)

    with tempfile.TemporaryDirectory(prefix="blaze-coin-pulse-") as temp:
        source = Path(temp) / "coin_pulse_capture.cpp"
        executable = Path(temp) / "coin_pulse_capture"
        source.write_text(cpp, encoding="utf-8")
        subprocess.run(
            ["g++", "-std=c++11", "-Wall", "-Wextra", "-Werror",
             "-I", str(HEADER.parent), str(source), "-o", str(executable)],
            check=True,
        )
        result = subprocess.run(
            [str(executable)], check=True, capture_output=True, text=True
        )
        print(result.stdout, end="")
    print("COIN_PULSE_CAPTURE_LAB_PASS")
    print("COIN_PULSE_CAPTURE_SIMULATED_ONLY=1")
    print("PHYSICAL_COIN_PULSE_ACCEPTANCE=0")


if __name__ == "__main__":
    main()

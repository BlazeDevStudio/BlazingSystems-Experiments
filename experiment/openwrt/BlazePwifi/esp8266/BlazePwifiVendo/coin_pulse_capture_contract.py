#!/usr/bin/env python3
"""Thin CLI entry point for the bounded, timestamp-preserving coin capture lab.

Source invariants and mutation checks live in coin_pulse_capture_source_contract;
deterministic models live in coin_pulse_capture_runtime_model.
"""
from pathlib import Path

from coin_pulse_capture_source_contract import assert_capture_source, verify_mutations
from coin_pulse_capture_runtime_model import verify_blocked_poll_two_burst_model, verify_edge_during_drain_model

BLAZEPWIFI = Path(__file__).resolve().parents[2]
SKETCHES = {
    "ESP8266": BLAZEPWIFI / "esp8266/BlazePwifiVendo/BlazePwifiVendo.ino",
    "ESP32": BLAZEPWIFI / "esp32/BlazePwifiVendo32/BlazePwifiVendo32.ino",
}
HEADERS = {
    "ESP8266": BLAZEPWIFI / "esp8266/BlazePwifiVendo/CoinPulseCapture.h",
    "ESP32": BLAZEPWIFI / "esp32/BlazePwifiVendo32/CoinPulseCapture.h",
}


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

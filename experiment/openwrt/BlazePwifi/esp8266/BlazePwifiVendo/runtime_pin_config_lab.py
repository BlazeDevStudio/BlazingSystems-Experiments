#!/usr/bin/env python3
"""Thin command-line entrypoint for the runtime GPIO configuration lab."""
from pathlib import Path

from runtime_pin_config_mutations import verify_board

ROOT = Path(__file__).resolve().parents[2]
SKETCHES = {
    "ESP8266": ROOT / "esp8266/BlazePwifiVendo/BlazePwifiVendo.ino",
    "ESP32": ROOT / "esp32/BlazePwifiVendo32/BlazePwifiVendo32.ino",
}
HEADERS = {
    "ESP8266": ROOT / "esp8266/BlazePwifiVendo/CoinPulseCapture.h",
    "ESP32": ROOT / "esp32/BlazePwifiVendo32/CoinPulseCapture.h",
}


def main() -> None:
    for board, path in SKETCHES.items():
        if not path.is_file():
            raise SystemExit(f"missing sketch: {path}")
        verify_board(board, path, HEADERS[board])
    print("RUNTIME_GPIO_CONFIG_SIMULATED_ONLY=1")
    print("PHYSICAL_GPIO_OR_RELAY_ACCEPTANCE=0")


if __name__ == "__main__":
    main()


if __name__ == "__main__":
    main()

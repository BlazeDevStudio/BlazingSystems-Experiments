# ESP32 controllers

The v0.6 ESP32 Vendo candidate is maintained in `BlazePwifiVendo32/BlazePwifiVendo32.ino`. It uses the durable pending-sequence support and ESP32 Preferences for persisted timing configuration.

## Persisted timing policy

The current candidate reads these Preferences values before narrowing them to `uint16_t`:

| Preferences key | Default | Allowed range |
|---|---:|---:|
| `debounce` | 40 ms | 1–2000 ms |
| `groupms` | 400 ms | 10–10000 ms |

The host-lab validator is `../esp8266/BlazePwifiVendo/esp32_timing_bounds_lab.py`. It checks the actual `loadConfig()` call sites (key, default and exact bounds), rejects direct narrowing and unsafe range mutations, and exercises boundary/overflow values including `UINT32_MAX`.

## Evidence boundary

These are source-level and CI/host-lab checks only. They do not prove physical Preferences/NVS corruption recovery, coin-acceptor pulse timing, GPIO/relay electrical behavior, power-cut recovery or sustained device operation. Those remain NOT TESTED until witnessed on noncustomer hardware. Coin and relay admission remain fail-closed; a successful compile or host test is not hardware acceptance.

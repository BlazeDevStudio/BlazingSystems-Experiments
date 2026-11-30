# ESP32 controllers

The v0.6 ESP32 Vendo candidate is maintained in `BlazePwifiVendo32/BlazePwifiVendo32.ino`. It uses the durable pending-sequence support and ESP32 Preferences for persisted timing configuration.

## Persisted timing policy

The current candidate reads these Preferences values before narrowing them to `uint16_t`:

| Preferences key | Default | Allowed range |
|---|---:|---:|
| `debounce` | 40 ms | 1–2000 ms |
| `groupms` | 400 ms | 10–10000 ms |

The host-lab validator is `../esp8266/BlazePwifiVendo/esp32_timing_bounds_lab.py`. It checks the actual `loadConfig()` call sites (key, default and exact bounds), rejects direct narrowing and unsafe range mutations, and exercises boundary/overflow values including `UINT32_MAX`. Its strict portal parser is failure-injected for signs, whitespace, suffixes, fractional input, uint32 overflow, null text/result pointers and invalid ranges. The `10:` vector ensures removal of the decimal-only guard becomes observable (colon would otherwise contribute digit value 10 and yield an in-range 110 ms value).

## Evidence boundary

These are source-level and CI/host-lab checks only. They do not prove physical Preferences/NVS corruption recovery, coin-acceptor pulse timing, GPIO/relay electrical behavior, power-cut recovery or sustained device operation. Those remain NOT TESTED until witnessed on noncustomer hardware. Coin and relay admission remain fail-closed; a successful compile or host test is not hardware acceptance.


## Preferences save failure behavior

The setup save path checks every Preferences write result. The ESP32 Preferences API returns zero when putString/putInt/putUInt cannot store a value and false when putBool fails. Firmware stops at the first failed write; the setup POST returns HTTP 500 and does not reboot. The error warns that earlier keys may already have been written. This is deliberately not described as an atomic multi-key transaction; actual NVS corruption and power-loss recovery remain NOT TESTED. Controller, coin and relay admission remain deny-only.

## Candidate configuration activation on NVS failure

The setup POST now stages submitted values in a local `Config candidate`. `saveConfig(const Config &candidate)` writes only that candidate. The active in-memory `cfg` is assigned only after all 13 Preferences writes report success.

If any write fails, the firmware reasserts `denyRemoteControl()`, disconnects the candidate Wi-Fi session, reconnects the previously active `cfg.ssid/cfg.pass`, restarts the setup AP, returns HTTP 500 and does not reboot. The error explicitly warns that persisted NVS keys may already be partially updated.

This protects the running session from using uncommitted settings; it does **not** make the 13-key Preferences update atomic. A power cut or later NVS failure can still leave mixed persisted keys. NVS transactionality and physical recovery remain NOT TESTED. Coin and relay admission remain deny-only.

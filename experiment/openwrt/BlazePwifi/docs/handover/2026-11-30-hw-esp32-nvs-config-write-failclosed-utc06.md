# PHX-HARDWARE UTC06 — ESP32 Preferences save failure is surfaced

**Updated:** 2026-11-30T06:25:32.316Z  
**Role:** PHX-HARDWARE  
**Task ID:** null — no Master assignment ID found  
**Repository:** BlazeDevStudio/BlazingSystems-Experiments  
**Draft PR:** https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/386  
**Branch:** `phoenix/hw-active-v06-output-guard-offsets-20261130-utc05-timing-bounds-canonical`  
**Base:** #384@`b0a4be5b68e4ed2c612e4435a550c70b2b088536`  
**Source/test SHA:** `86de1921ecfcb80d04d78498b025b385b392e6d9`  
**Firmware fix commit:** `2ef3fa1fa53bca9c1f7e875cc3d268ba9bd01657`  
**Test-first RED commit:** `1aaa1981b8bded19966e7a319e846b7ad986d6a8`  
**Test-harness regex correction:** `86de1921ecfcb80d04d78498b025b385b392e6d9`

## Finding

The ESP32 setup handler called `saveConfig()` and immediately returned HTTP 200 plus rebooted. The function ignored the return values from all 13 Preferences writes. Espressif's API documents zero as failure for `putString`, `putInt`, and `putUInt`, and false for `putBool`; a failed or unopened Preferences namespace can therefore be reported as a successful configuration save by the old code.

Source reference: [Espressif Arduino-ESP32 Preferences API](https://docs.espressif.com/projects/arduino-esp32/en/latest/api/preferences.html).

## Test-first and fix

- RED commit `1aaa1981b8bded19966e7a319e846b7ad986d6a8`; Poll exact-source job `141668490469` failed as expected because `bool saveConfig()` did not exist.
- Firmware fix commit `2ef3fa1fa53bca9c1f7e875cc3d268ba9bd01657` changes `saveConfig()` to return bool, checks each of the 13 writes and stops on the first zero/false result.
- The setup POST now returns HTTP 500 and exits without reboot on failure. Its message explicitly warns that earlier keys may have been partially persisted and that the controller remains disabled.
- A first test-harness run exposed over-escaped Python regexes; test-only correction commit `86de1921ecfcb80d04d78498b025b385b392e6d9` fixed the validator.

This is deliberately **not** described as an atomic multi-key NVS transaction. A later write failure may leave earlier keys persisted. The failure is now visible and does not trigger the success/reboot path; actual NVS corruption and power-loss recovery remain NOT TESTED. No coin, relay, journal, controller API, finance, signer, witness or migration authority was enabled or changed.

## Exact-SHA CI

**PR Poll [#46365385480](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46365385480)** at source/test SHA `86de1921ecfcb80d04d78498b025b385b392e6d9`:
- Exact-source job `141669777301` — PASS.
- ESP32 PSA 3.3.13 job `141669777668` — PASS.
- ESP32 PSA 4.0.0 job `141669777626` — PASS.
- Total: **3/3 PASS**.

**Push Poll [#46365380115](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46365380115)** at the same SHA:
- Exact-source job `141669759763` — PASS.
- ESP32 PSA 3.3.13 job `141669760180` — PASS.
- ESP32 PSA 4.0.0 job `141669760171` — PASS.
- Total: **3/3 PASS**.

**Native synthetic journal [#46365385495](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46365385495)**, job `141669777843` — PASS.

The exact-source log contains `ESP32_CONFIG_SAVE_FAILURE_INJECTION_PASS 13 NVS write failure points`. The host harness compiles the extracted firmware function with a mock Preferences object, injects a zero result at each of the 13 write positions, and verifies false/early-stop behavior; it then verifies all 13 writes succeed in the success case. The source validator also requires one guarded call, HTTP 500/return before HTTP 200 and reboot, and the explicit partial-write warning.

## Full integration

Pre-documentation Full [#46365385502](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46365385502), validate job `141669961852`, failed at `tests/handover_gate.sh` because source/lab commits were newer than the handover files. This is a documentation freshness failure, not a controller-parity result. The present commit synchronizes PROJECT_HANDOVER, CURRENT_STATE, CHANGE_LEDGER and this report; a new Full run is required to verify the freshness gate and proceed to the independent QA/controller assertion.

## Live coordination and blockers

- Experiments main: `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5`.
- Master PR #288 remains OPEN/DRAFT at `ac41d96d323db74399913f5622e64713dc4463df`; ROLE_ASSIGNMENTS/INTEGRATION_MATRIX still do not register #386. Master must refresh the current Hardware pin.
- CoinOperatedEcosystem main remains `a6513ab4412b4c014eee2863e45cbe32d06cb243`; frozen integration PR #26 remains `b382d233ff06c8791b1028bed3c617cc7b670d12`. No destination writes or migration.
- Protected Hardware drafts revalidated: #239@`d83b715b116185107737fef721c2eece8feebf39`, #254@`84c442a46ee2ee48dcbe68b71ff0f54edbc09ba9`, #283@`4dd0b01bf04cf80aec6d4dd6fc93b2fdc633da30`; none changed.
- P0 #177 poll-before-first-sample remains OPEN. Coin/relay admission remains DENIED.
- CORE authenticated `config_revision` producer semantics and QA parity remain unresolved.
- Private Google Drive `BLAZE_PROJECT_REGISTRY_v11_20261027.json` was not exposed by the available connector surface or Library search; no older snapshot was substituted.
- Physical NVS/electrical/GPIO acceptance, 150 power cuts, 30-device/24-hour soak, protected signer/witness, v1→v2 migration, durable accounting/replay and independent QA/release signoff remain NOT TESTED / NOT ACCEPTED.

## Status

- **CI VERIFIED:** source-level NVS save failure guard, 13-point host failure injection, ESP32 PSA core 3.3.13 and 4.0.0 compatibility, Native synthetic journal.
- **SIMULATED:** mock Preferences write-failure behavior.
- **NOT TESTED:** real ESP32 NVS failure/corruption, partial-write recovery, electrical pulse/GPIO/relay, physical power-cut/soak.
- **HARDWARE ACCEPTED:** NO.
- **PRODUCTION READY:** NO.

## Next exact action

Inspect the new docs-synchronized Full run at the resulting PR head. Master refreshes the #386 role and integration-matrix pins. CORE publishes the authenticated controller contract; QA reconciles independent parity. Keep coin and relay denied.

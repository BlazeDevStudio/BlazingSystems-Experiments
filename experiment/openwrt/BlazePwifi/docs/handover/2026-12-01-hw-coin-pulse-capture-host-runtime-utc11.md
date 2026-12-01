

## PHX-HARDWARE UTC11 — executable host regression for the actual bounded capture queue

Recorded: 2026-12-01T11:34Z

- **Role/task:** PHX-HARDWARE / PHX-HW-ISR-CAPTURE-HOST-TEST-20261201T11Z-001.
- **PR:** [#392](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/392), OPEN / DRAFT / UNMERGED; branch `phoenix/hw-first-pulse-capture-restack-20261201-utc09`, stacked on #389 at `32547c0ca8d5d64894df95423edcbd19878528f6`.
- **Source/test HEAD before handover sync:** `707b12d4af97894fed3196276826755d3667807d`.
- Added `coin_pulse_capture_host_test.cpp`, compiled against the real board-specific `CoinPulseCapture.h` for both ESP8266 and ESP32 with narrow Arduino/FreeRTOS host stubs.
- The C++ host test executes five scenarios per target: timestamp-preserving two-burst drain, an ISR edge deferred across the drain critical-section boundary (must appear in the next batch), wrap-safe debounce, 20-entry capacity / 21st-edge overflow latch, and insufficient drain capacity reporting overflow.
- Added a required Poll workflow step using `g++ -std=c++11 -Wall -Wextra -Werror -pedantic` for both MCU branches. The workflow path filter includes the harness and stubs.
- **Local exact-source experiment:** ESP8266 host build PASS; ESP32 host build PASS; 5/5 scenarios each. This is host execution of the queue class, not target-core or physical hardware acceptance.
- Exact-head GitHub Poll/Native/Full for the source/test head were queued after the contents commits; terminal results are not pre-claimed here.
- No production .ino behavior, controller contract, journal schema, coin admission, relay, finance, signer, witness, migration or COE source changed. Captured idle/unauthenticated poll edges remain discarded; queue overflow and ambiguity remain fail-closed.

### Classification and blockers

- **CI VERIFIED:** source-linked capture guard and previous exact-head 30 mutation suite at `78325ecb46ef39c6df36d95d0bbbff45fe7f3f70`; Native synthetic journal and 14/14 prior Full target jobs at that earlier head.
- **SIMULATED:** blocked-poll pulse grouping and queue timing models. The new host C++ test executes the real queue class against deterministic interrupt stubs, but does not prove electrical behavior or scheduler timing on target boards.
- **NOT TESTED:** physical GPIO/coin acceptor, electrical pulse/recovery, 150 power cuts, 30-device/24-hour soak.
- **NOT ACCEPTED:** protected signer/witness, anti-rollback, v1-to-v2 migration, durable accounting/replay, independent QA/release signoff.
- CORE owns authenticated `config_revision` producer semantics/golden vectors; QA owns independent parity. The candidate sketches still lack the QA-required field; no placeholder or weakened assertion was added.
- Private Drive `BLAZE_PROJECT_REGISTRY_v11_20261027.json` was not found in the exhaustive 1,422-item Library listing; no Google Drive file-read connector is exposed.

**Next exact action:** verify exact-head Poll/Native/Full on the synchronized docs head, inspect the new C++ host job logs, and keep coin/relay DENIED while CORE/QA resolve controller parity.


## PHX-HARDWARE UTC11 addendum — keep host fixtures outside Arduino packaging

Recorded: 2026-12-01T11:48Z

- **Current code head before this documentation sync:** `5bd2cc53341a46fee148e524ee24fc648799a56f` on `phoenix/hw-first-pulse-capture-restack-20261201-utc09`.
- The first Poll exact-source job at the earlier source head passed the host harness for both boards: [#46639164897](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46639164897), job `142613489784`, with `COIN_PULSE_CAPTURE_HOST_PASS` for ESP8266 and ESP32 (5 scenarios each). The exact-source suite also reported 30/30 capture mutations rejected.
- The accompanying Full run [#46639346474](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46639346474) exposed a packaging-layout defect: the host-only `.cpp` was inside the Arduino sketch directory and was copied into the ESP8266 sketch package, where it could not resolve the target header. This was a test-fixture placement failure, not a firmware-source compile failure.
- Corrected by moving the harness and stubs to `experiment/openwrt/BlazePwifi/tests/host/`, outside both board sketch directories; the Poll workflow now includes the new test paths and uses explicit ESP8266/ESP32 header include roots. The old sketch-local fixture files were deleted. No firmware source or packaging logic was weakened.
- Local strict host compile: ESP8266 PASS, ESP32 PASS; 5 scenarios each. Local failure injection: unlock-before-copy and unlock-before-reset mutations rejected for both boards (4/4); the first mutation attempt targeted the wrong occurrence and was discarded, then the function-scoped mutations were run and all rejected.
- Exact-head GitHub runs for the corrected `5bd2cc5` code head had not yet become visible at the time of this addendum. No corrected Full result is claimed.

**Next exact action:** obtain terminal Poll/Native/Full for the corrected code and synchronized docs head; confirm the ESP8266 package no longer contains host test files and that controller parity remains a separate CORE/QA gate.

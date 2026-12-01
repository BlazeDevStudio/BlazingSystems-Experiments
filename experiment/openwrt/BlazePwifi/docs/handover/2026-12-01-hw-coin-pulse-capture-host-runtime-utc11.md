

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

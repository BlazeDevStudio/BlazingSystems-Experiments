# PHX-HARDWARE UTC18 — executable quarantine append failure-injection host test

- **Role / task:** PHX-HARDWARE / PHX-HW-20261202T18Z-QUARANTINE-APPEND-HOST-FAILURE-001; no numeric Master assignment (`task_id=null`).
- **Repository / PR:** BlazeDevStudio/BlazingSystems-Experiments / [#400](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/400), OPEN / DRAFT / UNMERGED.
- **Branch / stack:** `phoenix/hw-deny-only-controller-restack-20261202-utc05`; parent #398 remains OPEN / DRAFT at `482b48deaeaabcda6b798ea63a2e0ee2e9d2faff`.
- **Source/test commit:** `cb9d7bfef8d22ce5c604909fa6e920e38884ef42`.
- **Workflow commit:** `f8274fb9956f66a5df0cdf428783eba99a6608d8`.
- **Start-of-task child head:** `dbb0994ff66b575387149c5496a8c095d27c5c69`.

## Gap and bounded change

The existing `coin_pulse_quarantine_contract.py` checked append/readback ordering and source-level failure mutations, but it did not execute the templated `blaze_coin_quarantine::append()` against a filesystem model. A lexical contract could therefore pass without exercising the actual write/flush/close/readback path.

Added `tests/host/coin_pulse_quarantine_host_test.cpp`, a small fake-FS harness that calls the real `CoinPulseQuarantine.h::append()` implementation. It exercises 14 host scenarios on each board include path:

1. valid first append and exact record fields;
2. second append offset continuity;
3. zero-count overflow record;
4. invalid pointer/count/reason rejection;
5. append-open failure;
6. short write leaves a torn tail and later append is refused;
7. write-byte corruption rejected by readback;
8. readback-byte corruption rejected;
9. readback short-read rejected;
10. existing-prefix mutation rejected;
11. extra byte rejected by exact size check;
12. readback-open failure;
13. pre-existing torn tail refused;
14. log-capacity and unreadable-prefix rejection.

The Poll workflow now compiles the harness with `g++ -std=c++11 -Wall -Wextra -Werror -pedantic` against the actual ESP8266 and ESP32 board headers and existing host stubs, then executes each binary. The test file and narrow handover are included in the child workflow's PR path filter. No production firmware behavior or shared controller API changed.

## Test evidence

- **Local host compile/run:** PASS, 14 scenarios for ESP8266 and 14 for ESP32. This was a host-only simulated filesystem, not LittleFS or flash durability.
- **Prior exact-head Poll:** [#46934967862](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46934967862), exact SHA `dbb0994ff66b575387149c5496a8c095d27c5c69`, PASS 3/3. Exact-source job `143653995763` logged `CONTROLLER_DENY_MUTATIONS_REJECTED cases=28` and the existing quarantine source contract `boards=2 mutations=9`. This run predates the new C++ harness and does **not** verify it.
- **New exact-head Poll:** pending on the final documentation-synchronized PR #400 head. The new harness is NOT CI VERIFIED until its two board executions appear in exact-SHA logs.
- **Native / Full:** not run on this change. Prior Full controller-parity failure remains an independent blocker; do not weaken or synthesize `config_revision` / response signatures.

## Safety and acceptance

No runtime `.ino/.h`, controller register/poll API, coin admission, relay, finance, journal authority, replay, signer, witness, migration or release behavior changed. The local diagnostic journal remains non-financial and non-authoritative. Coin admission and relay remain DENIED.

- Host harness: **SIMULATED**.
- New exact-head Poll: **NOT TESTED** pending Actions result.
- Physical GPIO/electrical recovery and LittleFS power-loss: **NOT TESTED**.
- 150 controlled power cuts and 30-device/24-hour soak: **NOT TESTED**.
- Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff: **NOT ACCEPTED**.
- HARDWARE ACCEPTED: **NO**. PRODUCTION READY: **NO-GO**.

**Next exact action:** inspect Poll on the final PR #400 head; require the new host harness to pass for both boards, then obtain exact-head Native and Full runs and preserve the controller parity result. Keep PR #400 DRAFT/unmerged.

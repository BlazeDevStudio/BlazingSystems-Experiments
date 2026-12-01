# PHX-HARDWARE UTC06 — first-pulse ISR capture fail-closed contract

PHX-HARDWARE UTC06 FIRST-PULSE ISR CAPTURE

- **PR:** [#391](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/391) — OPEN / DRAFT / UNMERGED.
- **Branch:** `phoenix/hw-first-pulse-capture-20261201-utc06`.
- **Parent:** [#389](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/389) at `65af8f4592ba58477f39088e96421a51c3563ab4`.
- **Test-first commit / source-test SHA:** `e90fecc3078e0f4e30f95e4d88b32ffe02a53b0b`.

## Test-first scope

The source contract now requires:

1. `LegacyPendingRecord` to be declared before `coinPulseIsr()` so Arduino prototype generation cannot emit a reference to an undeclared type.
2. A shared `failClosedCoinCapture(const char *reason)` helper that sets `fsReady=false`, latches `pendingReady=true`, calls `denyRemoteControl()` immediately, and logs the reason from loop context.
3. Every capture failure path—ISR queue overflow, pending-capacity exhaustion, target mismatch, and pending-journal persistence failure—to use that helper.
4. Negative mutations proving that removal of any failure-path shutdown is rejected.

## Current status

**TEST-FIRST / IMPLEMENTATION PENDING.** The existing branch still has the source defects targeted by these assertions. The prior exact-head run exposed an ESP8266 compile error at `legacyPendingChecksum(const LegacyPendingRecord &r)`; the handover freshness gate also required this post-source checkpoint. The next exact-head Poll run will verify the intended RED after this synchronization.

Coin and relay admission remain DENIED. No physical GPIO test, flash, reset, live payment, production migration, signer provisioning, release or deployment is authorized or claimed.

**Next exact action:** implement the shared fail-closed shutdown on both sketches, move the ESP8266 legacy type before the ISR callback, then rerun exact-head Poll, Native and Full.

- Handover synchronization is committed; exact-head Poll/Full validation is now requested by the branch update. This note does not claim a pass.


## Implementation update — PHX-HARDWARE UTC06 FIRST-PULSE ISR CAPTURE

## PHX-HARDWARE UTC06 FIRST-PULSE ISR CAPTURE — fail-closed implementation update (2026-12-01T06:xxZ)

- **Role:** PHX-HARDWARE · **PR:** https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/391 · **Branch:** `phoenix/hw-first-pulse-capture-20261201-utc06`.
- **Firmware source SHA:** `b2d7e461b429a6e8596d40c9d65fd0fb90b6f946`; **source/test SHA:** `0753ef6ed416e4df1fb51a7154f6b79fb46df48c`; test-first contract commit: `e90fecc3078e0f4e30f95e4d88b32ffe02a53b0b`.
- ESP8266 `LegacyPendingRecord` and its legacy magic constant now precede `coinPulseIsr()`, addressing the Arduino preprocessing order that caused the earlier ESP8266 build error.
- Both sketches now route ISR queue overflow, pending-capacity exhaustion, target mismatch, and pending-journal write failure through `failClosedCoinCapture()`. The helper clears `fsReady`, latches `pendingReady`, calls `denyRemoteControl()` immediately (which drives outputs to logical OFF), and logs the reason in loop context.
- The host source contract now checks declaration order, helper state, all four failure callsites, and 15 negative mutations. A fixture correction changed the helper-state mutation to match the helper's two-line formatting.
- **Validation limitation:** no exact-head Actions run/check was returned for the current commits after the GitHub connector ref updates. The last available run on pre-fix head `34e690a7cea09f5ff77247c446bd7c099538ffa8` was Full [#46590628173](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46590628173): ESP8266 job `142447511161` failed with `LegacyPendingRecord does not name a type`; ESP32 and Android passed. Poll [#46590627981](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46590627981) stopped at the stale-handover gate before the capture lab. The corrected current head is therefore **NOT CI VERIFIED**.
- Connector-side structural inspection passed for both sketches: type-before-callback, helper fail-closed assignments, all four helper callsites, ISR side-effect exclusion, setup registration order, pre-web and post-poll drains, and fixed queue capacity 20. This inspection is not a substitute for executing the Python mutation lab or target compiler.
- Coin/relay admission remains DENIED. No positive credit, relay enablement, API, finance, journal schema, signer, witness, migration, COE destination, physical flash, reset, or production operation changed.

**Next exact action:** obtain an exact-head Actions run for `0753ef6ed416e4df1fb51a7154f6b79fb46df48c`; require the Poll mutation lab and ESP8266/ESP32 target compilation to pass before any further runtime change or stack integration.

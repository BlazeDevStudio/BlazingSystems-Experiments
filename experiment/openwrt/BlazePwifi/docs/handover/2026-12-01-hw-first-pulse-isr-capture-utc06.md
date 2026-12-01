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

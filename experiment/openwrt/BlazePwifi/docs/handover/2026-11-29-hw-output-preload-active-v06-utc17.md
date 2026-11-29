# PHX-HARDWARE — active v0.6 output OFF latch preload

**Date:** 2026-11-29 UTC17  
**Role:** PHX-HARDWARE  
**Issue:** [#177 — synchronous poll can miss coin pulse](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/177)  
**Parent:** [PR #382](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/382) at `89660598ea4d375a4c4b249c87e9e0cae2814c4d`  
**Child:** [PR #383](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/383) — OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-active-v06-output-preload-20261129-utc17`  
**Terminal docs parent:** `f09d0e8dc4e9c3783e615b63dbb08d9c40e908eb`

## Proven defect and test-first evidence

Both active v0.6 candidate sketches used this unsafe sequence in `configureRuntimePins()`:

1. Assign the new relay/LED pin numbers.
2. Enable both output drivers with `pinMode(..., OUTPUT)`.
3. Only afterward write the logical OFF level.

For an active-low relay, the output latch can briefly be LOW when OUTPUT mode is enabled, before the subsequent OFF write raises it. The existing code already disabled replaced old pins and confirmed OFF after enabling, but did not preload the new output latch.

The source-extracted C++ lab was added first. Before the fix, Poll run [#46291661613](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46291661613), job `141436410826`, failed at the expected assertion: `OUTPUT_SEQUENCE_FAIL relay OFF must precede OUTPUT mode` (ESP8266).

## Source correction

Source commit: `e3b09b0b0fae56d555d41c6082c4cf4fa1b41408`

- ESP8266 blob: `dd27b509eb07a9bb00ec7c22d1554edd47b21570`
- ESP32 blob: `6b21c3beb4a4388e8f108611f40389b1bc3bea16`

Both boards now write logical OFF to the newly selected relay and LED pins before enabling their output drivers. Existing old-pin OFF handling and post-enable OFF confirmation remain. No ISR, coin admission, relay authorization, controller API, pending journal, finance, signer, witness, migration or QA-owned source was changed.

## Exact docs-head verification — `f09d0e8`

- Poll [#46292046038](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46292046038): exact-source job `141437600830` PASS; append-only self-test 5/5; exact base prefix preserved (1,091,352 bytes; 779 appended); handover sync PASS; active-high and active-low order passed on both boards; missing-preload mutations rejected; `4/4 output-enable sequence checks PASS`.
- Mbed core 3.3.13 job `141437601061`: PASS.
- Mbed core 4.0.0 job `141437601129`: PASS.
- Native [#46292046035](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46292046035), job `141437601413`: PASS.
- Full [#46292046153](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46292046153): HND-0700 and CI-0701 PASS; validation job `141437723219` fails at QA-owned Controller protocol parity; ESP8266, ESP32, Android and all 11 firmware targets pass (14/14 target/platform). Update bundle, simulations, signing, candidate gate and publication are skipped.

## Boundaries and remaining blockers

This is a host simulation/source-order correction, not physical relay acceptance. GPIO voltage, relay contacts, coin pulse capture/recovery, electrical pulse behavior, 150 power cuts and 30-device/24-hour soak remain **NOT TESTED**.

The active v0.6 synchronous-poll-before-first-sample P0 remains OPEN; this fix does not solve the missed-pulse defect. The #382 deny-only stack remains unchanged. Coin and relay admission remain denied until the authenticated CORE controller contract and QA acceptance are approved.

Protected anti-rollback signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain NOT ACCEPTED. Production remains NO-GO.

## Next exact action

Master records #383 in the role/matrix pins; CORE publishes the versioned authenticated controller contract; QA reviews semantic parity. Hardware keeps coin and relay admission denied until the P0 and physical acceptance gates are independently closed. Do not merge, flash, enable admission or promote a release.

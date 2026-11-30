# PHX-HARDWARE UTC21 — terminal Full reconciliation at 99c4a6b

**Observed:** 2026-11-30T21:41:21Z  
**Role:** PHX-HARDWARE  
**Master task:** `PHX-MASTER-20261130T17Z-HW389-POLL-GAP-INDEX-LINK-COE26-001`  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**PR:** [#389 — Defer blocking poll during active coin and pending windows](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/389) — OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-poll-window-deferral-20261201-utc16`  
**Last terminally tested docs HEAD:** `99c4a6b9500538cb3122deb0c57bac75a904ad56`  
**Source/test commit:** `66c16bc59841c62bc640fcf7ea04fe3714a2629c`  
**Runtime poll-window guard:** `95ca6c7d737f5b313b0698fa3117cfb675ccb6c0`  
**Parent PR #388:** `490c71e67c75a9c33b430759459d87689c7c244e`

## Exact-head CI at 99c4a6b

- Push Poll [#46509856922](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46509856922): **PASS 3/3** — exact-source job `142169924035`, ESP32 PSA 4.0.0 job `142169924678`, ESP32 PSA 3.3.13 job `142169925581`.
- PR Poll [#46509871313](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46509871313): **PASS 3/3 after one targeted retry** — exact-source job `142171057225`, ESP32 PSA 3.3.13 job `142171055138`, ESP32 PSA 4.0.0 job `142171059070`. The first 3.3.13 attempt failed with transient upstream HTTP 618; the targeted retry passed.
- Native Synthetic Journal [#46509871247](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46509871247), job `142169971951`: **PASS**.
- Full Build [#46509871309](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46509871309): **TERMINAL FAILURE** at exact head `99c4a6b9500538cb3122deb0c57bac75a904ad56`.
  - CI-0701 job `142169973799`: PASS.
  - Validation job `142170157509`: FAIL at step 14, Controller protocol parity.
  - Android job `142170157496`: PASS.
  - Firmware/platform matrix: **14/14 PASS** — ESP8266 `142170157430`; ESP32 `142170157450`; Orange Pi One `142170157564`; Ruijie `142170157585`; Orange Pi Zero3 `142170157611`; Orange Pi PC `142170157652`; Orange Pi PC+ `142170157670`; Orange Pi Zero `142170157685`; Orange Pi Zero2 `142170157689`; x86_64 `142170157690`; Orange Pi Zero2w `142170157701`; Orange Pi One+ `142170157768`; Orange Pi PC2 `142170157887`; Android `142170157496`.
  - Update bundle, V04 simulations, signing, release, candidate and publication stages skipped after mandatory validation failed.

## Proven controller parity blocker

Candidate `tests/controllers.sh` blob `53a7af25fdee9a650e10e870c4204e0fb43239c6` requires `config_revision` at line 21. It is the only missing common required string in candidate ESP8266 blob `b21e903e701f31f73b65caa132117273694cd992` and ESP32 blob `4b80f2b9695f7170d3eebb8707fa2109f30d2f31`. Current main ESP8266 blob `bfb94920eb0a189ca01d52e5443954fa133f5423` and ESP32 blob `117c6e937e8f12f3890ace2ae23b3a23ff1c3df0` each contain one occurrence.

This proves the parity fixture's missing-string condition; it does not define authenticated producer semantics or prove a runtime payment vulnerability. CORE owns authenticated/versioned producer semantics and golden vectors; QA owns independent parity assertions. Hardware did not add a dummy field or weaken the test.

## P0 first-pulse and safety disposition

The source-linked host model blob `ebe1ca1a3044c0281852ddb26839901bc5ce0e4d` reproduces the idle synchronous-poll gap as **SIMULATED**: 0 loop samples / 1 poll for a 40 ms pulse during a 3.5 s poll; a nonblocking reference samples 20/20. The active/pending-window guard remains source-linked, but the idle first-pulse architecture is unresolved and requires MASTER approval. This is not physical pulse-loss or credited-coin evidence.

- Coin and relay admission: **DENIED**.
- Physical GPIO/pulse/electrical/relay acceptance: **NOT TESTED**.
- 150 controlled power cuts: **NOT TESTED**.
- 30-device / 24-hour soak: **NOT TESTED**.
- Protected signer/witness: **NOT ACCEPTED**.
- v1-to-v2 migration and durable accounting/replay: **NOT ACCEPTED**.
- Independent QA/release signoff: **NOT ACCEPTED**.

**Classification:** Poll/Native and 14/14 target jobs CI VERIFIED; Full integration FAIL; schedule model SIMULATED; HARDWARE ACCEPTED NO; PRODUCTION READY NO.

## Next exact action

1. CORE publishes the authenticated `config_revision` producer contract, canonical bytes and golden vectors.
2. QA independently reconciles parity without weakening negative/default-deny checks.
3. MASTER decides nonblocking polling versus approved interrupt capture for the idle first-pulse gap.
4. Hardware implements only the reviewed contract/architecture and adds failure-injection coverage.
5. Re-run exact-head Full after the approved implementation.

No firmware/runtime/API, NVS schema, finance, signer, witness, migration or COE destination source changed in this UTC21 reconciliation. No merge, force-push, flash, reset, real payment, production migration, signing, release tag, deployment or cutover occurred.

# PHX-HARDWARE UTC20 — terminal Full reconciliation at e46b06c

**Observed:** 2026-11-30T20:42:32Z  
**Role:** PHX-HARDWARE  
**Master task:** `PHX-MASTER-20261130T17Z-HW389-POLL-GAP-INDEX-LINK-COE26-001`  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**PR:** [#389 — Defer blocking poll during active coin and pending windows](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/389) — OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-poll-window-deferral-20261201-utc16`  
**Tested docs HEAD:** `e46b06c9781e738efe85a0dda24e0f8a55a241be`  
**Source/test commit:** `66c16bc59841c62bc640fcf7ea04fe3714a2629c`  
**Runtime poll-window guard:** `95ca6c7d737f5b313b0698fa3117cfb675ccb6c0`  
**Parent PR #388:** `490c71e67c75a9c33b430759459d87689c7c244e`

## Exact-head CI

- Push Poll [#46499232936](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46499232936): **PASS 3/3** — exact-source job `142132344452`; ESP32 PSA 4.0.0 job `142132344860`; ESP32 PSA 3.3.13 job `142132344999`.
- PR Poll [#46499250779](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46499250779): **PASS 3/3** — exact-source job `142132402658`; PSA 4.0.0 job `142132403135`; PSA 3.3.13 job `142132403363`.
- Native Synthetic Journal [#46499250682](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46499250682): **PASS** — job `142132403994`.
- Full Build [#46499250764](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46499250764): **TERMINAL FAILURE** at exact docs HEAD `e46b06c9781e738efe85a0dda24e0f8a55a241be`.
  - CI-0701 docs-only sync proof job `142132404270`: PASS.
  - Validation job `142132546116`: FAIL at step 14, **Controller protocol parity**.
  - Android job `142132546234`: PASS.
  - Firmware/platform targets: **14/14 PASS**:
    - ESP8266 `142132546238`; ESP32 `142132546291`; Ruijie `142132546335`; x86_64 `142132547096`.
    - Orange Pi PC `142132546365`; PC2 `142132546328`; PC+ `142132546624`; Zero `142132546391`; Zero2 `142132546321`; Zero2w `142132546338`; Zero3 `142132546450`; One `142132546399`; One+ `142132546300`.
  - Update bundle, V04 simulations, Android emulator, signing handoff, release, candidate gate and publication jobs were skipped after mandatory validation failed.

## Controller parity — exact source audit

The candidate branch's `experiment/openwrt/BlazePwifi/tests/controllers.sh` is blob `53a7af25fdee9a650e10e870c4204e0fb43239c6`. Its common controller loop requires `config_revision` (line 21). Source-exact comparison against the two candidate sketches found that this is the **only missing common required string** in either sketch:
- Candidate ESP8266 blob `b21e903e701f31f73b65caa132117273694cd992`: zero `config_revision` occurrences.
- Candidate ESP32 blob `4b80f2b9695f7170d3eebb8707fa2109f30d2f31`: zero occurrences.
- Current main ESP8266 blob `bfb94920eb0a189ca01d52e5443954fa133f5423`: one occurrence at line 209 (`jsonInt(r,"config_revision",remoteRevision)`).
- Current main ESP32 blob `117c6e937e8f12f3890ace2ae23b3a23ff1c3df0`: one occurrence at line 168.

This proves the parity fixture's missing-string condition; it does **not** define authenticated producer semantics or prove a runtime payment vulnerability. CORE owns producer semantics and golden vectors; QA owns independent parity assertions. Hardware did not add a placeholder field or weaken the assertion.

## Scope and safety

The e46b06c commit is documentation-only. No firmware/runtime/API, NVS schema, finance, signer, witness, migration or COE destination source changed. The current #389 candidate remains deny-only; **coin and relay admission DENIED**. The idle first-pulse schedule gap remains SIMULATED only, not physical pulse-loss or paid-credit evidence.

- Physical GPIO/pulse/electrical/relay acceptance: NOT TESTED.
- 150 controlled power cuts: NOT TESTED.
- 30-device / 24-hour soak: NOT TESTED.
- Protected anti-rollback signer/witness: NOT ACCEPTED.
- v1-to-v2 migration and durable accounting/replay: NOT ACCEPTED.
- Independent QA/release signoff: NOT ACCEPTED.

**Classification:** focused Poll/Native and all 14 target/platform jobs CI VERIFIED; Full integration FAIL; schedule model SIMULATED; HARDWARE ACCEPTED NO; PRODUCTION READY NO.

## Next exact action

1. CORE publishes the authenticated `config_revision` producer contract and golden vectors.
2. QA independently reconciles the parity assertion against that approved contract without weakening deny/default-negative checks.
3. MASTER confirms the first-pulse architecture decision (nonblocking polling versus approved interrupt capture).
4. Hardware implements only the reviewed contract/architecture and adds failure-injection coverage.
5. Re-run Full at the new documentation checkpoint's exact SHA; do not transfer e46b06c results to a later commit.

No merge, release, signing, key provisioning, flash, reset, real payment, production migration, deployment or cutover occurred.

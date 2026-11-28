# PHX-HARDWARE — GPIO writer-authority contract module split

**Task:** PHX-HW-177-GPIO-CONTRACT-MODULE-SPLIT-20261128T21Z  
**Repository:** BlazeDevStudio/BlazingSystems-Experiments  
**PR:** [#380](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/380) — OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-gpio-writer-reconcile-20261128-utc17`  
**Base:** `6ba00822fe91b93861a886443cbd993090260c06`  
**Source/test commit:** `6ba00822fe91b93861a886443cbd993090260c06`

## Source changes

- Moved the GPIO bypass API list, direct-register patterns, call-argument parser and `gpio_write_authority_locations` into `gpio_write_authority_lab_contract.py`.
- Kept the existing public import path by re-exporting `gpio_write_authority_locations` from `poll_preflight_inhibit_lab_contract.py`.
- Reduced the mixed poll/register/storage contract module from 459 to 349 lines; new GPIO contract module is 126 lines.
- Added the module to both Poll workflow path filters and the current branch push filter.
- Added `handover_gate.sh` to the Hardware Poll workflow before host tests.

## Evidence

- Poll Intake Deny [#46193394622](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46193394622), job `141129075823`: PASS; 54/54 GPIO writer/API/register mutations rejected across ESP8266 and ESP32; both board guards PASS; `POLL_INTAKE_GUARD_SIMULATED_ONLY=1`.
- Full [#46193394619](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46193394619), validate job `141129177161`: failed at the pre-existing handover freshness gate because canonical records had not yet been updated after the source/workflow commit. This run did not reach controller parity assertions. Target jobs were still running at initial checkpoint.
- Mbed TLS [#46193394635](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46193394635): pending at initial checkpoint.

The subsequent documentation-only commits refresh the canonical records. The Hardware Poll workflow now reruns the handover gate after those records are current. No prior Full result is reclassified.

## Ownership and safety

- PHX-HARDWARE owns these host-lab modules and Hardware workflow changes.
- PHX-CORE owns the authenticated register/poll/receipt/disposition contract.
- PHX-QA owns semantic controller parity and PAY-0745 assertions.
- PHX-MASTER owns role/integration matrices and stack sequencing.

No production sketches, API, finance, signer, witness, migration, QA tests, or COE destination source changed. No physical flash, reset, real coin/money, migration, signing, merge, release or deployment occurred.

**HARDWARE ACCEPTED: NO. PRODUCTION READY: NO-GO.**


## PHX-HARDWARE UTC21 final exact-head correction — 2026-11-28T21:56Z

The canonical handover freshness gate is now **PASS** at tested commit `32b71d32ea28e10bd9dcf89b201ba5cc46f50427`; the append-only ledger guard also passes with `base_bytes=1132798` and `appended_bytes=95305`. The earlier Full run #46193394619 failed before product assertions because the handover had not yet been refreshed; that is historical and superseded by the final run below.

- Poll Intake Deny [run #46193828734](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46193828734), job `141130420054`: **SUCCESS**; exact checkout verified as `32b71d32ea28e10bd9dcf89b201ba5cc46f50427`; handover freshness PASS; append-only ledger PASS; 54 GPIO API/register mutations rejected; ESP8266 and ESP32 poll guards PASS; simulated-only marker retained.
- ESP32 Mbed TLS [run #46193828578](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46193828578): **3/3 PASS** at the same exact SHA — source-contract job `141130570968`, core 3.3.13 job `141130570746`, core 4.0.0 job `141130570564`.
- Full BlazePwifi [run #46193828625](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46193828625): **overall FAILURE** at QA-owned `tests/controllers.sh:21`, which requires literal `config_revision` in both sketches. The handover gate passed; validation reached the controller assertion. All 14 target/platform jobs passed (ESP32, ESP8266, Android and 11 OpenWrt target jobs). This is not a GPIO-module failure and is not permission to add a decoy field or change QA's test.

The prior #380 Full run #46187906187 had the same controller-parity failure. CORE owns the authenticated response contract; QA owns semantic parity/PAY-0745 tests; MASTER owns stack/matrix updates. Active v0.6 poll-before-first-sample P0 remains unresolved and blocked on the reviewed shared contract.

Status: source-contract cleanup **CI VERIFIED / SIMULATED**; physical GPIO/relay/coin acceptance **NOT TESTED**; HARDWARE ACCEPTED=NO; PRODUCTION READY=NO-GO.

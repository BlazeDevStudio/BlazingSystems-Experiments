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

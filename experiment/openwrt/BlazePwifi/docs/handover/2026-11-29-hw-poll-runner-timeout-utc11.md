# PHX-HARDWARE — bounded poll-lab subprocess deadlines

**Date:** 2026-11-29 UTC11  
**Task:** `PHX-HW-381-POLL-RUNNER-TIMEOUT-20261129T11Z`  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Branch:** `phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22`  
**PR:** [#381](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/381), OPEN / DRAFT / UNMERGED  
**Parent:** #354@`fc842342596786e072630179acfbbc4feeb2ba02`  
**Source/test commit:** [`6ee3bfd7f90454a9b43c5e4c22db2e2c676e7850`](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/6ee3bfd7f90454a9b43c5e4c22db2e2c676e7850)

## Why this task

The Hardware-owned poll-lab runner invoked `g++` and its generated harness with unbounded `subprocess.run` calls. A stuck compiler or generated host harness could occupy a runner indefinitely and produce poor diagnostics. The active firmware poll-order P0 remains blocked from positive admission pending CORE/QA's authenticated contract, so this task stays inside the owned host-lab boundary and does not touch production sketches.

## Implementation

- Added `COMPILE_TIMEOUT_SECONDS = 30` and `HARNESS_TIMEOUT_SECONDS = 5`.
- Added one `_run_with_timeout()` owner for subprocess invocation.
- Convert `subprocess.TimeoutExpired` into a labeled `AssertionError`, retaining partial stdout/stderr (including byte output).
- Both `compile_and_run()` and `compile_blocking_poll_and_run()` use the bounded helper.
- Extended the AST module contract to require finite timeout constants and helper usage.
- Added two deterministic `unittest.mock` failure-injection cases and wired them into the existing Poll workflow.
- Added the child PR branch to the workflow push filter so the owned child branch receives its own Poll run.

## Evidence

### Test-first RED

[Poll run #46258394444](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46258394444), job `141332210696`: expected FAIL. Both tests raised uncaught `subprocess.TimeoutExpired`; the old compile and execution calls had no `timeout` argument.

### GREEN

- [Poll push #46258536596](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46258536596), job `141332656476`: PASS.
- [Poll PR #46258543636](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46258543636), job `141332677409`: PASS.
- Timeout failure-injection tests: **2/2 PASS**.
- Existing source-extracted poll/deny/relay/pending suite and GPIO authority mutations: PASS; physical GPIO and power-cut markers remain 0.

### Independent integration

- [Native #46258543637](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46258543637), job `141332677658`: FAIL at QA-owned PAY-0745 pending-disposition assertion. Hardware did not add dummy `clearPending` calls.
- [Full #46258543634](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46258543634), validate job `141332806276`: FAIL at HND-0700 because source commit `6ee3bfd7f90454a9b43c5e4c22db2e2c676e7850` had not yet been recorded in the canonical handover. This commit records it; exact docs-head Full rerun is required.
- Mbed source-head #46258543630 was still in progress when this handover was prepared. No PASS is claimed.

## Ownership and safety

No production ESP8266/ESP32 sketch, shared controller API, finance/ledger, pending journal, signer, witness, migration, QA-owned source or COE destination changed. Coin and relay admission remain denied. No flash, reset, live money, production migration, signing, deployment, merge or release tag.

**Classification:** runner/host-lab checks **CI VERIFIED**; pulse timing model **SIMULATED**; physical coin/GPIO/relay/electrical acceptance **NOT TESTED**; 150 power cuts and 30-device/24-hour soak **NOT TESTED**; signer/witness, v1→v2 migration, durable accounting/replay and independent QA/release signoff **NOT ACCEPTED**. HARDWARE ACCEPTED=NO; PRODUCTION READY=NO-GO.

## BLAZE-COMMS/1 checkpoint

```json
{
  "protocol": "BLAZE-COMMS/1",
  "message_id": "PHX-HW-20261129T11Z-POLL-RUNNER-TIMEOUT-001",
  "from": "PHX-HARDWARE",
  "to": ["PHX-MASTER", "PHX-CORE", "PHX-QA", "PHX-RELEASE"],
  "type": "PROGRESS",
  "priority": "P2",
  "task_id": "PHX-HW-381-POLL-RUNNER-TIMEOUT-20261129T11Z",
  "branch": "phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22",
  "base_sha": "fc842342596786e072630179acfbbc4feeb2ba02",
  "scope": [
    ".github/workflows/phx-hw-active-v06-poll-intake-deny.yml",
    "experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/poll_preflight_inhibit_lab_runner.py",
    "experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/poll_preflight_inhibit_lab_module_contract.py",
    "experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/poll_preflight_inhibit_lab_runner_tests.py"
  ],
  "status": "PR_READY",
  "evidence": [
    "RED Poll 46258394444 job 141332210696: expected uncaught TimeoutExpired failures.",
    "GREEN Poll 46258536596 job 141332656476: PASS; timeout tests 2/2.",
    "GREEN PR Poll 46258543636 job 141332677409: PASS.",
    "Native 46258543637 job 141332677658: FAIL at QA-owned PAY-0745.",
    "Full 46258543634 validate 141332806276: HND-0700 freshness failed before docs sync."
  ],
  "blockers": [
    "CORE/QA authenticated register-poll-receipt-disposition contract and PAY-0745 semantics remain unresolved.",
    "Physical acceptance, signer/witness, migration, durable accounting/replay and independent release signoff remain open.",
    "Private Google Drive BLAZE_PROJECT_REGISTRY_v11_20261027.json is not available through the exposed connector surface."
  ],
  "next_action": "Run exact docs-head Poll/Full/Mbed checks after this handover sync; keep firmware coin/relay admission denied pending CORE/QA contract and independent acceptance.",
  "updated_utc": "2026-11-29T11:44:30Z"
}
```

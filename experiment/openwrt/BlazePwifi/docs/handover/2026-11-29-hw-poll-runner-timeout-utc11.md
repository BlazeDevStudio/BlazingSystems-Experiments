# PHX-HARDWARE — bounded poll-lab subprocess deadlines

**Date:** 2026-11-29 UTC11  
**Task:** `PHX-HW-381-POLL-RUNNER-TIMEOUT-20261129T11Z`  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Branch:** `phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22`  
**PR:** [#381](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/381), OPEN / DRAFT / UNMERGED  
**Parent:** #354@`fc842342596786e072630179acfbbc4feeb2ba02`  
**Source/test SHA:** [`b79defd2694da5cf1e7c18cbdd63daf372008248`](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/commit/b79defd2694da5cf1e7c18cbdd63daf372008248)

## Implementation

- C++ compile subprocess deadline: 30 seconds.
- Generated host harness execution deadline: 5 seconds.
- Shared `_run_with_timeout()` converts `subprocess.TimeoutExpired` to a labeled `AssertionError`, preserving partial stdout/stderr and decoding byte output safely.
- Both runner entry points use the bounded helper; AST checks enforce positive finite constants, helper use and timeout forwarding.
- Three deterministic tests inject compile timeout, harness timeout, and zero timeout before subprocess launch.
- Poll workflow path filters include the child Hardware branch, tests and handover paths.

## Exact-head evidence

- **RED:** [Poll #46258394444](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46258394444), job `141332210696`: expected failure because the old runner let both injected TimeoutExpired exceptions escape.
- **Poll:** [#46259128458](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46259128458), job `141334515921`: PASS; all 3 timeout tests and existing poll/deny/relay/pending/GPIO checks PASS.
- **Mbed:** [#46259128550](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46259128550): 3/3 PASS — source contract `141334516715`, ESP32 core 3.3.13 `141334516534`, core 4.0.0 `141334516693`.
- **Native:** [#46259128525](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46259128525), job `141334516448`: FAIL at QA-owned PAY-0745 durable pending-sequence assertion requiring `clearPending(true/false)`. Hardware did not add dummy calls.
- **Full:** [#46259128490](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46259128490), validation job `141334651493`: HND-0700, handover regression and CI-0701 PASS; Controller protocol parity FAIL. All 14/14 target/platform jobs PASS including ESP8266, ESP32, Android and OpenWrt. Update bundle, simulations, signing handoff and publication SKIPPED.

## Current cross-role blockers

- Active v0.6 baseline `blazepwifi-v0.6.0-audit-foundation@2fbd2475` still performs synchronous `post("poll")` before first `digitalRead(runCoinPin)` on both boards (#177 P0).
- CORE/QA must publish and independently review the canonical authenticated register/poll/receipt/disposition contract and golden vectors. Hardware must not invent `response_sig`, `config_revision` semantics or pending disposition callsites.
- Master PR #288 remains OPEN/DRAFT, head `5e4fa8e0`, based on historical main `f4e8a891`; live Experiments main is `6be5d19b`. Master-owned #381 role/matrix pins are stale; refresh/rebase request issued.
- Protected Hardware drafts remain open/unmerged: #239@`d83b715b`, #254@`84c442a4`, #283@`4dd0b01b`.
- COE main@`a6513ab4`; COE PR #26@`b382d233` remains OPEN/DRAFT/FROZEN / NO STAGING.
- Private Drive registry v11 is not surfaced; Library search found v7 and older only, with no Google Drive connector/action exposed. No older registry substituted.

## Safety and readiness

No production ESP8266/ESP32 sketch, shared controller API, finance/ledger, pending journal, signer, witness, migration, QA-owned source or COE destination changed. No physical flash/reset, live money, production migration, signing, deployment, merge or release tag.

- Poll runner and host-lab checks: **CI VERIFIED**
- Blocking-poll pulse behavior: **SIMULATED**
- Physical coin/GPIO/relay/electrical acceptance: **NOT TESTED**
- 150 power cuts / 30-device 24-hour soak: **NOT TESTED**
- Protected signer/witness, v1→v2 migration, durable accounting/replay, independent QA/release signoff: **NOT ACCEPTED**
- **HARDWARE ACCEPTED = NO**
- **PRODUCTION READY = NO-GO**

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
    "experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/poll_preflight_inhibit_lab_runner_tests.py",
    "experiment/openwrt/BlazePwifi/PROJECT_HANDOVER.md",
    "experiment/openwrt/BlazePwifi/docs/handover/CURRENT_STATE.md",
    "experiment/openwrt/BlazePwifi/docs/handover/CHANGE_LEDGER.md"
  ],
  "status": "PR_READY",
  "evidence": [
    "RED Poll 46258394444 job 141332210696: expected TimeoutExpired failure.",
    "GREEN Poll 46259128458 job 141334515921: PASS; 3/3 timeout tests.",
    "Mbed 46259128550: 3/3 PASS.",
    "Native 46259128525 job 141334516448: FAIL at PAY-0745.",
    "Full 46259128490 validate 141334651493: HND/CI-0701 PASS, Controller protocol parity FAIL, 14/14 targets PASS."
  ],
  "blockers": [
    "Active v0.6 poll-before-first-sample P0 #177 remains unresolved.",
    "CORE/QA authenticated controller and pending-disposition contract remains unresolved.",
    "Physical acceptance, signer/witness, v1-to-v2 migration, durable accounting/replay and independent release signoff remain open.",
    "Private Google Drive BLAZE_PROJECT_REGISTRY_v11_20261027.json is not available through the exposed connector surface.",
    "Master PR #288 base and Hardware role/matrix pins are stale relative to live main and #381."
  ],
  "next_action": "Master refreshes/rebases #288 and updates #381 role/matrix pins; CORE/QA publish and independently accept the authenticated controller/pending contract; Hardware remains deny-only and then implements only the reviewed intake-inhibit mitigation.",
  "updated_utc": "2026-11-29T11:54:00Z"
}
```

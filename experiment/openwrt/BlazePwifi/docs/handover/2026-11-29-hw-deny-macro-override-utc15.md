# PHX-HARDWARE UTC15 — preprocessor deny-macro override regression

**Role:** PHX-HARDWARE  
**Task:** `PHX-HW-177-DENY-MACRO-OVERRIDE-20261129T15Z`  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Issue:** [#177](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/177)  
**Draft PR:** [#382](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/382)  
**Branch:** `phoenix/hw-active-v06-poll-intake-inhibit-20261129-utc12`  
**Base:** `blazepwifi-v0.6.0-audit-foundation@2fbd2475e9f54878c316fa7cea2f228386b0e859`  
**Source/test SHA:** `f37013165b7b589aed0028705379d116810fc420`

## Proven test gap

The active deny-only candidate's source lab recognized visible `denyRemoteControl();` tokens but did not account for C/C++ preprocessing. A function-like macro placed after the function definition and before `loop()` can rewrite every later deny callsite to `((void)0)`, leaving the relay/admission state unchanged while lexical source-order checks still see the call.

## Implementation

- Added a source-level preprocessor guard rejecting direct and continued `#define denyRemoteControl` and `#undef denyRemoteControl` directives.
- Added per-board source failure injection for function-like define, backslash-continued define, and undef.
- Added a compiled C++ mutation that defines the no-op macro after the actual deny function and before the callsite; the safe-state harness rejects the neutralized call.
- Added this handover path to the Poll workflow path filter so documentation sync triggers exact-head validation.

Only the Hardware-owned host lab and its workflow changed. No production sketch or shared controller/finance contract changed.

## Exact-source evidence

- Poll [#46280370075](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46280370075): exact-source job `141400935118` PASS; ESP32 core 3.3.13 `141400935378` PASS; core 4.0.0 `141400935626` PASS.
- Native Synthetic Journal [#46280370077](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46280370077), job `141400935151`: PASS.
- Pre-sync Full [#46280370073](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46280370073) failed HND-0700 before the handover repair. Exact docs-head Full [#46281084416](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46281084416) completed: HND-0700 and CI-0701 PASS; validate job `141403302432` FAIL at QA-owned `tests/controllers.sh` / controller protocol parity; all 14/14 target/platform jobs PASS. Update bundle, simulations, signing and publication remain skipped.

## Boundaries and status

- PR #382 remains OPEN / DRAFT / UNMERGED, direct child of active v0.6.
- Coin and relay admission remain denied; no positive admission or pending-journal mutation.
- Host mutation coverage is SIMULATED / CI VERIFIED only.
- Physical coin pulse, GPIO voltage/polarity, relay/electrical recovery, 150 power cuts and 30-device/24-hour soak: NOT TESTED.
- Protected anti-rollback signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff: NOT ACCEPTED.
- No secrets, live money, flashing, resets, production migration, signing, deployment, merge or release tagging.

## Next exact action

Run exact-docs-head Poll/Mbed/Native/Full after this handover commit, then request CORE/QA review of the authenticated controller contract. Keep coin/relay admission denied.


## PHX-HARDWARE UTC13 PENDING DISPATCH DENY — predecessor checkpoint

This UTC15 update preserves the exact prior pending-dispatch safety checkpoint as historical context; it does not claim that the earlier source SHA is current.

source/test SHA: `0f0b39e14e8d4c7e3dea91aa7e4d0d85a9df9b9d`  
PR: [#382](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/382)  
Historical handover: [2026-11-29-hw-pending-dispatch-deny-utc13.md](2026-11-29-hw-pending-dispatch-deny-utc13.md)

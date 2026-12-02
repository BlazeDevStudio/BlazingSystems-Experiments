# CURRENT STATUS — PHX-HARDWARE UTC20 TERMINAL RECONCILIATION

**Role:** PHX-HARDWARE  
**PR:** [#400](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/400), OPEN / DRAFT / UNMERGED  
**Branch:** phoenix/hw-deny-only-controller-restack-20261202-utc05  
**Verified source/test SHA:** cff36e7607e07ae03223f672f15f6133c3c41e08  
**Docs-only reconciliation commit:** 19c8dea6e30a95dfebd11f8db4a363d10c28b540  
**Parent:** #398@482b48deaeaabcda6b798ea63a2e0ee2e9d2faff  
**Master task ID:** null.

## Exact-head evidence

- Poll [#46957586362](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46957586362): PASS 3/3; exact-source job 143736144463; PSA jobs 143736144097 / 143736144668.
- Duplicate push Poll [#46957572771](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46957572771): PASS 3/3.
- Native [#46957586421](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46957586421), job 143736145626: PASS / SIMULATED / LAB ONLY.
- Full [#46957586367](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46957586367): terminal FAILURE at Controller protocol parity, job 143736323246 step 14; handover freshness/HND-0700/CI-0701 PASS; target/platform 14/14 PASS; downstream bundle/simulation/signing/candidate/release jobs skipped.

## Parallel #283 audit

Live #283 head `4dd0b01bf04cf80aec6d4dd6fc93b2fdc633da30`: both sketches return false on quarantine append failure before `clearPending()`; `quarantinePending()` is definition-only with no active callsite. The original unconditional-clear audit lead is absent at this head. Register/poll `response_sig` references are comments/static tokens, not an approved authentication contract. Keep the helper dormant and coin/relay DENIED.

## Boundary / next action

The C++ host fake-filesystem append harness is CI VERIFIED at source/test SHA cff36e7, but remains SIMULATED filesystem behavior, not LittleFS or physical durability. Native is SIMULATED/LAB ONLY. Full is FAILED at CORE/QA-owned controller parity. No dummy `config_revision`, invented signature, member-signature substitution or weakened parity assertion. CORE publishes the authenticated register/poll contract and golden vectors; QA independently verifies parity; Hardware changes only the approved consumer.

Physical GPIO/electrical recovery, LittleFS power-loss, 150 power cuts and 30-device/24-hour soak NOT TESTED. Protected signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff NOT ACCEPTED.

**HARDWARE ACCEPTED: NO. PRODUCTION READY: NO-GO. Coin admission: DENIED. Relay: DENIED.**

This is a docs/evidence reconciliation only; no firmware runtime or financial authority changed.

---


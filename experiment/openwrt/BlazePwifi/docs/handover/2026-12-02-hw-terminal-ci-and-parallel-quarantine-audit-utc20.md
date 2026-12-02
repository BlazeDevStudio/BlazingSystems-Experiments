# PHX-HARDWARE UTC20 — terminal CI and parallel quarantine audit

- Role: PHX-HARDWARE
- PR: [#400](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/400), OPEN / DRAFT / UNMERGED
- Branch: `phoenix/hw-deny-only-controller-restack-20261202-utc05`
- Source/test SHA: `cff36e7607e07ae03223f672f15f6133c3c41e08`
- Documentation reconciliation commits: `19c8dea6e30a95dfebd11f8db4a363d10c28b540`, `65b8b64b0b1f973fe06a2dcc4078a38c76d38139`
- Parent: #398@`482b48deaeaabcda6b798ea63a2e0ee2e9d2faff`

## Exact-head evidence

- Poll [#46957586362](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46957586362): 3/3 PASS; exact-source `143736144463`; PSA jobs `143736144097`, `143736144668`.
- Duplicate push Poll [#46957572771](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46957572771): 3/3 PASS.
- Native [#46957586421](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46957586421), job `143736145626`: PASS / SIMULATED / LAB ONLY.
- Full [#46957586367](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46957586367): terminal FAILURE at Controller protocol parity, job `143736323246`, step 14; target matrix 14/14 PASS; downstream jobs skipped.

## #283 audit

At live #283 head `4dd0b01bf04cf80aec6d4dd6fc93b2fdc633da30`, both sketch helpers return false on append failure before `clearPending()`. `quarantinePending()` is definition-only; no active callsite. The original unconditional-clear audit lead is absent at this head. Register/poll `response_sig` references are comments/static tokens, not an approved authentication contract.

## Safety / next action

No runtime source/API/authority changed. Coin admission and relay remain DENIED. Host filesystem tests are CI VERIFIED but SIMULATED, not LittleFS/flash durability. Physical GPIO/electrical recovery, power cuts, 30-device soak remain NOT TESTED. Signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff remain NOT ACCEPTED.

CORE publishes the authenticated register/poll contract and golden vectors; QA independently verifies parity; Hardware changes only the approved consumer. HARDWARE ACCEPTED: NO. PRODUCTION READY: NO-GO.

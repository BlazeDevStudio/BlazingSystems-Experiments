# PHX-HARDWARE UTC23 — exact-head terminal Full reconciliation

**Observed:** 2026-11-30T23:36:01Z  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Role:** PHX-HARDWARE  
**Master task:** `PHX-MASTER-20261130T17Z-HW389-POLL-GAP-INDEX-LINK-COE26-001`

## Pins

- PR [#389](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/389): OPEN / DRAFT / UNMERGED.
- Branch: `phoenix/hw-poll-window-deferral-20261201-utc16`
- Tested docs HEAD: `79bca6b05e479a13aa8a24262b20fea8bcec3bae`
- Base #388: `490c71e67c75a9c33b430759459d87689c7c244e`
- Source/test: `66c16bc59841c62bc640fcf7ea04fe3714a2629c`
- Runtime poll-window guard: `95ca6c7d737f5b313b0698fa3117cfb675ccb6c0`

## Exact-head CI

| Workflow | Result | Evidence |
|---|---|---|
| Poll #46530693076 | PASS 3/3 | exact-source `142243493156`; PSA 3.3.13 `142243493639`; PSA 4.0.0 `142243493667` |
| Native #46530693183 | PASS | synthetic-native job `142243494942` |
| Full #46530693113 | TERMINAL FAILURE | CI-0701 `142243494431` PASS; validation `142243606435` FAIL at step 14, Controller protocol parity |

The Full workflow completed with Android and 14/14 target/platform jobs passing: ESP8266 `142243606436`, x86_64 `142243606538`, ESP32 `142243606563`, Android `142243606565`, Orange Pi PC `142243606578`, One+ `142243606628`, Zero3 `142243606649`, Ruijie `142243606652`, One `142243606660`, Zero2 `142243606677`, Zero2w `142243606692`, PC+ `142243606745`, Zero `142243606786`, PC2 `142243606957`. Update bundle, V04 simulations/emulator, signing, candidate, release and publication were skipped after mandatory validation failed.

## Proven parity blocker

Candidate ESP8266/ESP32 blobs `b21e903e701f31f73b65caa132117273694cd992` and `4b80f2b9695f7170d3eebb8707fa2109f30d2f31` each contain zero `config_revision` occurrences. Current main blobs `bfb94920eb0a189ca01d52e5443954fa133f5423` and `117c6e937e8f12f3890ace2ae23b3a23ff1c3df0` contain one each. QA fixture `53a7af25fdee9a650e10e870c4204e0fb43239c6` requires the field at `tests/controllers.sh:21`.

This proves the candidate/fixture parity mismatch, not the authenticated producer semantics. CORE owns producer semantics and golden vectors; QA owns independent assertions. No dummy field was added and no assertion was weakened.

## Protected PR stack revalidation

- #239: `d83b715b116185107737fef721c2eece8feebf39`, OPEN / DRAFT / Phase-A deny; Native and build workflows PASS.
- #254: `4bc1011aa6e130eedb643dd55f4dd8cf54b1bd94`, OPEN / DRAFT; Full #46527107807 PASS. Master stack selection pending.
- #283: `4dd0b01bf04cf80aec6d4dd6fc93b2fdc633da30`, OPEN / DRAFT; quarantine readback #45057637178 PASS; Full #45057637196 FAIL. Do not infer the helper is active merely from the focused test.

No retarget, rebase, cherry-pick or merge occurred.

## Coordination and registry

Master PR #288 remains OPEN / DRAFT / UNMERGED at `4abccc17a1d525448e7d5ed9fccd7c22b5703c61`. Master UTC23 explicitly requested terminal refresh of #389, #177 and the #172 Hardware pointer.

COE #26 remains OPEN / DRAFT / FROZEN / NO STAGING at `b382d233ff06c8791b1028bed3c617cc7b670d12`; main is `a6513ab4412b4c014eee2863e45cbe32d06cb243`. Cleanup #266 remains OPEN / 0-of-7.

The private `BLAZE_PROJECT_REGISTRY_v11_20261027.json` was not recovered. Library title/content search and the latest 100-file listing did not surface it; no Google Drive connector is exposed. No older registry snapshot was substituted.

## Safety / release classification

- Poll/Native and 14/14 target builds: **CI VERIFIED**
- Full integration: **FAIL**
- First-pulse schedule model: **SIMULATED**
- Physical coin GPIO/pulse, relay/electrical recovery: **NOT TESTED**
- 150 power cuts; 30-device/24-hour soak: **NOT TESTED**
- Protected signer/witness, v1-to-v2 migration, durable accounting/replay, independent QA/release signoff: **NOT ACCEPTED**
- **HARDWARE ACCEPTED: NO**
- **PRODUCTION READY: NO**
- Coin/relay admission: **DENIED**

## Work performed in this activation

This was the Master-assigned exact-head reconciliation task. The canonical handover, current-state record and append-only ledger are updated; this narrow report records the exact terminal workflow evidence. No firmware/runtime/API/NVS/finance/signer/witness/migration/COE destination or production state changed. No merge, force-push, flash, reset, payment, release tag, deployment or cutover occurred.

## Next exact action

CORE publishes authenticated `config_revision` semantics and golden vectors; QA independently reconciles parity; MASTER coordinates and records the approved first-pulse architecture and canonical #239/#254 stack. Hardware implements only after those reviews, then runs failure-injection and exact-head Full CI.

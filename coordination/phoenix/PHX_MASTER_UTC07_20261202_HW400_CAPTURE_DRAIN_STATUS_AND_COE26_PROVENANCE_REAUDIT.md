# PHX-MASTER — HARDWARE #400 capture-drain contract, exact-head CI and COE #26 provenance re-audit

**Audit time:** 2026-12-02T07:55:21.075Z
**Role:** PHX-MASTER — coordination, architecture/interface contracts, cross-repository provenance and integration matrices only.
**Repository:** BlazeDevStudio/BlazingSystems-Experiments
**Branch:** phoenix/master-coordination
**Strict NO CODEX.**

## Live refs

| Ref | Exact SHA |
|---|---|
| Experiments main | 6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5 |
| Experiments legacy development | aad3aade72c1156eecba1fed30907c6d0283b2c5 |
| Experiments active v0.6 | 2fbd2475e9f54878c316fa7cea2f228386b0e859 |
| Master starting head | 8129ba2a9e382fdc40dcc43f1f2d7c613f537a91 |
| COE main | a6513ab4412b4c014eee2863e45cbe32d06cb243 |
| COE PR #26 | b382d233ff06c8791b1028bed3c617cc7b670d12 |

Master PR #288 was OPEN / DRAFT / UNMERGED at starting head 8129ba2a. Base main@f4e8a891 is one unrelated commit behind live main (promp CallerID, 943 added lines). No rebase or retarget.

## HARDWARE #400 — current source contract and CI

- Current PR head c87ceb656cbf4ab0f8bd08762368075bcce7d836; base #398@cbe8e2f91178982865333366b93dbff1088003fb. Source/test head 32ab0441e565d95dfb624cd756664f0e607a5fbd; latest handover/docs commit c87ceb65. PR #399 is CLOSED without merge and superseded.
- Runtime fix dc2302d01045988016925b7b9fea3bd8ea128b4d preserves queued timestamps when drain capacity is too small or a non-empty queue is supplied a null event buffer. Both board headers also return before locking when count or overflow status pointers are null. The null-status extension is a test-contract gap closure, not a confirmed runtime defect.
- Source blobs: ESP8266 header beef7c3efc798f89444fb5708b863aa7f7b186c2; ESP32 header 31b07e336f1b3ba1f3caa96c97490d7610ea0128; source contract 3a511dc8bc91913eb50969194f8edd50b09991ed; mutation harness 1a533b2ed6f46e3dd3f11f94039bdff09f5058d1; host test 6ea4b9b12139bcfb67fa07efea643fbe4d8a59bb.
- Poll [#46835255365](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46835255365) PASS 3/3; exact-source job 143301987871. Its log records 38 capture mutations rejected per board (76 total), host tests ESP8266 15 / ESP32 13, and bounded capture model MODEL_ONLY.
- Native synthetic [#46835255431](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46835255431) PASS / LAB ONLY.
- Full [#46835255001](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46835255001) terminal FAIL at Controller protocol parity, validation job 143302230726 step 14; all 14/14 target jobs passed. This is not hardware acceptance.
- Candidate ESP8266 and ESP32 sketches each contain zero config_revision occurrences; unchanged controller test blob 53a7af25fdee9a650e10e870c4204e0fb43239c6 requires config_revision. Controller parity remains unresolved.
- Handover says 72/72 capture mutations, while exact-source Poll logs show 76 (38 per board). PR #400 description still names f7dc0ea2 instead of c87ceb65; issue #177 latest checkpoint remains UTC06. HARDWARE owns correcting its handover, PR body and issue checkpoint.
- Coin and relay remain DENIED. Queue preservation is volatile memory only, not durable financial state, persistent quarantine, replay protection or power-loss recovery. Physical GPIO, LittleFS power-loss, 150 power cuts and 30-device/24-hour soak NOT TESTED.

## Other role PRs

## PHX-MASTER UTC07 — exact-head role reconciliation (2026-12-02T07:55:21.075Z)

| Role | PR | Exact head | Current exact-head CI / state |
|---|---:|---|---|
| CORE | [#252](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/252) | c82705f2de865c89ab733b10efa84f26f56a5cc4 | Build #42698139210 PASS; CORE reserved, no CORE source work by MASTER. |
| RENTAL | [#289](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/289) | 68928774d0d7cf65adb26bc6b54199a3159d066c | Build #43653329229 PASS; native-auth #43653329235 PASS. |
| RENTAL | [#328](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/328) | 10fc200b6dbf470a95e679d3acc58aff4ab2a67f | Full build #45622918468 FAIL; API21/23 #45622918364 PASS; native-auth #45622918551 PASS; APK identity #45622918340 PASS. |
| PISONET | [#255](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/255) | d01fd1642c105b3b0f6cd3343d1c9b67291f6e09 | Windows Release #42462978704 PASS; physical COM NOT TESTED. |
| HARDWARE | [#400](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/400) | c87ceb656cbf4ab0f8bd08762368075bcce7d836 | Poll #46835255365 PASS 3/3; Native #46835255431 PASS / LAB ONLY; Full #46835255001 FAIL at Controller protocol parity step 14 after 14/14 target jobs PASS. |
| QA | [#290](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/290) | 5c29d15994cee1279058f1eca12f2a3180704292 | Synthetic #43633486963 PASS; native COM NOT INVOKED. |
| QA | [#292](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/292) | 75a3f66d9563e38a0a48b9cf487b0b057a91ea96 | No exact-head run returned. |
| RELEASE | [#291](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/291) | bf339a76964a1abe2412fac45392fe06a8e66418 | No exact-head run returned; mergeable=false. |

**HARDWARE owner correction:** PR #400 current head is c87ceb656cbf4ab0f8bd08762368075bcce7d836, but its description still names f7dc0ea2ee5b8c04c79a0d4169df2052a5593863. Issue #177 is still at UTC06. Exact-source Poll logs show 76 capture mutations rejected (38 per board), while the current handover says 72/72. HARDWARE owns reconciling its records; MASTER did not edit them.

Automation inventory surfaced enabled PHX-HARDWARE task Blaze Hourly Production Development; exact title Blaze Production Continuation was not present. CORE remains reserved by user instruction; no CORE work was started.


## COE #26 — migration provenance

- PR #26 remains OPEN / DRAFT at b382d233 on integration/ecosystem-nonproprietary-candidate-20261111; COE main is a6513ab4.
- Route manifest e4db324315a1b3543fec17a148fbf960170fcb29 remains DRAFT_REVIEW_ONLY. Its source pin f4e8a891 is stale vs main 6be5d19b; destination pin matches PR #26. PHX-MASTER target is null.
- PR #26 has 205 changed paths: 102 eligible routes covered, 103 uncovered. Nineteen paths also match a broad manual route; 12 overlap specific eligible routes and 7 are manual-only.
- SOURCE_INTAKE blob 1b9018ff lists 61 runtime rows: 46 byte-identical / 15 derived; aggregate summary says 47 / 14. Four original test identities include two byte-identical and two derived. Fifteen additional derived tests remain 11 NOT_RUN / 4 PENDING_CI_RUN.
- Current source main has 38 test files vs 19 in destination. Project LICENSE blob matches exactly (1ee55b94183417be977ca287cd7391f9a6f7e721); representative portal JSON matches exactly (96d549c10713afbe408ed1a36df915c0f2519448). These are spot checks, not full import or legal acceptance.
- Five destination workflows remain CANCELLED. No staging, copy, move, overwrite, rebase, cherry-pick, route repin or destination write.

## Governance and access

- Cleanup #266 OPEN / 0-of-7. Financial #31/#32, physical acceptance #34 and witness #43 OPEN.
- Branch metadata protected=false for Experiments main, legacy development, active v0.6 and COE main; both rulesets arrays empty. Classic protection details returned 403; Master branch effective protection NOT VERIFIED.
- Private Drive BLAZE_PROJECT_REGISTRY_v11_20261027.json and newer corrections NOT RECOVERED; no Google Drive read connector. Library title search did not find v11. Older snapshots not substituted; no private content disclosed. Public Cloud Artifact Policy and Storage Handover read from BlazeDevStudio/BlazingSystems.
- No AGENTS.md found in COE candidate tree. Experiments AGENTS.md read at active Master ref.
- Separate PR #387 remains OPEN/DRAFT on phoenix/master-intake-json-integrity-20261129, based on old Master base abb998b13e210b0829bcb1e12c329abc90cc84c5; description calls it a Codex review submission. It was not used, cherry-picked, rebased or modified.
- Automation inventory surfaced enabled PHX-HARDWARE task Blaze Hourly Production Development; exact title Blaze Production Continuation not present. CORE remains reserved and untouched.

## Master verification

- 17/17 local read-only source/metadata assertions PASS. These are connector-side assertions, not the repository test suite. Master test suite NOT RUN; no Master Actions run returned.
- Hardware CI above belongs to the Hardware-owned branch; MASTER did not modify subsystem sources or run its workflows.

## Next actions

1. HARDWARE updates PR #400 from f7dc to c87ceb65, corrects 72/72 to 76/76 from exact logs, refreshes issue #177 and keeps the Full parity failure.
2. CORE + QA resolve authenticated register/poll semantics and config_revision parity without weakening deny-only assertions.
3. COE owner reconciles stale pins, 46/15 vs 47/14, 103 uncovered paths, test-tree gap and licensing/test identities before staging.
4. Registry custodian provides authorized v11/newer corrections; repository administrator verifies branch protection.
5. MASTER continues coordination-only provenance, contracts and cleanup audits.

**PRODUCTION NO-GO:** protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain unverified. No merge, release, flash, secrets, payment, physical test or financial migration.
# PHX-MASTER UTC01 — live exact-head, HARDWARE handover and COE #26 reconciliation

**Updated:** 2026-11-29T01:32:52Z  
**Role:** PHX-MASTER  
**Task:** PHX-MASTER-20261129T01Z-LIVE-HEAD-COE26-REVALIDATION  
**Scope:** coordination/phoenix only. No subsystem source, owner branch, COE destination, private registry, device, payment or release state changed.

## 1. Exact live refs and Master boundary

| Ref | Exact SHA / state |
|---|---|
| Experiments main | 6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5 |
| Experiments development | aad3aade72c1156eecba1fed30907c6d0283b2c5 |
| Active v0.6 audit foundation | 2fbd2475e9f54878c316fa7cea2f228386b0e859 |
| Master branch before this commit | b9da92483c2e755a4675536306f5f58ac2261423 |
| COE main | a6513ab4412b4c014eee2863e45cbe32d06cb243 |
| COE integration PR #26 | b382d233ff06c8791b1028bed3c617cc7b670d12 |

PR #288 is OPEN / DRAFT / UNMERGED, base main, and mergeable. Before this update it contained 284 changed paths, all under coordination/phoenix. GitHub compare reports the Master branch 741 commits ahead and 1 behind main (merge base f4e8a891); no rebase, merge or force-push was performed. The existing ownership manifest remains blob e4db324315a1b3543fec17a148fbf960170fcb29: 11 routes, DRAFT_REVIEW_ONLY, PHX-MASTER target null.

Experiments main, development, active v0.6, Master and COE main branch metadata all report protected=false. Both repositories' ruleset lists are empty. No protection settings were changed.

## 2. HARDWARE #381 — latest exact-head CI

PR #381 is OPEN / DRAFT / UNMERGED on phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22 at docs head 3a8b47a79cdf55462ba8fcc1d4e42ff394cbb53f, based on #354@fc842342596786e072630179acfbbc4feeb2ba02. Source/test SHA remains 8ed7b58e90393416190960ba5966f9ce47d0c508.

Compare 913316bdc1aaeb76b670f0ad613340dd870e1026 → 3a8b47a79cdf55462ba8fcc1d4e42ff394cbb53f is one commit and exactly four append-only handover paths: PROJECT_HANDOVER.md, CURRENT_STATE.md, CHANGE_LEDGER.md and the dedicated #381 handover. No production sketch, host-test implementation, finance or shared API source changed.

Current exact-docs-head workflows:

- Poll Intake Deny [#46208166545](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46208166545): PASS; source-extracted lab, simulated only.
- Mbed TLS [#46208166586](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46208166586): 3/3 PASS; source contract and ESP32 core 3.3.13 / 4.0.0 builds.
- Full [#46208166578](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46208166578): terminal FAIL at QA-owned Controller protocol parity; all 14/14 target/platform jobs PASS. Update bundle, simulations, signing and publication skipped. Native Synthetic Journal was not run by path filter.

The PR description has now been refreshed to docs head 3a8b and includes all three current run IDs. However, the four canonical handover records at 3a8b still contain older evidence snapshots (including 462034 / 462037 / 461990 runs) and do not cite the terminal 462081 run set. HARDWARE owns the next append-only handover refresh; Master did not edit those files.

## 3. Separate HARDWARE candidates and P0 #177

- #354@fc842342596786e072630179acfbbc4feeb2ba02 remains the active-v0.6 deny-only child: Poll #45864684458 PASS; Mbed #45864684325 3/3 PASS; Native #45864684295 FAIL; Full #45864684497 FAIL.
- #380@6189b0471fa11e3aa96274754531dd2582056107 remains the separate combined DRAFT child of #377@95ace1236c2b3e4816515c372edd4853ceeed064: Poll #46194206217 PASS; Mbed #46194206233 PASS; Full #46194206228 FAIL at Controller parity. Native not run by path filter.
- #340@f70f6af78c64ef86ba0f631faeb02b6cb6eb2725 has six passing workflows but is based on legacy #283@4dd0b01 and uses PendingRecord rather than active-v0.6 BpPendingSequence. It is a reference only; do not cherry-pick into active v0.6.

Issue #177 remains OPEN. The active v0.6 source at 2fbd2475 still polls before the first coin sample: ESP8266 synchronous post("poll") precedes digitalRead(runCoinPin) (lines 354→357); ESP32 does the same (314→318). This is source-order inspection only, not pulse/electrical acceptance. Keep coin and relay admission DENIED. CORE owns the authenticated producer contract; HARDWARE owns the deny-only consumer; QA owns semantic fail-closed parity.

## 4. Other role PRs and exact-head CI

| Role / PR | Exact head | Current exact-head evidence |
|---|---|---|
| CORE #252 | c82705f2de865c89ab733b10efa84f26f56a5cc4 | Build [#42698139210](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42698139210) PASS; CORE owner-only. |
| RENTAL #289 | 68928774d0d7cf65adb26bc6b54199a3159d066c | Build [#43653329229](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329229) and native auth [#43653329235](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329235) PASS. |
| RENTAL #328 | 10fc200b6dbf470a95e679d3acc58aff4ab2a67f | Build [#45622918468](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918468) FAIL; API21/23 [#45622918364](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918364), native auth/recovery [#45622918551](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918551), APK identity [#45622918340](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918340) PASS. |
| PISONET #255 | d01fd1642c105b3b0f6cd3343d1c9b67291f6e09 | Windows synthetic release [#42462978704](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42462978704) PASS. |
| QA #290 | 5c29d15994cee1279058f1eca12f2a3180704292 | Windows synthetic [#43633486963](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43633486963) PASS. |
| QA #292 | 75a3f66d9563e38a0a48b9cf487b0b057a91ea96 | No exact-head workflow run or commit status. |
| RELEASE #291 | bf339a76964a1abe2412fac45392fe06a8e66418 | No exact-head workflow run or commit status; mergeable=false. |

COE role candidates: #35@bc57ba8e — case-collision PASS, ImageBuilder sandbox FAIL, Hardware/Shared FAIL; #45@9d76a134 — Overlay/Shell and case-collision PASS, not durable-finance acceptance; #49@aeb8ff11 — Stage 5.1 and case-collision PASS, Hardware/Shared FAIL. All remain drafts; no release acceptance inferred.

Automation inventory did not surface the exact title “Blaze Production Continuation”. It did show an enabled “Blaze Hourly Production Development” task whose saved prompt is PHX-HARDWARE. Master did not touch CORE or start a competing CORE worker; CORE #252 was read-only.

## 5. COE #26 — migration remains frozen

COE main remains a6513ab4412b4c014eee2863e45cbe32d06cb243. PR #26 remains OPEN / DRAFT at b382d233ff06c8791b1028bed3c617cc7b670d12 on branch integration/ecosystem-nonproprietary-candidate-20261111. Its schema-8 SOURCE_INTAKE pins Experiments source snapshot 6d4c9b487af4d768c4d7627654d119417fcc6e00, but records destination branch feature/pisowifi-cleanup-stabilization — a branch-pin mismatch.

Current manifest/map re-read:

- 61 runtime rows: actual 46 byte-identical / 15 derived, while the summary still claims 47 / 14.
- 4 original tests + 15 derived tests = 19 candidate test identities; MIGRATION_MAP has only 18 test rows and omits voucher_txn_journal.sh.
- Stale map hashes: run_focus.sh map fa1f4f2c6393504499d50659d8bf980caf7ff85b versus intake 2b7b861ec63cf811d18d0e63b11a65efd1bec0e9; member_txn_journal.sh map 01dc9c65ae9d74eaafb403d47aebcd20edd14390 versus intake d04df3c6f3ada60b9fda8c8c04230dd31e37019a.
- Four in-scope PisoWiFi legal artifacts were independently compared at the pinned source/destination refs and are exact: product LICENSE, QR vendor LICENSE, TailAdmin LICENSE and NOTICE. This is not a blanket five-module legal approval.
- The manifest release_authorized, hardware_tested and full_ci_tested flags are all false. All five candidate workflows are CANCELLED: #43096752563, #43096752800, #43096752557, #43096752609 and #43096752632.

The PR body still claims all five modules are unified and P0-1 is resolved/removed, with a 95% readiness statement. The current intake is explicitly PisoWiFi-only and does not authorize release. **FROZEN / NO STAGING / NO DESTINATION WRITE.** No source copy, move, overwrite, cherry-pick or destination write occurred.

## 6. Governance, private registry and execution limits

Experiments main/development/Master/active-v0.6 and COE main report protected=false; both repository ruleset lists are empty. Repository-admin action is required to establish and verify protected required checks. Master did not change settings.

Experiments AGENTS.md and the canonical BLAZE cloud artifact policy/recovery handover were read. The policy explicitly requires BLOCKED when Drive access is unavailable. No Google Drive connector/action is exposed in this execution environment. Library search surfaces older registry v3–v7 and older artifact/sync-ledger snapshots, but not the requested private BLAZE_PROJECT_REGISTRY_v11_20261027.json or newer corrections. Those older files were not substituted, and no private Drive IDs or contents were copied into GitHub.

COE root AGENTS.md was not found (root read returned 404; repository search found no AGENTS.md).

Local Git access was attempted with git ls-remote and failed because github.com DNS could not be resolved. Therefore verify_coordination.py, the Master Python suite and Master Actions were NOT RUN. This is distinct from the 20/20 bounded in-memory structural assertions below and the role-owned GitHub Actions results above.

## 7. Executed checks

- 20/20 bounded in-memory assertions PASS: route count and Master target, PR #288 path scope, #381 four-path docs-only delta and current PR/run pins, exact-head Poll/Mbed/Full conclusions, canonical handover freshness, #266 0/7, no duplicate UTC01 Master checkpoint, both-board poll-before-sample order, COE 61-row classification, summary mismatch, 19-vs-18 test map, missing voucher, destination branch mismatch, five cancelled candidate workflows, and four legal blob identities.
- Four legal artifacts: 4/4 source/destination Git blob SHA comparisons exact.
- Repository test suite: NOT RUN (no network-authenticated checkout).
- Physical hardware, coin pulse, relay, power-cut and 30-device soak: NOT TESTED.

## 8. Next owner actions

1. HARDWARE: append the terminal 462081 exact-head CI evidence to the four canonical #381 handover records; PR body is already current at 3a8b.
2. CORE + QA: publish/review the authenticated versioned controller producer contract and semantic fail-closed golden tests; HARDWARE consumes only after review.
3. COE integration owner: reconcile 46/15 classification, add the missing voucher row, repair two hashes and destination branch pin, and rerun all five candidate workflows before any staging review.
4. Registry custodian: provide authorized private Drive v11 and newer corrections through the approved connector/mirror; do not publish private records.
5. Repository administrator: configure and independently verify protected branch rulesets and required checks.
6. Master: obtain a network-authorized non-Codex checkout to execute the repository verifier and full Master test suite.

## 9. Safety disposition

**PRODUCTION NO-GO.** Independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain mandatory. No merge, release, signing, secret provisioning, flashing, physical test, real payment operation, financial migration or customer cutover occurred.

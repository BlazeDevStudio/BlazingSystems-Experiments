# PHX-MASTER UTC02 — exact-head HARDWARE #381, controller-contract and COE #26 provenance audit

**Updated:** 2026-11-29T02:35:19Z  
**Role:** PHX-MASTER  
**Task:** PHX-MASTER-20261129T02Z-HW381-25ACA8-COE26-REVALIDATION  
**Scope:** coordination/phoenix only. No subsystem source, owner branch, destination tree, private registry, device, payment or release state changed.

## 1. Exact live refs and Master boundary

| Ref | Exact SHA / state |
|---|---|
| Experiments default main | 6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5 |
| Experiments development branch blazepwifi-v0.5.3-development | aad3aade72c1156eecba1fed30907c6d0283b2c5 |
| Active v0.6 audit foundation | 2fbd2475e9f54878c316fa7cea2f228386b0e859 |
| Master branch before this update | f740c53f51f58686573ef7e13b3ffc06d5760ba7 |
| COE default main | a6513ab4412b4c014eee2863e45cbe32d06cb243 |
| COE integration PR #26 | b382d233ff06c8791b1028bed3c617cc7b670d12 |

PR #288 remains OPEN / DRAFT / UNMERGED, base main at f4e8a891aed8af86d5fd315d28750a0ac3a7372b, head f740c53f51f58686573ef7e13b3ffc06d5760ba7, mergeable=true. Compare main...Master reports 742 commits ahead and 1 behind, with merge base f4e8a891. No rebase, merge, force-push or base retarget was performed.

OWNERSHIP_ROUTES.json remains blob e4db324315a1b3543fec17a148fbf960170fcb29: 11 routes, DRAFT_REVIEW_ONLY, PHX-MASTER target null. No route or owner changed. Cleanup issue #266 remains OPEN with 0/7 checked. P0 issue #177 remains OPEN.

## 2. HARDWARE #381 — current docs head and exact-head CI

PR #381 remains OPEN / DRAFT / UNMERGED, branch phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22, cleanup-only child of #354 at fc842342596786e072630179acfbbc4feeb2ba02.

- Current PR/docs head: 25aca8f1c082eee68c5afca216b405d30f327353.
- Exact source/test head: 6adbbf4fca7a700e5838428bcbf53389fab6377c.
- The latest source/test change is the host-side poll-guard adjacency contract/harness/cases. The later docs-head run set is on 25aca8f; no production .ino changed in #381.

Exact docs-head workflows:

- Poll Intake Deny [#46213439816](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46213439816), job 141192037041: PASS. Source-extracted lab and mutation checks only; simulated, not physical.
- Mbed TLS [#46213439873](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46213439873): 3/3 PASS — source-contract job 141192037522; ESP32 core 3.3.13 job 141192037649; core 4.0.0 job 141192037717.
- Full [#46213439915](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46213439915): terminal FAIL. CI-0701 docs proof passed; Android job 141192090079 passed; all 14/14 target/platform jobs passed; QA-owned validate job 141192090098 failed when running tests/controllers.sh. Update, simulation, signing and publication stages were skipped. Native Synthetic Journal did not run for this path set.

The PR description contains a later UTC01 section with docs head 25aca8f and the 462134 run IDs, but its opening block and repeated historical LATEST blocks still pin 913316bd and earlier runs. The canonical Hardware records are behind that PR description: PROJECT_HANDOVER.md blob 4bdd62cceed99da1bf83d35a149984954333165d, CURRENT_STATE.md blob 2554ff803e29e77cf93c0b6cc1caaaf2981fe570, and the dedicated UTC01 handover blob 66010af7c694f4e2ef9d30db3d2d2d3f175713eb do not contain 25aca8f or the 462134 run set; they stop at source/test 6adbbf4 and runs 462131. These are HARDWARE-owned files. The active separate PHX-HARDWARE continuation was observed in progress; Master did not edit its branch or handovers.

## 3. Controller contract mismatch — route, do not mask

The Full failure is reproducible from the exact tree:

- Inherited QA test blob 53a7af25fdee9a650e10e870c4204e0fb43239c6 contains one literal config_revision assertion in tests/controllers.sh.
- Candidate #381 branch ESP8266 sketch blob b45eb2d0bebfc0088e1c9f506c5e94c59cf054d9 contains zero config_revision occurrences.
- Candidate #381 branch ESP32 sketch blob 3edbe38da543ef118b287f3e04c1601692cfa99f contains zero config_revision occurrences.
- Active v0.6 ESP8266/ESP32 blobs 12c4bb82b6fddafe813674a0b5f692c1d3634073 and 29f1125d52ff474a0d028ad41f7af201be1f0f9d each contain config_revision and use BpPendingSequence with legacy-read compatibility.

This is a producer/consumer/test contract mismatch across the #354 lineage, not evidence that Master may add a decoy field or rewrite QA tests. CORE must publish the authenticated, versioned controller/register/poll/receipt contract and golden vectors; QA must align semantic source-linked assertions to that approved contract; HARDWARE remains deny-only. Master owns only the cross-role contract and stack pin.

## 4. P0 #177 — source-order finding remains unresolved

The exact active v0.6 branch sketches still call synchronous post("poll") before the first coin sample:

- ESP8266 blob 12c4bb82: poll at line 354; digitalRead(runCoinPin) at line 357.
- ESP32 blob 29f1125d: poll at line 314; digitalRead(runCoinPin) at line 318.

The #381 adjacency lab does not change those production sketches and does not prove pulse capture during a 3.5-second blocking request. This is source-order inspection plus simulated CI only. No physical coin, relay, electrical polarity, power-cut or money-state test occurred.

PR #340 remains an unselected legacy reference: its base is cleanup/esp-firmware-hardening-and-quarantine-20261111, and its ESP sketches use PendingRecord rather than active v0.6 BpPendingSequence. Its six passing workflows do not authorize direct cherry-pick into active v0.6.

## 5. Current role PRs and exact-head CI

| Role / PR | Exact head | Current exact-head evidence |
|---|---|---|
| CORE #252 | c82705f2de865c89ab733b10efa84f26f56a5cc4 | Build [#42698139210](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42698139210) PASS; CORE owner-only |
| RENTAL #289 | 68928774d0d7cf65adb26bc6b54199a3159d066c | Build [#43653329229](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329229) and native auth [#43653329235](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329235) PASS |
| RENTAL #328 | 10fc200b6dbf470a95e679d3acc58aff4ab2a67f | Build [#45622918468](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918468) FAIL; API21/23 [#45622918364](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918364), native auth/recovery [#45622918551](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918551), APK identity [#45622918340](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918340) PASS |
| PISONET #255 | d01fd1642c105b3b0f6cd3343d1c9b67291f6e09 | Windows Release [#42462978704](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42462978704) PASS |
| QA #290 | 5c29d15994cee1279058f1eca12f2a3180704292 | Windows synthetic [#43633486963](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43633486963) PASS |
| QA #292 | 75a3f66d9563e38a0a48b9cf487b0b057a91ea96 | No exact-head workflow |
| RELEASE #291 | bf339a76964a1abe2412fac45392fe06a8e66418 | No exact-head workflow; mergeable=false |
| HARDWARE #354 | fc842342596786e072630179acfbbc4feeb2ba02 | Poll PASS; Mbed 3/3 PASS; Native and Full FAIL |
| HARDWARE #377 | 95ace1236c2b3e4816515c372edd4853ceeed064 | Poll/Mbed PASS; Native and Full FAIL |
| HARDWARE #380 | 6189b0471fa11e3aa96274754531dd2582056107 | Poll/Mbed PASS; Full FAIL; Native not run by path filter |
| HARDWARE #340 | f70f6af78c64ef86ba0f631faeb02b6cb6eb2725 | Six exact-head workflows PASS; legacy lineage, unselected |
| COE RELEASE #35 | bc57ba8ecc5245ce538c6770a45bb25e2b8b5ef3 | Case-collision PASS; sandbox and Hardware/Shared FAIL |
| COE CORE #45 | 9d76a134c1f6512aa40c20ec4d247306a71a8cce | Overlay/Shell and case-collision PASS |
| COE INTERCON #49 | aeb8ff11b2f5db9a5f86280ab62ab988245f3919 | Stage 5.1 and case-collision PASS; Hardware/Shared FAIL |

CORE source and branch were read-only. The active separate PHX-HARDWARE continuation was left untouched. No competing CORE work was started.

## 6. COE #26 — exact source/destination tree and migration gate

Current COE main remains a6513ab4412b4c014eee2863e45cbe32d06cb243. PR #26 remains OPEN / DRAFT at b382d233ff06c8791b1028bed3c617cc7b670d12. Its candidate workflows remain CANCELLED: #43096752563, #43096752800, #43096752557, #43096752609 and #43096752632.

A complete recursive tree comparison was performed at the exact pinned source and candidate commits. Both Git trees were non-truncated: source commit 6d4c9b487af4d768c4d7627654d119417fcc6e00 / tree 9b0ec594cb5d2bfe62d09d4a7fb9a254b9ffad3f (2,391 entries); destination commit b382d233ff06c8791b1028bed3c617cc7b670d12 / tree 8a7d4cf81d7227118b876c1138dd2da12345fefa (286 entries).

- Runtime: 61/61 source and destination blob/mode rows match SOURCE_INTAKE.json. Actual source/destination classification is 46 byte-identical and 15 derived. The manifest summary incorrectly says 47 identical / 14 derived.
- Tests: 4/4 original source and destination rows match manifest; two are byte-identical and two intentionally derived. All 15/15 derived-test destination blobs match the manifest, but MIGRATION_MAP.md maps only 14/15 and omits tests/voucher_txn_journal.sh.
- Two migration-map hashes are stale: tests/run_focus.sh map fa1f4f2c versus actual/manifest 2b7b861e; tests/member_txn_journal.sh map 01dc9c65 versus actual/manifest d04df3c6.
- Four in-scope legal artifacts are exact blob+mode matches: PisoWiFi MIT LICENSE, QR vendor LICENSE, TailAdmin LICENSE and TailAdmin NOTICE.
- SOURCE_INTAKE.json pins source 6d4c9b and destination branch feature/pisowifi-cleanup-stabilization, while the live #26 branch is integration/ecosystem-nonproprietary-candidate-20261111. The pinned source is older than current Experiments main 6be5d19 and active v0.6 2fbd2475.
- release_authorized=false, hardware_tested=false, full_ci_tested=false and source_admission_complete=false.

This is an exact-tree provenance audit, not test execution or production acceptance. The intake count, missing voucher mapping, two stale hashes and branch pin mismatch remain blockers. No staging, copy, move, overwrite, cherry-pick or destination write was performed.

## 7. Governance, registry and execution blockers

- Experiments main and development, and COE main, report protected=false; both repository ruleset lists are empty. Repository administrator action is required.
- Cleanup #266 remains 0/7. P0 #177 remains open.
- Private BLAZE_PROJECT_REGISTRY_v11_20261027.json and newer corrections were NOT RECOVERED. Library search surfaced historical v3-v7 registry copies and older checkpoints only; no Google Drive connector/action is exposed in this run. No historical substitute or private data was published.
- Experiments root AGENTS.md was read at blob d8777e3b58efc41caa5aa3c969c932aee9103d5f. README_FIRST, COMMUNICATION_PROTOCOL.md and the uploaded Master execution instructions were read.
- Master Python suite and verify_coordination.py were NOT RUN. Ordinary git ls-remote failed because the execution container could not resolve github.com. GitHub Actions listed above are actual remote CI executions; tree/manifest checks are source-tree inspection, not test execution.

## 8. Next exact actions

1. CORE publishes the authenticated versioned controller/register/poll/receipt/disposition contract and golden vectors.
2. QA and HARDWARE resolve the config_revision parity mismatch against that approved contract; do not add a decoy field or weaken fail-closed behavior.
3. HARDWARE refreshes the canonical #381 handovers with docs head 25aca8f and runs 46213439816/39873/39915, then consolidates the repeated PR-body snapshots.
4. COE owner corrects the 46/15 summary, adds the voucher test mapping, fixes both hashes and the destination branch pin before any new staging review.
5. Registry custodian supplies v11 and newer corrections through authorized private Drive access.
6. Repository administrator configures and verifies branch protection.
7. Master runs its actual verifier and tests when an authenticated non-Codex checkout/network is available.

**PRODUCTION NO-GO.** Independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain mandatory.

No merge, release, signing, secret provisioning, hardware flash, physical test, real payment operation, financial migration or customer cutover occurred.

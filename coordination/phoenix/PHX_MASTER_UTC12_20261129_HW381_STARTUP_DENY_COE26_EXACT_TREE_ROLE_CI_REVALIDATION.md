# PHX-MASTER UTC12 — startup-deny, exact-head CI and COE #26 provenance revalidation

**Observed GitHub UTC:** 2026-11-29T12:21Z  
**Role:** PHX-MASTER — coordination, architecture/interface contracts, migration provenance and integration matrix only  
**No Codex:** no Codex app, CLI, API, agent or workflow was used.

## Inputs re-read

- User Library 00_MASTER_PROJECT_PHOENIX(1).txt (68 lines), README_FIRST(9).md, and COMMUNICATION_PROTOCOL.md / BLAZE-COMMS/1.
- Experiments root AGENTS.md at live main and Master branch.
- Cloud artifact policy and storage handover from BlazeDevStudio/BlazingSystems.
- Live #172, #266, #177, PR #288, current Master docs and ownership manifest.
- Current role PRs and exact-head workflow runs; COE main, PR #26, SOURCE_INTAKE and MIGRATION_MAP.
- The canonical private Drive v11 registry and newer corrections were NOT accessible in this runtime; no older Library snapshot was substituted.

## Live repository references

| Reference | Exact HEAD / state |
|---|---|
| Experiments main | 6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5 |
| Named development | blazepwifi-v0.5.3-development@aad3aade72c1156eecba1fed30907c6d0283b2c5 |
| Literal branch development | Not found |
| Active v0.6 foundation | 2fbd2475e9f54878c316fa7cea2f228386b0e859 |
| Master parent HEAD | 8806d78a0a0b344a5ce3d11bd8db534c73a9633e |
| COE main | a6513ab4412b4c014eee2863e45cbe32d06cb243 |
| COE PR #26 | b382d233ff06c8791b1028bed3c617cc7b670d12 |

PR #288 is OPEN / DRAFT / UNMERGED. Its base pointer f4e8a891aed8af86d5fd315d28750a0ac3a7372b differs from live main 6be5d19b; no rebase, retarget or merge was attempted. Before this update the PR had 298 changed files; all 298 were verified under coordination/phoenix/. This commit changes only six Master coordination documents and adds this report. OWNERSHIP_ROUTES.json remains unchanged at blob e4db324315a1b3543fec17a148fbf960170fcb29: 11 routes, DRAFT_REVIEW_ONLY, PHX-MASTER target null.

## HARDWARE #381 — exact current state (read-only)

- PR/docs branch HEAD: 76baeb385e6c9cddae8b7944943bac0b97144c00.
- Source/test HEAD: 9d0f8a91e01d097fe707c3e7c00deb129584abeb.
- Parent: #354 at fc842342596786e072630179acfbbc4feeb2ba02.
- The new startup-deny host contract requires runtime pin configuration → unconditional denyRemoteControl() → portal startup → station/network connection. Three mutations per board (missing, conditional, moved-after-connect) were rejected. Source/test Poll #46261090779 passed; Mbed #46261094494 passed 3/3.
- Current docs-head Poll #46261556941 PASS; Mbed #46261556961 3/3 PASS.
- Native #46261557004 FAIL at QA-owned PAY-0745 because the deny-only candidate does not provide the required clearPending(true/false) disposition callsites. No dummy calls were added.
- Full #46261557122 FAIL at Controller protocol parity after HND-0700/CI-0701 passed; target/platform and Android builds completed, while downstream update/simulation/signing/publication remained skipped.
- The PR description still advertises older docs/source heads 348b6325 / b79defd2; HARDWARE must refresh its PR description and canonical handovers. Master did not edit Hardware-owned files.

Separate P0: active v0.6 still performs synchronous poll before the first coin sample: ESP8266 lines 354→357; ESP32 314→318. Issue #177 remains OPEN. Startup deny-order CI does not fix pulse loss, prove physical relay-off, or establish electrical acceptance. No production sketch was changed by the startup-deny test work.

## Exact-head role PR / CI matrix

| Role / PR | Exact head | Current exact-head evidence |
|---|---|---|
| CORE #252 | c82705f2de865c89ab733b10efa84f26f56a5cc4 | Build #42698139210 PASS; CORE source remains owner-only. |
| RENTAL #289 | 68928774d0d7cf65adb26bc6b54199a3159d066c | Build #43653329229 and native-auth #43653329235 PASS. |
| RENTAL #328 | 10fc200b6dbf470a95e679d3acc58aff4ab2a67f | Full build #45622918468 FAIL; ESP32 compile reports missing mbedtls/sha256.h; API21/23 #45622918364, native-auth #45622918551 and APK identity #45622918340 PASS. |
| PISONET #255 | d01fd1642c105b3b0f6cd3343d1c9b67291f6e09 | Windows Release #42462978704 PASS. |
| QA #290 | 5c29d15994cee1279058f1eca12f2a3180704292 | Windows synthetic #43633486963 PASS. |
| QA #292 | 75a3f66d9563e38a0a48b9cf487b0b057a91ea96 | No exact-head workflow; base pins old Master b1ca02e2, not current 8806d78a. |
| RELEASE #291 | bf339a76964a1abe2412fac45392fe06a8e66418 | No exact-head workflow returned. |
| COE RELEASE #35 | bc57ba8ecc5245ce538c6770a45bb25e2b8b5ef3 | Case collision PASS; ImageBuilder sandbox fails because Bubblewrap is unavailable; Hardware/Shared appliance-profile validation fails. |
| COE CORE #45 | 9d76a134c1f6512aa40c20ec4d247306a71a8cce | PisoWiFi overlay/shell and case-collision checks PASS. |
| COE INTERCON #49 | aeb8ff11b2f5db9a5f86280ab62ab988245f3919 | Stage 5.1 bridge and case-collision PASS; Hardware/Shared fails at ESP32 compile (mbedtls/sha256.h unavailable). |

CORE remained read-only. Automation inventory confirmed a separate enabled PHX-HARDWARE continuation; no parallel Hardware work was started. No CORE source changes were made.

## COE #26 — exact tree, test and license provenance

Pinned source tree 6d4c9b487af4d768c4d7627654d119417fcc6e00: 2,391 entries, non-truncated. Destination PR tree b382d233ff06c8791b1028bed3c617cc7b670d12: 286 entries, non-truncated.

- Runtime manifest: 61/61 source blobs and destination blobs/modes match their pinned records. Actual classification is 46 byte-identical / 15 derived; SOURCE_INTAKE summary still claims 47/14.
- Original tests: 4/4 source and destination blob identities match.
- Derived tests: 15/15 SOURCE_INTAKE blobs match the destination tree.
- MIGRATION_MAP has only 14 derived-test rows: 12 hashes match; run_focus.sh records fa1f4f2c instead of actual 2b7b861e; member_txn_journal.sh records 01dc9c65 instead of actual d04df3c6; voucher_txn_journal.sh is missing from the map.
- Root PisoWiFi LICENSE, QR LICENSE and TailAdmin LICENSE match exact source/destination blobs. Source TailAdmin NOTICE.md blob f0425bbbe34c1227311098173b1eae0c3e2a807b is absent from the destination tree; legal completeness is therefore not 4/4.
- SOURCE_INTAKE and MIGRATION_MAP pin destination branch feature/pisowifi-cleanup-stabilization, while live PR #26 branch is integration/ecosystem-nonproprietary-candidate-20261111.
- All five candidate PR #26 workflows are CANCELLED. release_authorized, hardware_tested, full_ci_tested and source_admission_complete remain false.

Decision: COE #26 remains FROZEN / NO STAGING. No file copy, move, overwrite, cherry-pick, merge, destination write or release proposal. COE owner must correct the classification summary, test map and hashes, add the missing voucher row and TailAdmin NOTICE with provenance, reconcile the destination branch pin, then obtain non-cancelled exact-head CI and independent owner/QA review.

## Governance, execution and blockers

- CONTROL PLANE #172 OPEN; cleanup #266 OPEN / 0-of-7; P0 #177 OPEN.
- Private BLAZE_PROJECT_REGISTRY_v11_20261027.json and newer corrections: NOT ACCESSIBLE. No Google Drive connector/action is exposed; only older Library snapshots surfaced, and none was substituted.
- Branch-protection endpoint returned 403; effective protected-branch state remains unverified.
- Master Python suite and verify_coordination.py: NOT RUN. Master exact-head CI: NOT RUN. This run executed remote Git-tree/blob identity comparisons and bounded structural assertions; it did not run a local checkout/test suite.
- Physical coin/relay/electrical tests, 150 power cuts and 30-device/24-hour soak: NOT TESTED.

## Next owner actions

1. HARDWARE refresh #381 body and canonical handovers for docs HEAD 76baeb38, source/test 9d0f8a91; keep deny-only while CORE/QA resolve authenticated disposition and controller parity.
2. CORE/QA publish and independently verify the authenticated/versioned register-poll-receipt-disposition contract and PAY-0745 semantics; do not add dummy calls or fields.
3. COE integration owner repair SOURCE_INTAKE/MIGRATION_MAP counts, hashes, voucher row, TailAdmin NOTICE and branch pin; rerun the five cancelled workflows at the exact candidate head.
4. Registry custodian provide authorized private v11 and newer corrections; repository administrator restore authenticated branch-protection visibility.
5. MASTER obtain a network-authorized non-Codex checkout and run the actual coordination verifier and Python suite.

PRODUCTION NO-GO. Independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain mandatory. No merge, release, signing, secret provisioning, hardware flash, physical test, payment operation, financial migration or customer cutover occurred.

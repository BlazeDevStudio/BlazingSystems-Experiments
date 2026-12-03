# PHX-MASTER UTC15 — exact-head, deny-macro regression and COE provenance revalidation

**Observed GitHub UTC:** 2026-11-29T15:50:59Z  
**Role:** PHX-MASTER — coordination/phoenix, architecture/interface contracts, migration provenance and integration matrices only.  
**Task:** PHX-MASTER-20261129T15Z-HW382-COE26-REVALIDATION  
**Policy:** STRICT NO CODEX. No Codex app, CLI, API, agent or workflow was used.  
**Starting Master HEAD:** 9103ad1a98f6e16e025083b57d0cb246d5ddc7fd.

## 1. Authority and inputs re-read

- Owner instructions: 00_MASTER_PROJECT_PHOENIX(1).txt.
- Latest surfaced README_FIRST: README_FIRST(20261114-191926).md.
- COMMUNICATION_PROTOCOL.md / BLAZE-COMMS/1.
- Experiments AGENTS.md at main: d8777e3b58efc41caa5aa3c969c932aee9103d5f.
- Live CONTROL PLANE #172, cleanup #266, P0 #177, Master PR #288, current Master docs and OWNERSHIP_ROUTES.json.
- Current role PRs and exact-head CI for CORE, RENTAL, PISONET, HARDWARE, QA, RELEASE and COE.
- COE main, integration PR #26, SOURCE_INTAKE.json, MIGRATION_MAP.md, selected exact source/destination blobs, four original test pairs, four scoped legal artifacts and Hardware firmware/test inputs.

The canonical private Drive BLAZE_PROJECT_REGISTRY_v11_20261027.json and newer corrections remain **NOT ACCESSIBLE**. No Google Drive connector/action surfaced and Library search did not return the canonical registry. No older snapshot was substituted. AGENTS.md requires the private registry, artifact manifest and sync ledger before new restricted artifacts; no such artifact or private record was created or published.

## 2. Exact live refs and Master PR state

| Reference | Exact SHA / state |
|---|---|
| Experiments default main | 6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5 |
| Named development branch | blazepwifi-v0.5.3-development @ aad3aade72c1156eecba1fed30907c6d0283b2c5 |
| Literal branch named development | Not found |
| Active v0.6 foundation | 2fbd2475e9f54878c316fa7cea2f228386b0e859 |
| Master starting HEAD | 9103ad1a98f6e16e025083b57d0cb246d5ddc7fd |
| COE default main | a6513ab4412b4c014eee2863e45cbe32d06cb243 |
| COE integration PR #26 | b382d233ff06c8791b1028bed3c617cc7b670d12 |

PR #288 is OPEN / DRAFT / UNMERGED. Its current head matches Master starting HEAD. Its historical base pointer is f4e8a891aed8af86d5fd315d28750a0ac3a7372b, not live main. A fresh compare reports Master 787 commits ahead and 1 behind; no rebase, retarget, force update or merge was attempted. All 301 PR #288 paths remain under coordination/phoenix/.

OWNERSHIP_ROUTES.json remains blob e4db324315a1b3543fec17a148fbf960170fcb29: 11 routes, DRAFT_REVIEW_ONLY, PHX-MASTER target null. No role route, owner, source target or migration permission changed. CORE/RENTAL/PISONET/HARDWARE/QA/RELEASE source branches remain owner-only.

## 3. HARDWARE #382 — new exact head and deny-macro regression

[PR #382](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/382) remains a separate direct child of active v0.6, not stacked on #381/#354.

| Reference | Exact SHA |
|---|---|
| Current PR/source-test HEAD | f37013165b7b589aed0028705379d116810fc420 |
| Previous firmware source commit | 3e19848071ce10874f18c25ace1106aac3e33e1c |
| Base | 2fbd2475e9f54878c316fa7cea2f228386b0e859 |

The new source/test commit adds a preprocessor-integrity guard to the Hardware-owned poll-intake lab. It masks non-code, folds continued preprocessor directives, rejects function-like #define, continued #define and #undef overrides of denyRemoteControl, and compiles a macro-neutralized harness to prove that a visible deny callsite cannot be silently replaced with a no-op.

Exact Poll [run #46280370075](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46280370075) **PASS**. Exact-source job 141400935118 logged all three macro mutations rejected on ESP8266 and ESP32, both GPIO polarity paths, pending-send deny guards and the PSA signed-request failure boundary. Native Synthetic Journal [run #46280370077](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46280370077) **PASS**.

Full [run #46280370073](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46280370073) is **NOT GREEN**. CI-0701 passed, but validate job 141400987434 failed the mandatory HND-0700 handover freshness gate: source/workflow changes are newer than PROJECT_HANDOVER.md. The exact log names poll_preflight_inhibit_lab.py and instructs the owner to update the live record after the code change. ESP8266 passed; ESP32 and several target/Android builds were still in progress at the last job read. Downstream update/publication stages were skipped. Do not describe this run as a terminal Full pass or as a current-head controller-parity result.

The PR body and canonical handovers still pin the prior docs/source-test pair ed041495 / 3ddc5e49. The actual current PR/source-test HEAD is f37013165. Hardware must refresh PROJECT_HANDOVER.md, CURRENT_STATE.md, CHANGE_LEDGER.md, the PR description and issue #177 before rerunning Full. Master did not edit Hardware-owned files.

At the prior tested head ed041495, Full #46278495058 failed controller parity in tests/controllers.sh. The candidate firmware at that source state contains zero config_revision occurrences on both boards, while the active v0.6 base contains one per board. It retains one clearPending(true) and one clearPending(false) per board, so it does not inherit #381's PAY-0745 failure. Because current Full stops earlier at HND-0700, controller parity has not been freshly re-executed at f37013165. No decoy field, dummy disposition call or weakened QA assertion was added.

## 4. HARDWARE #381 and active v0.6 P0 #177

[PR #381](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/381) remains a separate cleanup/host-lab child of #354 @ fc842342596786e072630179acfbbc4feeb2ba02.

- Docs head: 8ad96e67463efd8ece37899810e822dafb7d052f.
- Source/test head: 9d0f8a91e01d097fe707c3e7c00deb129584abeb.
- Poll #46261961361 PASS; Mbed #46261961368 3/3 PASS.
- Native #46261961398 FAIL at PAY-0745 because this candidate lacks clearPending(true/false).
- Full #46261961393 FAIL at controller protocol parity because config_revision is absent.

[P0 issue #177](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/177) remains OPEN on active v0.6 @ 2fbd2475. Current source order is unchanged: ESP8266 synchronous poll line 354 precedes first coin sample line 357; ESP32 poll line 314 precedes first sample line 318. This is source inspection, not physical pulse/relay acceptance. #382 remains deny-only and does not repair the active base.

## 5. Other role PRs and exact-head CI

| Role / PR | Exact head | Exact-head evidence |
|---|---|---|
| CORE #252 | c82705f2de865c89ab733b10efa84f26f56a5cc4 | Build #42698139210 PASS. CORE remained read-only. |
| RENTAL #289 | 68928774d0d7cf65adb26bc6b54199a3159d066c | Build #43653329229 and native-auth #43653329235 PASS. |
| RENTAL #328 | 10fc200b6dbf470a95e679d3acc58aff4ab2a67f | Full #45622918468 FAIL: HND-0700 freshness and ESP32 mbedtls/sha256.h missing; API21/23 #45622918364, native-auth #45622918551 and APK identity #45622918340 PASS. |
| PISONET #255 | d01fd1642c105b3b0f6cd3343d1c9b67291f6e09 | Windows Release #42462978704 PASS. |
| QA #290 | 5c29d15994cee1279058f1eca12f2a3180704292 | Windows synthetic #43633486963 PASS; this workflow does not execute NativeComInterfaceHandleLab. |
| QA #292 | 75a3f66d9563e38a0a48b9cf487b0b057a91ea96 | No exact-head workflow returned; base b1ca02e2 is stale against Master. |
| RELEASE #291 | bf339a76964a1abe2412fac45392fe06a8e66418 | No exact-head workflow returned; mergeable=false. |
| COE RELEASE #35 | bc57ba8ecc5245ce538c6770a45bb25e2b8b5ef3 | Case-collision #45897198239 PASS; sandbox #45897198204 and Hardware/Shared #45897198326 FAIL. |
| COE CORE #45 | 9d76a134c1f6512aa40c20ec4d247306a71a8cce | Overlay/Shell #44295049727 and case-collision #44295049903 PASS. |
| COE INTERCON #49 | aeb8ff11b2f5db9a5f86280ab62ab988245f3919 | Stage 5.1 #44646341873 and case-collision #44646341992 PASS; Hardware/Shared #44646341922 FAIL. |

Automation deconfliction: the visible separate enabled Phoenix continuation is PHX-HARDWARE and was left untouched. No enabled task with the exact title “Blaze Production Continuation” surfaced. No CORE source work was started.

## 6. COE #26 — migration provenance, tests and license scope

[COE PR #26](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/pull/26) remains OPEN / DRAFT / FROZEN. Source pin is Experiments@6d4c9b487af4d768c4d7627654d119417fcc6e00 under experiment/openwrt/BlazePwifi. Destination intake pin says feature/pisowifi-cleanup-stabilization, while the live PR branch is integration/ecosystem-nonproprietary-candidate-20261111.

Current intake blob: 1b9018ff944f7f673934d0fc2a97e0a0090d3f5f (schema 8). It declares 61 runtime rows and summary 47 byte-identical / 14 derived; the 61 row statuses themselves count 46 byte-identical / 15 derived. This activation re-read the exact intake/map and re-fetched all four original test pairs, four scoped legal artifacts and selected firmware blobs; it did not repeat a full 61-path tree walk. The prior exact-tree audit at the same unchanged source/destination pins reported 61/61 runtime mapping identities.

Original tests: 4/4 paths exist at both pinned trees. config.sh and integration.sh are intentionally derived; portal.sh and security.sh are byte-identical. The intake lists 15 derived tests, but MIGRATION_MAP.md contains only 14 derived rows. The voucher_txn_journal.sh row is missing. Two map hashes are stale: run_focus.sh records fa1f4f2c while the destination blob is 2b7b861e; member_txn_journal.sh records 01dc9c65 while the destination blob is d04df3c6. The actual voucher destination blob is 4277a56af800b930135745bb942d62b6d580cb99. Four derived tests are still marked PENDING_CI_RUN in intake.

Four scoped legal artifacts were re-fetched and byte-identical source/destination:
- PisoWiFi LICENSE: 1ee55b94183417be977ca287cd7391f9a6f7e721.
- QR vendor LICENSE: 150770c0fc2994865ccdbef6662735cc083e780d.
- TailAdmin LICENSE: cb92d4176b21b0594e5a6caf94d79340505e3d33.
- TailAdmin NOTICE.md: f0425bbbe34c1227311098173b1eae0c3e2a807b.

A separate Hardware provenance gap is visible outside the 61-row Pisowifi intake. At the pinned source and COE #26 head, ESP32 firmware blobs differ (29f1125d vs 3cc7ec54) and ESP8266 blobs differ (12c4bb82 vs c8be98f7). The source firmware lacks response_sig, |register| and |poll| markers required by the destination Hardware test script; destination firmware contains them. The source has config_revision and both clearPending(bool) calls; destination Hardware firmware has no clearPending(true/false) callsites. These are not byte-identical migrations and are not covered by Pisowifi/SOURCE_INTAKE.json. A separate owner-supplied Hardware source/provenance/test identity is required; this is an evidence gap, not a conclusion that the destination firmware is inherently unsafe.

Five PR #26 candidate workflows remain CANCELLED: #43096752563, #43096752800, #43096752557, #43096752609 and #43096752632. Intake flags release_authorized, hardware_tested, full_ci_tested and source_admission_complete are all false; native OpenWrt packages remain unadmitted. No staging, copy, move, overwrite, cherry-pick or destination write occurred.

## 7. Governance, verification and next actions

- CONTROL PLANE #172 remains OPEN.
- Cleanup #266 remains OPEN / 0 of 7.
- P0 #177 remains OPEN.
- Master PR #288 remains OPEN / DRAFT / UNMERGED.
- Private Drive registry v11/newer corrections remain NOT ACCESSIBLE.
- Effective branch protection was not independently reverified in this activation.
- Master local Python suite, verify_coordination.py and test_architecture_contracts.py were NOT RUN; no authorized local checkout was available in this execution. GitHub API inspections, exact-head CI/log reads and bounded in-memory structural assertions were executed.
- Physical coin/relay/electrical acceptance, 150 power cuts and 30-device/24-hour soak were NOT TESTED.

Next owner actions:
1. HARDWARE updates #382 handovers, PR body and #177 checkpoint to exact source/test HEAD f37013165, then reruns Full without bypassing HND-0700.
2. CORE publishes the approved authenticated/versioned register-poll-receipt-disposition contract and golden vectors; QA independently validates it. Keep #382 deny-only until then.
3. COE integration owner corrects the 46/15 summary, all 15 derived-test rows, voucher row and stale hashes, fixes the destination branch pin, and supplies a separate Hardware firmware provenance/test map before any new staging review.
4. Registry custodian supplies authorized private v11 and newer corrections; repository administrator verifies effective branch protection.
5. MASTER obtains a non-Codex local checkout and runs its verifier and Python suite.

**PRODUCTION NO-GO.** Independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain unverified. No merge, release, signing, secret provisioning, flashing, payment operation, financial migration or customer cutover occurred.


---

## UTC15 in-hour correction — HARDWARE #382 handover sync and current Full result (observed 2026-11-29T15:58:39Z)

HARDWARE advanced PR #382 after the first UTC15 snapshot. Current PR/docs head is b775705ac770960c19101c93acc134e80ccdf7e8; the source/test commit remains f37013165b7b589aed0028705379d116810fc420. The b775705a commit is a docs/ledger synchronization, not a new firmware-source change. The PR body now contains a later current-docs-head line for b775705a, but its leading block still lists docs ed041495 and source/test 3ddc5e49. Issue #177's leading live block also still lists 3ddc5e49 / ed041495. CURRENT_STATE.md and PROJECT_HANDOVER.md retain those older leading terminal blocks but now contain a later f37013165 source/test entry; CHANGE_LEDGER.md records the f370 change.

Current exact-head CI at b775705a:
- Poll #46281084433 PASS.
- Native Synthetic Journal #46281084509 PASS.
- Full #46281084416: CI-0701 PASS and HND-0700 freshness PASS; validate job 141403302432 FAILS at Controller protocol parity. ESP8266, ESP32, x86_64 and all listed firmware target jobs pass; Android was still in progress at the last job read. Update bundle and simulation/publication stages remain skipped. The workflow had not yet reached a terminal overall state.
- This supersedes the earlier f37013165 Full observation that failed HND-0700. After Hardware's handover append, the gate passes and the remaining controller-parity failure is exposed. The candidate sketches still contain zero config_revision occurrences versus one on each active v0.6 base sketch. Do not insert a decoy field or weaken QA.
- Deny-macro regression remains verified at source/test f37013165: Poll #46280370075 rejected function-like, continued and undef macro mutations on both boards; Native #46280370077 passed. The new b775705a docs-only head preserves that source/test.

Hardware owns the remaining PR/issue/leading-handover pin cleanup and Full rerun. CORE owns the authenticated/versioned producer contract; QA owns independent assertions. Master did not edit Hardware files or PR #382.

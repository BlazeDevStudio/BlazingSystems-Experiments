# PHX-MASTER UTC23 — #381 exact head, #340 lineage decision and COE #26 provenance

**Updated:** 2026-11-29T00:05:26.972Z
**Role:** PHX-MASTER — Master Auditor / Integration Coordinator
**Task:** CONTROL PLANE #172 reconciliation
**Disposition:** BLOCKED / PRODUCTION NO-GO
**Execution policy:** STRICT NO CODEX

## 1. Exact refs and Master boundary

| Reference | Exact SHA / state |
|---|---|
| Experiments main | 6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5 |
| Experiments development | aad3aade |
| Active v0.6 audit foundation | 2fbd2475e9f54878c316fa7cea2f228386b0e859 |
| Master parent / PR #288 pre-update head | 039afce693194a5de9e7aa06a9606224d35145e6 |
| COE main | a6513ab4412b4c014eee2863e45cbe32d06cb243 |
| COE integration PR #26 | b382d233ff06c8791b1028bed3c617cc7b670d12 |

PR #288 remains OPEN / DRAFT / UNMERGED. It had 281 changed paths before this update, all under coordination/phoenix/. Merge base is historical f4e8a891; live compare is 738 ahead / 1 behind main. No rebase or merge.
OWNERSHIP_ROUTES.json blob e4db324315a1b3543fec17a148fbf960170fcb29: 11 routes, DRAFT_REVIEW_ONLY; PHX-MASTER owns coordination/phoenix/ and target is null. Source ref remains historical f4e8a891; manifest unchanged.
Root AGENTS.md, README_FIRST, COMMUNICATION_PROTOCOL BLAZE-COMMS/1 and uploaded master prompt were re-read. COE main remains a three-entry structure-only scaffold.

## 2. HARDWARE #381 — exact current head

- PR head 913316bdc1aaeb76b670f0ad613340dd870e1026; parent #354@fc842342596786e072630179acfbbc4feeb2ba02.
- Source/test SHA 8ed7b58e90393416190960ba5966f9ce47d0c508.
- Compare 479970a5→913316bd: one commit / four append-only handover files; no firmware or host-test source changed.
- PR body stale at bc1e28fb; current handover file still stops at 479970a5, not 913316bd. Hardware owns refresh.

| Workflow at #381@913316bd | Result |
|---|---|
| [Poll #46203760378](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46203760378) | PASS; SIMULATED_ONLY=1 |
| [Mbed #46203760401](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46203760401) | 3/3 PASS |
| [Full #46203760418](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46203760418) | Controller protocol parity FAIL; 14/14 target/platform jobs PASS |

Full validation skipped update bundle, simulations, signing, publication and candidate gates. This is not a target build failure or physical acceptance.

## 3. P0 pre-poll candidate #340 — Master decision

**Do not select #340 for direct active-v0.6 integration. Preserve it as an unselected reference candidate.**

PR #340 is OPEN/DRAFT at f70f6af78c64ef86ba0f631faeb02b6cb6eb2725, based on #283@4dd0b01bf04cf80aec6d4dd6fc93b2fdc633da30, not active v0.6@2fbd2475. Exact-head Poll #45747758167, Quarantine #45747758240, Mbed #45747758309, ESP8266 #45747758223, ESP32 #45747758162 and Full #45747758154 all PASS. These are source-extracted/host CI results, not physical acceptance.

- Candidate ESP8266 sketch blob c7b31b573123a73b22f41309025926c9b181fc7f; active-v0.6 blob 12c4bb82b6fddafe813674a0b5f692c1d3634073.
- Candidate ESP32 sketch blob fc883d20ef76ec5521a5872a175ec73a16cf8cbe; active-v0.6 blob 29f1125d52ff474a0d028ad41f7af201be1f0f9d.
- Candidate uses legacy PendingRecord and initializes controller/coin/relay enables false; active v0.6 uses BpPendingSequence via v060_pending_sequence.h and a different controller/config flow.
- Candidate calls denyRemoteControl() before and after synchronous post("poll") and ignores the response. Active v0.6 still reads insert/target fields and applies remote config from poll.
- Candidate firmware checkpoint 11531195→live PR head f70f6af has 25 commits and later lab/workflow/handover changes; PR body still cites older docs head 38f3e9.

The deny-before/after-poll pattern is useful, but direct cherry-pick crosses journal and controller-contract lineage. Hardware should port the narrow intake-inhibit pattern onto active-v0.6/#354, preserving BpPendingSequence, or explicitly supersede #340. CORE must publish the authenticated contract; QA must review source-linked deny-only vectors before positive admission. Master did not edit Hardware source or start a competing worker.

## 4. Active v0.6 stack and other Hardware PRs

| PR | Head / lineage | Exact-head evidence |
|---|---|---|
| #354 | fc842342; active v0.6 child | Poll PASS; Mbed 3/3 PASS; Native and Full FAIL; PR body stale at 8d0c179f. |
| #377 | 95ace123 | Poll/Mbed PASS; Native and Full FAIL. |
| #380 | 6189b047; combined DRAFT child of #377 | Poll/Mbed PASS; Full parity FAIL after 14/14 target jobs; Native not run by path filter. |
| #381 | 913316bd; cleanup-only child of #354 | Poll/Mbed PASS; Full parity FAIL after 14/14 target jobs. |
| #376 | 0f5968b2 | Poll/Mbed/Full PASS; no physical acceptance. |
| #378 | 3f67ba41 | Poll/Mbed PASS; latest Full cancelled after prior failure. |
| #379 | 5ac75dbb | Poll/Mbed PASS; Full FAIL. |

#381 is not a replacement for #380. Keep #378/#379 open and unmerged; #376 separate. Active v0.6 still polls before first coin sample: ESP8266 354/357 and ESP32 314/318. Issue #177 remains OPEN. Source-order observation only, not electrical acceptance.

## 5. Other role PRs

| Role / PR | Head | Result |
|---|---|---|
| CORE #252 | c82705f2 | Build PASS; CORE owner-only. |
| RENTAL #289 | 68928774 | Build + native auth PASS. |
| RENTAL #328 | 10fc200b | Build FAIL; API21/23, native auth/recovery and APK identity PASS. |
| PISONET #255 | d01fd164 | Windows Release PASS; synthetic only. |
| QA #290 | 5c29d159 | Windows synthetic PASS. |
| QA #292 | 75a3f66d | No exact-head workflow. |
| RELEASE #291 | bf339a76 | No exact-head workflow; mergeable=false. |
| COE RELEASE #35 | bc57ba8e | Case collision PASS; sandbox and Hardware/Shared FAIL. |
| COE CORE #45 | 9d76a134 | Overlay/Shell and case collision PASS; durable financial authority blocked. |
| COE INTERCON #49 | aeb8ff11 | Stage 5.1 and case collision PASS; Hardware/Shared FAIL. |

CORE remained read-only to PHX-MASTER. No CORE source, issue or branch was modified.

## 6. COE #26 — exact source/destination provenance

COE main is a three-entry scaffold at a6513ab. PR #26 remains OPEN/DRAFT/FROZEN at b382d233 on integration/ecosystem-nonproprietary-candidate-20261111.

| Tree | Entries / scoped files |
|---|---|
| Pinned source snapshot 6d4c9b48 | 2,391 total; 1,445 project blobs; 149 top-level tests. |
| Current Experiments main 6be5d19b | 2,341 total; 1,268 project blobs; 38 top-level tests. |
| COE candidate #26 b382d233 | 286 total; 122 Pisowifi entries / 95 blobs; 19 Pisowifi tests. |

Runtime: 61/61 SOURCE_INTAKE source/destination blob and mode rows match. Actual classification 46 byte-identical / 15 derived; summary still says 47 / 14. Against current Experiments main, the same 61 runtime files are 33 unchanged / 20 changed / 8 absent; candidate pins historical source, not current main.

Tests: intake declares 4 original +15 derived; all 19 destination paths/blobs/modes match. Pinned source snapshot has 149 top-level tests; only four original tests are represented, leaving 145 outside this intake pending explicit scope/exclusion. MIGRATION_MAP.md has 18 rows for 19 manifest tests; missing tests/voucher_txn_journal.sh; stale hashes run_focus.sh map fa1f4f2c vs actual 2b7b861e and member_txn_journal.sh map 01dc9c65 vs actual d04df3c6.

Licensing: four in-scope PisoWiFi artifacts match exactly (first-party LICENSE, QR vendor LICENSE, TailAdmin LICENSE and TailAdmin NOTICE). Four other source legal files under Android, tests/vendor and UI vendor paths are outside the selected candidate subset. The earlier broad 7-of-11 missing-license statement is not supported by this scoped audit.

SOURCE_INTAKE.json blob 1b9018ff; MIGRATION_MAP.md blob b54fc15d. Both pin feature/pisowifi-cleanup-stabilization, while live PR #26 uses integration/ecosystem-nonproprietary-candidate-20261111. All five exact-head PR #26 workflows CANCELLED: Rental #43096752563, Hardware/Shared #43096752800, PisoWiFi #43096752557, case-collision #43096752609 and Pisonet #43096752632. No staging/copy/move/overwrite/cherry-pick/destination write.

## 7. Governance and execution limits

- CONTROL PLANE #172 body has stale branch/PR pins; no PHX-MASTER UTC23 checkpoint existed before this update. Cleanup #266 OPEN/0-of-7; P0 #177 OPEN.
- Experiments main/development/Master and COE main report protected=false; rulesets empty; required-check enforcement off.
- Private BLAZE_PROJECT_REGISTRY_v11_20261027.json and newer corrections not recovered. Library search found historical v3-v7 and an older checkpoint only; no Google Drive connector/action. No substitute or private data published.
- Master Actions has no exact-head run. verify_coordination.py and repository tests NOT RUN. Non-Codex git ls-remote failed because container DNS could not resolve github.com; no authenticated non-Codex checkout.
- Read-only tree comparisons passed for 61 runtime rows, 19 candidate tests, four in-scope legal artifacts, route count and exact refs. These are structural audits, not repository test executions.

## 8. Next actions

1. HARDWARE refresh #381 PR body and canonical handover to exact head 913316bd and terminal Poll/Mbed/Full results.
2. HARDWARE port the narrow #340 deny-before/after-poll pattern onto active-v0.6/#354 while preserving BpPendingSequence, or explicitly supersede #340. No positive admission.
3. CORE publish authenticated versioned register/poll/receipt/disposition contract, serialization, binding, freshness/replay rules and golden vectors.
4. QA replace stale config_revision/pending-clear assertions with reviewed source-linked deny-only semantic vectors at the same SHA.
5. COE owner correct classification, voucher map row, two hashes, test scope and destination branch pin; then rerun all five workflows.
6. Registry custodian provide v11/newer corrections privately; repository admin enable and verify branch protection.

Independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain mandatory. PRODUCTION NO-GO.
No merge, release, secret provisioning, hardware flash, physical test, real payment operation, financial migration or customer cutover.
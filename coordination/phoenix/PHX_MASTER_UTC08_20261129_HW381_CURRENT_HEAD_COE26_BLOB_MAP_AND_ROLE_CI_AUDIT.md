# PHX-MASTER UTC08 — live exact-head, source-order and COE provenance audit

**Updated:** 2026-11-29T08:39Z  
**Role:** PHX-MASTER — coordination, architecture/interface contracts, migration provenance and integration matrix only  
**Input Master head:** `01a482c86689ae7c3e792fbf3baf86a356e2fef5`  
**Status:** OPEN / DRAFT / UNMERGED; production NO-GO. Strict NO CODEX.

## Disposition

The current Master branch is still `phoenix/master-coordination@`01a482c86689ae7c3e792fbf3baf86a356e2fef5`. The existing PR #288 has 295 changed paths, all under `coordination/phoenix/`. This run updates only Master-owned coordination documents and adds this report. No CORE, RENTAL, PISONET, HARDWARE, QA, RELEASE or COE source branch is changed.

PR #288's API-reported base pointer remains `main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b`, while the live Experiments `main` ref is `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5`. This discrepancy is recorded; no rebase, retarget, merge or force update is attempted.

## Exact repository references

| Reference | Exact head |
|---|---|
| Experiments default branch `main` | `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` |
| Literal branch `development` | absent (404) |
| Named v0.5.3 development | `aad3aade72c1156eecba1fed30907c6d0283b2c5` |
| Active v0.6 foundation | `2fbd2475e9f54878c316fa7cea2f228386b0e859` |
| Master input branch | `01a482c86689ae7c3e792fbf3baf86a356e2fef5` |
| COE `main` | `a6513ab4412b4c014eee2863e45cbe32d06cb243` |
| COE integration PR #26 | `b382d233ff06c8791b1028bed3c617cc7b670d12` |

The 11-route `OWNERSHIP_ROUTES.json` remains unchanged. PHX-MASTER stays `DRAFT_REVIEW_ONLY` with `target: null`.

## HARDWARE #381 — exact docs-head evidence

PR #381 remains OPEN / DRAFT / UNMERGED, a cleanup-only child of #354.

- Source/test head: `648a21cb43eac14926acd85561bd4a5b4fe6330f`.
- Current docs/PR head: `e620e55b25f4a62d10be5da1230b0a8c437da581`.
- Parent: #354@`fc842342596786e072630179acfbbc4feeb2ba02`.

Exact docs-head CI:

| Workflow | Result |
|---|---|
| [Poll #46239714241](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46239714241) | PASS |
| [Native #46239714261](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46239714261) | FAIL — PAY-0745 |
| [Mbed #46239714266](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46239714266) | 3/3 PASS |
| [Full #46239714271](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46239714271) | TERMINAL FAIL — Controller protocol parity |

The native job reaches `tests/v060_vendo_sequence_contract.py:20` and fails because the candidate has no `clearPending(true)` and `clearPending(false)` callsites. No dummy disposition calls were added.

Full validation passes handover freshness, HND-0700 and CI-0701, all 14/14 target/platform jobs, and Android. It fails at the QA-owned Controller protocol parity step (`tests/controllers.sh:21`, `config_revision`). The PR's source-linked comparison records zero candidate occurrences in both ESP sketches versus one per board in current main. Update bundle, simulations, signing and publication are skipped. These are CI results, not physical acceptance.

The current PR body records no production `.ino` executable change. Master does not edit Hardware source or its handover ledger.

## Historical P0 source order — still OPEN

The active v0.6 source remains poll-before-first-sample:

- ESP8266 source blob `12c4bb82b6fddafe813674a0b5f692c1d3634073`: `post("poll")` at line 354, first `digitalRead(runCoinPin)` at line 357; timeout setup at line 263.
- ESP32 source blob `29f1125d52ff474a0d028ad41f7af201be1f0f9d`: `post("poll")` at line 314, first `digitalRead(runCoinPin)` at line 318; timeout setup at line 230.

Issue #177 remains OPEN. The source order is not changed by the #381 host-lab/module work. CORE/HARDWARE/QA must agree on authenticated response and pending-disposition semantics before any production-source change. Keep firmware deny-only; no physical pulse or relay test is claimed.

## Other role PRs and exact-head CI

| Role / PR | Head | Current evidence |
|---|---|---|
| CORE #252 | `c82705f2` | Build #42698139210 PASS; CORE source remains owner-only |
| RENTAL #289 | `68928774` | Build #43653329229 and native-auth #43653329235 PASS |
| RENTAL #328 | `10fc200b` | Build #45622918468 FAILS at mandatory handover freshness (HND-0700); API21/23 #45622918364, native-auth #45622918551, APK identity #45622918340 and ESP32 build job #139235967613 PASS. The earlier mbedTLS compile-failure statement is stale for this exact head |
| PISONET #255 | `d01fd164` | Windows Release #42462978704 PASS |
| QA #290 | `5c29d159` | Windows synthetic #43633486963 PASS |
| QA #292 | `75a3f66d` | No exact-head workflow |
| RELEASE #291 | `bf339a76` | No exact-head workflow; PR is non-mergeable |
| HARDWARE #239 | `d83b715b` | Native synthetic and build PASS |
| HARDWARE #254 | `84c442a4` | Focused controller header PASS; build FAIL |
| HARDWARE #283 | `4dd0b01b` | Quarantine append PASS; build FAIL |
| HARDWARE #340 | `f70f6af7` | Six exact-head workflows PASS; older lineage |
| HARDWARE #354 | `fc842342` | Poll and Mbed PASS; Native and Full build FAIL |
| HARDWARE #377 | `95ace123` | Poll and Mbed PASS; Native and build FAIL |
| HARDWARE #380 | `6189b047` | Poll and Mbed PASS; build FAIL |
| HARDWARE #381 | `e620e55b` | Poll/Mbed PASS; Native PAY-0745 and Full controller parity FAIL |
| COE #35 | `bc57ba8e` | Case-collision PASS; sandbox blocked because trusted bubblewrap is absent; shared-profile validation fails all 10 profiles because no approved site-scoped RFC 4193 ULA /48 is defined |
| COE #45 | `9d76a134` | Overlay/shell and case-collision PASS |
| COE #49 | `aeb8ff11` | Stage 5.1 and case-collision PASS; ESP32 compile fails on missing `mbedtls/sha256.h` |
| COE #26 | `b382d233` | All five candidate workflows CANCELLED |

The separate CORE production continuation remains owner-isolated; Master performs no CORE implementation. The separate active Hardware worker owns #381 source changes. No parallel subsystem worker is started.

## COE #26 — exact migration provenance; FROZEN / NO STAGING

Pinned source: Experiments@`6d4c9b487af4d768c4d7627654d119417fcc6e00`, project root `experiment/openwrt/BlazePwifi/`. Destination: COE PR #26@`b382d233ff06c8791b1028bed3c617cc7b670d12`, root `Pisowifi/`. Recursive source and destination trees are complete and non-truncated: 2,391 and 286 entries respectively.

- Runtime manifest: 61/61 source blobs, destination blobs and Git modes match the exact trees.
- Actual runtime classification: 46 byte-identical and 15 derived; the manifest summary incorrectly says 47/14.
- Original tests: 4/4 source and destination identities match.
- Derived tests: 15/15 destination blobs and modes match the intake; 11 are marked NOT_RUN and 4 PENDING_CI_RUN.
- `MIGRATION_MAP.md` has only 18 test rows: the 4 original plus 14 derived. It omits `tests/voucher_txn_journal.sh`; its `run_focus.sh` and `member_txn_journal.sh` hashes are stale.
- Four scoped legal artifacts (root LICENSE, QR LICENSE, TailAdmin LICENSE and TailAdmin NOTICE) match source/destination blobs and modes. Root NOTICE is absent in both trees; no blanket licensing-completeness claim is made.
- `SOURCE_INTAKE.json` and `MIGRATION_MAP.md` pin destination branch `feature/pisowifi-cleanup-stabilization`, while live PR #26 uses `integration/ecosystem-nonproprietary-candidate-20261111`.
- All release/hardware/full-CI/source-admission flags remain false. Five candidate workflows are CANCELLED.

No copy, move, overwrite, cherry-pick, staging or destination write occurred. The source ZIP/rootfs inventory is not a bootable firmware image or a complete Git-history backup.

## Governance, storage and execution limits

- CONTROL PLANE #172 remains OPEN; cleanup #266 remains OPEN / 0-of-7; P0 #177 remains OPEN.
- The private `BLAZE_PROJECT_REGISTRY_v11_20261027.json` and newer authorized corrections are NOT_ACCESSIBLE. Library search surfaced older registry material only. No Google Drive connector/action is exposed.
- The public `BLAZE_CLOUD_ARTIFACT_POLICY.md` and `BLAZE_CLOUD_STORAGE_HANDOVER.md` were reread. Policy requires the private registry/sync ledger before mirror work. No Drive folder, sharing, upload, artifact or registry record was changed.
- Master exact-head Actions: no workflow run returned. Master Python suite and `verify_coordination.py`: NOT RUN; no local checkout was established.
- Tree/blob comparisons and workflow-log inspections are source/evidence inspection, not local test-suite execution. No physical hardware, power-cut or soak test was run.

## Next owner actions

1. HARDWARE/CORE/QA: resolve the authenticated controller `config_revision` and PAY-0745 pending-disposition contract; refresh the exact-source handovers and rerun #381 without dummy fields/calls or weakened assertions.
2. RENTAL: refresh #328's authoritative handover after the latest source changes, then rerun HND-0700.
3. COE integration owner: correct the 47/14 summary, add the voucher test row, update the two stale hashes and destination branch pin, then obtain non-cancelled exact-head CI.
4. Registry custodian: provide authorized private v11 and newer corrections through an approved Drive connector.
5. MASTER: rerun its own coordination verifier and test suite once a network-authorized non-Codex checkout is available.

**Readiness:** PRODUCTION NO-GO. Independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain mandatory.

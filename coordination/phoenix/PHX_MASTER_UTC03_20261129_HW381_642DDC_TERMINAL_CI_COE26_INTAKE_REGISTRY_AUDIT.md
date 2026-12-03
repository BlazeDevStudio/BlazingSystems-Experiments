# PHX-MASTER UTC03 — #381 terminal CI, COE #26 intake integrity, registry access

**Observed:** 2026-11-29T03:35:30Z  
**Role:** PHX-MASTER / Master Auditor and Integration Coordinator  
**Scope:** `coordination/phoenix/` only. No subsystem source, COE destination, ownership-manifest, private-registry, payment, signer, or hardware changes.

## Live refs and control plane

| Reference | Exact current value |
|---|---|
| Experiments default branch | `main@6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` |
| Legacy named development line | `blazepwifi-v0.5.3-development@aad3aade72c1156eecba1fed30907c6d0283b2c5` |
| Active v0.6 development line | `blazepwifi-v0.6.0-audit-foundation@2fbd2475e9f54878c316fa7cea2f228386b0e859` |
| Master branch before this audit | `phoenix/master-coordination@6cabc0b9c98f43fde95b4d5baa511f7f6b05e8d8` |
| COE default branch | `main@a6513ab4412b4c014eee2863e45cbe32d06cb243` |
| Master PR #288 before this audit | OPEN / DRAFT / UNMERGED; head `6cabc0b9`, base `main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b` |
| COE integration PR #26 | OPEN / DRAFT / UNMERGED; branch `integration/ecosystem-nonproprietary-candidate-20261111@b382d233ff06c8791b1028bed3c617cc7b670d12` |

The literal branch ref `development` does not exist (GitHub returned 422); the named v0.5.3 development line and active v0.6 line above were fetched directly. PR #288 compares as 743 commits ahead / 1 behind current `main`; all 286 existing changed paths are under `coordination/phoenix/`. It remains mergeable, but no rebase or merge was performed.

Re-read: CONTROL PLANE #172, cleanup-first #266, P0 #177, PR #288, PR #26, root Experiments `AGENTS.md`, the owner-uploaded `00_MASTER_PROJECT_PHOENIX(1).txt`, current `README_FIRST`, `COMMUNICATION_PROTOCOL`, INDEX, ROLE_ASSIGNMENTS, INTEGRATION_MATRIX, ARCHITECTURE_CONTRACTS, AUDIT_SUMMARY, and `OWNERSHIP_ROUTES.json`.

The ownership manifest remains blob `e4db324315a1b3543fec17a148fbf960170fcb29`: 11 routes, `DRAFT_REVIEW_ONLY`, PHX-MASTER target null. No route or owner changed. Cleanup #266 remains OPEN / 0-of-7.

## HARDWARE #381 — exact current docs-head CI

PR [#381](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/381) is OPEN / DRAFT / UNMERGED, cleanup-only child of #354@ `fc842342596786e072630179acfbbc4feeb2ba02`.

- Current docs/PR head: `642ddc2116827ad2d9964033aadd4ed3d55241eb`.
- Source/test SHA: `fa5a6cd2e2f90f8869f78cbfe94b54346d05d1ab`.
- Poll [run 46220342148](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46220342148), job 141213372775: **PASS**.
- Native Synthetic Journal [run 46220342129](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46220342129), job 141213372960: **FAIL** at QA-owned PAY-0745.
- Mbed [run 46220342189](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46220342189): **3/3 PASS** (source contract, ESP32 core 3.3.13, core 4.0.0).
- Full [run 46220342168](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46220342168): **FAIL** at Controller protocol parity. CI-0701 and handover freshness passed; 14/14 target/platform jobs passed; simulation, update-bundle, signing and publication stages were skipped.

### Exact source-linked failures

1. `tests/controllers.sh` blob `53a7af25fdee9a650e10e870c4204e0fb43239c6`, line 21, requires `config_revision`. Candidate ESP8266/ESP32 blobs `4eac4226` / `0c698078` contain zero occurrences. Active v0.6 blobs `12c4bb82` / `29f1125d` each contain one. This is a producer/consumer contract mismatch, not permission to add a decoy field or weaken QA.
2. `tests/v060_vendo_sequence_contract.py` blob `301d6d9287b7a059595e541ab570b9b4dd8fe226`, line 20, requires `clearPending(true)` and `clearPending(false)` callsites. Candidate sketches define `clearPending(bool)` but contain no callsites; active v0.6 contains both callsites. The Native job log ends with this assertion failure. QA must decide the semantic contract; do not add meaningless calls.

The source/test SHA also has Poll mutation evidence at [run 46219849304](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46219849304), job 141211890979: 62/62 GPIO-writer alias mutations rejected. That run used docs head bfe474 but the same source/test SHA; it is not mislabelled as the current docs-head run.

### Handover and PR-body freshness defect

At current PR head 642ddc, `PROJECT_HANDOVER.md`, `docs/handover/CURRENT_STATE.md`, and the dedicated UTC03 handover still cite evidence docs head bfe474 and runs 46219849304 / 46219849309. They do not contain current docs head 642ddc or the terminal 462203 run set. The PR body names current runs but still labels Mbed/Full target jobs as in progress, while the Actions API now reports terminal success/failure. HARDWARE owns the correction; Master did not edit Hardware files.

The active v0.6 sketches still synchronously poll before the first coin sample (ESP8266 354→357; ESP32 314→318). #381 remains host/source-lab evidence, not physical acceptance or a production fix. #380 remains a separate combined DRAFT child of #377; it is not replaced by #381.

## Other role PRs and exact-head CI

| Owner | PR / exact head | Exact-head result |
|---|---|---|
| CORE | #252 `c82705f2` | Build #42698139210 PASS; CORE-owned |
| RENTAL | #289 `68928774` | Build #43653329229 and native-auth #43653329235 PASS |
| RENTAL | #328 `10fc200b` | Build #45622918468 FAIL; API21/23, native-auth/recovery, APK-identity checks PASS |
| PISONET | #255 `d01fd164` | Windows Release #42462978704 PASS |
| QA | #290 `5c29d159` | Windows synthetic #43633486963 PASS |
| QA | #292 `75a3f66d` | No exact-head workflow |
| RELEASE | #291 `bf339a76` | No exact-head workflow; mergeable=false |
| HARDWARE | #354 `fc842342` | Poll/Mbed PASS; Native/Full FAIL |
| HARDWARE | #380 `6189b047` | Poll/Mbed PASS; Full FAIL |
| HARDWARE | #381 `642ddc21` | Poll PASS; Mbed 3/3 PASS; Native/Full FAIL |
| COE RELEASE | #35 `bc57ba8e` | Case-collision PASS; sandbox and Hardware/Shared FAIL |
| COE CORE | #45 `9d76a134` | Overlay/Shell and case-collision PASS |
| COE INTERCON | #49 `aeb8ff11` | Stage 5.1 and case-collision PASS; Hardware/Shared FAIL |

CORE remained read-only. The visible separate enabled production-development automation's saved instructions designate PHX-HARDWARE; no parallel CORE worker was started and no Hardware source was changed by Master.

## COE #26 — exact intake, test and licence revalidation

PR [#26](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/pull/26) remains OPEN / DRAFT / FROZEN at `b382d233ff06c8791b1028bed3c617cc7b670d12`, base `main@a6513ab4412b4c014eee2863e45cbe32d06cb243`, 205 changed paths.

- `Pisowifi/SOURCE_INTAKE.json` blob `1b9018ff944f7f673934d0fc2a97e0a0090d3f5f` pins Experiments source commit `6d4c9b487af4d768c4d7627654d119417fcc6e00` and claims 47 identical / 14 derived runtime files.
- Recounting its 61 runtime rows by source/destination blob equality yields **46 identical / 15 different**. The manifest summary is stale by one in each category. The earlier complete recursive-tree comparison used these same immutable source/destination refs; no new tree copy or staging occurred in this run.
- Intake destination branch pin `feature/pisowifi-cleanup-stabilization` disagrees with the live PR branch `integration/ecosystem-nonproprietary-candidate-20261111`.
- Tests: 4 original +15 derived = 19. All 15 derived destination test blobs were re-fetched and matched the intake manifest; all 4 original source and destination test blobs were re-fetched and matched the manifest. `Pisowifi/MIGRATION_MAP.md` blob `b54fc15d83bc2269de03db8aadd0e76259fd13d9` has only 18 test rows, omits `voucher_txn_journal.sh`, and retains two stale hashes: `run_focus.sh` map `fa1f4f2c` vs intake `2b7b861e`; `member_txn_journal.sh` map `01dc9c65` vs intake `d04df3c6`.
- Four source/destination legal blobs were independently re-fetched and matched: root LICENSE, QR vendor LICENSE, TailAdmin LICENSE, TailAdmin NOTICE (4/4 exact).
- All five candidate workflows on #26 remain CANCELLED: 43096752563, 43096752800, 43096752557, 43096752609, 43096752632.
- Intake flags remain `release_authorized=false`, `hardware_tested=false`, `full_ci_tested=false`, `source_admission_complete=false`.

The #26 description and `docs/migration/MIGRATION_PLAN.md` still claim all five modules are unified and 95% software-release-ready. The actual intake describes only PisoWiFi first-party public MIT recovery. Those broad claims are not supported by the selected intake or cancelled candidate workflows. **Decision: FROZEN / NO STAGING / NO DESTINATION WRITE.**

## Private registry and execution limits

The accessible Library index was exhaustively paged (1,422 items); the exact private `BLAZE_PROJECT_REGISTRY_v11_20261027.json` was not present. A later checkpoint copy surfaced, but it is not the canonical v11 registry and was not substituted. No Google Drive connector/action is exposed in this execution environment. No private registry contents or identifiers were copied into this public report.

GitHub role CI above was executed by Actions and inspected at exact heads. Master repository tests and `verify_coordination.py` were **NOT RUN**: ordinary `git ls-remote` failed because the container could not resolve `github.com`. No local checkout is claimed. No physical test was run.

## Required next actions

1. HARDWARE: refresh the PR #381 body and three canonical handovers with terminal 642ddc / 462203 evidence.
2. QA + CORE + HARDWARE: resolve `config_revision` producer/consumer semantics and PAY-0745 pending-clear callsite expectations without decoy fields or weakened assertions.
3. CORE: publish the authenticated, versioned controller contract and golden vectors.
4. COE integration owner: reconcile the 47/14 summary, 18/19 test map, missing voucher row, two stale hashes, destination branch pin, and unsupported five-module/95% narrative; rerun candidate CI only after owner review.
5. Registry custodian: provide authorized v11 and newer corrections through private Drive access.
6. Repository administrator: configure and verify protected branch/ruleset gates.

**PRODUCTION NO-GO.** Independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak, and owner-authorized release gates remain mandatory. No merge, release, signer, secret, flash, physical test, payment operation, migration, or customer cutover occurred.

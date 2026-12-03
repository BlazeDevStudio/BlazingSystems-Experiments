# PHX-MASTER UTC14 — exact-head, Hardware and COE provenance revalidation

**Observed GitHub UTC:** 2026-11-29T14:42:36Z  
**Role:** PHX-MASTER — coordination/phoenix, architecture/interface contracts, cross-repository provenance and integration matrices only.  
**Policy:** STRICT NO CODEX. No Codex app, CLI, API, agent or workflow used.

## 1. Inputs and live authority

Re-read for this activation:

- Owner file `00_MASTER_PROJECT_PHOENIX(1).txt`.
- Latest surfaced `README_FIRST(20261114-191926).md` and `COMMUNICATION_PROTOCOL.md` / BLAZE-COMMS/1.
- Experiments `AGENTS.md`, root `README.md`, public cloud artifact policy and cloud storage recovery handover.
- Live [CONTROL PLANE #172](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/172), [cleanup #266](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/266), [P0 #177](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/177), Master PR #288, all current Master coordination docs and `OWNERSHIP_ROUTES.json`.
- Current role PRs and exact-head CI for CORE, RENTAL, PISONET, HARDWARE, QA, RELEASE and COE.
- COE main, integration PR #26, exact `SOURCE_INTAKE.json`, `MIGRATION_MAP.md`, and non-truncated source/destination Git trees.

The canonical private Drive `BLAZE_PROJECT_REGISTRY_v11_20261027.json` and newer corrections were not accessible. No Google Drive connector/action surfaced; Library search did not return the canonical file. No older registry snapshot was substituted. The AGENTS-required private registry, artifact manifest and sync ledger remain unread. No private registry IDs or content were published.

## 2. Exact live repository references

| Reference | Exact SHA / state |
|---|---|
| Experiments default `main` | `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` |
| Named development branch | `blazepwifi-v0.5.3-development@aad3aade72c1156eecba1fed30907c6d0283b2c5` |
| Literal branch named `development` | Not found |
| Active v0.6 foundation | `blazepwifi-v0.6.0-audit-foundation@2fbd2475e9f54878c316fa7cea2f228386b0e859` |
| Master starting HEAD | `4369260b24b9efbe42178b61b972208abcb970b1` |
| COE default `main` | `a6513ab4412b4c014eee2863e45cbe32d06cb243` |
| COE PR #26 | `b382d233ff06c8791b1028bed3c617cc7b670d12` |

### PR #288 base discrepancy

PR #288 remains OPEN / DRAFT / UNMERGED / mergeable. Its base branch is `main`, but its reported base pointer is `f4e8a891aed8af86d5fd315d28750a0ac3a7372b`, while live main is `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5`. GitHub compare reports main is 1 commit ahead of the merge base (one 943-line file named `promp CallerID`) and Master is 786 commits ahead / 1 behind. This is not a safe reason to rewrite 786 commits automatically. No rebase, retarget, force update or merge was performed. All new paths remain under `coordination/phoenix/`.

### Ownership manifest

`OWNERSHIP_ROUTES.json` blob `e4db324315a1b3543fec17a148fbf960170fcb29` remains 11 routes / `DRAFT_REVIEW_ONLY`. PHX-MASTER owns `coordination/phoenix/` and has `target: null`. Its `source_ref=f4e8a891` is historical routing metadata, not a source-migration pin or copy plan. CORE/RENTAL/PISONET/HARDWARE/QA/RELEASE paths remain owner-only.

## 3. HARDWARE #382 — current exact-head correction

[PR #382](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/382) is a separate direct child of active v0.6, not a child of #381/#354.

| Reference | Exact SHA |
|---|---|
| PR/docs HEAD | `ec182a2089af9141f8cb90cb4d4d607f3400b4de` |
| Source/test HEAD in current handovers | `5c2790ddbe7f612778c5306b602f77a11942078d` |
| Firmware source commit | `3e19848071ce10874f18c25ace1106aac3e33e1c` |
| Base | `2fbd2475e9f54878c316fa7cea2f228386b0e859` |

The PR description still names `885e5a5d` as source/test SHA, but the current `PROJECT_HANDOVER.md` and `CURRENT_STATE.md` at docs HEAD name `5c2790dd`. Compare confirms the docs head is two documentation-only commits ahead of the source/test head. Master records the stale PR-body pin; Hardware owns its PR description and source handovers.

### Current exact-head CI at docs HEAD `ec182a20`

- [Poll #46272910810](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46272910810): **PASS**.
- [Native synthetic #46272910816](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46272910816): **PASS**.
- [Full #46272910891](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46272910891): **FAIL only at Controller protocol parity**. Job `141377721448`, step 14, runs `sh experiment/openwrt/BlazePwifi/tests/controllers.sh` and exits 1. HND-0700, its freshness regression, CI-0701, static checks, v0.3 foundation, admin security, config API and template gallery checks pass. ESP8266, ESP32, Android and all 14/14 target/platform jobs pass; downstream update, simulations, signing and publication stages are skipped.

The former ESP32 `mbedtls/sha256.h` failure is resolved by the Hardware-owned PSA Crypto SHA-256 change. Current Full ESP32 job `141377721486` passes. Dedicated PSA matrix [#46272129371](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46272129371) passed core 3.3.13 and 4.0.0 at `7483768ee89c77e6062bfc85c2c2d29d92d87b0e`; current handover identifies the firmware source as unchanged from PSA source commit `3e198480`. The host harness uses a fixed PSA stub and is not cryptographic certification.

Exact source inspection at #382 docs HEAD:

- Candidate ESP8266 and ESP32 sketches each contain zero `config_revision` occurrences; the current `tests/controllers.sh` requires that token in both. Active v0.6 contains one per board.
- Both candidate boards retain `clearPending(true)` and `clearPending(false)`; this does not inherit #381's PAY-0745 missing-callsite failure.
- #382 remains deny-only. It preserves pending journal state and prevents unauthenticated positive admission; it does not restore paid service. Do not add a decoy field or weaken QA.

## 4. HARDWARE #381 — separate cleanup lineage

[PR #381](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/381) remains OPEN / DRAFT / UNMERGED, child of #354@`fc842342596786e072630179acfbbc4feeb2ba02`.

- Docs HEAD: `8ad96e67463efd8ece37899810e822dafb7d052f`.
- Source/test HEAD: `9d0f8a91e01d097fe707c3e7c00deb129584abeb`.
- [Poll #46261961361](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46261961361) PASS; [Mbed #46261961368](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46261961368) 3/3 PASS.
- [Native #46261961398](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46261961398) FAIL at QA-owned PAY-0745 because #381 lacks `clearPending(true/false)`.
- [Full #46261961393](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46261961393) FAIL at Controller protocol parity because candidate sketches lack `config_revision`. HND-0700/CI-0701 and 14/14 target/platform plus Android pass; downstream release stages skipped.

#381 and #382 are distinct candidates with different parents, source scopes and Native outcomes. CORE owns authenticated producer semantics; HARDWARE owns firmware/host labs; QA owns independent assertions; MASTER owns integration reconciliation.

## 5. Active v0.6 P0 #177 — source-order remains unresolved

Issue [#177](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/177) remains OPEN.

At current active v0.6 branch HEAD `2fbd2475`:

- ESP8266 blob `12c4bb82b6fddafe813674a0b5f692c1d3634073`: synchronous poll line 354 precedes first `digitalRead(runCoinPin)` at line 357.
- ESP32 blob `29f1125d52ff474a0d028ad41f7af201be1f0f9d`: synchronous poll line 314 precedes first sample line 318.

The issue body still pins `9df0a7e7cae31fc06d098d5a0ea7ae27f56a75ed`; compare shows the active branch is 78 commits ahead. The issue source pin is stale and should be refreshed by HARDWARE. This is source inspection, not physical coin pulse/relay acceptance. #382's deny-only branch does not change the active v0.6 branch.

## 6. Other current role PRs and CI

| Role / PR | Exact head | Result |
|---|---|---|
| CORE #252 | `c82705f2de865c89ab733b10efa84f26f56a5cc4` | Build PASS. CORE remains owner-only. |
| RENTAL #289 | `68928774d0d7cf65adb26bc6b54199a3159d066c` | Build and native-auth PASS. |
| RENTAL #328 | `10fc200b6dbf470a95e679d3acc58aff4ab2a67f` | Full fails HND-0700 freshness and ESP32 missing `mbedtls/sha256.h`; API21/23, native-auth and APK identity pass. |
| PISONET #255 | `d01fd1642c105b3b0f6cd3343d1c9b67291f6e09` | Windows Release PASS. |
| QA #290 | `5c29d15994cee1279058f1eca12f2a3180704292` | Windows synthetic PASS. |
| QA #292 | `75a3f66d9563e38a0a48b9cf487b0b057a91ea96` | No exact-head workflow. |
| RELEASE #291 | `bf339a76964a1abe2412fac45392fe06a8e66418` | No exact-head workflow; mergeable=false. |
| COE RELEASE #35 | `bc57ba8ecc5245ce538c6770a45bb25e2b8b5ef3` | Case collision PASS; sandbox and Hardware/Shared FAIL. |
| COE CORE #45 | `9d76a134c1f6512aa40c20ec4d247306a71a8cce` | Overlay/Shell and case collision PASS. |
| COE INTERCON #49 | `aeb8ff11b2f5db9a5f86280ab62ab988245f3919` | Stage 5.1 and case collision PASS; Hardware/Shared FAIL. |

CORE was not modified. Live automation inventory surfaced the separate enabled Phoenix task as PHX-HARDWARE, not a task titled “Blaze Production Continuation”; it was left untouched. No parallel CORE worker or competing source branch was started.

## 7. COE #26 — exact migration provenance, tests and licenses

[COE integration PR #26](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/pull/26) remains OPEN / DRAFT / NO-GO at `b382d233ff06c8791b1028bed3c617cc7b670d12`; COE main remains `a6513ab4412b4c014eee2863e45cbe32d06cb243`.

- Recursive source tree at Experiments@`6d4c9b487af4d768c4d7627654d119417fcc6e00`: 2,391 entries, `truncated=false`.
- Recursive destination tree at PR #26: 286 entries, `truncated=false`.
- COE main tree: 3 entries. Main remains scaffold-only; #26 is a draft candidate, not proof of a completed five-module integration.
- SOURCE_INTAKE blob `1b9018ff944f7f673934d0fc2a97e0a0090d3f5f`; MIGRATION_MAP blob `b54fc15d83bc2269de03db8aadd0e76259fd13d9`.
- Intake source commit `6d4c9b487af4d768c4d7627654d119417fcc6e00`; intake destination branch pin `feature/pisowifi-cleanup-stabilization`, while live PR #26 branch is `integration/ecosystem-nonproprietary-candidate-20261111`.

### Runtime files

All 61 runtime rows have source and destination paths present; all 61 source blobs, destination blobs and modes match their intake declarations. Actual exact-tree classification is **46 byte-identical / 15 derived**, while intake summary still says **47 / 14**. This is a summary defect, not a missing runtime row.

### Tests

- Four original test paths all exist and their declared source/destination blob+mode identities match the trees. Two are byte-identical (`portal.sh`, `security.sh`); two are intentionally derived (`config.sh`, `integration.sh`).
- All 15 derived tests exist at destination and match intake blob+mode declarations.
- MIGRATION_MAP contains 18 rows (4 original +14 derived), omits `tests/voucher_txn_journal.sh` (declared blob `4277a56af800b930135745bb942d62b6d580cb99`), and has two stale hashes:
  - `run_focus.sh`: map `fa1f4f2c6393504499d50659d8bf980caf7ff85b`; actual `2b7b861ec63cf811d18d0e63b11a65efd1bec0e9`.
  - `member_txn_journal.sh`: map `01dc9c65ae9d74eaafb403d47aebcd20edd14390`; actual `d04df3c6f3ada60b9fda8c8c04230dd31e37019a`.

### Legal artifacts and CI

Four scoped legal artifacts match source/destination blob+mode exactly: PisoWiFi root LICENSE, QR vendor LICENSE, TailAdmin LICENSE and TailAdmin NOTICE.md. This is an exact artifact comparison, not blanket legal approval for all five product areas.

All five candidate workflows remain CANCELLED: [#43096752563](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752563), [#43096752800](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752800), [#43096752557](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752557), [#43096752609](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752609), [#43096752632](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752632).

The PR body states that the licensing/privacy conflict is resolved and all five modules are unified; current exact evidence does not substantiate that broad claim. Keep #26 **FROZEN / NO STAGING**. No copy, move, overwrite, cherry-pick, destination write or migration proposal occurred.

## 8. Governance, access and execution limits

- CONTROL PLANE #172 OPEN; cleanup #266 OPEN / 0-of-7; P0 #177 OPEN; PR #288 OPEN / DRAFT; COE #26 OPEN / DRAFT / NO-GO.
- Private Drive v11 and newer corrections are NOT_ACCESSIBLE; no Google Drive connector/action surfaced. No private registry IDs/content were copied or published.
- Local `git ls-remote` failed: `Could not resolve host: github.com`. Therefore local Master checkout, Python suite, `verify_coordination.py`, `test_architecture_contracts.py` and Master exact-head Actions were NOT RUN.
- GitHub API source/tree/blob comparisons, exact PR/branch metadata, workflow runs, job list and failing job logs were inspected. These are not a local Master test-suite execution.
- Physical coin/relay/electrical acceptance, 150 power cuts and 30-device/24-hour soak are NOT TESTED.

## 9. Next exact actions

1. HARDWARE refreshes #382 PR description to source/test `5c2790dd` and refreshes #177's source pin to active v0.6 `2fbd2475`; keep deny-only.
2. CORE and QA resolve the authenticated/versioned `config_revision` producer/consumer contract without decoy fields or weakened assertions.
3. COE integration owner corrects 46/15 summary, voucher row, two stale map hashes and destination branch pin, then obtains non-cancelled exact-head CI before any staging review.
4. Registry custodian supplies authorized private v11 and newer corrections; repo administrator verifies effective branch protections.
5. MASTER obtains a network-enabled non-Codex checkout and runs its actual verifier and Python suite.

**PRODUCTION NO-GO.** Independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain mandatory. No merge, release, signing, secret provisioning, flashing, real payment operation, financial migration or customer cutover occurred.

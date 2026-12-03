# PHX-MASTER UTC06 — exact-head role CI and COE #26 provenance audit

**Run date:** 2026-11-29, UTC06  
**Role:** PHX-MASTER — coordination, architecture/interface contracts, migration provenance and integration matrices only.  
**Execution constraint:** Strict NO CODEX. No Codex app, CLI, API, agent or workflow was used.

## 1. Starting refs and ownership

| Ref | Exact SHA / state |
|---|---|
| Experiments default branch `main` | `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` |
| Named development branch `blazepwifi-v0.5.3-development` | `aad3aade72c1156eecba1fed30907c6d0283b2c5` |
| Active v0.6 comparison branch | `2fbd2475e9f54878c316fa7cea2f228386b0e859` |
| PHX-MASTER branch before this update | `9856f5552eec400aed931161b93ed3bcc15fb36b` |
| COE default branch `main` | `a6513ab4412b4c014eee2863e45cbe32d06cb243` |
| COE integration PR #26 | `b382d233ff06c8791b1028bed3c617cc7b670d12` |

There is no literal branch named `development`; the named v0.5.3 development branch above is the live development reference.

PR #288 remains OPEN / DRAFT / UNMERGED. It has 292 changed paths, all under `coordination/phoenix/`. Its base is `main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b`; current main is one commit ahead of that base. The PR compares 760 commits ahead / 1 behind current main. No rebase, merge, base change or force-push was performed.

`OWNERSHIP_ROUTES.json` remains blob `e4db324315a1b3543fec17a148fbf960170fcb29`: 11 routes, `DRAFT_REVIEW_ONLY`; PHX-MASTER source is `coordination/phoenix/`, target remains null. Its `source_ref` is historical `f4e8a891`, not current main. The manifest was not changed because the canonical private registry and newer corrections were unavailable.

## 2. HARDWARE #381 — current exact-head CI

PR #381 is OPEN / DRAFT / UNMERGED, a child of #354@ `fc842342596786e072630179acfbbc4feeb2ba02`.

- Current docs/PR head: `f734bee84a526c38013f1a38903dd44942d4a80d`.
- Current source/test head: `82e5eadd4508939d43a98ee637b75ad2ae3eb307`.
- The source/test commit changes only `poll_preflight_inhibit_lab_cases.py`: it fixes a macro-injection fixture to use an actual newline rather than a literal backslash-n. It does not change either production `.ino` sketch.

| Workflow | Exact run | Result |
|---|---:|---|
| Poll Intake Deny | [46234447597](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46234447597) | PASS |
| Mbed TLS 3/4 | [46234447587](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46234447587) | 3/3 PASS |
| Native Synthetic Journal | [46234447603](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46234447603) | FAIL — PAY-0745 |
| Full build | [46234447600](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46234447600) | FAIL — controller contract |

The latest Full run's HND-0700 and CI-0701 jobs PASS. All 14/14 target/platform jobs, including ESP8266, ESP32, Android and x86_64, PASS. The earlier ledger-freshness and x86 package-retrieval blockers are therefore cleared at this docs head. The `validate` job fails at `tests/controllers.sh:21`, which requires `config_revision`; simulation, update bundle, signing and publication stages are skipped.

The Native run fails at `tests/v060_vendo_sequence_contract.py:20`, which requires both `clearPending(true)` and `clearPending(false)` callsites. Exact source inspection shows both candidate sketches have zero `config_revision` occurrences and zero such clearPending callsites. The active v0.6 comparison sketches have one `config_revision`, one true callsite and one false callsite per board. These are unresolved producer/consumer and deny-only/disposition contract mismatches. QA owns assertion semantics; CORE/HARDWARE own producer and firmware semantics. Do not add dummy calls or weaken QA checks to manufacture a pass.

The #381 PR description still references older docs/source pins (90420318 / 71f64b73), and the latest P0 #177 checkpoint remains UTC05. HARDWARE must refresh its PR description and #177 pointer to the current f734bee / 82e5eadd refs and exact run IDs. Master did not edit Hardware-owned files.

## 3. Other live role PRs and CI

| Role / PR | Exact head | Exact-head evidence |
|---|---|---|
| CORE #252 | `c82705f2` | Build #42698139210 PASS; CORE remains owner-only |
| RENTAL #289 | `68928774` | Build #43653329229 and native-auth #43653329235 PASS |
| RENTAL #328 | `10fc200b` | Build #45622918468 FAIL; API21/23, native-auth/recovery and APK identity checks PASS |
| PISONET #255 | `d01fd164` | Windows Release #42462978704 PASS |
| QA #290 | `5c29d159` | Windows synthetic #43633486963 PASS |
| QA #292 | `75a3f66d` | No exact-head workflow result |
| RELEASE #291 | `bf339a76` | No exact-head workflow result; mergeable=false |
| COE RELEASE #35 | `bc57ba8e` | Case-collision PASS; sandbox and Hardware/Shared FAIL |
| COE CORE #45 | `9d76a134` | Overlay/Shell and case-collision PASS |
| COE INTERCON #49 | `aeb8ff11` | Stage 5.1 and case-collision PASS; Hardware/Shared FAIL |

CORE was read-only. The separate production-continuation automation remains a distinct owner lane; no parallel CORE worker or CORE source edit was started.

## 4. COE #26 — exact-tree migration provenance

The frozen intake pins Experiments source commit `6d4c9b487af4d768c4d7627654d119417fcc6e00`, not current Experiments main. Both recursive trees were complete and non-truncated.

| Tree / comparison | Result |
|---|---:|
| Pinned source tree | 2,391 entries |
| Current Experiments main tree | 2,341 entries |
| COE #26 candidate tree | 286 entries |
| Pinned source PisoWiFi rootfs | 61 files |
| Destination PisoWiFi rootfs | 62 files |

All 61 intake runtime rows resolve to the exact source and destination blobs and modes. Actual classification is 46 byte-identical / 15 derived, while `SOURCE_INTAKE.json` summary says 47 / 14. The destination has one extra unmapped runtime diagnostic, `openwrt/rootfs/usr/sbin/blaze-appliance-diag`. Comparing the pinned 61-file source rootfs with current Experiments main gives 33 same, 20 different and 8 absent; the pinned source is historical, not current-main authority.

Test provenance:
- Four original tests: 4/4 source blobs, destination blobs and modes match the intake.
- Fifteen derived tests: 15/15 destination blobs match the intake.
- `MIGRATION_MAP.md` lists 18 of 19 tests. It omits `tests/voucher_txn_journal.sh`.
- The map's `run_focus.sh` hash is `fa1f4f2c...`, while the actual destination blob is `2b7b861e...`.
- The map's `member_txn_journal.sh` hash is `01dc9c65...`, while the actual destination blob is `d04df3c6...`.

Licensing:
- Four scoped PisoWiFi LICENSE/NOTICE artifacts (first-party PisoWiFi LICENSE, QRCode LICENSE, TailAdmin LICENSE and TailAdmin NOTICE) match exact blobs and modes.
- The source repository root `NOTICE.md` has no COE root counterpart.
- Additional source-only license files exist under the Android launcher, jsqr test vendor and UI vendor trees; they are outside this PisoWiFi rootfs intake and are not claimed as imported. No repository-wide licensing-completeness conclusion is made.

The intake/map still pin destination branch `feature/pisowifi-cleanup-stabilization`, while live PR #26 uses `integration/ecosystem-nonproprietary-candidate-20261111`. All five candidate workflows are CANCELLED. No staging, copy, move, overwrite, cherry-pick, rebase, retarget or destination write occurred. COE #26 remains FROZEN.

## 5. Master structural and governance checks

- `OWNERSHIP_ROUTES.json`: schema valid, 11 routes, one PHX-MASTER coordination-only route, target null, valid role names.
- `INDEX.md`: initial 290-link scan found three legacy links with a redundant `coordination/phoenix/` prefix; the Master follow-up corrected those paths and added the UTC06 report link. Final index: 291/291 relative Markdown links resolve.
- PR #288: 292/292 current changed paths are under `coordination/phoenix/`.
- Master exact-head PR-triggered CI: no runs returned.
- Experiments and COE ruleset lists: empty. Experiments main, named development, active v0.6 and COE main report `protected=false`.
- CONTROL PLANE #172 OPEN; cleanup #266 OPEN / 0-of-7; P0 #177 OPEN.
- The exact private `BLAZE_PROJECT_REGISTRY_v11_20261027.json` and newer corrections were not found in the accessible Library. The latest accessible registry snapshot is v7; it was not substituted. No Google Drive connector/action is exposed. The AGENTS-linked cloud artifact policy and storage handover could not be fetched through the available GitHub/web surfaces. No private IDs or registry contents were published.
- A non-Codex `git ls-remote` attempt failed because the execution container cannot resolve `github.com`. Master local verifier and repository test suite are NOT RUN; no local checkout is claimed. Physical acceptance is NOT TESTED.

## 6. Next owner actions

1. HARDWARE: refresh PR #381 description and P0 #177 checkpoint to f734bee / 82e5eadd and exact terminal run IDs.
2. CORE / QA / HARDWARE: adjudicate `config_revision` and PAY-0745 semantics without dummy calls or weakened assertions.
3. COE integration owner: correct the 47/14 summary, migration-map test rows/hashes, destination branch pin, and notice/license scope before any staging review.
4. Registry custodian: provide canonical private v11 and newer corrections through an authorized private Drive path.
5. Repository administrator: enable and independently verify branch protection/rulesets and required checks.
6. PHX-MASTER: obtain a network-authorized non-Codex checkout and execute the actual coordination verifier/test suite.

**PRODUCTION NO-GO.** Independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain mandatory. No merge, release, signing, secret provisioning, hardware flashing, physical test, real payment operation, financial migration or customer cutover occurred.

# PHX-MASTER UTC22 — COE #26 live-main import identity, route coverage and license audit

**Updated:** 2026-12-01T22:01:55Z  
**Role:** PHX-MASTER  
**Task:** source-grounded migration-provenance and integration audit  
**Write scope:** `coordination/phoenix/` only  
**Safety:** STRICT NO CODEX · COE remains FROZEN / NO STAGING · PRODUCTION NO-GO

## 1. Exact starting refs

- Experiments default `main`: `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5`
- Legacy development: `blazepwifi-v0.5.3-development@aad3aade72c1156eecba1fed30907c6d0283b2c5`
- Active v0.6 foundation: `blazepwifi-v0.6.0-audit-foundation@2fbd2475e9f54878c316fa7cea2f228386b0e859`
- Master starting HEAD: `phoenix/master-coordination@9d3e159e6cd44342eac316888f60854157b910da`
- Master PR #288: OPEN / DRAFT / UNMERGED, head `9d3e159e6cd44342eac316888f60854157b910da`, base `main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b`, 345 changed paths before this audit.
- Experiments main is one commit ahead of PR #288's base: compare reports only the added path `promp CallerID`; no rebase or retarget was attempted.
- COE default `main`: `a6513ab4412b4c014eee2863e45cbe32d06cb243`
- COE PR #26: OPEN / DRAFT / UNMERGED, branch `integration/ecosystem-nonproprietary-candidate-20261111`, head `b382d233ff06c8791b1028bed3c617cc7b670d12`, base `main@a6513ab4412b4c014eee2863e45cbe32d06cb243`, 205 changed paths.

The current ownership manifest is blob `e4db324315a1b3543fec17a148fbf960170fcb29`, 11 routes, `DRAFT_REVIEW_ONLY`; PHX-MASTER's destination remains null. The source pin is `f4e8a891aed8af86d5fd315d28750a0ac3a7372b`, one commit behind live main. No route, target or owner was changed.

## 2. Read-only exact-tree method

GitHub recursive trees were read at exact commits (neither checkout nor source writes):

- Historical source intake commit `6d4c9b487af4d768c4d7627654d119417fcc6e00`: 2,391 tree entries.
- Current Experiments main `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5`: 2,341 tree entries.
- COE candidate `b382d233ff06c8791b1028bed3c617cc7b670d12`: 286 tree entries.
- PR #26 changed-file list: 205 paths.

Recomputed route coverage against the current 11-route manifest: **102/205 explicitly routed; 103/205 uncovered**. Broad/manual-map and null targets were not treated as copy permission.

## 3. Rootfs identity — correction to the prior 61/61 wording

At the historical source commit named by `SOURCE_INTAKE.json`, mapping `experiment/openwrt/BlazePwifi/openwrt/rootfs/` to `Pisowifi/openwrt/rootfs/` gives:

| Classification | Count |
|---|---:|
| Historical source files | 61 |
| Destination files | 62 |
| Same path + exact blob + mode | 46 |
| Same path, derived blob | 15 |
| Source entries missing at destination | 0 |
| Destination-only files | 1 |
| Mode mismatches | 0 |

The intake's 61 runtime rows themselves classify as **46 `byte_identical` + 15 `derived_cleanup_review_required_real_router_test`**. Its summary instead says 47 identical + 14 derived. The row-level status counts and Git-tree comparison agree with each other; the summary is off by one in each category. Thus “61/61” means every historical source entry has a corresponding destination path, **not** 61 identical blobs. Previous Master wording that implied 61 byte-identical files is corrected here.

Against *current* Experiments main, the same rootfs mapping is materially different:

| Classification | Count |
|---|---:|
| Current-main source files | 53 |
| Destination files | 62 |
| Exact blob + mode | 25 |
| Derived blob | 28 |
| Missing source paths | 0 |
| Destination-only paths | 9 |

This is a source-lineage difference, not an import acceptance result. The historical intake commit `6d4c9b48` is in divergent history from current main; the compare API reports the refs as diverged. Do not use the historical 61-file result as proof of equivalence to current main.

## 4. Other route and test identities

The following counts use the historical intake source commit and exact COE candidate head, except where explicitly labelled current-main:

| Manifest route | Source files | Destination files | Exact | Derived | Missing source | Destination-only |
|---|---:|---:|---:|---:|---:|---:|
| QA PisoWiFi tests | 149 | 19 | 2 | 2 | 145 | 15 |
| Rental Android | 983 | 8 | 0 | 0 | 983 | 8 |
| Rental standalone server | 12 | 4 | 0 | 1 | 11 | 3 |
| Pisonet SoftTimer | 44 | 47 | 16 | 9 | 19 | 22 |

The current-main QA test route is 38 source files vs 19 destination files (1 exact, 3 derived, 34 missing, 15 destination-only); this differs from the historical 149-file intake tree. The intake's original test list maps only four rows (two exact, two derived); 145 historical source-only tests have no per-file disposition. Its 15 destination-derived tests remain 11 NOT_RUN / 4 PENDING_CI_RUN.

The Android route is not a byte-preserving move: the 983 source files under `experiment/openwrt/BlazePwifi/android/` do not map to the eight differently structured files under `Rental/android/`. Treat this as an owner-reviewed reimplementation/lineage gap, not a recursive copy task.

Current-main Hardware route comparisons also show only 1 derived match and 2 missing source files for each of ESP32 and ESP8266; no exact source/destination identity is established for those paths.

## 5. License and notice provenance

At the historical source commit, 10 source license/notice paths were identified:

- **Exact destination matches (4):** PisoWiFi root `LICENSE`; rootfs QRCode `LICENSE`; rootfs TailAdmin `LICENSE`; rootfs TailAdmin `NOTICE.md`.
- **Missing destination files (5):** Android Launcher `LICENSE`; Android Launcher `assets/license.html`; jsQR 1.4.0 test-vendor `LICENSE`; UI QRCode `LICENSE`; UI Tabler `LICENSE`.
- **Unrouted (1):** source repository-root `NOTICE.md`; its destination applicability/path needs owner/legal disposition.

The five missing license/notice files are blockers. No license file was copied or modified.

## 6. Intake, branch and readiness contradictions

The current candidate's `Pisowifi/SOURCE_INTAKE.json` blob is `1b9018ff944f7f673934d0fc2a97e0a0090d3f5f`:

- Intake source commit: `6d4c9b487af4d768c4d7627654d119417fcc6e00`.
- Intake destination branch: `feature/pisowifi-cleanup-stabilization`; current PR #26 head branch is instead `integration/ecosystem-nonproprietary-candidate-20261111`.
- Intake summary: 47 byte-identical / 14 derived; runtime rows: 46 / 15.
- `source_admission_complete=false`, `full_ci_tested=false`, `hardware_tested=false`, `release_authorized=false`.

The candidate `docs/migration/MIGRATION_PLAN.md` still calls G1/G2 resolved/removed and labels the software “95%” release-ready. Those claims are not admission evidence and conflict with the explicit intake flags and current CI. They must not override the source, license, test, CI or owner gates.

All five exact-head COE workflows at PR #26 head are CANCELLED: Standalone CI #43096752563, Hardware CI #43096752800, PisoWiFi CI #43096752557, case-collision #43096752609, and Pisonet CI #43096752632. No destination acceptance CI is established.

## 7. Current role CI and ownership

- CORE #252 `c82705f2`: Build #42698139210 PASS. CORE branch and source were not touched.
- RENTAL #289 `68928774`: Build #43653329229 PASS; native-auth #43653329235 PASS.
- RENTAL #328 `10fc200b`: Build #45622918468 FAIL; API21/23 #45622918364, native-auth #45622918551 and APK identity #45622918340 PASS.
- PISONET #255 `d01fd164`: Windows Release #42462978704 PASS; physical COM NOT TESTED.
- HARDWARE #389 `32547c0c`: Poll #46611649964 and Native #46611649801 PASS; Full #46611650243 FAIL.
- HARDWARE #392 `c108f2c5`: Poll #46649965241 and Native #46649965291 PASS; Full #46649965459 FAIL.
- HARDWARE #393 `da107d04`: Poll #46698887372 and Native #46698887817 PASS; Full #46698887322 FAIL.
- HARDWARE #394 `e7392f47`: Poll #46673625253 PASS; Full #46673624995 FAIL; its base metadata `4ea9fe92` differs from current #393 head `da107d04`, and mergeable=false.
- HARDWARE #395 docs head `77916b8b`, source/test `a2e9133d`: latest Poll #46753697597 attempt 3 is PASS 3/3 (exact-source and both ESP32 PSA versions); earlier package HTTP 500 attempt is superseded. Full #46753697706 is terminal FAIL at Controller protocol parity step 14, while all 14/14 target/platform jobs PASS; downstream update/simulation/sign/release/publication jobs are skipped. #177 has current handover evidence; PR #395 body remains stale at UTC20 and HARDWARE owns refreshing it.
- QA #290 `5c29d159`: Windows synthetic #43633486963 PASS; native COM lab NOT INVOKED.
- QA #292 `75a3f66d`: no exact-head workflow run returned.
- RELEASE #291 `bf339a76`: no exact-head workflow run returned; mergeable=false.
- PR #387 remains excluded because its own description identifies it as a Codex review submission; strict NO CODEX means no execution, porting or adoption.

QA owns deny-only Controller parity semantics; CORE owns any future authenticated revision producer and golden vectors; HARDWARE owns its source, handover and PR description. No subsystem source branch was edited.

## 8. Governance, access and execution limits

- Cleanup #266 remains OPEN / 0-of-7 accepted; the Master checkbox stays unchecked because the wider duplicate/dead-code cleanup inventory is incomplete.
- Rulesets endpoint returned an empty list; classic branch-protection read returned 403. Effective branch protection remains UNKNOWN.
- The automation inventory shows enabled `Blaze Hourly Production Development` is PHX-HARDWARE. The exact title `Blaze Production Continuation` was not surfaced. CORE remains owner-reserved and untouched; no inference or competing CORE work was performed.
- The requested private Drive `BLAZE_PROJECT_REGISTRY_v11_20261027.json` and newer corrections remain NOT_RECOVERED. The file Library search found older v3-v7 snapshots only; no Google Drive read connector was exposed. No older snapshot was substituted and no private IDs/content were published.
- Master GitHub Actions: no run returned for starting HEAD. Local Master Python suite and `py_compile` were NOT RUN in this pass. The tree/path/blob/license calculations above are read-only GitHub API inspection, not project tests or CI.
- `AGENTS.md`, uploaded master prompt, README_FIRST and BLAZE-COMMS/1 protocol were read. The registry/Drive readback requirement remains BLOCKED by access.

## 9. Disposition and next exact actions

**COE #26 remains FROZEN / NO STAGING.** No file was copied, staged, moved, overwritten or cherry-picked. Do not update the source pin or expand routes until the COE owner resolves the intake source commit/branch mismatch, per-file identity map, 46/15 summary correction, Android lineage, 103 uncovered candidate paths, five missing licenses, root NOTICE disposition, all 145 test dispositions and exact-head CI.

1. COE owner: publish a corrected intake at the actual candidate head with per-file source/destination paths, blob SHAs, modes, license dispositions, test identity/status and source-lineage rationale.
2. QA: resolve Controller deny-only parity without weakening negative assertions.
3. HARDWARE: refresh PR #395's stale body to current head and terminal Poll/Full evidence.
4. CORE: separately own the authenticated revision producer contract; no CORE source was changed by Master.
5. Registry custodian: provide authorized v11 and newer corrections through an accessible Drive read path.
6. Repository administrator: verify effective branch protection and assign/accept the seven cleanup tracks.

No merge, release, flash, secrets, real payments, physical tests, financial migration or customer cutover occurred.

**PRODUCTION NO-GO** remains mandatory until independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates are independently evidenced.

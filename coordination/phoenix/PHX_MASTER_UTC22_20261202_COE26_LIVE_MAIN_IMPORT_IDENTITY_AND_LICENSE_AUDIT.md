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

## UTC22 in-hour cross-role path/ownership collision audit — 2026-12-01T22:40:56Z

### Scope and method

Read current changed-file lists for 15 open draft role PRs: #238, #240, #248, #252, #255, #289, #328, #389, #392, #393, #394, #395, #290, #292 and #291. This was a read-only GitHub PR-path audit; no source branch was checked out, modified, rebased, merged or staged.

### Three shared handover files — exact head blob identities

All six role groups (CORE, RENTAL, PISONET, QA, RELEASE, HARDWARE) modify each of these paths. Each of the 18 observed role/path blob IDs is distinct:

| Role / PR | PR head | `PROJECT_HANDOVER.md` blob | `CURRENT_STATE.md` blob | `CHANGE_LEDGER.md` blob |
|---|---|---|---|---|
| CORE #252 | `c82705f2de865c89ab733b10efa84f26f56a5cc4` | `72e8e487d333a9488f77c2c3e68652d1a650ff85` | `72c38aeb93377f3aedb758c91d670ff1150e87bd` | `df50981c1596838b1abf544e94f68e89ad556b7d` |
| RENTAL #289 | `68928774d0d7cf65adb26bc6b54199a3159d066c` | `936b82d2593eb154e67225a4e2ed14776528fd3c` | `4211988f9649e2b81827777abfadebd14f0ab45a` | `9d276a4d67deaa886722369a1f528bef46e5515e` |
| PISONET #255 | `d01fd1642c105b3b0f6cd3343d1c9b67291f6e09` | `d3e66608280644af8c42635168a7e27c8fba8f31` | `47e07b7c0e06766d0d4ebb18bc13bfb274adfe22` | `02963d32018ea09ad2a6a5a95b487de1f65ff4f2` |
| QA #290 | `5c29d15994cee1279058f1eca12f2a3180704292` | `83db03cf387f280ba2d595ff6e9d58ffa23417c5` | `73b9d1d6acbd8b58c13f2d1b9d17512c392f444a` | `3180e1a93c852e5c983f947e8ca45a897df0479f` |
| RELEASE #291 | `bf339a76964a1abe2412fac45392fe06a8e66418` | `f1a2bb4c87c02b69c4b5438b9471e5b7ea1ee0ab` | `85dd3c1e9254d947c4e75daaeaf3351ef3e105e3` | `e5f4c1a6d44182132a295ace44c6d45b76e8e7a6` |
| HARDWARE #395 | `77916b8bf9dee9036e4f7f7b4106a4b8c2cb3ab8` | `0e4959c5f71a527097fd99e4b0ace7b935156dc4` | `a5656b47ebb53ddac72d245b0a1da17cd41dd70e` | `0d38caa48c93f4cf34e16f3667cd1772b1cf308c` |

This is confirmed divergent content at exact role heads, not proof of an unresolvable merge conflict: branches may contain append-only checkpoints on different bases. It is nevertheless a shared merge-surface risk and must not be resolved by copying a stale whole file over another role's history.

### Additional cross-role code/workflow overlaps

| PRs | Shared paths | Source-grounded change evidence | Required owner action |
|---|---|---|---|
| PISONET #238 + RELEASE #291 | `.github/workflows/blazepisonet-softtimer-release.yml` | #238 adds a push-to-main condition for candidate artifact upload; #291 changes workflow permissions, pinned checkout/setup-dotnet actions, signing conditions and publisher-mock tests | PISONET + RELEASE review same workflow diff |
| RENTAL #240 + RELEASE #291 | `.github/workflows/blazepwifi-build.yml` | #240 adds `assembleAospDebugAndroidTest`; #291 adds release path triggers, immutable action pins, concurrency controls and release checks | RENTAL + RELEASE review same workflow diff |
| PISONET #255 + QA #290 | `NativePulseCaptureCases.cs`, `Program.cs` | QA #290 base is PISONET #255 exact head `d01fd164...`; QA changes the same source-linked native COM test harness files | Keep QA overlay pinned to #255 and obtain PISONET source-owner review |

The HARDWARE stack also shares handover/workflow paths across #389 → #392 → #393 → #395; these are same-role stacked changes, not six independent owners. #394 is separate: PR base metadata says `4ea9fe9233f8a7ee51cece32b1dd779a0bba9e74`, while the named base branch currently points at #393 `da107d04c9606e420624e1b5e9bce22b8ad7389d`; GitHub reports #394 `mergeable=false`. HARDWARE owns its base reconciliation; MASTER does not restack it.

### Exact-head role CI re-read

| Role / PR | Exact head | Observed exact-head result |
|---|---|---|
| CORE #252 | `c82705f2de865c89ab733b10efa84f26f56a5cc4` | Build [#42698139210](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42698139210) PASS |
| RENTAL #289 | `68928774d0d7cf65adb26bc6b54199a3159d066c` | Build [#43653329229](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329229) + native-auth [#43653329235](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329235) PASS |
| RENTAL #328 | `10fc200b6dbf470a95e679d3acc58aff4ab2a67f` | Build [#45622918468](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918468) FAIL; API21/23 [#45622918364](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918364), native-auth [#45622918551](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918551), APK identity [#45622918340](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918340) PASS |
| PISONET #255 | `d01fd1642c105b3b0f6cd3343d1c9b67291f6e09` | Windows Release [#42462978704](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42462978704) PASS; physical COM NOT TESTED |
| HARDWARE #389 | `32547c0ca8d5d64894df95423edcbd19878528f6` | Poll [#46611649964](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46611649964) + Native [#46611649801](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46611649801) PASS; Full [#46611650243](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46611650243) FAIL |
| HARDWARE #392 | `c108f2c536eeeb2d14f08f92dfc0b2697e06dc8e` | Poll [#46649965241](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46649965241) + Native [#46649965291](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46649965291) PASS; Full [#46649965459](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46649965459) FAIL |
| HARDWARE #393 | `da107d04c9606e420624e1b5e9bce22b8ad7389d` | Poll [#46698887372](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46698887372) + Native [#46698887817](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46698887817) PASS; Full [#46698887322](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46698887322) FAIL |
| HARDWARE #394 | `e7392f47040bf16bfee1668c7eafd081afad7cdf` | Poll [#46673625253](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46673625253) PASS; Full [#46673624995](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46673624995) FAIL; mergeable=false |
| HARDWARE #395 | `77916b8bf9dee9036e4f7f7b4106a4b8c2cb3ab8` | Poll [#46753697597](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46753697597) PASS 3/3; Full [#46753697706](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46753697706) FAIL at Controller parity step 14 after 14/14 target/platform builds PASS |
| QA #290 | `5c29d15994cee1279058f1eca12f2a3180704292` | Synthetic Windows Release [#43633486963](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43633486963) PASS; native COM lab NOT INVOKED |
| QA #292 | `75a3f66d9563e38a0a48b9cf487b0b057a91ea96` | No exact-head workflow run returned |
| RELEASE #291 | `bf339a76964a1abe2412fac45392fe06a8e66418` | No exact-head workflow run returned; mergeable=false |

### Owner routing and next actions

- All shared handover file updates remain with the originating role. Require append-only, role-labeled entries and exact base/head blob reconciliation before integration.
- PISONET and RELEASE must review the shared SoftTimer release workflow diff together.
- RENTAL and RELEASE must review the shared BlazePwifi build workflow diff together.
- QA and PISONET must preserve the exact source anchor for #290 and independently review the test-only overlap.
- HARDWARE must reconcile #394 base metadata and refresh #395's stale PR description; QA still owns deny-only controller parity.
- Cleanup #266 remains OPEN / 0-of-7; the Master checklist stays unchecked because this is not a full duplicate/dead-code inventory.

### Coordination and safety

- Experiments main `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5`; legacy development `blazepwifi-v0.5.3-development@aad3aade72c1156eecba1fed30907c6d0283b2c5`; active v0.6 `blazepwifi-v0.6.0-audit-foundation@2fbd2475e9f54878c316fa7cea2f228386b0e859`; Master start `274b8144adae6e624514747281281f7a22bc4397`.
- COE main `a6513ab4412b4c014eee2863e45cbe32d06cb243`; COE #26 `b382d233ff06c8791b1028bed3c617cc7b670d12`. Its five exact-head workflows are CANCELLED; 102/205 routes explicit, 103 uncovered. No destination staging.
- `OWNERSHIP_ROUTES.json` blob `e4db324315a1b3543fec17a148fbf960170fcb29` remains 11 routes / DRAFT_REVIEW_ONLY / Master target null; source_ref f4e8a891 remains stale versus live main 6be5d19b.
- The private Drive registry v11 and newer corrections were not found in Library; no Google Drive read connector was available. Older registry v3–v6 files were not substituted. Cloud artifact policy/handover files linked from AGENTS.md were not readable through the current GitHub connector. Branch rulesets list empty; classic branch protection returns 403, so effective protection UNKNOWN.
- Automation inventory surfaced a separate enabled `Blaze Hourly Production Development` whose prompt identifies PHX-HARDWARE. The exact title `Blaze Production Continuation` was not returned by inventory. CORE remains reserved and untouched; no automation was modified.
- Strict NO CODEX. No source-owner branch, subsystem workflow, COE destination, payment system, secret, hardware device or production release was changed.

**Disposition:** verified shared-path collision audit; Master test smoke only; no full repository test suite or Master Actions run; COE #26 FROZEN / NO STAGING; PRODUCTION NO-GO.


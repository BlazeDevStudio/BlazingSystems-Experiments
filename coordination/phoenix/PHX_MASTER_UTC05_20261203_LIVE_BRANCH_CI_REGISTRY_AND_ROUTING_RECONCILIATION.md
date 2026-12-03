# PHX-MASTER UTC05 — live branch, routing, role-CI and registry reconciliation

**Observed:** 2026-12-03T05:35:45Z  
**Role:** PHX-MASTER — coordination/architecture/integration provenance only  
**Policy:** strict NO CODEX; no subsystem source ownership assumed.

## 1. Exact repository refs

| Ref | Exact commit |
|---|---|
| Experiments `main` | `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` |
| Legacy development `blazepwifi-v0.5.3-development` | `aad3aade72c1156eecba1fed30907c6d0283b2c5` |
| Active v0.6 `blazepwifi-v0.6.0-audit-foundation` | `2fbd2475e9f54878c316fa7cea2f228386b0e859` |
| Master `phoenix/master-coordination` (starting head) | `2ddff61806a4628381472d63bf279c64301192f1` |
| COE `main` | `a6513ab4412b4c014eee2863e45cbe32d06cb243` |
| COE PR #26 candidate | `b382d233ff06c8791b1028bed3c617cc7b670d12` |

Experiments PR #288 is OPEN / DRAFT, head equals the starting Master branch head, base `main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b`, 378 changed paths. The complete changed-filename listing contains **378/378 paths under `coordination/phoenix/`**; no subsystem source path is in this PR. No rebase or retarget was performed.

A fresh GitHub compare confirms PR #288 base is one commit behind live main: exactly one added root file, `promp CallerID` (+943 lines); zero modified/deleted files. This does not require a rebase and no rebase was performed.

## 2. Ownership routing manifest

Re-read `coordination/phoenix/OWNERSHIP_ROUTES.json`, blob `503c7290844820d0fe9153c02d69999b438553b5`, and `REPOSITORY_ROUTING.md`, blob `6b196246453185cea1314b54ce9b270f2cb73d17`.

Manifest facts:
- 11 routes; seven registered PHX roles.
- `source_ref` is current Experiments main `6be5d19b...`.
- COE candidate remains separately pinned at `b382d233...`.
- Status remains `DRAFT_REVIEW_ONLY`.
- PHX-MASTER target is null.
- Broad Rental route explicitly has `copy_permitted:false` and requires manual per-file mapping.
- No route authorizes recursive copying or migration.

No destination staging, file move, copy, overwrite, cherry-pick or integration write occurred.

## 3. Current role PR heads and exact-head CI

These are current PR heads queried during this activation; CI rows are the runs returned for those exact head SHAs. PASS means that named workflow passed, not that the role is production accepted.

| Role / PR | Exact head | Returned exact-head CI |
|---|---|---|
| CORE #252 | `c82705f2de865c89ab733b10efa84f26f56a5cc4` | Build PASS [#42698139210](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42698139210) |
| RENTAL #289 | `68928774d0d7cf65adb26bc6b54199a3159d066c` | Build PASS [#43653329229](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329229); native-auth instrumentation PASS [#43653329235](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329235) |
| RENTAL #328 | `10fc200b6dbf470a95e679d3acc58aff4ab2a67f` | Build FAIL [#45622918468](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918468); API21/23 smoke, native-auth recovery instrumentation and APK identity focused gates PASS |
| PISONET #255 | `d01fd1642c105b3b0f6cd3343d1c9b67291f6e09` | Windows Release PASS [#42462978704](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42462978704); not physical COM acceptance |
| HARDWARE #254 | `aeade756a10894e1d653be2584190bbf9a4388f2` | Build, Mbed TLS compatibility, native synthetic and controller-header focused workflows PASS |
| HARDWARE #283 | `4dd0b01bf04cf80aec6d4dd6fc93b2fdc633da30` | Build FAIL [#45057637196](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45057637196); quarantine append/readback focused gate PASS |
| HARDWARE #383 | `47dd4c91a68a5184b9ba0daccb391a34965cd4dd` | Build FAIL [#46312937554](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46312937554); native synthetic and Poll focused gates PASS |
| HARDWARE #395 | `e9d6497cda49f7d7c49cda391a3d4dfc8737acd2` | Build FAIL [#46773226282](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46773226282); Poll focused gate PASS |
| HARDWARE #400 | `169f4981b9435ccaca5be25c1e68254103ead1fd` | Poll PASS [#46990152310](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46990152310); Native synthetic PASS / LAB only [#46990152443](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46990152443); Full FAIL [#46990152379](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46990152379) |
| QA #290 | `5c29d15994cee1279058f1eca12f2a3180704292` | Windows Release / synthetic gate PASS [#43633486963](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43633486963) |
| QA #292 | `75a3f66d9563e38a0a48b9cf487b0b057a91ea96` | No exact-head workflow run returned |
| RELEASE #291 | `bf339a76964a1abe2412fac45392fe06a8e66418` | No exact-head workflow run returned |

### HARDWARE #400 Full failure details

Run #46990152379 is terminal failure. Job `validate` (143854794569) failed step 14, **Controller protocol parity**. ESP8266, ESP32, Android and all 14/14 target/platform jobs passed. Downstream browser/ESP/x86/Orange Pi simulations, update bundle, signing handoff, candidate and publication jobs were skipped.

The previous Master source comparison remains relevant: active v0.6 `tests/controllers.sh` asserts a `config_revision` consumer token; the #400 candidate sketches intentionally remain deny-only and omit that consumer. This lexical mismatch is not proof of semantic protocol compatibility. CORE owns authenticated response semantics and golden vectors; QA owns independent semantic/negative parity tests; HARDWARE owns its consumers and reruns. MASTER did not alter their branches.

## 4. COE #26 integration status

Live PR #26 remains OPEN / DRAFT, candidate `b382d233ff06c8791b1028bed3c617cc7b670d12`, base `a6513ab4412b4c014eee2863e45cbe32d06cb243`, 205 changed files. It is **FROZEN / NO STAGING**. Prior exact-tree/import/license/test provenance findings are carried forward; this activation did not claim a new full recursive source/destination comparison. No destination write occurred.

## 5. Cleanup, private registry and automation ownership

- Cleanup issue #266 remains OPEN. Master canonical/duplicate/dead-code inventory is incomplete; no cleanup completion is claimed.
- Library title/content search and Library metadata inventory did not return the canonical private `BLAZE_PROJECT_REGISTRY_v11_20261027.json` or a newer correction. Older registry snapshots and the November checkpoint are not substitutes. The private registry is **NOT RECOVERED**; no private IDs or registry content are published.
- Automation inventory shows this Phoenix Master task active. The visible `Blaze Hourly Production Development` task is paused; no exact active task titled `Blaze Production Continuation` was returned. Nevertheless CORE remains reserved to the separately designated CORE continuation owner per coordination instructions; Master made no CORE source changes and did not reassign it.

## 6. Execution classification and next actions

- GitHub issue/PR/branch/ref/manifest reads: EXECUTED.
- Exact PR #288 changed-path audit: 378/378 Master coordination paths.
- GitHub Actions: inspected existing exact-head runs; no workflow was triggered.
- Master tests: NOT RUN. No Master-head Actions run was returned.
- Hardware/physical tests: NOT RUN.
- COE destination writes, financial operations, flash, release, merge, rebase, secrets: NOT PERFORMED.

Next:
1. CORE supplies authenticated register/poll response schema, canonical signed bytes and golden vectors.
2. QA independently validates semantic deny/replay/stale/malformed response behavior.
3. HARDWARE updates its own exact-head handover and reruns Full after owner-reviewed changes.
4. COE owners resolve import, license and test identity gaps before any staging proposal.
5. Registry custodian supplies authorized v11 and newer corrections.
6. Administrator verifies effective branch protection.
7. MASTER continues the bounded #266 duplicate/canonical/dead-code inventory without mass moves.

**Production remains NO-GO.** Independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain mandatory.

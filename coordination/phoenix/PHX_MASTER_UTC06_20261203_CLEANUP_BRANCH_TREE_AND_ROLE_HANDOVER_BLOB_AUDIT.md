# PHX-MASTER UTC06 — branch-tree and role handover blob reconciliation

**Observed:** 2026-12-03T06:38Z  
**Role:** PHX-MASTER — coordination, architecture contracts, integration provenance  
**Branch:** `phoenix/master-coordination`  
**Starting PR #288 head:** `e4a75ac73fbd3a2a1325584269213cf33892a135`  
**PR #288 base:** `main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b`  
**Scope:** `coordination/phoenix/` only. No subsystem source or destination files changed.

## Executive result

A fresh recursive Git tree comparison and exact PR-head blob inspection establish two actionable cleanup facts:

1. The three Phoenix source branches are not interchangeable. The legacy development branch is a path-subset of main, while active v0.6 has 217 paths absent from main and 273 absent from legacy development; shared paths also contain divergent blobs.
2. Multiple open role PRs carry different exact blobs for the same aggregate handover files. This is a concrete merge-order and stale-documentation risk, not proof that any file is dead or that one role's copy is canonical.

No moves, renames, deletions, source edits, merges, staging or rebase were performed. The Master cleanup checkbox on issue #266 remains open.

## 1. Exact branch identities and tree comparison

Refs were read from GitHub at the start of this activation. All three recursive tree responses were non-truncated.

| Source ref | Exact commit | Blob paths |
|---|---|---:|
| default `main` | `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` | 1,765 |
| legacy development `blazepwifi-v0.5.3-development` | `aad3aade72c1156eecba1fed30907c6d0283b2c5` | 1,573 |
| active v0.6 `blazepwifi-v0.6.0-audit-foundation` | `2fbd2475e9f54878c316fa7cea2f228386b0e859` | 1,846 |

Counts compare exact path, blob SHA and file mode:

| Pair | Shared paths | Identical | Different blob/mode | Left-only | Right-only |
|---|---:|---:|---:|---:|---:|
| main vs legacy development | 1,573 | 1,542 | 31 | 192 | 0 |
| main vs active v0.6 | 1,629 | 1,542 | 87 | 136 | 217 |
| legacy development vs active v0.6 | 1,573 | 1,495 | 78 | 0 | 273 |

Representative changed paths include the build workflow, `PROJECT_HANDOVER.md`, firmware sketches, OpenWrt configuration, controller/auth/rental/update modules, admin UI and test scripts. These are path-level differences only; no semantic equivalence is inferred.

**Cleanup consequence:** never use main or legacy development as a silent substitute for active v0.6. Any future move must pin the exact source commit and compare the individual source blob, mode, licence and test identity.

## 2. Current role PRs and exact CI

Current open role PR heads were re-read. CI rows below are the workflow runs returned for those exact PR head SHAs, not newly dispatched runs.

| Role / PR | Exact PR head | Exact-head evidence |
|---|---|---|
| CORE #252 | `c82705f2de865c89ab733b10efa84f26f56a5cc4` | [Build #42698139210](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42698139210) PASS |
| RENTAL #289 | `68928774d0d7cf65adb26bc6b54199a3159d066c` | [Build #43653329229](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329229) PASS; [native-auth #43653329235](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329235) PASS |
| RENTAL #328 | `10fc200b6dbf470a95e679d3acc58aff4ab2a67f` | [Build #45622918468](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918468) FAIL; API21/23 #45622918364, native-auth #45622918551 and APK identity #45622918340 PASS |
| PISONET #255 | `d01fd1642c105b3b0f6cd3343d1c9b67291f6e09` | [Windows Release #42462978704](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42462978704) PASS; physical COM remains untested |
| HARDWARE #254 | `aeade756a10894e1d653be2584190bbf9a4388f2` | Build #46876319967, Mbed TLS #46876319693, synthetic journal #46876319729 and controller-header #46876320015 PASS |
| HARDWARE #283 | `4dd0b01bf04cf80aec6d4dd6fc93b2fdc633da30` | [Build #45057637196](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45057637196) FAIL; quarantine #45057637178 PASS |
| HARDWARE #383 | `47dd4c91a68a5184b9ba0daccb391a34965cd4dd` | [Build #46312937554](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46312937554) FAIL; synthetic journal #46312937482 and poll #46312937511 PASS |
| HARDWARE #395 | `e9d6497cda49f7d7c49cda391a3d4dfc8737acd2` | [Build #46773226282](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46773226282) FAIL; poll #46773226289 PASS |
| HARDWARE #398 | `482b48deaeaabcda6b798ea63a2e0ee2e9d2faff` | [Build #46936193581](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46936193581) FAIL; poll #46936193479 PASS |
| HARDWARE #400 | `169f4981b9435ccaca5be25c1e68254103ead1fd` | [Full/build #46990152379](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46990152379) FAIL; [synthetic Native #46990152443](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46990152443) PASS / LAB only; [Poll #46990152310](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46990152310) PASS |
| QA #290 | `5c29d15994cee1279058f1eca12f2a3180704292` | [Windows Release #43633486963](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43633486963) PASS; this is not execution of the native COM lab at this exact head |
| QA #292 | `75a3f66d9563e38a0a48b9cf487b0b057a91ea96` | No exact-head run returned |
| RELEASE #291 | `bf339a76964a1abe2412fac45392fe06a8e66418` | No exact-head run returned |

HARDWARE #400's PR docs head is `169f4981...`; its source/test SHA is `ccb9a2665d55836c151c043ddba38c512fe0720d`. The terminal Full failure is Controller protocol parity step 14. All 14/14 target/platform builds passed; downstream update, simulation, signing, candidate and publication stages were skipped. CORE owns the authenticated register/poll response contract and golden vectors; QA owns independent semantic parity; HARDWARE owns firmware consumers and its rerun. MASTER did not change these sources.

## 3. Cross-role handover path/blob collisions

Changed-file lists show repeated writes to these aggregate handover paths. Exact blob reads at the following current PR heads prove the copies are not byte-identical.

### `experiment/openwrt/BlazePwifi/PROJECT_HANDOVER.md`

| PR / role | PR head | Exact blob |
|---|---|---|
| #252 CORE | `c82705f2...` | `72e8e487d333a9488f77c2c3e68652d1a650ff85` |
| #289 RENTAL | `68928774...` | `936b82d2593eb154e67225a4e2ed14776528fd3c` |
| #255 PISONET | `d01fd164...` | `d3e66608280644af8c42635168a7e27c8fba8f31` |
| #254 HARDWARE | `aeade756...` | `4ccaa8610cb8d0410c21aff8a85ea6dc7b44e659` |
| #383 HARDWARE | `47dd4c91...` | `59422d746db56ed06e280b71f80e8dfd72c6f114` |
| #395 HARDWARE | `e9d6497c...` | `e8cdef4e70697309d1ea1e4aaaa504a97c3760c1` |
| #400 HARDWARE | `169f4981...` | `0af9acebe5aca378e0656fd30e7234435e404e60` |
| #290 QA | `5c29d159...` | `83db03cf387f280ba2d595ff6e9d58ffa23417c5` |

All eight sampled heads contain eight different blobs for this path.

### `docs/handover/CHANGE_LEDGER.md` and `CURRENT_STATE.md`

Four sampled role PRs each contain distinct blobs for both files:

| PR | CHANGE_LEDGER blob | CURRENT_STATE blob |
|---|---|---|
| #252 | `df50981c1596838b1abf544e94f68e89ad556b7d` | `72c38aeb93377f3aedb758c91d670ff1150e87bd` |
| #255 | `02963d32018ea09ad2a6a5a95b487de1f65ff4f2` | `47e07b7c0e06766d0d4ebb18bc13bfb274adfe22` |
| #395 | `3660d252308ee29f54f1efe5a4407f7b9d499fc1` | `3dd2fd714631c1288c1ad3a77f7d82fdeb467a82` |
| #290 | `3180e1a93c852e5c983f947e8ca45a897df0479f` | `73b9d1d6acbd8b58c13f2d1b9d17512c392f444a` |

These are aggregate files being touched by independent role PRs. Some PRs are stacked (for example #328 on #289, #290 on #255, and #400 on #398); therefore path overlap alone is not a merge conflict. Preserve each role's history and compare base ancestry, exact changed hunks, blob and mode before any integration. MASTER will not rewrite subsystem-owned handovers.

## 4. Master and COE integration pins

- Experiments main: `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5`.
- Master PR #288: OPEN / DRAFT / UNMERGED; head `e4a75ac73fbd3a2a1325584269213cf33892a135`; base `f4e8a891aed8af86d5fd315d28750a0ac3a7372b`; 379 changed paths, all under `coordination/phoenix/`.
- Exact compare from PR base to current main is one commit ahead: only root file `promp CallerID` was added (+943 lines); no existing path/blob/mode changed. No rebase is required for this finding.
- Current Master route manifest blob `503c7290844820d0fe9153c02d69999b438553b5`: 11 routes, `DRAFT_REVIEW_ONLY`, Master target null, broad Rental copy forbidden.
- COE main: `a6513ab4412b4c014eee2863e45cbe32d06cb243`.
- COE PR #26: OPEN / DRAFT, candidate `b382d233ff06c8791b1028bed3c617cc7b670d12`, base equals current COE main, 205 changed files. FROZEN / NO STAGING. The previous UTC23 mapped-route comparison remains the last detailed route audit; this activation did not redo its full licence/import/test-tree comparison.
- Private `BLAZE_PROJECT_REGISTRY_v11_20261027.json` and newer corrections were not returned by exact-name Library search. No Google Drive file-read connector was available. Older registry snapshots were not substituted and private registry content was not published.

## 5. Governance and test classification

- Read the uploaded Master prompt, the latest Library `README_FIRST` and `COMMUNICATION_PROTOCOL.md`, repository `AGENTS.md`, current #172/#266, PR #288, routing manifest, Master index, audit summary, architecture contracts, integration matrix and controller-auth contract.
- `README_FIRST` and `COMMUNICATION_PROTOCOL.md` are Library handover files, not present in the current default-branch tree under those names. The AGENTS-referenced Cloud Artifact Policy/Storage Handover links did not return readable file content from the connected GitHub repository.
- Automation inventory shows this Master automation active; `Blaze Hourly Production Development` is paused. No exact active task titled `Blaze Production Continuation` was returned. CORE ownership remains reserved; MASTER did no CORE work.
- Source/tree inspection and CI-log retrieval were executed. Master unit tests were NOT RUN; no Master Actions run was returned. No physical COM/GPIO test, power-cut test or soak test was run.
- No source code, subsystem handover, COE destination, secrets, hardware, payment system or production state changed.

## 6. Next exact actions

1. Continue the complete Master-owned canonical/duplicate/dead-code inventory by exact path, blob, mode, PR ancestry and role owner. Do not classify files dead from tree membership alone.
2. Ask each affected role owner to reconcile its own aggregate handover changes; Master coordinates only.
3. Re-run the exact-head HARDWARE #400 Full suite only after CORE/QA contract closure and HARDWARE's owner-approved update.
4. Recover the canonical private registry v11 and newer corrections through an authorized Drive read path before any route change.
5. Keep COE #26 frozen until exact import completeness, source blobs, legal artifacts, tests and CI are reconciled.
6. Keep production NO-GO until independent signing/anti-rollback, crash-atomic financial state, reversible migration, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized gates have verified evidence.

**Disposition:** useful source-grounded cleanup inventory increment; broader MASTER cleanup remains IN PROGRESS. No move, merge, rebase, release or migration authority granted.

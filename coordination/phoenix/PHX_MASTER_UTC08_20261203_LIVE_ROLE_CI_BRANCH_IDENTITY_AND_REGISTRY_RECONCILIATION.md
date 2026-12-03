# PHX-MASTER UTC08 — live branch, role CI, routing and registry reconciliation

**Timestamp:** 2026-12-03T08:37:00Z  
**Role:** PHX-MASTER — coordination / architecture / integration audit only  
**Strict NO CODEX:** maintained

## Verified repository identities

| Ref | Exact SHA | Notes |
|---|---|---|
| Experiments default `main` | `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` | Repository default branch |
| Legacy development `blazepwifi-v0.5.3-development` | `aad3aade72c1156eecba1fed30907c6d0283b2c5` | No branch literally named `development` was returned |
| Active v0.6 foundation `blazepwifi-v0.6.0-audit-foundation` | `2fbd2475e9f54878c316fa7cea2f228386b0e859` | Separate implementation lineage |
| Master `phoenix/master-coordination` | `16a0c1ea162eae15b98f38f0927419eb58ea769c` | Starting and pre-write head |
| COE default `main` | `a6513ab4412b4c014eee2863e45cbe32d06cb243` | Default branch |
| COE PR #26 candidate | `b382d233ff06c8791b1028bed3c617cc7b670d12` | `integration/ecosystem-nonproprietary-candidate-20261111` |

PR #288 is OPEN / DRAFT / UNMERGED, head `16a0c1ea162eae15b98f38f0927419eb58ea769c`, base `f4e8a891aed8af86d5fd315d28750a0ac3a7372b`. Its 381 changed paths were enumerated; **all 381 are under `coordination/phoenix/`**. No rebase or retarget was made.

## Instructions and routing re-read

- The uploaded `00_MASTER_PROJECT_PHOENIX(1).txt` was read in full (68 lines).
- Latest available `README_FIRST(20261114-191926).md` and `COMMUNICATION_PROTOCOL(20261114-191912).md` were read in full.
- Root `AGENTS.md` was read from the Master branch. It requires private registry/manifest/ledger review, SHA256 readback for artifacts, no disclosure of private Drive identifiers, draft PRs kept draft, and no production/hardware release without independent evidence.
- Exact `coordination/phoenix/OWNERSHIP_ROUTES.json` blob: `503c7290844820d0fe9153c02d69999b438553b5`. It has 11 routes, `DRAFT_REVIEW_ONLY`, Master target null, source pin at Experiments main `6be5d19b...`, and separately pinned COE candidate #26 `b382d233...`. It is not migration authorization.

## Current role PR heads and exact-head pull_request CI

All runs below were retrieved by each PR's current head SHA. A focused pass does not override a failed full build.

| Role / PR | Exact head | Exact-head Actions evidence |
|---|---|---|
| CORE #252 | `c82705f2de865c89ab733b10efa84f26f56a5cc4` | Build #42698139210 PASS |
| HARDWARE #254 | `aeade756a10894e1d653be2584190bbf9a4388f2` | Build #46876319967, Mbed TLS #46876319693, synthetic journal #46876319729, controller header #46876320015 all PASS |
| PISONET #255 | `d01fd1642c105b3b0f6cd3343d1c9b67291f6e09` | Windows Release #42462978704 PASS; not physical COM acceptance |
| HARDWARE #283 | `4dd0b01bf04cf80aec6d4dd6fc93b2fdc633da30` | Build #45057637196 FAIL; synthetic journal #45057637178 PASS |
| RENTAL #289 | `68928774d0d7cf65adb26bc6b54199a3159d066c` | Build #43653329229 and native-auth #43653329235 PASS |
| QA #290 | `5c29d15994cee1279058f1eca12f2a3180704292` | Windows Release #43633486963 PASS; not native COM acceptance |
| RELEASE #291 | `bf339a76964a1abe2412fac45392fe06a8e66418` | No exact-head pull_request runs returned |
| QA #292 | `75a3f66d9563e38a0a48b9cf487b0b057a91ea96` | No exact-head pull_request runs returned |
| RENTAL #328 | `10fc200b6dbf470a95e679d3acc58aff4ab2a67f` | Build #45622918468 FAIL; API21/23 #45622918364, native-auth #45622918551, APK identity #45622918340 PASS |
| HARDWARE #383 | `47dd4c91a68a5184b9ba0daccb391a34965cd4dd` | Build #46312937554 FAIL; synthetic journal #46312937482 and Poll #46312937511 PASS |
| HARDWARE #395 | `e9d6497cda49f7d7c49cda391a3d4dfc8737acd2` | Poll #46773226289 PASS; Build #46773226282 FAIL |
| HARDWARE #398 | `482b48deaeaabcda6b798ea63a2e0ee2e9d2faff` | Poll #46936193479 PASS; Build #46936193581 FAIL |
| HARDWARE #400 | `169f4981b9435ccaca5be25c1e68254103ead1fd` | Poll #46990152310 PASS; synthetic Native #46990152443 PASS / LAB ONLY; Build #46990152379 FAIL |

HARDWARE #400 remains blocked at Controller protocol parity / validation step 14. Its exact-head Poll and synthetic Native results do not clear the Full failure, do not prove physical GPIO/COM behavior, and do not establish financial durability. CORE owns the authenticated response contract/golden vectors; QA owns independent semantic parity; HARDWARE owns firmware consumers and its own branch/PR records. MASTER made no changes to those role paths.

## COE integration and cleanup

COE PR #26 remains OPEN / DRAFT at `b382d233ff06c8791b1028bed3c617cc7b670d12`, based on main `a6513ab4412b4c014eee2863e45cbe32d06cb243`. It remains **FROZEN / NO STAGING**. This activation re-read metadata and branch identities; it did not repeat the full recursive mapped-tree/license/test comparison and does not claim new import completeness.

Cleanup issue #266 remains OPEN. The Master canonical/duplicate/dead-code inventory is incomplete. No source was declared dead based on branch absence; no mass move, rename, deletion or destination write was performed.

## Private registry and automation

The requested private `BLAZE_PROJECT_REGISTRY_v11_20261027.json` and newer corrections were not recovered by exact-title Library search or recursive Library listing. Older registry/checkpoint artifacts are not substitutes. No Google Drive read connector was exposed in this run. Private registry data and IDs were not copied into GitHub.

The automation inventory showed this Master automation active and `Blaze Hourly Production Development` paused; it did not return an enabled exact-title `Blaze Production Continuation`. Regardless, CORE remains reserved to its separate owner: no CORE source work, reassignment or competing worker was started.

## Execution classification

- GitHub issues, PRs, exact branch refs, routing manifest, PR changed paths and exact-head Actions runs: **inspected**.
- Master recursive source-tree comparison: **not rerun**; UTC06 tree counts are historical carry-forward only.
- Master unit tests / local tests: **NOT RUN**.
- Master GitHub Actions: **no new run initiated**.
- COE staging, merge, rebase, release, secrets, payments, firmware flash and physical acceptance: **NOT PERFORMED**.

## Next exact action

Continue the Master-owned cleanup #266 path inventory with exact path/blob/mode and ancestry evidence; classify candidates as canonical / duplicate-same-blob / divergent / owner-review / dead-unproven. Ask subsystem owners for decisions before any source movement. Reconcile the missing private registry through an authorized Drive readback before any artifact creation or migration proposal.

**Production remains NO-GO.** Independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device 24-hour soak, and owner-authorized release gates remain independently required.

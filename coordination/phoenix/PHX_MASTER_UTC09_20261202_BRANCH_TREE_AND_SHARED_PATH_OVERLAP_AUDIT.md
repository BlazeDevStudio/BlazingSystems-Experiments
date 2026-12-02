# PHX-MASTER UTC09 follow-up — exact branch-tree and cross-role path-overlap inventory

**Audit time:** 2026-12-02T09:24:57Z  
**Role:** PHX-MASTER — coordination/phoenix, architecture/interface contracts, migration provenance and integration matrices only.  
**Policy:** Strict NO CODEX. No subsystem source branch or COE destination was modified.

## 1. Exact live refs

| Ref | Exact SHA |
|---|---|
| Experiments default `main` | `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` |
| Legacy development `blazepwifi-v0.5.3-development` | `aad3aade72c1156eecba1fed30907c6d0283b2c5` |
| Active v0.6 `blazepwifi-v0.6.0-audit-foundation` | `2fbd2475e9f54878c316fa7cea2f228386b0e859` |
| Master branch at start | `d7cb75f6c58e3c69606610adc1884f62eaeca3fe` |
| COE main | `a6513ab4412b4c014eee2863e45cbe32d06cb243` |
| COE PR #26 candidate | `b382d233ff06c8791b1028bed3c617cc7b670d12` |

PR #288 was OPEN / DRAFT / UNMERGED at the starting head, base `main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b`. The branch and PR head were rechecked immediately before the write. The base was not rebased or retargeted.

## 2. Exact recursive tree comparison

All Git tree responses were complete (not truncated). Counts below are blob files; path equality is not byte identity.

| Comparison | Left / right files | Shared paths | Identical blob+mode | Different blob or mode | Left only | Right only |
|---|---:|---:|---:|---:|---:|---:|
| Experiments main → active v0.6 | 1,765 / 1,846 | 1,629 | 1,542 | 87 | 136 | 217 |
| Legacy development → active v0.6 | 1,573 / 1,846 | 1,573 | 1,495 | 78 | 0 | 273 |
| COE main → PR #26 | 2 / 207 | 2 | 2 | 0 | 0 | 205 |

**Interpretation:**
- Active v0.6 contains every path in legacy development, but 78 shared paths have different blob/mode identity and 273 paths are additional. This is not a byte-identical branch alias.
- Main and active v0.6 are materially different snapshots: 87 shared paths differ, 136 main-only and 217 v0.6-only. Do not use the default branch as a substitute for the active v0.6 source.
- COE main is structure-only at this exact SHA (two files); PR #26 introduces 205 additional candidate files. This is not evidence that those files are imported, tested or ready to stage.

## 3. Cross-role changed-path overlap

Changed-file lists were fetched for current open role PRs #252, #289, #328, #255, #400, #290, #291, #254 and #283. Exact recursive trees were then read at each head and blob IDs compared.

Three shared aggregate handover paths are changed across multiple roles:

| Shared path | PR heads containing it | Distinct blob identities |
|---|---|---:|
| `experiment/openwrt/BlazePwifi/PROJECT_HANDOVER.md` | #252 CORE, #289/#328 RENTAL, #255 PISONET, #400 HARDWARE, #290 QA, #291 RELEASE, #254 HARDWARE, #283 HARDWARE | 8 |
| `experiment/openwrt/BlazePwifi/docs/handover/CHANGE_LEDGER.md` | #252 CORE, #289/#328 RENTAL, #255 PISONET, #400 HARDWARE, #290 QA, #291 RELEASE, #254 HARDWARE | 7 |
| `experiment/openwrt/BlazePwifi/docs/handover/CURRENT_STATE.md` | #252 CORE, #289/#328 RENTAL, #255 PISONET, #400 HARDWARE, #290 QA, #291 RELEASE, #254 HARDWARE | 7 |

The #289/#328 pair is a same-role stack: both heads have identical blobs for these three aggregate handover files, while their role-specific `PHX_RENTAL_DEBUGGING.md` blobs differ. That is a sequential RENTAL update, not an independent cross-role writer.

The firmware sketches are also present at multiple role branch heads. The ESP32 sketch has four distinct blob identities across the nine inspected PR trees; the ESP8266 sketch also has four. The distinct firmware blobs occur on HARDWARE-owned PRs #400, #254 and #283; the other inspected role branches retain the same baseline blobs.

### Coordination disposition

These are **path collisions and divergent snapshots**, not yet adjudicated semantic conflicts. No single canonical blob is selected by this audit. Before any merge involving the shared handover paths:
1. each PR owner identifies only the role-specific facts introduced by that PR;
2. owners reconcile the aggregate handover files in a deliberate single-writer sequence against the current base;
3. role-specific detail stays in unique role-owned handover files where practical;
4. MASTER records the cross-role result in `coordination/phoenix/` but does not edit subsystem source or handover files.

No automatic merge, conflict resolution, source rewrite or ownership transfer is authorized by this report.

## 4. Exact role PR and CI matrix

| Role / PR | Exact head | Current returned exact-head CI |
|---|---|---|
| CORE #252 | `c82705f2de865c89ab733b10efa84f26f56a5cc4` | Build [42698139210](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42698139210) PASS; CORE left untouched |
| RENTAL #289 | `68928774d0d7cf65adb26bc6b54199a3159d066c` | Build [43653329229](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329229) and native-auth [43653329235](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329235) PASS |
| RENTAL #328 | `10fc200b6dbf470a95e679d3acc58aff4ab2a67f` | Build [45622918468](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918468) FAIL; API [45622918364](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918364), native-auth [45622918551](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918551) and APK identity [45622918340](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918340) PASS |
| PISONET #255 | `d01fd1642c105b3b0f6cd3343d1c9b67291f6e09` | Windows Release [42462978704](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42462978704) PASS; physical COM NOT TESTED |
| HARDWARE #400 | `f2b6bfb364c731cac4b0eabfd8d2c50c6883202a` | Poll [46844091843](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46844091843) PASS 3/3; Native [46844091829](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46844091829) PASS / LAB ONLY; Full [46844091899](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46844091899) FAIL at Controller parity step 14 |
| QA #290 | `5c29d15994cee1279058f1eca12f2a3180704292` | Synthetic [43633486963](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43633486963) PASS; native COM NOT INVOKED |
| QA #292 | `75a3f66d9563e38a0a48b9cf487b0b057a91ea96` | No exact-head run returned; base is stale `b1ca02e2` |
| RELEASE #291 | `bf339a76964a1abe2412fac45392fe06a8e66418` | No exact-head run returned |
| HARDWARE #254 | `4bc1011aa6e130eedb643dd55f4dd8cf54b1bd94` | Controller header [46527107698](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46527107698), SHA256 compatibility [46527107779](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46527107779), Native synthetic [46527107695](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46527107695) LAB ONLY, Build [46527107807](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46527107807): PASS |
| HARDWARE #283 | `4dd0b01bf04cf80aec6d4dd6fc93b2fdc633da30` | Build [45057637196](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45057637196) FAIL; quarantine readback [45057637178](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45057637178) PASS |

These results belong to the listed exact heads only. Synthetic/lab evidence is not physical acceptance. No role branch was modified by MASTER.

## 5. COE #26 migration remains frozen

- Candidate #26: `b382d233ff06c8791b1028bed3c617cc7b670d12`; COE main: `a6513ab4412b4c014eee2863e45cbe32d06cb243`.
- Routing manifest remains `DRAFT_REVIEW_ONLY`, 11 declared routes / 9 eligible routes.
- 102/205 changed paths explicitly covered; 103 uncovered; 0 ambiguous.
- Manifest source pin `f4e8a891` is stale against live Experiments main `6be5d19b`; destination pin matches candidate #26.
- Intake detail 61 rows = 46 byte-identical + 15 derived, while summary still says 47 + 14.
- Source/destination test trees 38/19: 1 identical relative path/blob/mode, 3 same-path differences, 34 source-only and 15 destination-only.
- Five candidate workflows remain CANCELLED.
- No source/destination copy, move, overwrite, staging or route repin.

## 6. Cleanup #266 — MASTER track remains open

This audit advances the requested path-level overlap inventory but does **not** complete the full canonical/duplicate/dead-code review. Tree membership and blob differences alone cannot prove dead code or safe deletion. Build/import references, source callsites, licensing and target behavior remain required before a path can be classified as canonical, duplicate or dead.

**MASTER checkbox stays unchecked.** No mass rename, move, deletion or subsystem source edit occurred.

## 7. Governance, registry and execution limits

- Experiments AGENTS.md, README, latest available README_FIRST and COMMUNICATION_PROTOCOL were re-read. COE AGENTS.md returned 404 on main/candidate.
- The private `BLAZE_PROJECT_REGISTRY_v11_20261027.json` and newer corrections were not retrieved. The Library search did not return v11, and no Google Drive read connector was exposed. Older registry snapshots were not substituted; no private registry data was published.
- Branch API metadata reported `protected=false` on inspected refs; effective branch/ruleset protection remains unverified.
- Recursive tree reads, PR changed-file reads, exact blob comparisons and role CI lookups were executed. The in-memory audit JSON passed parse and count invariants.
- Master repository test suite NOT RUN; no Actions run was returned for the starting Master head. No new workflow was dispatched.
- No hardware, payment, secret, release or production operation occurred.

## 8. Next actions

1. Role owners of #252, #289, #255, #400, #290 and #291 must reconcile their own divergent shared handover snapshots before any merge that touches those paths. HARDWARE owns #254/#283 firmware conflicts; RENTAL owns #289/#328 role-specific debugging changes.
2. QA #292 owner must refresh its stale base and provide exact-head CI before review.
3. COE integration owner must resolve route gaps, stale source pin, intake mismatch, test identities and full license/import review before any staging proposal.
4. CORE/QA/HARDWARE continue the controller contract/parity sequence without weakening the deny-only gate.
5. Registry custodian must provide authorized access to v11 and newer corrections; repository administrator must verify effective branch protection.
6. MASTER continues the remaining path-level canonical/duplicate/dead-code inventory and keeps cleanup #266 open.

**PRODUCTION NO-GO:** independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain unverified.

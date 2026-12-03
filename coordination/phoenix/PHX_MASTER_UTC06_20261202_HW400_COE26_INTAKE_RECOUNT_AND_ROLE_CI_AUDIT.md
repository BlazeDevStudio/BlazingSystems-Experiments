# PHX-MASTER UTC06 — live role CI, HARDWARE #400 and COE #26 provenance audit

**Updated:** 2026-12-02 06:35:58 UTC  
**Role:** PHX-MASTER  
**Repository:** BlazeDevStudio/BlazingSystems-Experiments  
**Branch:** `phoenix/master-coordination`  
**Starting HEAD:** `6d6439df863f4b1edfb03daa14541081acbb8e44`  
**Scope:** coordination/phoenix only; no subsystem source ownership transfer  
**Policy:** strict NO CODEX; production NO-GO

## 1. Live refs and PR state

| Ref | Exact SHA | Meaning |
|---|---|---|
| Experiments `main` | `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` | Default/source branch |
| Legacy development `blazepwifi-v0.5.3-development` | `aad3aade72c1156eecba1fed30907c6d0283b2c5` | Legacy development |
| Active v0.6 `blazepwifi-v0.6.0-audit-foundation` | `2fbd2475e9f54878c316fa7cea2f228386b0e859` | Development, not production |
| Master `phoenix/master-coordination` | `6d6439df863f4b1edfb03daa14541081acbb8e44` | Coordination branch |
| COE `main` | `a6513ab4412b4c014eee2863e45cbe32d06cb243` | Structure-only destination main |
| COE PR #26 | `b382d233ff06c8791b1028bed3c617cc7b670d12` | Draft candidate branch |

PR #288 was OPEN / DRAFT / UNMERGED at the starting Master HEAD, base main@`f4e8a891aed8af86d5fd315d28750a0ac3a7372b`. The base is one unrelated commit behind live main; no rebase, retarget or merge was performed.

## 2. Role PRs and exact-head CI

| Role / PR | Exact head | CI readback |
|---|---|---|
| CORE [#252](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/252) | `c82705f2de865c89ab733b10efa84f26f56a5cc4` | Build [#42698139210](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42698139210) PASS |
| RENTAL [#289](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/289) | `68928774d0d7cf65adb26bc6b54199a3159d066c` | Build #43653329229 + native-auth #43653329235 PASS |
| RENTAL [#328](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/328) | `10fc200b6dbf470a95e679d3acc58aff4ab2a67f` | Build #45622918468 FAIL; API21/23 #45622918364, native-auth #45622918551 and APK identity #45622918340 PASS |
| PISONET [#255](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/255) | `d01fd1642c105b3b0f6cd3343d1c9b67291f6e09` | Windows Release #42462978704 PASS; physical COM NOT TESTED |
| HARDWARE [#400](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/400) | `f7dc0ea2ee5b8c04c79a0d4169df2052a5593863` | Poll [#46823891881](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46823891881) PASS 3/3; Native [#46823891905](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46823891905) PASS LAB ONLY; Full [#46823891889](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46823891889) FAIL |
| QA [#290](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/290) | `5c29d15994cee1279058f1eca12f2a3180704292` | Windows synthetic #43633486963 PASS; native COM NOT INVOKED |
| QA [#292](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/292) | `75a3f66d9563e38a0a48b9cf487b0b057a91ea96` | No exact-head workflow run returned |
| RELEASE [#291](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/291) | `bf339a76964a1abe2412fac45392fe06a8e66418` | No exact-head workflow run returned; mergeable=false |

CORE remains reserved to the separate CORE owner/continuation. No CORE branch, files, PR or automation were modified. The separately visible enabled PHX-HARDWARE automation was not used to run or change CORE work.

## 3. HARDWARE #400 — current exact-head reconciliation

Current branch `phoenix/hw-deny-only-controller-restack-20261202-utc05` head is `f7dc0ea2ee5b8c04c79a0d4169df2052a5593863`, based on #398@`cbe8e2f91178982865333366b93dbff1088003fb`. Firmware source commit remains `beaf4f28f96ac0995a380468b72f5b36651c2966`.

- Poll #46823891881: 3/3 PASS.
- Native synthetic #46823891905: PASS, LAB ONLY.
- Full #46823891889: terminal failure at Controller protocol parity, validation job `143264163212`, step 14. All 14/14 target/platform jobs PASS. Downstream update/simulation/sign/release/publication stages were skipped.
- Main controller parity test at `experiment/openwrt/BlazePwifi/tests/controllers.sh` is blob `53a7af25fdee9a650e10e870c4204e0fb43239c6`; it contains the required `config_revision` check. Candidate ESP8266/ESP32 sketches are blobs `f53e10982269c926c71898738531ecd6083bf208` / `667d8b54421e3fc1133ce15445c4967bf872c948`; each contains zero `config_revision` occurrences.
- The current implementation remains deny-only: receipt/disposition authority false, register/poll transport only, pending clear guarded, coin/relay denied. No placeholder field, guessed response signature or weakened assertion was added.

Ownership: CORE owns authenticated producer semantics and golden vectors; QA owns independent parity; HARDWARE owns firmware consumer and handover. MASTER records the boundary only.

## 4. COE #26 — exact route, intake, test and license audit

PR #26 is OPEN / DRAFT / UNMERGED, branch `integration/ecosystem-nonproprietary-candidate-20261111`, head `b382d233ff06c8791b1028bed3c617cc7b670d12`, base COE main@`a6513ab4412b4c014eee2863e45cbe32d06cb243`.

### Route manifest

- `coordination/phoenix/OWNERSHIP_ROUTES.json` blob: `e4db324315a1b3543fec17a148fbf960170fcb29`.
- Status: `DRAFT_REVIEW_ONLY`; 11 routes; PHX-MASTER target null.
- Source pin `f4e8a891aed8af86d5fd315d28750a0ac3a7372b` is stale against live Experiments main `6be5d19b...`; destination candidate pin matches PR #26.
- Exact 205 changed paths: 102 covered by 9 eligible routes, 103 uncovered, 0 ambiguous.

### Source intake and test identity

- `Pisowifi/SOURCE_INTAKE.json` blob `1b9018ff944f7f673934d0fc2a97e0a0090d3f5f` has 61 runtime rows. Detailed statuses count 46 byte-identical and 15 derived; aggregate summary claims 47 and 14. The one-row discrepancy is confirmed from the actual row statuses.
- Source pin is historical Experiments commit `6d4c9b487af4d768c4d7627654d119417fcc6e00`; recorded destination branch `feature/pisowifi-cleanup-stabilization` does not match the live PR branch.
- The intake records 4 original tests (2 derived cleanup, 2 byte-identical) and 15 derived tests. Of the 15, 11 are NOT_RUN and 4 are PENDING_CI_RUN.
- Directory listing: destination tests 19 entries, historical source tests 143 entries, live-main source tests 38 entries. This is not proof that all source tests have been imported or that all test identities are preserved.

### Blob and license spot checks

- Project LICENSE source/destination both blob `1ee55b94183417be977ca287cd7391f9a6f7e721`.
- `portal.json` source historical, source live main and destination all blob `96d549c10713afbe408ed1a36df915c0f2519448`.
- Derived `auth.sh` source blob `ecf2f1e8af8a56a6c02c5bd28a066c587741bfc0`, destination blob `872385dfcd07bdd978c6c36ef166dd4130d56f84`; derived changes need reviewed diff and real-router test evidence.
- Vendor license/notice files appear in the runtime intake. Full legal review remains incomplete.
- Candidate CI workflows #43096752563, #43096752800, #43096752557, #43096752609 and #43096752632 are all CANCELLED.

No destination staging, copy, move, overwrite, route repin or migration was performed.

## 5. Governance and execution limits

- Cleanup #266: OPEN / 0-of-7.
- Financial #31/#32, physical acceptance #34 and witness #43: OPEN.
- Branch API metadata reports protected=false for Experiments main, legacy development, active v0.6 and Master; rulesets list is empty. Detailed branch-protection read returned 403. Administrator must independently verify effective protection.
- Exact private Drive `BLAZE_PROJECT_REGISTRY_v11_20261027.json` and newer corrections remain NOT RECOVERED. No Google Drive read connector is available; Library search did not find v11. No older snapshot was substituted and no private data was published.
- 13/13 read-only live-data assertions passed. This is connector-side audit logic, not a repository test suite. Master Python suite NOT RUN; no Master GitHub Actions run was returned.
- Source/tree inspection and existing CI readback are reported separately; no physical test was invoked.

## 6. Required next actions

1. COE integration owner: reconcile the 46/15 row details against the 47/14 aggregate, refresh source/destination pins and branch identity, and publish complete file/test/license provenance before any staging.
2. CORE + QA: approve authenticated controller producer semantics and independent parity vectors; keep coin/relay denied until then.
3. HARDWARE: rerun exact-head Full only after the shared contract is approved.
4. Registry custodian: provide authorized v11 and newer corrections.
5. Repository administrator: independently verify effective branch protection.
6. MASTER: continue coordination-only audits and cleanup #266 tracking.

**PRODUCTION NO-GO.** Independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible v1→v2 migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain unverified.

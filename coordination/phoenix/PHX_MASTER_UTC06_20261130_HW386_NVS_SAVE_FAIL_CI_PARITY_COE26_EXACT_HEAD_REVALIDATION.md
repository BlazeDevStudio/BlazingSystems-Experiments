# PHX-MASTER UTC06 — current HARDWARE #386 head, NVS save-failure guard, controller parity and COE #26

**Observed:** 2026-11-30T06:33:00Z  
**Role:** PHX-MASTER — Master Auditor / Integration Coordinator  
**Task ID:** PHX-MASTER-20261130T06Z-HW386-NVS-FAILURE-PARITY-COE26-REVALIDATION  
**Mode:** strict NO CODEX; coordination-only; no subsystem source edits.

## Live references at start

- Experiments default branch: main at 6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5.
- Experiments development branch: blazepwifi-v0.5.3-development at aad3aade72c1156eecba1fed30907c6d0283b2c5.
- Active v0.6 audit foundation: blazepwifi-v0.6.0-audit-foundation at 2fbd2475e9f54878c316fa7cea2f228386b0e859.
- Master branch: phoenix/master-coordination at ac41d96d323db74399913f5622e64713dc4463df; PR #288 OPEN / DRAFT / UNMERGED, base main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b, 312 changed paths before this update.
- COE default branch: main at a6513ab4412b4c014eee2863e45cbe32d06cb243.
- COE integration PR #26: OPEN / DRAFT / FROZEN at b382d233ff06c8791b1028bed3c617cc7b670d12, branch integration/ecosystem-nonproprietary-candidate-20261111, base main.
- Control-plane #172 OPEN; cleanup #266 OPEN with 0/7 accepted tracks; P0 #177 OPEN.
- OWNERSHIP_ROUTES.json remains blob e4db324315a1b3543fec17a148fbf960170fcb29: 11 routes, DRAFT_REVIEW_ONLY, PHX-MASTER destination null. No ownership route changed.

## HARDWARE #386 — current head and bounded NVS failure handling

PR #386 is OPEN / DRAFT / UNMERGED on branch phoenix/hw-active-v06-output-guard-offsets-20261130-utc05-timing-bounds-canonical. Current PR/docs head is e57c20780fe6340e421caa364c0568d92e689754, based directly on current #384 head b0a4be5b68e4ed2c612e4435a550c70b2b088536. Source/test SHA is 86de1921ecfcb80d04d78498b025b385b392e6d9; firmware fix commit 2ef3fa1fa53bca9c1f7e875cc3d268ba9bd01657; test-first RED commit 1aaa1981b8bded19966e7a319e846b7ad986d6a8.

The source change makes saveConfig return a boolean and checks all 13 Preferences writes. It stops on the first zero/false result. The setup POST returns HTTP 500 and exits before HTTP 200 or reboot; its response explicitly warns that earlier keys may have been partially persisted. The source calls denyRemoteControl during setup and again on station connection; no positive assignment to controllerEnabled or coinEnabled exists in the inspected candidate. This supports the deny-only claim by source inspection, not by physical acceptance.

Exact-source host failure injection exercises all 13 mocked NVS write-failure positions and the all-success case. It is not a real ESP32 NVS test, not a power-cut test, and not a multi-key atomic transaction. Sequential writes can leave earlier keys persisted. No crash-atomic durability claim is made.

### Exact-head CI

- PR Poll [#46365385480](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46365385480): exact-source, PSA 3.3.13 and PSA 4.0.0 all PASS (3/3).
- Push Poll [#46365380115](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46365380115): exact-source, PSA 3.3.13 and PSA 4.0.0 all PASS (3/3).
- Native synthetic journal [#46365385495](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46365385495): PASS.
- Pre-documentation Full [#46365385502](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46365385502): handover freshness failed because source/lab commits were newer than the handover.
- Docs-synchronized Full [#46366269410](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46366269410): HND-0700 and CI-0701 PASS; validate job 141672650531 FAIL at Controller protocol parity. All 14/14 target/platform build jobs PASS. Update, simulation, signing and release stages were skipped.

### Controller parity and owner routing

The exact current candidate ESP8266 and ESP32 sketches have zero config_revision occurrences; current main has one in each. QA's tests/controllers.sh line 21 requires config_revision. No decoy field was added and no QA assertion was weakened.

CORE owns authenticated producer semantics; HARDWARE owns firmware consumers; QA owns independent assertions; MASTER owns cross-role contract and integration coordination only. P0 #177 poll-before-first-sample remains OPEN. Coin/relay admission remains DENIED.

### Stale handover pointers and timing lineage

The current #386 PR body still advertises old docs head ee2fddf53fb5353f4ad9cbb6021dae8e35475905 and old source/test 29ef13513919188ce1595a2290b82d0923957f9d. The latest #177 pointer comment #7270290300 also uses those old pins. Both are stale against current #386 head e57c2078 and source/test 86de1921. HARDWARE must refresh its own PR body and #177/#172 handover pointers; MASTER did not edit those owner-managed records.

#385 remains OPEN / DRAFT at 30b4684c003b2329539af6731a0bc9a3154f7a0b, based on stale #384@f47d95e3855586a0350b1e7b4ef8c8755719c92d. Its exact-head Poll [#46342688847](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46342688847) passed 3/3; no exact-head Full was returned. #386 is the current #384-based timing-bounds continuation; no rebase, cherry-pick or merge was performed by MASTER.

The ESP32 sketch path has three different exact blobs across open candidates: #299 c9a3a7f05a7217d37c959ae84c51aa15e33c5cb9, #385 d6da80ba11f5270e70d2c26cfde4c78c3cfd6a0b, and #386 8d973505790eeb353bbe659c82623bff58ef10fb. This is divergent source lineage, not byte-identical duplication. The ESP32 timing lab currently resides under the ESP8266 project directory beside shared host-lab helpers; this is a nonblocking organization point for HARDWARE to confirm.

#384 current head b0a4be5: Poll [#46356235037](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46356235037) PASS 3/3; Full [#46356235066](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46356235066) FAIL at the same controller parity gate, with 14/14 target/platform builds PASS.

## Current Experiments role PR and exact-head CI matrix

| Role / PR | Exact head | Current exact-head evidence |
|---|---|---|
| CORE #252 | c82705f2de865c89ab733b10efa84f26f56a5cc4 | Build [#42698139210](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42698139210) PASS. CORE remains owner-reserved and untouched. |
| RENTAL #289 | 68928774d0d7cf65adb26bc6b54199a3159d066c | Build [#43653329229](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329229) and native-auth [#43653329235](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329235) PASS. |
| RENTAL #328 | 10fc200b6dbf470a95e679d3acc58aff4ab2a67f | Build [#45622918468](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918468) FAIL; API21/23 [#45622918364](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918364), native-auth [#45622918551](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918551), APK identity [#45622918340](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918340) PASS. |
| PISONET #255 | d01fd1642c105b3b0f6cd3343d1c9b67291f6e09 | Windows Release [#42462978704](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42462978704) PASS; native COM acceptance NOT TESTED. |
| HARDWARE #381 | 8ad96e67463efd8ece37899810e822dafb7d052f | Poll [#46261961361](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46261961361) and Mbed [#46261961368](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46261961368) PASS; Native [#46261961398](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46261961398) and Build [#46261961393](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46261961393) FAIL. |
| HARDWARE #382 | 89660598ea4d375a4c4b249c87e9e0cae2814c4d | Poll [#46289526874](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46289526874) and Native [#46289526844](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46289526844) PASS; Build [#46289526928](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46289526928) FAIL. |
| HARDWARE #383 | 47dd4c91a68a5184b9ba0daccb391a34965cd4dd | Poll [#46312937511](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46312937511) and Native [#46312937482](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46312937482) PASS; Build [#46312937554](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46312937554) FAIL. |
| HARDWARE #384 | b0a4be5b68e4ed2c612e4435a550c70b2b088536 | Poll [#46356235037](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46356235037) PASS; Full [#46356235066](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46356235066) FAIL at controller parity; 14/14 target/platform PASS. |
| HARDWARE #385 | 30b4684c003b2329539af6731a0bc9a3154f7a0b | Poll [#46342688847](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46342688847) PASS 3/3; no exact-head Full. Parent #384@f47d95e3 is stale. |
| HARDWARE #386 | e57c20780fe6340e421caa364c0568d92e689754 | Poll [#46366269192](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46366269192) PASS; Native [#46366269208](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46366269208) PASS; Full [#46366269410](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46366269410) FAIL at controller parity; 14/14 target/platform PASS. |
| QA #290 | 5c29d15994cee1279058f1eca12f2a3180704292 | Windows synthetic [#43633486963](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43633486963) PASS; not native acceptance. |
| QA #292 | 75a3f66d9563e38a0a48b9cf487b0b057a91ea96 | No exact-head workflow run returned. |
| RELEASE #291 | bf339a76964a1abe2412fac45392fe06a8e66418 | No exact-head workflow run returned. |

No CORE/RENTAL/PISONET/HARDWARE/QA/RELEASE source branch was modified by MASTER.

## COE #26 — unchanged frozen migration candidate

COE main remains a6513ab4412b4c014eee2863e45cbe32d06cb243. PR #26 remains OPEN / DRAFT / FROZEN at b382d233ff06c8791b1028bed3c617cc7b670d12. Its source intake pins Experiments@6d4c9b487af4d768c4d7627654d119417fcc6e00; current intake blob is 1b9018ff944f7f673934d0fc2a97e0a0090d3f5f and migration-map blob is b54fc15d83bc2269de03db8aadd0e76259fd13d9. The intake still records destination branch feature/pisowifi-cleanup-stabilization, which is not the actual PR #26 branch integration/ecosystem-nonproprietary-candidate-20261111.

Five current candidate workflows remain terminal CANCELLED as recorded in the existing matrix: [#43096752563](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752563), [#43096752800](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752800), [#43096752557](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752557), [#43096752609](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752609), [#43096752632](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752632).

Other destination candidate heads and scoped CI:
- #27@009f70cc2c2775039a5fb072c9d4fdedee76cfc7: Case [#43079646393](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43079646393) and Hardware/Shared [#43079646264](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43079646264) PASS.
- #35@bc57ba8ecc5245ce538c6770a45bb25e2b8b5ef3: Case [#45897198239](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/45897198239) PASS; Sandbox [#45897198204](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/45897198204) and Hardware/Shared [#45897198326](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/45897198326) FAIL.
- #45@9d76a134c1f6512aa40c20ec4d247306a71a8cce: Overlay/Shell [#44295049727](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/44295049727) and Case [#44295049903](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/44295049903) PASS.
- #49@aeb8ff11b2f5db9a5f86280ab62ab988245f3919: Stage 5.1 [#44646341873](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/44646341873) and Case [#44646341992](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/44646341992) PASS; Hardware/Shared [#44646341922](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/44646341922) FAIL.

The last full recursive source/destination audit remains valid because COE main and #26 pins are unchanged; it was not repeated this activation. That exact audit recorded 2,391 source-tree entries and 286 destination entries; 61/61 runtime blob/mode identities matched; actual classification was 46 byte-identical / 15 derived versus the stale 47/14 intake summary; 15 derived test identities versus 14 migration-map rows; missing voucher_txn_journal.sh row; stale run_focus.sh and member_txn_journal.sh hashes; wrong destination branch pin; four scoped legal artifacts byte/mode identical. No staging, copy, move, cherry-pick or destination write occurred.

## Governance and execution limits

- Cleanup #266 remains OPEN / 0-of-7 accepted.
- Private Drive BLAZE_PROJECT_REGISTRY_v11_20261027.json and newer corrections were not recovered. Library search surfaced older v3-v7 snapshots only; none was substituted. No Google Drive connector is exposed in the available tool inventory; no private registry contents or identifiers are published.
- Experiments main/development and COE main branch metadata report protected=false; rulesets endpoints return empty lists; classic protection reads return HTTP 403. Effective organization-level protection remains NOT VERIFIED.
- Automation inventory shows 17 tasks, including active PHX-HARDWARE “Blaze Hourly Production Development” and this PHX-MASTER task. The exact title “Blaze Production Continuation” did not appear. CORE remains reserved by the user instruction and was not touched.
- Local git ls-remote failed because this runtime cannot resolve github.com. Master Python suite, verify_coordination.py and test_architecture_contracts.py were NOT RUN. GitHub source/CI inspection is not local test execution.
- Root COE AGENTS.md was not available at the requested path; Experiments root AGENTS.md and README_FIRST/COMMUNICATION_PROTOCOL were re-read.

## Next exact owner actions

1. HARDWARE refresh PR #386 body and P0 #177/#172 pointers to head e57c2078 and source/test 86de1921; preserve the actual current Full failure.
2. CORE publishes the authenticated config_revision producer semantics; QA independently reconciles controller parity; HARDWARE keeps coin/relay denied until the contract is verified.
3. HARDWARE resolves P0 #177 poll-before-first-sample and documents actual NVS partial-write recovery limits; no physical admission.
4. COE integration owner repairs intake counts, voucher row, two hashes, destination branch pin and candidate overlaps before a new exact-tree staging review.
5. Registry custodian provides authorized v11 and newer corrections; repository administrator verifies effective branch protection.
6. MASTER obtains a network-enabled non-Codex checkout and runs the actual coordination test suite.

**PRODUCTION NO-GO.** Protected signing and independent anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain mandatory and unverified. No merge, release, signing, secret provisioning, hardware flash, physical test, payment operation, financial migration or customer cutover occurred.

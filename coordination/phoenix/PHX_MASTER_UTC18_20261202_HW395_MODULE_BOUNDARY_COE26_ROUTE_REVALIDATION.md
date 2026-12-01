# PHX-MASTER UTC18 — HARDWARE #395 module-boundary cleanup, exact CI, and COE #26 route revalidation

**Recorded:** 2026-12-01T18:36:31Z  
**Role:** PHX-MASTER — coordination, architecture/interface contracts, migration provenance and integration matrices only  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Master start:** `phoenix/master-coordination@a34762f695001808f79c9a3394e2774768ad0e82`  
**PR #288 at start:** OPEN / DRAFT / UNMERGED; base `main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b`; 341 changed paths, all under `coordination/phoenix/`.

Strict NO CODEX. No Codex app, CLI, API, agent or workflow. CORE, RENTAL, PISONET, HARDWARE, QA and RELEASE source branches remain owner-controlled. No COE destination file was staged or written.

## 1. Live repository refs and control plane

- Experiments default branch: `main@6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5`.
- Legacy development: `blazepwifi-v0.5.3-development@aad3aade72c1156eecba1fed30907c6d0283b2c5`.
- Active v0.6 audit foundation: `blazepwifi-v0.6.0-audit-foundation@2fbd2475e9f54878c316fa7cea2f228386b0e859`.
- COE default `main@a6513ab4412b4c014eee2863e45cbe32d06cb243`.
- COE integration PR #26: `b382d233ff06c8791b1028bed3c617cc7b670d12`, based on COE main.
- Live [#172 control plane](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/172), [#266 cleanup gate](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/266), [#177 P0 hardware issue](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/177), PR #288 and PR #26 were re-read.
- Root `AGENTS.md`, `00_MASTER_PROJECT_PHOENIX.txt`, latest `README_FIRST`, and `COMMUNICATION_PROTOCOL.md` were re-read.
- PR #288 base is one commit behind live Experiments main (`f4e8a891` → `6be5d19b`). No rebase or retarget was performed.
- GitHub branch metadata reports `protected=false` for Experiments main, legacy development, v0.6 audit foundation and COE main; repository rulesets list is empty. Effective branch-protection enforcement remains UNKNOWN, not assumed absent or adequate.
- Control-plane deduplication found no `PHX-MASTER-20261202T18Z` checkpoint before this activation.

## 2. HARDWARE #395 — bounded cleanup review

[PR #395](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/395) remains OPEN / DRAFT / UNMERGED and is a direct child of [HARDWARE #393](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/393) at exact parent `da107d04c9606e420624e1b5e9bce22b8ad7389d`.

- Source/test SHA: `7ad06d9272b8bc9f520fbf8cad58470a4da458cb`.
- Documentation HEAD: `4ab874ce4e93d82ee9cfbede2b47079dedae44d3`.
- PR changed paths: 11. A read-only scope guard found **zero** firmware `.ino` / `.h` or native product-source changes. Changes are limited to the Poll workflow, handover/ledger records, and Hardware-owned Python lab/test modules.
- The previous 407-line runtime GPIO lab is separated into a thin CLI entrypoint, source-contract checks, compiled-host harness, mutation orchestration, and a module-boundary contract. The host harness uses the shared bounded process runner (30-second compile / 5-second harness bounds).
- The AST boundary now walks nested scopes and detects function-local/aliased `subprocess` imports, preventing the harness from bypassing the shared process-tree timeout helper.
- Test-first RED: Poll [#46712157509](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46712157509), exact-source job `142874275890`, failed as intended on the function-local subprocess-import mutation.
- Source/test GREEN: Poll [#46712330061](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46712330061), attempt 2 PASS; 10/10 module-boundary mutations rejected.
- Current docs-head Poll [#46713288501](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46713288501) PASS 3/3. Append-only ledger guard passes; recorded base prefix 1,273,263 bytes, candidate 1,275,972 bytes, appended 2,709 bytes.
- Current docs-head Full [#46713288712](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46713288712) is terminal FAIL at the separate QA-owned Controller protocol parity step. CI-0701, mandatory handover freshness, HND-0700 and preceding validation steps pass. All 14/14 target/platform jobs pass after ESP32 retry job `142881079831`.
- Native synthetic journal gate: NOT RUN. This PR does not change firmware, GPIO behavior, controller API, CGI, journal, accounting, signer, witness, migration or COE code.

**Disposition:** one Hardware-owned cleanup contribution is CI VERIFIED for the host contract and Poll matrix only. It is not Master/QA acceptance, hardware acceptance, or completion of #266. The cleanup issue remains OPEN / 0-of-7 accepted.

## 3. HARDWARE #393 parent and #394 divergence

- #393 docs HEAD `da107d04c9606e420624e1b5e9bce22b8ad7389d`; source/test HEAD `75f42049b76948ed47ccb256fc68d9ca88b12cab`.
- The ESP32 runtime validator and direct capture validator reject GPIO1/TX and GPIO3/RX for coin, relay and LED roles. The GPIO2 LED-only default remains and is not physically qualified.
- Poll [#46698887372](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46698887372) PASS 3/3; Native [#46698887817](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46698887817) PASS; Full [#46698887322](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46698887322) terminal FAIL at Controller protocol parity after freshness and 14/14 target/platform builds pass.
- #394 remains separate at `e7392f47040bf16bfee1668c7eafd081afad7cdf`. Exact compare against current #393 is DIVERGED: 4 ahead / 19 behind, merge base `4ea9fe9233f8a7ee51cece32b1dd779a0bba9e74`. Poll #46673625253 PASS; Full #46673624995 FAIL. No automatic restack, cherry-pick or merge.

## 4. Exact-head owner PR / CI matrix

| Role / PR | Exact head | Exact-head evidence |
|---|---|---|
| CORE #252 | `c82705f2de865c89ab733b10efa84f26f56a5cc4` | Build [#42698139210](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42698139210) PASS; CORE untouched |
| RENTAL #289 | `68928774d0d7cf65adb26bc6b54199a3159d066c` | Build [#43653329229](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329229) + native-auth [#43653329235](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329235) PASS |
| RENTAL #328 | `10fc200b6dbf470a95e679d3acc58aff4ab2a67f` | Full [#45622918468](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918468) FAIL; API21/23 [#45622918364](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918364), native-auth [#45622918551](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918551), APK identity [#45622918340](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918340) PASS |
| PISONET #255 | `d01fd1642c105b3b0f6cd3343d1c9b67291f6e09` | Windows Release [#42462978704](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42462978704) PASS; physical COM NOT TESTED |
| HARDWARE #389 | `32547c0ca8d5d64894df95423edcbd19878528f6` | Poll #46611649964 + Native #46611649801 PASS; Full #46611650243 FAIL |
| HARDWARE #392 | `c108f2c536eeeb2d14f08f92dfc0b2697e06dc8e` | Poll #46649965241 + Native #46649965291 PASS; Full #46649965459 FAIL |
| HARDWARE #393 | docs `da107d04`; source/test `75f42049` | Poll #46698887372 + Native #46698887817 PASS; Full #46698887322 parity FAIL after 14/14 target builds |
| HARDWARE #394 | `e7392f47040bf16bfee1668c7eafd081afad7cdf` | Poll #46673625253 PASS; Full #46673624995 FAIL; diverged 4/19 |
| HARDWARE #395 | docs `4ab874ce`; source/test `7ad06d92` | Poll #46713288501 PASS 3/3; Full #46713288712 parity FAIL after 14/14 target builds; Native journal NOT RUN |
| QA #290 | `5c29d15994cee1279058f1eca12f2a3180704292` | Windows synthetic [#43633486963](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43633486963) PASS; native COM lab not invoked |
| QA #292 | `75a3f66d9563e38a0a48b9cf487b0b057a91ea96` | No exact-head workflow run returned |
| RELEASE #291 | `bf339a76964a1abe2412fac45392fe06a8e66418` | No exact-head workflow run returned |

These are exact-head GitHub Actions results. No older SHA result is promoted to current-head evidence.

## 5. COE #26 — migration admission remains frozen

- COE main `a6513ab4412b4c014eee2863e45cbe32d06cb243`; PR #26 `b382d233ff06c8791b1028bed3c617cc7b670d12`.
- Current PR changed-file list: 205 paths.
- A read-only route-coverage recomputation against `OWNERSHIP_ROUTES.json` blob `e4db324315a1b3543fec17a148fbf960170fcb29` found 102/205 under explicit non-broad routes and 103 uncovered.
- The 11-route manifest remains `DRAFT_REVIEW_ONLY`; PHX-MASTER target is null. Its source pin `f4e8a891...` is stale against live Experiments main `6be5d19b...`. The manifest was not changed or treated as a copy instruction.
- All five workflows on exact COE #26 head are CANCELLED: #43096752563, #43096752800, #43096752557, #43096752609 and #43096752632.
- Prior 61/61 runtime blob/mode matches remain historical at the pinned identities; the full blob comparison was not repeated this activation.
- Intake remains incomplete: 149 source tests vs 19 destination tests; 15 derived tests listed vs 14 mapped; `voucher_txn_journal.sh` unmapped; two stale hashes; 145/149 source tests without individual disposition; jsQR and Tabler license blobs missing; root NOTICE applicability unresolved.
- No destination file was copied, moved, staged, overwritten or cherry-picked. **COE #26 remains FROZEN / NO STAGING.**

## 6. Cleanup, private registry and automation deconfliction

- Cleanup #266 remains OPEN / 0-of-7. #395 is one Hardware-owned contribution only; Master/QA acceptance and the other role-owned cleanup tracks remain outstanding.
- The private `BLAZE_PROJECT_REGISTRY_v11_20261027.json` and newer corrections were not recovered. Library search surfaced older v3–v7 snapshots and a checkpoint summary, not the canonical v11 file. No Google Drive file-read connector is exposed in this runtime. No older snapshot was substituted and no private registry contents or identifiers are published.
- Automation inventory shows this PHX-MASTER task and a separate enabled `Blaze Hourly Production Development` task whose prompt is PHX-HARDWARE. The exact title `Blaze Production Continuation` was not surfaced, so its claimed CORE ownership could not be independently confirmed from inventory. CORE remains untouched; no CORE issue, branch, source or automation was invoked.

## 7. Tests and execution limits

- Executed a read-only route-coverage recomputation against the current 205-file COE #26 list and exact manifest: 102 covered / 103 uncovered.
- Executed a read-only PR #395 changed-path scope guard: 11 paths; zero firmware `.ino` / `.h` or native product-source paths.
- HARDWARE Poll and Full results above are GitHub Actions executions, not Master local tests.
- Master Python suite and Master Actions were NOT RUN; no authenticated local checkout was available. The current Master head has no associated PR workflow runs.
- No hardware, native COM, payment, power-cut, soak, signing or migration tests were performed by PHX-MASTER.

## 8. Next actions

1. QA independently reviews #395's module-boundary and bounded-process mutations; do not infer hardware acceptance.
2. QA owns Controller protocol parity semantics; CORE owns the separate positive authenticated revision producer contract. Do not add placeholder tokens or weaken deny-only assertions.
3. HARDWARE keeps #393/#395 handovers and PRs exact-head; decide #394 disposition without automatic restack.
4. COE integration owner resolves 103 uncovered paths, source pin, exact test identities, license/NOTICE applicability and cancelled CI before any staging proposal.
5. Registry custodian supplies authorized v11/newer corrections through a supported Drive read path; repository administrator verifies effective branch protection and cleanup #266.
6. Continue to preserve subsystem ownership and the production safety boundary.

## 9. Production gate

**PRODUCTION NO-GO.** Independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain mandatory. No merge, release, flash, secret provisioning, physical test, real payment operation, financial migration or customer cutover occurred.

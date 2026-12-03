# PHX-MASTER UTC23 — branch protection, exact-head role CI and COE #26 tree revalidation

**Updated:** 2026-12-01T23:37:45Z  
**Role:** PHX-MASTER  
**Task ID:** not assigned by an existing GitHub task; BLAZE-COMMS task_id remains null  
**Write scope:** `coordination/phoenix/` only  
**Safety:** STRICT NO CODEX · COE #26 FROZEN / NO STAGING · PRODUCTION NO-GO

## 1. Exact live refs and branch governance

| Ref | Exact current SHA | State |
|---|---|---|
| Experiments default `main` | `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` | Default branch |
| Legacy development `blazepwifi-v0.5.3-development` | `aad3aade72c1156eecba1fed30907c6d0283b2c5` | Legacy product branch |
| Active v0.6 foundation `blazepwifi-v0.6.0-audit-foundation` | `2fbd2475e9f54878c316fa7cea2f228386b0e859` | Product branch; current head is a merge commit whose subject references `codex/full-qr-terminal-20261113`; this run only inspected metadata/docs and did not invoke, execute, or adopt Codex work |
| Master `phoenix/master-coordination` | `c7f0b351d6fb4d4126b0fb26e45e4f7b2283dd16` | Existing Master draft branch |
| COE default `main` | `a6513ab4412b4c014eee2863e45cbe32d06cb243` | Structure-only destination main |
| COE PR #26 | `b382d233ff06c8791b1028bed3c617cc7b670d12` | OPEN / DRAFT / UNMERGED |

**New governance finding:** GitHub branch metadata returned `protected=false`, `protection.enabled=false`, and required-status-check enforcement `off` for Experiments `main`, legacy development, and active v0.6 foundation. The repository rulesets endpoint returned an empty array. This is direct API evidence that those three queried branches do not currently expose branch protection/ruleset enforcement. The Master branch's own protection endpoint was not successfully queried; do not infer its state from the other branches.

PR #288 remains OPEN / DRAFT / UNMERGED at `c7f0b351d6fb4d4126b0fb26e45e4f7b2283dd16`, base `main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b`, 346 changed paths, all under `coordination/phoenix/`. A fresh compare confirms base-to-live-main is exactly one commit ahead, with only the unrelated added path `promp CallerID` (943 additions); no rebase or retarget was attempted.

## 2. Current role PRs and exact-head CI

The following heads were re-read from live PR metadata. Run conclusions are from GitHub Actions at those exact head SHAs; absence of a run is not treated as PASS.

| Role / PR | Exact head | Current exact-head CI / disposition |
|---|---|---|
| PISONET #238 | `0496482a22c28eab30d2850b72d13db366ae969e` | Windows Release [#40882827945](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/40882827945) PASS |
| HARDWARE #239 | `d83b715b116185107737fef721c2eece8feebf39` | Native synthetic [#40815737375](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/40815737375) PASS; build [#40815737447](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/40815737447) PASS |
| RENTAL #240 | `a7d113fb8ae3f0c5e838e64d31cae7a154e37b56` | Build [#40910311159](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/40910311159) PASS; native-auth [#40910311141](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/40910311141) PASS; GitHub reports mergeable=false and base SHA predates current v0.6 head |
| CORE #248 | `a1f80f305614531a7b3ec8e9815d6e7027076bca` | Build [#40882042148](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/40882042148) FAIL |
| CORE #252 | `c82705f2de865c89ab733b10efa84f26f56a5cc4` | Build [#42698139210](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42698139210) PASS; source ownership remains CORE |
| HARDWARE #254 | `4bc1011aa6e130eedb643dd55f4dd8cf54b1bd94` | Focused header [#46527107698](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46527107698), Mbed TLS [#46527107779](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46527107779), native synthetic [#46527107695](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46527107695), and build [#46527107807](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46527107807) PASS |
| PISONET #255 | `d01fd1642c105b3b0f6cd3343d1c9b67291f6e09` | Windows Release [#42462978704](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42462978704) PASS; physical COM NOT TESTED |
| RENTAL #289 | `68928774d0d7cf65adb26bc6b54199a3159d066c` | Build [#43653329229](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329229) PASS; native-auth [#43653329235](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329235) PASS |
| QA #290 | `5c29d15994cee1279058f1eca12f2a3180704292` | Windows synthetic [#43633486963](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43633486963) PASS; native COM lab NOT INVOKED |
| RELEASE #291 | `bf339a76964a1abe2412fac45392fe06a8e66418` | No exact-head workflow run returned; mergeable=false |
| QA #292 | `75a3f66d9563e38a0a48b9cf487b0b057a91ea96` | No exact-head workflow run returned; mergeable=false; base SHA `b1ca02e2` is stale versus current Master head |
| RENTAL #328 | `10fc200b6dbf470a95e679d3acc58aff4ab2a67f` | Build [#45622918468](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918468) FAIL; API21/23 [#45622918364](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918364), native-auth [#45622918551](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918551), and APK identity [#45622918340](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918340) PASS |
| HARDWARE #389 | `32547c0ca8d5d64894df95423edcbd19878528f6` | Poll [#46611649964](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46611649964) and native [#46611649801](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46611649801) PASS; Full [#46611650243](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46611650243) FAIL |
| HARDWARE #392 | `c108f2c536eeeb2d14f08f92dfc0b2697e06dc8e` | Poll [#46649965241](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46649965241) and native [#46649965291](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46649965291) PASS; Full [#46649965459](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46649965459) FAIL |
| HARDWARE #393 | `da107d04c9606e420624e1b5e9bce22b8ad7389d` | Poll [#46698887372](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46698887372) and native [#46698887817](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46698887817) PASS; Full [#46698887322](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46698887322) FAIL |
| HARDWARE #394 | `e7392f47040bf16bfee1668c7eafd081afad7cdf` | Poll [#46673625253](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46673625253) PASS; Full [#46673624995](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46673624995) FAIL; base `4ea9fe92` differs from current #393 head and GitHub says mergeable=false |
| HARDWARE #395 | docs `8dd001a9ee458a2d00f5de6633745c59d6945ff0`; source/test `a2e9133dc238922fab7348f39bcc90fb716be8d6` | Poll [#46763456539](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46763456539) PASS 3/3. Full [#46763456647](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46763456647) terminal FAIL at Controller protocol parity step 14; CI-0701 and handover freshness PASS; all 14/14 target/platform builds PASS; downstream update/simulation/signing/release/publication jobs SKIPPED. Native synthetic journal NOT RUN. HARDWARE owns source and handover; QA owns deny-only parity; CORE owns authenticated producer semantics. |

PR #395's current docs-head run results were independently read from Actions: Poll and Full both checked out exactly `8dd001a9`; validation job `143057946936` failed only at step 14 Controller protocol parity. No target-build failure is inferred from that validation failure.

## 3. COE #26 exact-tree, route, test and license revalidation

Exact tree objects were read at:
- Historical intake source `6d4c9b487af4d768c4d7627654d119417fcc6e00` — 2,391 entries.
- Current Experiments main `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` — 2,341 entries.
- COE candidate `b382d233ff06c8791b1028bed3c617cc7b670d12` — 286 entries.

The live 11-route manifest remains blob `e4db324315a1b3543fec17a148fbf960170fcb29`, status `DRAFT_REVIEW_ONLY`, PHX-MASTER target `null`. Its source pin `f4e8a891aed8af86d5fd315d28750a0ac3a7372b` differs from live Experiments main; its destination candidate pin matches PR #26. Recomputed PR #26 changed-path coverage: **102/205 explicit, 103 uncovered, 0 ambiguous**. Manual-map and null targets are excluded from copy coverage.

| Route | Source → destination | Exact | Derived | Missing source | Destination-only |
|---|---:|---:|---:|---:|---:|
| Historical PisoWiFi rootfs | 61 → 62 | 46 | 15 | 0 | 1 |
| Current-main PisoWiFi rootfs | 53 → 62 | 25 | 28 | 0 | 9 |
| Historical QA tests | 149 → 19 | 2 | 2 | 145 | 15 |
| Current-main QA tests | 38 → 19 | 1 | 3 | 34 | 15 |
| Historical Rental Android | 983 → 8 | 0 | 0 | 983 | 8 |
| Historical Rental server | 12 → 4 | 0 | 1 | 11 | 3 |
| Historical Pisonet SoftTimer | 44 → 47 | 16 | 9 | 19 | 22 |
| Current-main Hardware ESP32 | 3 → 1 | 0 | 1 | 2 | 0 |
| Current-main Hardware ESP8266 | 3 → 1 | 0 | 1 | 2 | 0 |

The old intake summary's 47 exact / 14 derived is contradicted by its own 61 row statuses and exact Git-tree comparison: 46 exact / 15 derived. The 61 count is path coverage, not 61 byte-identical files.

License/notice audit: four destination exact matches (PisoWiFi root LICENSE, rootfs QRCode LICENSE, TailAdmin LICENSE and TailAdmin NOTICE.md); five missing files (Android Launcher LICENSE + assets/license.html, test-vendor jsQR LICENSE, UI QRCode LICENSE, UI Tabler LICENSE); source repository-root NOTICE.md remains unrouted. The five missing files and unrouted notice remain blockers.

The current `SOURCE_INTAKE.json` blob `1b9018ff944f7f673934d0fc2a97e0a0090d3f5f` still pins historical source `6d4c9b48` and destination branch `feature/pisowifi-cleanup-stabilization`, not the current PR #26 branch `integration/ecosystem-nonproprietary-candidate-20261111`. It explicitly sets source admission, full CI, hardware test and release authorization false. The migration plan's G1/G2 removed and 95% software-ready claims are not admission evidence. All five current PR #26 workflows remain CANCELLED: [Rental #43096752563](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752563), [Hardware #43096752800](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752800), [PisoWiFi #43096752557](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752557), [case collision #43096752609](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752609), [Pisonet #43096752632](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/actions/runs/43096752632).

**Disposition:** COE #26 remains FROZEN / NO STAGING. No destination files were copied, moved, overwritten, cherry-picked or staged. The current exact tree comparisons are evidence for review only, not migration authorization.

## 4. Master-local test evidence

The exact fetched Git blobs for `verify_ownership_route_coverage.py` (`b0fad4349fc0208716518be92965829405678c2e`) and `test_verify_ownership_route_coverage.py` (`904b6c11733c90117fa25694488b587d5c4b3428`) were independently recomputed and matched their Git blob SHAs. The focused offline Python unittest suite ran locally: **15/15 PASS, 0 failures, 0 errors**. This exercises the route verifier's unit fixtures only; it does not test destination code or authorize migration.

Master branch workflow lookup for `c7f0b351d6fb4d4126b0fb26e45e4f7b2283dd16` returned no Actions runs. The full Master Python suite and architecture-contract suite were NOT RUN. No physical tests were run.

## 5. Access, automation and cleanup limits

- Cleanup #266 remains OPEN / 0-of-7; Master has not completed the full canonical/duplicate/dead-code inventory.
- The canonical private Drive `BLAZE_PROJECT_REGISTRY_v11_20261027.json` and newer corrections were NOT RECOVERED. No Google Drive read connector was exposed; older registry versions were not substituted and no private identifiers/data were published.
- AGENTS.md was read. Its linked cloud artifact policy and cloud storage handover could not be read through the connected GitHub file action.
- Automation inventory shows active PHX-MASTER and PHX-HARDWARE tasks. The exact user-designated CORE automation title was not present in the returned active inventory; CORE remains reserved and untouched. No CORE branch, PR, issue, source or automation was changed.
- Strict NO CODEX. No Codex app, CLI, API, agent or workflow was invoked. The historical v0.6 branch merge subject is noted only as provenance; its code was not executed by this audit.

## 6. Next actions and production gate

1. Repository administrator: independently enable and verify required branch protection/rulesets for Experiments `main`, legacy development and active v0.6 product branch; separately verify Master branch protection. Do not merge PR #288 while the default branch reports unprotected.
2. COE owner: reconcile stale source pin and intake destination branch, all 103 uncovered paths, source/test identities, five missing license files and root NOTICE disposition.
3. QA + CORE: resolve deny-only Controller parity without a placeholder `config_revision` or positive coin/relay admission.
4. HARDWARE: continue only on its owned branch after the parity contract is corrected; native journal and physical acceptance remain NOT RUN.
5. Registry custodian: provide authorized v11 and newer corrections through a readable Drive connector.

**PRODUCTION NO-GO** until independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates are independently evidenced. No merge, release, flash, secret provisioning, payment operation, financial migration, physical test or customer cutover occurred.


## Append-only placement correction

The initial UTC23 commit `06c7ddfb5476b3d2140f1fda4aca36f8d77740d9` used repository-root-relative tree paths and briefly created these five audit files at the repository root. This follow-up commit removes those root entries and writes the same content under `coordination/phoenix/`. The initial commit remains in history; the final branch tree and PR diff are verified to keep every changed path inside `coordination/phoenix/`. No subsystem or destination source was touched.

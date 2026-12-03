# PHX-MASTER UTC19 — COE route pin freshness and HARDWARE #395 live CI audit

**Audit timestamp:** 2026-12-01T19:50:55.406Z  
**Role:** PHX-MASTER — coordination, architecture/interface contracts, migration provenance, integration matrices  
**Repository:** \`BlazeDevStudio/BlazingSystems-Experiments\`  
**Branch at start:** \`phoenix/master-coordination\`  
**Starting HEAD:** \`fa0774e65f727b8aaf738d3ddad7b875942ad6ca\`  
**Starting parent:** \`a34762f695001808f79c9a3394e2774768ad0e82\`  
**Scope:** Master-owned coordination and read-only cross-repository audit. No subsystem source branch or COE destination file was modified.

## 1. Source instructions and governance read

Read the uploaded \`00_MASTER_PROJECT_PHOENIX(1).txt\`, latest Library \`README_FIRST(20261114-191926).md\`, \`COMMUNICATION_PROTOCOL(20261114-191905).md\`, repository \`AGENTS.md\`, Cloud Artifact Policy, Cloud Storage Recovery Handover, live issue #172, cleanup issue #266, current Master PR #288, current branch heads, role routing, role PRs and exact-head CI.

The private canonical registry \`BLAZE_PROJECT_REGISTRY_v11_20261027.json\` and newer corrections were not available: exact-title Library search did not find them and no Google Drive read connector was exposed. No older registry snapshot was substituted. No private Drive IDs or contents were disclosed.

## 2. Master-owned implementation — route pin freshness

The existing \`coordination/phoenix/verify_ownership_route_coverage.py\` counted explicit eligible route matches but did not compare the manifest's pinned source/destination commits with live refs. This allowed a route-coverage report to look current even when the manifest described a different source snapshot.

Added two optional read-only CLI inputs:

- \`--source-head\`: compare live source branch HEAD with \`OWNERSHIP_ROUTES.json.source_ref\`.
- \`--destination-head\`: compare live destination PR HEAD with \`destination_candidate_sha\`.

The JSON report now records both manifest pins, both live refs, and per-pin status: \`NOT_CHECKED\`, \`MATCH\`, \`DIFFERS\`, \`INVALID_INPUT\`, or \`INVALID_MANIFEST_PIN\`. A differing pin is a review-required snapshot, not an automatic instruction to rewrite the manifest. The manifest is not modified and \`migration_authorized\` remains false. Existing callers that omit the optional refs remain compatible.

Added five tests for default NOT_CHECKED behavior, matching pins, differing source pin, differing destination pin, and malformed live SHA.

### Local test evidence

- Focused local unittest harness: **15/15 PASS**.
- \`python -m py_compile\` for verifier and test module: **PASS**.
- The tests ran in an isolated local temporary harness against the intended modified verifier/test content. This is not a GitHub Actions run and not a full repository test suite.
- No Master Actions workflow was returned.

## 3. COE #26 route/provenance revalidation

Exact refs:

| Item | SHA / result |
|---|---|
| Experiments default \`main\` | \`6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5\` |
| Legacy development | \`aad3aade72c1156eecba1fed30907c6d0283b2c5\` |
| Active v0.6 foundation | \`2fbd2475e9f54878c316fa7cea2f228386b0e859\` |
| COE default \`main\` | \`a6513ab4412b4c014eee2863e45cbe32d06cb243\` |
| COE PR #26 head | \`b382d233ff06c8791b1028bed3c617cc7b670d12\` |
| Manifest blob | \`e4db324315a1b3543fec17a148fbf960170fcb29\` |
| Manifest status | \`DRAFT_REVIEW_ONLY\` |
| Manifest route count | 11 |
| PR #26 changed paths | 205 |
| Explicit eligible route matches | 102 |
| Uncovered paths | 103 |

The manifest source pin \`f4e8a891aed8af86d5fd315d28750a0ac3a7372b\` differs from live Experiments main \`6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5\`. The manifest destination candidate pin \`b382d233ff06c8791b1028bed3c617cc7b670d12\` matches current COE PR #26 head.

The new verifier is designed to expose that difference without silently changing the pinned candidate. The 103 uncovered paths still require explicit ownership or documented exclusion. All five exact-head COE PR #26 workflows are CANCELLED.

Prior 61/61 runtime blob/mode matches remain historical evidence at their pinned identities; they were not repeated. Existing test/license discrepancies remain: 149 source tests versus 19 destination tests; 15 derived tests listed versus 14 map rows; \`voucher_txn_journal.sh\` unmapped; two stale test hashes; 145 source tests without individual disposition; jsQR and Tabler UI license blobs absent; root NOTICE applicability unresolved.

**Disposition: COE #26 remains FROZEN / NO STAGING.** No destination file was copied, moved, staged, cherry-picked or overwritten.

## 4. HARDWARE #395 — latest exact head and CI

Current PR #395 remains OPEN / DRAFT / UNMERGED, based on #393:

- Current docs/head commit: \`568fc873026179a71084629c31dafb2b91133719\`.
- Source/test commit: \`ad92c98cb351932d59a4e8334028a03fdcfdde0d\`.
- Parent #393 head: \`da107d04c9606e420624e1b5e9bce22b8ad7389d\`.
- Source change: host-lab AST module boundary rejects dynamic import/evaluation APIs and process-launch bypasses.
- Docs commit updates \`PROJECT_HANDOVER.md\`, \`CURRENT_STATE.md\`, \`CHANGE_LEDGER.md\`, and the focused handover record.
- No firmware \`.ino\`/\`.h\`, controller API, CGI, journal, accounting, signer, witness, migration or COE source changed.

Exact docs-head Poll [#46729952130](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46729952130) is **PASS**:
- exact-source job PASS;
- ESP32 PSA compatibility 3.3.13 PASS;
- ESP32 PSA compatibility 4.0.0 PASS;
- log records \`RUNTIME_GPIO_MODULE_BOUNDARY_PASS\`, 33 process failure-injection cases, ESP8266/ESP32 GPIO policy/failure-injection checks, output-enable ordering, and bounded process-runner checks.

Full [#46729952157](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46729952157) was **IN PROGRESS** at readback:
- CI-0701 docs-only sync proof PASS;
- Controller protocol parity validation job FAIL;
- 13/14 target/platform jobs completed successfully;
- Android remained IN PROGRESS;
- downstream update/simulation jobs were skipped or not yet terminal.

No terminal 14/14 claim is made. Native synthetic journal was not run at this exact head. Physical GPIO/electrical acceptance was not tested.

The PR #395 description still referenced older source/docs SHAs and earlier queued run IDs at readback. HARDWARE owns its PR description refresh after the current Full run is terminal. MASTER did not edit Hardware-owned files.

## 5. Other owner PR and CI reconciliation

| Role / PR | Exact head | Current observed CI |
|---|---|---|
| CORE #252 | \`c82705f2de865c89ab733b10efa84f26f56a5cc4\` | Build PASS [42698139210](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42698139210) |
| RENTAL #289 | \`68928774d0d7cf65adb26bc6b54199a3159d066c\` | Build PASS [43653329229](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329229); native-auth PASS [43653329235](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43653329235) |
| RENTAL #328 | \`10fc200b6dbf470a95e679d3acc58aff4ab2a67f\` | Build FAIL [45622918468](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/45622918468); API smoke/native-auth/APK identity focused checks PASS |
| PISONET #255 | \`d01fd1642c105b3b0f6cd3343d1c9b67291f6e09\` | Windows Release PASS [42462978704](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/42462978704); physical COM NOT TESTED |
| QA #290 | \`5c29d15994cee1279058f1eca12f2a3180704292\` | Windows Release workflow PASS [43633486963](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/43633486963); native COM lab NOT INVOKED |
| QA #292 | \`75a3f66d9563e38a0a48b9cf487b0b057a91ea96\` | No exact-head workflow run returned |
| RELEASE #291 | \`bf339a76964a1abe2412fac45392fe06a8e66418\` | No exact-head workflow run returned |
| HARDWARE #389 | \`32547c0ca8d5d64894df95423edcbd19878528f6\` | Poll + Native PASS; Full FAIL |
| HARDWARE #392 | \`c108f2c536eeeb2d14f08f92dfc0b2697e06dc8e\` | Poll + Native PASS; Full FAIL |
| HARDWARE #393 | \`da107d04c9606e420624e1b5e9bce22b8ad7389d\` | Poll + Native PASS; Full FAIL at Controller parity |
| HARDWARE #394 | \`e7392f47040bf16bfee1668c7eafd081afad7cdf\` | Poll PASS; Full FAIL |

#394's base branch ref currently points to #393 head \`da107d04\`; its head is 32 commits ahead / 0 behind that live branch. PR metadata still reports base SHA \`4ea9fe9233f8a7ee51cece32b1dd779a0bba9e74\`. This is a base metadata/stack reconciliation request for HARDWARE, not authorization for MASTER to retarget or restack.

## 6. Governance and blockers

- Master PR #288 remains OPEN / DRAFT / UNMERGED. Before this UTC19 commit it had 342 changed paths, all under \`coordination/phoenix/\`; base \`f4e8a891\` is behind live main \`6be5d19b\`. No rebase or retarget.
- Cleanup issue #266 remains OPEN / 0-of-7 accepted.
- Effective branch protection is UNKNOWN: rulesets list empty; classic branch-protection endpoint returned 403.
- Automation inventory showed Master and a separate Hardware continuation enabled; no exact active title \`Blaze Production Continuation\` was surfaced. CORE remained untouched regardless.
- Registry v11/newer corrections remain NOT_RECOVERED; no Google Drive read connector. No older registry substituted.
- No local physical hardware or native COM test was available.

## 7. Required next actions

1. HARDWARE refreshes PR #395 body and handover after terminal Full; preserve the Controller parity failure.
2. QA independently resolves Controller parity without weakening deny-only assertions.
3. CORE owns the versioned register/poll/coin response producer contract; MASTER does not edit CORE.
4. HARDWARE reconciles #394 base metadata and preserves history.
5. COE owners disposition all 103 uncovered paths and prove exact per-file source blob/mode, licence/NOTICE, import completeness, test identity and exact-head CI.
6. Registry custodian provides authorized v11/newer corrections; repository administrator resolves cleanup #266 and verifies effective branch protection.

## 8. Safety disposition

**PRODUCTION NO-GO.** Independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain mandatory.

No merge, release, flash, secret provisioning, real payment operation, physical test, financial migration or customer cutover occurred.


## 9. Later UTC19 Hardware re-read — 2026-12-01T19:55:00.059Z

The Hardware owner advanced #395 after the first snapshot. Current PR head is \`0776e22c6a5f2191cedfc5d5753640f77f648750\` (docs-only, parent \`568fc873026179a71084629c31dafb2b91133719\`); source/test commit remains \`ad92c98cb351932d59a4e8334028a03fdcfdde0d\`.

- Latest Poll [#46730958341](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46730958341) PASS 3/3.
- Prior Full [#46729952157](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46729952157) terminal FAIL at Controller parity after 14/14 target/platform jobs passed.
- New Full [#46730958350](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46730958350) was run-level IN PROGRESS at readback. Controller parity validation failed; ESP32 core installation failed with upstream HTTP 500 for \`esp32:esp32c3-libs@4.0.0\`; Android passed; 13/14 target jobs passed. Downstream update/simulation/signing/publication jobs were skipped.
- PR #395 description remains stale relative to docs head \`0776e22\` and latest Poll/Full run IDs; Hardware owns the refresh.
- This is not a firmware compile failure claim and does not establish hardware acceptance.


## 10. Later UTC19 terminal Full re-read — 2026-12-01T20:01:30Z

This section supersedes the earlier in-progress readback in §9. The exact run [#46730958350](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46730958350) for PR #395 docs HEAD `0776e22c6a5f2191cedfc5d5753640f77f648750` is now COMPLETED / FAILURE (attempt 2):
- Poll [#46730958341](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46730958341) PASS 3/3.
- Full validation job `142945241123` fails step 14, Controller protocol parity.
- All 14/14 target/platform jobs are terminal SUCCESS. The earlier transient ESP32 package HTTP 500 did not persist in the terminal attempt.
- Downstream update bundle, simulations, signing handoff, prerelease, release and publication jobs are SKIPPED after validation failure.
- No Native synthetic journal run exists at this exact #395 head. Physical GPIO/electrical acceptance was not performed.

### Exact parity source check

At PR #395 head, `tests/controllers.sh` blob `53a7af25fdee9a650e10e870c4204e0fb43239c6` is identical to main and requires `config_revision` in both candidate sketches. The candidate ESP8266 blob `fb3adec70a518521971545691e9857055da87391` and ESP32 blob `653a3a58ecb7b5c68bb3a0124601230b30a03fb3` have zero occurrences; all preceding grep patterns pass. Main's corresponding blobs `bfb94920eb0a189ca01d52e5443954fa133f5423` and `117c6e937e8f12f3890ace2ae23b3a23ff1c3df0` each have one occurrence. The first missing lexical check is the ESP8266 `config_revision` grep. This is source inspection, not a local execution of the test script.

QA owns the deny-only parity assertion correction; CORE owns the future authenticated revision producer contract. Do not add placeholder fields or enable positive remote admission to satisfy the inherited lexical check. HARDWARE owns refreshing PR #395's stale body/handover to docs `0776e22c`, source/test `ad92c98c`, Poll #46730958341 and terminal Full #46730958350.

### #394 base reconciliation

PR #394 head remains `e7392f47040bf16bfee1668c7eafd081afad7cdf`. Its PR metadata base SHA is `4ea9fe9233f8a7ee51cece32b1dd779a0bba9e74`, while its base branch ref currently resolves to #393 head `da107d04c9606e420624e1b5e9bce22b8ad7389d`; PR reports mergeable=false. This is a Hardware-owner reconciliation request only. Master did not retarget or restack it.

The COE #26 route recount remains 102/205 explicit non-broad target matches and 103 uncovered. Manifest source pin f4e8a891 differs from live Experiments main 6be5d19b; destination pin b382d233 matches current PR #26. FROZEN / NO STAGING. No source, destination, subsystem or financial files were changed.

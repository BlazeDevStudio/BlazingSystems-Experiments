# PHX-MASTER UTC04 — #398/#399 deny-only stack, lineage and COE #26 revalidation

**Snapshot:** 2026-12-02T04:50:45Z  
**Role:** PHX-MASTER — coordination and integration audit only  
**Policy:** STRICT NO CODEX; no subsystem source ownership transferred.

## 1. Exact repository refs

| Ref | Exact SHA |
|---|---|
| Experiments main | 6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5 |
| Legacy development | aad3aade72c1156eecba1fed30907c6d0283b2c5 |
| Active v0.6 development | 2fbd2475e9f54878c316fa7cea2f228386b0e859 |
| Master coordination before this update | 4e5bf41acbfb71fde811885ee43b25c947b7ef3d |
| COE main | a6513ab4412b4c014eee2863e45cbe32d06cb243 |
| COE PR #26 | b382d233ff06c8791b1028bed3c617cc7b670d12 |

PR #288 was OPEN / DRAFT / UNMERGED at the start, base main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b, 351 changed paths, all under coordination/phoenix/. Live main is one unrelated commit ahead; no rebase or retarget.

## 2. HARDWARE #398 — current parent

[PR #398](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/398) remains OPEN / DRAFT / UNMERGED.

- Current docs/PR head: cbe8e2f91178982865333366b93dbff1088003fb.
- Source/test head: a8023368bdec7b8014553901a0b978e5681f91e9.
- Base: #397@843b96d3c5dadf8e8b3bc0b6edfacc3207595454.
- The latest change separates fail-closed mutation tests into a dedicated module and updates the canonical Hardware handover. Firmware .ino/.h files are unchanged in the cbe8e2f docs commit.

Exact-head CI:

- Push Poll [#46812205539](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46812205539): 3/3 PASS.
- PR Poll [#46812211560](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46812211560): 3/3 PASS.
- Full [#46812211685](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46812211685): terminal FAIL at Controller protocol parity, validation job 143225225081, step 14. Handover freshness, HND-0700 and CI-0701 pass. All 14/14 target/platform jobs pass. Downstream update, simulation, emulator, signing, candidate, release and publication stages are skipped.

The prior Full run #46811949486 failed at handover freshness before parity; that result is superseded by the corrected cbe8e2f head. The current failure is Controller parity.

The exact-source Poll records 64/64 return-removal mutations rejected, five blocked-poll models, one drain-race model, and host queue scenarios ESP8266 10 / ESP32 8 PASS. These are source/host CI results, not physical acceptance.

## 3. HARDWARE #399 — stale child and description/source mismatch

[PR #399](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/399) remains OPEN / DRAFT / UNMERGED at 9ca2821975a9d4ac417069120bd307a918249115. Its base still pins #398 at 3ec0f6db04cf4fc00a6ccfd0afec4dc3f6981c8a.

Exact-head runs:

- Poll [#46806982655](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46806982655): 3/3 PASS.
- Native synthetic [#46806982569](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46806982569): PASS.
- Full [#46806982812](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46806982812): terminal FAIL at Controller protocol parity step 14; 14/14 target/platform builds PASS.

### Branch lineage

Current #398 head cbe8e2f is not the base used by #399. Comparing #399 head 9ca28219 to current #398 cbe8e2f returns DIVERGED: 10 commits on current #398 not in #399, and 9 commits on #399 not in current #398. This is a stale stacked-child relationship. HARDWARE must reconcile/restack #399 on current #398 after reviewing the new parent handover. MASTER did not rebase or modify either Hardware branch.

### Exact source finding

At #399 head:

- ESP8266 sketch blob f53e10982269c926c71898738531ecd6083bf208 has zero config_revision occurrences.
- ESP32 sketch blob 667d8b54421e3fc1133ce15445c4967bf872c948 has zero config_revision occurrences.
- Current main sketches bfb94920eb0a189ca01d52e5443954fa133f5423 and 117c6e937e8f12f3890ace2ae23b3a23ff1c3df0 each have one.
- Unchanged main test blob 53a7af25fdee9a650e10e870c4204e0fb43239c6 checks for config_revision. This is a lexical parity gate, not authenticated protocol acceptance.

The PR title/body say “Remove dormant coin POST and raw-response clear path,” but the exact diff does not remove these source paths:

- Both sketches set kControllerReceiptDispositionEnabled=false.
- post() allows only register/poll before Wi-Fi/HTTP side effects.
- clearPending() returns false while receipt/disposition authority is false.
- The post("coin") callsite and clearPending helper/calls remain behind the disabled compile-time gate.
- Hardware source-contract blob 4a8cf36db3e4f74f2deacbcf4d8284750b83a007 explicitly requires the guarded coin callsite and both clear dispositions.

Therefore this is a deny-only gate, not literal removal. HARDWARE should either correct the PR title/body and handover wording or actually remove the dormant code and adapt its tests. No source edit was made by MASTER.

The main CGI producer blob 2e3a1430d08cc6606429a042df3b5848f53c7267 still lacks an approved response_sig for register/poll. CORE owns the authenticated producer contract and golden vectors; QA owns independent parity assertions; HARDWARE owns firmware consumers.

## 4. COE #26 — route and intake revalidation

[COE PR #26](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/pull/26) remains OPEN / DRAFT / FROZEN / NO STAGING.

- OWNERSHIP_ROUTES.json blob e4db324315a1b3543fec17a148fbf960170fcb29 remains 11 routes / DRAFT_REVIEW_ONLY; PHX-MASTER target null.
- Its source_ref f4e8a891 is stale against live Experiments main 6be5d19b; destination candidate pin b382d233 matches current PR #26.
- Recomputed against 205 changed paths: 102 explicit non-broad route matches, 103 uncovered, 0 ambiguous.
- Broad Rental destination mapping remains manual-file-mapping-only and copy-forbidden.
- SOURCE_INTAKE.json blob 1b9018ff944f7f673934d0fc2a97e0a0090d3f5f contains 61 runtime rows: 46 byte-identical and 15 derived, while summary says 47/14.
- Intake source commit 6d4c9b48 is historical; destination branch feature/pisowifi-cleanup-stabilization does not match live PR #26 branch integration/ecosystem-nonproprietary-candidate-20261111.
- release_authorized, hardware_tested, full_ci_tested and source_admission_complete are false.
- Five exact-head candidate workflows remain CANCELLED: #43096752563, #43096752800, #43096752557, #43096752609, #43096752632.

No complete source/destination blob, license, import or test-identity inventory was rerun in this activation. Route coverage is not migration completeness. No copy, move, overwrite, cherry-pick, route repin or destination write occurred.

## 5. Other role CI and ownership

| Role / PR | Exact head | Exact-head evidence |
|---|---|---|
| CORE #252 | c82705f2 | Build #42698139210 PASS; CORE remains reserved |
| RENTAL #289 | 68928774 | Build #43653329229 and native-auth #43653329235 PASS |
| RENTAL #328 | 10fc200b | Build #45622918468 FAIL; API21/23 #45622918364, native-auth #45622918551, APK identity #45622918340 PASS |
| PISONET #255 | d01fd164 | Windows Release #42462978704 PASS; physical COM NOT TESTED |
| QA #290 | 5c29d159 | Windows synthetic #43633486963 PASS; native COM NOT INVOKED |
| QA #292 | 75a3f66d | No exact-head workflow run returned |
| RELEASE #291 | bf339a76 | No exact-head workflow run returned; mergeable=false |

No CORE, RENTAL, PISONET, QA, RELEASE or HARDWARE source branch was modified.

## 6. Governance, storage and tests

- Cleanup #266 remains OPEN / 0-of-7.
- Latest recorded branch metadata reports protected=false for Experiments main, legacy development, active v0.6, Master coordination and COE main; rulesets were empty and detailed classic protection endpoints returned 403. Repository administrator must independently verify effective protection.
- Private BLAZE_PROJECT_REGISTRY_v11_20261027.json and newer corrections remain NOT_RECOVERED. No Google Drive read connector is exposed. Older Library snapshots were not substituted; no private IDs or contents were published.
- The active automation inventory shows a separate PHX-HARDWARE task, “Blaze Hourly Production Development.” The exact title “Blaze Production Continuation” was not returned. CORE remains reserved and untouched under the explicit owner instruction.
- Master local suite NOT RUN. A standard git ls-remote attempt failed because DNS could not resolve github.com. No Master GitHub Actions run was returned for the prior head. Role CI above is GitHub evidence, not a local Master test.

## 7. Required next actions

1. PHX-HARDWARE: restack/reconcile #399 on current #398@cbe8e2f; correct #399 description to match the actual deny-only gate, or remove the dormant code and adjust owner tests.
2. PHX-HARDWARE: keep #398 handover/PR exact to cbe8e2f and its terminal Full result.
3. PHX-CORE + PHX-QA: resolve the authenticated register/poll/coin response contract and independent parity vectors; do not add a placeholder config_revision or weaken tests.
4. COE owner: reconcile source pins, destination branch, 46/15 vs 47/14, 103 uncovered paths, license/import/test identity and cancelled CI before any staging proposal.
5. Registry custodian: provide authorized v11 and newer corrections; repository administrator: verify branch protections.
6. MASTER: continue coordination/phoenix-only provenance and cleanup audits.

**Decision: PR #288 remains draft; COE #26 remains frozen; PRODUCTION NO-GO.** No merge, release, flash, secret provisioning, payment operation, physical test or financial migration occurred.
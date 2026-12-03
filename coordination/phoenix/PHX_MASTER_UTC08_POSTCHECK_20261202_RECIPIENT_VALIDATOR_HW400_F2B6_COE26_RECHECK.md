# PHX-MASTER UTC08 post-checkpoint — recipient validator, HARDWARE #400 final head and COE #26 provenance

**Audit time:** 2026-12-02T08:53:36Z  
**Role:** PHX-MASTER — coordination/phoenix, architecture/interface contracts, migration provenance and integration matrices only.  
**Execution policy:** strict NO CODEX. No subsystem source branch, destination staging, payment system, secrets, hardware or release action was touched.

## 1. Exact repository references

| Reference | Exact SHA / state |
|---|---|
| Experiments main | 6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5 |
| Experiments development | blazepwifi-v0.5.3-development @ aad3aade72c1156eecba1fed30907c6d0283b2c5 |
| Active v0.6 comparison branch | blazepwifi-v0.6.0-audit-foundation @ 2fbd2475e9f54878c316fa7cea2f228386b0e859 |
| Master branch before this post-checkpoint | phoenix/master-coordination @ 096430af0af8612bb0d759652f9bb8fd5619f4c0 |
| COE main | a6513ab4412b4c014eee2863e45cbe32d06cb243 |
| COE PR #26 | b382d233ff06c8791b1028bed3c617cc7b670d12 |
| Master PR #288 base | main @ f4e8a891aed8af86d5fd315d28750a0ac3a7372b |

The PR #288 base is one unrelated commit behind live Experiments main. The exact compare is one commit ahead: the unrelated added path “promp CallerID” contains 943 additions. No rebase, retarget or merge was performed.

## 2. BLAZE-COMMS/1 recipient validation

Current Master source: coordination/phoenix/verify_coordination.py blob f2442966cbe6ca93cf0ef69e44ed5d328568b580.  
Current example fixture: COMMUNICATION_EXAMPLE.json blob f7a8ad161df15fbf8eb07ce80f5a0fb327e528b4.

The live validator accepts exactly one registered PHX role or ALL in the to field. Unknown roles and semicolon-delimited multi-target strings are rejected. This matches the protocol’s ROLE-ID-or-ALL contract; do not use arrays or semicolon lists as recipient values.

QA PR #292 remains OPEN / DRAFT at head 75a3f66d9563e38a0a48b9cf487b0b057a91ea96, based on stale Master base b1ca02e2087f3b1a7169ceab9c34e52646e700df. It has no exact-head Actions run. Its body records an earlier 4/4 source-exact result against verifier blob 903df4034f8aa46f66e32de6e0be9b9ab2ca4b48, not the current verifier blob.

A bounded local Python source-extracted harness was run against the current validate_envelope logic and current example values: **4 tests PASS / 0 FAIL**. It covered ALL and PHX-QA positive cases plus PHX-UNKNOWN and PHX-QA;PHX-UNKNOWN denial cases. This is not execution of the complete QA PR test file, the full Master repository suite or GitHub Actions. QA should refresh its test branch against the current Master base and rerun the exact test file at the current source SHA.

## 3. HARDWARE #400 — latest exact head

Current PR #400 head: f2b6bfb364c731cac4b0eabfd8d2c50c6883202a.  
Source/test head: 32ab0441e565d95dfb624cd756664f0e607a5fbd.  
Base: #398 @ cbe8e2f91178982865333366b93dbff1088003fb.

The f2b6 successor changes only the Hardware-owned capture-drain handover file (12 changed lines); firmware and source-test files are unchanged.

| Exact-head workflow | Result |
|---|---|
| Poll #46844091843 | PASS 3/3 |
| Native synthetic #46844091829 | PASS — LAB ONLY |
| Full #46844091899 | TERMINAL FAILURE at Controller protocol parity, validation job 143331941284, step 14 |

The Full run completed all 14/14 target/platform jobs successfully. CI-0701 sync proof passed. Signing, simulation, candidate, release and publication jobs were skipped. The controller parity failure remains unresolved; do not add a placeholder config_revision, invent response_sig or weaken the test. CORE owns authenticated response semantics/golden vectors; QA owns independent parity; HARDWARE owns the consumer and its handovers.

The prior capture-mutation count discrepancy is now corrected by HARDWARE. Current PR #400 and its handover report 76/76 rejected mutations (38 ESP8266 + 38 ESP32); Hardware issue #177 comment 7339966168 independently confirms the exact current Poll log count. MASTER did not edit Hardware-owned records.

Coin admission and relay actuation remain DENIED. Native is synthetic only; physical GPIO/electrical, LittleFS power-loss and device acceptance remain NOT TESTED.

## 4. COE #26 — exact candidate provenance, still frozen

COE main: a6513ab4412b4c014eee2863e45cbe32d06cb243.  
PR #26: OPEN / DRAFT, branch integration/ecosystem-nonproprietary-candidate-20261111, head b382d233ff06c8791b1028bed3c617cc7b670d12, base main.

The candidate has 205 changed paths. The current OWNERSHIP_ROUTES.json blob e4db324315a1b3543fec17a148fbf960170fcb29 remains DRAFT_REVIEW_ONLY with 11 routes; PHX-MASTER target is null. Its source_ref f4e8a891aed8af86d5fd315d28750a0ac3a7372b is stale against live Experiments main 6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5. Its destination_candidate_sha matches PR #26 head b382d233.

Recomputed route coverage remains 102/205, with 103 uncovered and zero ambiguous. No route or destination was changed.

SOURCE_INTAKE.json blob 1b9018ff944f7f673934d0fc2a97e0a0090d3f5f is schema version 8. It still pins historical source commit 6d4c9b487af4d768c4d7627654d119417fcc6e00 and stale destination branch feature/pisowifi-cleanup-stabilization. Its destination field does not match the live PR #26 branch.

| Intake measurement | Current detail | Summary field |
|---|---:|---:|
| Runtime rows | 61 | 61 |
| Byte-identical | 46 | 47 |
| Derived | 15 | 14 |
| Derived tests NOT_RUN | 11 | — |
| Derived tests PENDING_CI_RUN | 4 | — |

Exact recursive test-tree comparison at source main and COE candidate:

- Source tests: 38 files.
- Destination tests: 19 files.
- Same relative path, Git blob and mode: 1.
- Same relative path but differing blob or mode: 3.
- Source relative paths absent at destination: 34.
- Destination-only relative paths: 15.

The project root LICENSE blob is identical at both exact refs (1ee55b94183417be977ca287cd7391f9a6f7e721). This does not complete vendor/subproject license review or prove import completeness. Five candidate workflows remain CANCELLED: 43096752563, 43096752800, 43096752557, 43096752609 and 43096752632.

**Disposition: FROZEN / NO STAGING.** No copy, move, overwrite, cherry-pick, route repin or destination write.

## 5. Other role-owned exact-head CI

| Role / PR | Exact head | Returned exact-head evidence |
|---|---|---|
| CORE #252 | c82705f2de865c89ab733b10efa84f26f56a5cc4 | Build #42698139210 PASS |
| RENTAL #289 | 68928774d0d7cf65adb26bc6b54199a3159d066c | Build #43653329229 PASS; native-auth #43653329235 PASS |
| RENTAL #328 | 10fc200b6dbf470a95e679d3acc58aff4ab2a67f | Build #45622918468 FAIL; API #45622918364, native-auth #45622918551 and APK identity #45622918340 PASS |
| PISONET #255 | d01fd1642c105b3b0f6cd3343d1c9b67291f6e09 | Windows Release #42462978704 PASS; physical COM NOT TESTED |
| HARDWARE #400 | f2b6bfb364c731cac4b0eabfd8d2c50c6883202a | Poll PASS; Native LAB PASS; Full terminal Controller parity FAIL after 14/14 target builds PASS |
| QA #290 | 5c29d15994cee1279058f1eca12f2a3180704292 | Synthetic #43633486963 PASS; native COM NOT INVOKED |
| QA #292 | 75a3f66d9563e38a0a48b9cf487b0b057a91ea96 | No exact-head run returned |
| RELEASE #291 | bf339a76964a1abe2412fac45392fe06a8e66418 | No exact-head run returned |

CORE remained reserved and untouched. Automation inventory shows the separate enabled “Blaze Hourly Production Development” prompt explicitly acts as PHX-HARDWARE; the exact title “Blaze Production Continuation” was not found. MASTER did not start or modify another role’s automation.

## 6. Governance and access

- Cleanup issue #266 remains OPEN with 0/7 tracks checked.
- Financial issues #31/#32, physical acceptance #34 and witness #43 remain OPEN.
- Experiments AGENTS.md was read. COE AGENTS.md returned 404 on main and candidate.
- Branch metadata reports protected=false for inspected branches; repository rulesets are empty. Detailed protection endpoints return 403, so effective branch protection remains unverified and requires administrator confirmation.
- Exact private BLAZE_PROJECT_REGISTRY_v11_20261027.json and newer Drive corrections remain NOT RECOVERED. No Google Drive read connector was exposed. Older Library snapshots were not substituted; no private registry content or IDs were published.

## 7. Test execution boundary

- Source-extracted local recipient harness: 4/4 PASS.
- Master full repository Python/unit suite: NOT RUN.
- Master exact-head GitHub Actions: no runs returned for starting HEAD 096430af0af8612bb0d759652f9bb8fd5619f4c0.
- This report’s source/tree inspection is not claimed as test or CI execution.

## 8. Next exact actions

1. QA refreshes #292 onto current Master and runs the exact recipient test file at the current verifier SHA.
2. CORE publishes the authenticated controller register/poll response contract and golden vectors; QA independently approves parity; HARDWARE implements only the approved consumer.
3. COE integration owner reconciles the 46/15 versus 47/14 intake mismatch, stale source/destination pins, uncovered paths, test identities and full legal review before any staging proposal.
4. Registry custodian provides authorized v11 and newer corrections.
5. Repository administrator verifies effective branch protection.
6. MASTER continues coordination-only work; no subsystem source ownership changes.

**PRODUCTION NO-GO:** independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain unverified.

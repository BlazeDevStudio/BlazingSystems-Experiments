# PHX-MASTER UTC09 — COE #26 route-pin, test-tree, license and HARDWARE #400 controller parity audit

**Audit time:** 2026-12-02T09:00:43Z  
**Role:** PHX-MASTER — coordination/phoenix, architecture/interface contracts, cross-repository migration provenance and integration matrices only.  
**Policy:** strict NO CODEX. No subsystem source branch, COE destination, payment system, secrets, hardware or release action was touched.

## 1. Exact live refs

| Ref | Exact SHA / state |
|---|---|
| Experiments main | 6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5 |
| Legacy development | blazepwifi-v0.5.3-development @ aad3aade72c1156eecba1fed30907c6d0283b2c5 |
| Active v0.6 comparison | blazepwifi-v0.6.0-audit-foundation @ 2fbd2475e9f54878c316fa7cea2f228386b0e859 |
| Master starting branch | phoenix/master-coordination @ 5bf559b8000f201c32757d5981900f45144b89c6 |
| COE main | a6513ab4412b4c014eee2863e45cbe32d06cb243 |
| COE PR #26 | integration/ecosystem-nonproprietary-candidate-20261111 @ b382d233ff06c8791b1028bed3c617cc7b670d12 |
| Master PR #288 base | main @ f4e8a891aed8af86d5fd315d28750a0ac3a7372b |

PR #288 is OPEN / DRAFT / UNMERGED. Its current head at activation was 5bf559b8000f201c32757d5981900f45144b89c6. The exact changed-file list contained 358 paths, all under coordination/phoenix. Live main is one unrelated commit ahead of the PR base: one added path named promp CallerID, 943 additions. No rebase, retarget or merge was performed.

## 2. Control-plane checkpoint drift

The latest issue #172 snapshot and PR #288 description still referenced the earlier UTC08 commit 096430af0af8612bb0d759652f9bb8fd5619f4c0 and 357 changed paths. The actual branch and PR had advanced to 5bf559b8000f201c32757d5981900f45144b89c6 and 358 paths after a UTC08 post-checkpoint commit.

This activation records the actual starting head, adds this report, and synchronizes the current PR description and control-plane body. The older UTC08 history remains intact.

## 3. COE #26 route manifest and intake

Exact source: coordination/phoenix/OWNERSHIP_ROUTES.json blob e4db324315a1b3543fec17a148fbf960170fcb29. Exact candidate intake: Pisowifi/SOURCE_INTAKE.json blob 1b9018ff944f7f673934d0fc2a97e0a0090d3f5f.

| Check | Result |
|---|---|
| Manifest status | DRAFT_REVIEW_ONLY |
| Declared routes | 11 |
| Eligible routes | 9 |
| Candidate changed paths | 205 |
| Explicitly covered | 102 |
| Uncovered | 103 |
| Ambiguous | 0 |
| Source pin | f4e8a891... — STALE vs live main 6be5d19b... |
| Destination pin | b382d233... — MATCHES live PR #26 |

PHX-MASTER has a null target. The broad RENTAL route is manual-file-mapping-required and copy_permitted=false; it is not a recursive copy route. The route verifier reports migration_authorized=false.

SOURCE_INTAKE detail contains 61 runtime rows: 46 byte-identical and 15 derived. Its summary still reports 47 identical and 14 derived. The intake pins historical source 6d4c9b487af4d768c4d7627654d119417fcc6e00 and destination branch feature/pisowifi-cleanup-stabilization, while the live candidate branch is integration/ecosystem-nonproprietary-candidate-20261111.

## 4. Exact test-tree identity

Recursive Git trees were fetched at Experiments main 6be5d19b and COE candidate b382d233; neither tree response was truncated.

| Test identity | Count |
|---|---:|
| Source tests | 38 |
| Destination tests | 19 |
| Same relative path + blob + mode | 1 |
| Same relative path, differing blob or mode | 3 |
| Source paths absent at same destination path | 34 |
| Destination-only paths | 15 |

The source-only set includes controllers.sh, config.sh, security.sh, static.sh, rental.sh, android.sh and other versioned compatibility suites. The destination-only set includes config fault/concurrency, member transaction, voucher transaction and nft guard suites. These are different test identities, not proof that one suite replaces another. Import completeness and exact test-equivalence remain unaccepted.

## 5. License / NOTICE provenance

The source PisoWiFi subtree has eight LICENSE/NOTICE files; the destination candidate has four. The PisoWiFi root LICENSE and the in-scope runtime vendor files qrcode/LICENSE, tailadmin/LICENSE and tailadmin/NOTICE.md match exact blobs and modes. Four additional source license files are under Android/UI paths outside this PisoWiFi-only candidate. Their absence is not classified as a missing PisoWiFi destination file.

This exact match is limited to those four files. It is not full vendor/subproject legal approval. The five COE candidate workflows remain CANCELLED. **COE #26 remains FROZEN / NO STAGING.**

## 6. HARDWARE #400 exact controller parity failure

Current PR/docs head f2b6bfb364c731cac4b0eabfd8d2c50c6883202a; source/test head 32ab0441e565d95dfb624cd756664f0e607a5fbd; base #398@cbe8e2f91178982865333366b93dbff1088003fb.

| Workflow | Exact run | Result |
|---|---:|---|
| Poll | 46844091843 | PASS 3/3 |
| Native synthetic | 46844091829 | PASS — LAB ONLY |
| Full | 46844091899 | TERMINAL FAIL — validation job 143331941284, step 14 |

The exact Full job log shows the handover freshness, HND-0700, CI-0701, BusyBox form-decoder and static/foundation/security/config/gallery steps passing. Step 14 invokes experiment/openwrt/BlazePwifi/tests/controllers.sh and exits 1. Later firmware/build, signing, simulation, release and publication stages are skipped.

The exact test blob 53a7af25fdee9a650e10e870c4204e0fb43239c6 requires the string config_revision in both firmware sketches. Main ESP8266/ESP32 blobs bfb94920eb0a189ca01d52e5443954fa133f5423 and 117c6e937e8f12f3890ace2ae23b3a23ff1c3df0 contain it. Candidate blobs f53e10982269c926c71898738531ecd6083bf208 and 667d8b54421e3fc1133ce15445c4967bf872c948 do not. The common controller.sh blob 54bdc59949884bd3e734f8c07ddeb1d7c2cf9848 still emits config_revision.

This is a source-level lexical compatibility failure. It does not establish an authenticated register/poll response contract. Do not add a dummy field or weaken the test. CORE owns authenticated response semantics and golden vectors; QA owns independent semantic parity; HARDWARE owns the firmware consumer. Coin and relay remain DENIED.

## 7. Other role-owned exact-head CI

| Role / PR | Exact head | Current returned CI |
|---|---|---|
| CORE #252 | c82705f2de865c89ab733b10efa84f26f56a5cc4 | Build #42698139210 PASS |
| RENTAL #289 | 68928774d0d7cf65adb26bc6b54199a3159d066c | Build #43653329229 and native-auth #43653329235 PASS |
| RENTAL #328 | 10fc200b6dbf470a95e679d3acc58aff4ab2a67f | Build #45622918468 FAIL; API/native-auth/APK identity focused runs PASS |
| PISONET #255 | d01fd1642c105b3b0f6cd3343d1c9b67291f6e09 | Windows Release #42462978704 PASS; physical COM NOT TESTED |
| QA #290 | 5c29d15994cee1279058f1eca12f2a3180704292 | Synthetic #43633486963 PASS; native COM NOT INVOKED |
| QA #292 | 75a3f66d9563e38a0a48b9cf487b0b057a91ea96 | No exact-head run returned |
| RELEASE #291 | bf339a76964a1abe2412fac45392fe06a8e66418 | No exact-head run returned; mergeable=false |

CORE remains reserved and untouched by MASTER.

## 8. Cleanup, governance and access

- Cleanup issue #266 remains OPEN. MASTER's checklist remains unchecked: the full duplicate/canonical/dead-code inventory is not complete. No mass move, rename or deletion was attempted.
- Experiments AGENTS.md was read from main. COE AGENTS.md returned 404 on main/candidate.
- The canonical Cloud Artifact Policy and Storage Handover links in AGENTS.md could not be read through the current GitHub connector.
- Branch-protection reads returned 403; repository rulesets are empty. Effective protection is not verified.
- The exact private BLAZE_PROJECT_REGISTRY_v11_20261027.json and newer corrections were not accessible. No Google Drive read connector is exposed; older Library snapshots were not substituted. No private registry data or IDs were published.
- Automation inventory shows enabled PHX-HARDWARE task “Blaze Hourly Production Development”. The exact title “Blaze Production Continuation” was not found in inventory. CORE remains reserved by user instruction; no CORE work or automation change was made.

## 9. Execution evidence and limits

- GitHub exact branch/PR/issue reads, current role CI reads, Full job steps/logs, recursive tree comparisons, route-coverage computation, intake row recount and license/blob/mode comparisons were executed.
- These connector-side assertions are not the repository Python test suite.
- A local Git clone was attempted but blocked because the container could not resolve github.com. Master repository tests were NOT RUN.
- No Master Actions run was returned for starting HEAD 5bf559b8000f201c32757d5981900f45144b89c6.
- No subsystem source branch, COE destination file, private Drive record, payment system, secret, router or physical device was changed or touched.

## 10. Next exact actions

1. COE integration owner: correct the 46/15 vs 47/14 intake summary, stale source/destination pins and destination branch; resolve all 103 uncovered paths and exact test/license identities before any staging proposal.
2. CORE: publish the authenticated controller register/poll response contract and golden vectors.
3. QA: independently verify semantic parity against the approved contract.
4. HARDWARE: update its consumer only after contract approval, then rerun exact-head Full CI.
5. Registry custodian: provide authorized v11 and newer corrections; repository administrator: verify effective branch protection.
6. MASTER: complete the full coordination/source-ownership and duplicate/dead-code inventory before checking the MASTER item on cleanup #266.

**PRODUCTION NO-GO:** independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain unverified.

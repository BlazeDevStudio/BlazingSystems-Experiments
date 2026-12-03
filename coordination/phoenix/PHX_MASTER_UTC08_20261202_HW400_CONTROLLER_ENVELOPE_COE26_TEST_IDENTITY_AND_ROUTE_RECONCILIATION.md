# PHX-MASTER UTC08 — controller envelope/parity boundary, capture-mutation count, and COE provenance reconciliation

**Updated:** 2026-12-02T08:00:39Z
**Role:** PHX-MASTER / coordination and integration only
**Task ID:** null (no numeric task assigned in the live Master checkpoint)
**Strict NO CODEX:** maintained

## 1. Exact starting state

- Experiments default branch: main@6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5.
- Legacy development: blazepwifi-v0.5.3-development@aad3aade72c1156eecba1fed30907c6d0283b2c5.
- Active v0.6: blazepwifi-v0.6.0-audit-foundation@2fbd2475e9f54878c316fa7cea2f228386b0e859.
- Master branch start: phoenix/master-coordination@67a7c228d57043e2f97ca0afd319640b09d2e2a4.
- COE main: a6513ab4412b4c014eee2863e45cbe32d06cb243.
- COE integration PR #26: integration/ecosystem-nonproprietary-candidate-20261111@b382d233ff06c8791b1028bed3c617cc7b670d12.
- Master PR #288: OPEN / DRAFT / UNMERGED; base main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b.

The compare endpoint confirms live main is one commit ahead of PR #288 base, with only the unrelated “promp CallerID” addition (943 lines). No rebase or retarget was performed.

## 2. PR #288 scope correction

Before this activation, the paginated changed-file list contained 356 paths, all under coordination/phoenix/. The UTC07 issue snapshot stated 362; the exact PR file-list readback is 356 and supersedes that stale count. This activation changes six already-listed coordination files and adds one report, so the expected final path count is 357. Final readback is required.

## 3. HARDWARE #400 — exact-head CI and source evidence

Current PR head c87ceb656cbf4ab0f8bd08762368075bcce7d836; base #398@cbe8e2f91178982865333366b93dbff1088003fb.

- Poll [46835255365](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46835255365): PASS 3/3. Exact-source job 143301987871; PSA 3.3.13 job 143301987188; PSA 4.0.0 job 143301987648.
- Native synthetic [46835255431](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46835255431): PASS / LAB ONLY.
- Full [46835255001](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46835255001): terminal FAILURE at Controller protocol parity, validation job 143302230726, step 14. All 14/14 target/platform jobs passed. Downstream signing, candidate, release and publication jobs were skipped.

The exact Poll job log was downloaded and counted: 76 capture mutation rejection lines, split 38 ESP8266 / 38 ESP32. Host bounded-queue scenarios are ESP8266 15 and ESP32 13. The current Hardware PR body and handover say 72/72. This discrepancy is assigned to HARDWARE; MASTER did not edit Hardware-owned PRs or handovers.

### Controller parity interpretation

- The current main test script blob 53a7af25fdee9a650e10e870c4204e0fb43239c6 checks both sketches for a literal config_revision token with grep. It is a lexical compatibility assertion, not a semantic authenticated-protocol test.
- Main ESP8266 and ESP32 firmware blobs bfb94920eb0a189ca01d52e5443954fa133f5423 and 117c6e937e8f12f3890ace2ae23b3a23ff1c3df0 each parse config_revision.
- Main controller helper blob 54bdc59949884bd3e734f8c07ddeb1d7c2cf9848 emits config_revision in the nested controller object returned by register|ping and poll.
- Candidate #400 ESP8266 and ESP32 blobs f53e10982269c926c71898738531ecd6083bf208 and 667d8b54421e3fc1133ce15445c4967bf872c948 contain no config_revision token because the deny-only candidate intentionally discards register/poll response bodies and keeps receipt/disposition authority disabled.
- Main CGI blob 2e3a1430d08cc6606429a042df3b5848f53c7267 does not sign controller register/poll responses. Its response_sig fields belong to member-specific endpoints and cannot be reused as controller signatures.

This is not a reason to add a dummy field, invent a signature, or weaken the test. CORE must publish the authenticated controller contract and golden vectors; QA must independently review semantic parity; HARDWARE may then implement the approved consumer. Coin and relay remain DENIED.

## 4. COE #26 — exact route, test-identity and license provenance

Current refs: COE main a6513ab4412b4c014eee2863e45cbe32d06cb243; PR #26 b382d233ff06c8791b1028bed3c617cc7b670d12; Experiments main 6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5.

- OWNERSHIP_ROUTES.json blob e4db324315a1b3543fec17a148fbf960170fcb29: 11 routes, 9 selective/reimplementation review routes, one manual mapping route and one Master coordination-only route with null target. Source pin f4e8a891 is stale.
- Exact PR #26 changed-file list: 205. Recomputed eligible-prefix coverage: 102 covered, 103 uncovered, zero ambiguous.
- SOURCE_INTAKE.json blob 1b9018ff944f7f673934d0fc2a97e0a0090d3f5f: 61 runtime rows, detailed 46 byte-identical / 15 derived, summary 47 / 14. Source pin is historical 6d4c9b48; destination branch field is stale versus the live PR branch.
- Recursive Git-tree test comparison: source 38, destination 19; 1 same-relative-path exact blob, 3 same path with differing blob, 34 source paths absent at that relative destination path, 15 destination-only tests.
- Project root LICENSE blob 1ee55b94183417be977ca287cd7391f9a6f7e721 is identical. Source has additional Android/UI/vendor license files outside the current PisoWiFi target subset. This is not a complete legal or import review.
- All five destination workflows remain CANCELLED: 43096752563, 43096752800, 43096752557, 43096752609, 43096752632.

PR #26 remains FROZEN / NO STAGING. No route repin, copy, move, overwrite, cherry-pick or destination write occurred.

## 5. Other role CI

- CORE #252 c82705f2: Build 42698139210 PASS; CORE reserved and untouched.
- RENTAL #289 68928774: Build 43653329229 PASS; native-auth 43653329235 PASS.
- RENTAL #328 10fc200b: Full build 45622918468 FAIL; API21/23 45622918364, native-auth 45622918551 and APK identity 45622918340 PASS.
- PISONET #255 d01fd164: Windows Release 42462978704 PASS; physical COM NOT TESTED.
- QA #290 5c29d159: synthetic 43633486963 PASS; native COM NOT INVOKED.
- QA #292 75a3f66d: no exact-head run returned.
- RELEASE #291 bf339a76: no exact-head run returned.

No subsystem source branch was changed.

## 6. Governance and access blockers

- Cleanup #266 OPEN / 0-of-7.
- Financial #31/#32, acceptance #34 and witness #43 remain OPEN.
- Branch metadata reports protected=false for Experiments main, legacy development, active v0.6 and COE main; both rulesets lists are empty. Detailed branch-protection endpoints returned 403. Effective Master branch protection remains unverified; repository administrator verification is required.
- Experiments AGENTS.md blob d8777e3b58efc41caa5aa3c969c932aee9103d5f was read at the active Master branch. COE AGENTS.md returned 404 on main and the PR #26 candidate.
- The exact private BLAZE_PROJECT_REGISTRY_v11_20261027.json and newer corrections remain NOT RECOVERED. No Google Drive read connector is exposed in this runtime; Library search did not find v11. Older snapshots were not substituted. No private IDs or registry contents were published.
- Automation inventory surfaced enabled PHX-HARDWARE task “Blaze Hourly Production Development”. The exact title “Blaze Production Continuation” was not returned. CORE remains reserved by the user's explicit instruction; no CORE work or automation change occurred.

## 7. Tests and verification performed in this activation

**Source/tree and connector-side reconciliation:**
- Recomputed route coverage from 205 exact PR paths and the current route manifest: 102/205, 103 uncovered, zero ambiguous.
- Parsed all 61 SOURCE_INTAKE runtime rows and verified the 46/15 versus 47/14 discrepancy.
- Compared exact recursive source and destination Git trees for test path identity and license inventory.
- Downloaded exact Hardware Poll and Full job logs; counted 76 mutation rejection lines and confirmed Full step 14 failure.
- Compared PR #288 base to live main: one unrelated commit ahead.
- PR #288 starting changed-file list: 356; all coordination/phoenix.
- Master Actions at starting HEAD 67a7c228 returned no runs.

**Not executed:** Master repository Python/unit suite, local git diff/check, new Master GitHub Actions, physical COM, native hardware, power cuts, device soak or payment tests. These must not be inferred from source inspection or other roles' CI.

## 8. Next exact actions

1. HARDWARE: reconcile the 72/72 PR/handover claim with the 76 exact Poll log entries; retain the Controller parity failure.
2. CORE: publish authenticated controller register/poll response semantics, canonical signed bytes, target/device binding, freshness/revision and golden vectors.
3. QA: independently review semantic parity and deny-only test compatibility; do not reduce coverage to a token grep.
4. HARDWARE: implement only the approved consumer and rerun exact-head Poll/Full.
5. COE owner: correct intake counts and stale pins; complete per-file route, test-identity, import and licensing review before any staging proposal.
6. Registry custodian: provide authorized v11 and newer corrections through an actual Drive read connector.
7. Repository administrator: verify effective branch protection and rulesets.

## 9. Release boundary

**PRODUCTION NO-GO.** Independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain mandatory.

No merge, release, flash, secret provisioning, real payment operation, physical test or financial migration occurred.
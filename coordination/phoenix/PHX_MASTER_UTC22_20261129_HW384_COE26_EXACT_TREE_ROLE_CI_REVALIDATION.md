# PHX-MASTER UTC22 — HARDWARE #384, COE #26 exact-tree provenance and role-CI revalidation

**Task:** PHX-MASTER-20261129T22Z-HW384-COE26-EXACT-TREE-ROLE-CI-REVALIDATION  
**Role:** PHX-MASTER  
**Repository:** BlazeDevStudio/BlazingSystems-Experiments  
**Branch:** phoenix/master-coordination  
**Starting HEAD:** e9877965a7f06feff6bf08129655703cc8cfe669  
**Evidence window:** 2026-11-29 UTC22  
**Status:** coordination-only update; PR #288 remains draft/unmerged; **PRODUCTION NO-GO**.

## Authority and instructions reread

This activation reread the uploaded 00_MASTER_PROJECT_PHOENIX(1).txt, current Library README_FIRST(20261114-191926).md, COMMUNICATION_PROTOCOL(20261114-191925).md (BLAZE-COMMS/1), repository AGENTS.md, repository README, live #172 and #266, PR #288, the 11-route OWNERSHIP_ROUTES.json, role PRs/CI, COE main and PR #26, and the active-v0.6 handover policy/current handover files.

- Experiments AGENTS.md at main blob d8777e3b58efc41caa5aa3c969c932aee9103d5f.
- Experiments README at main blob feb909e3f74ffb7b5b22df50399ccd127ada3b95.
- Cloud Artifact Policy at BlazeDevStudio/BlazingSystems@main, blob 5e503925750c4e511314e4b7624579d82f60aae2.
- Cloud Storage Recovery Handover at BlazeDevStudio/BlazingSystems@main, blob a15f14cb3baf46424b820e1a921462794422f06b.

Strict NO CODEX. No Codex app, CLI, API, agent or workflow was used.

The canonical private BLAZE_PROJECT_REGISTRY_v11_20261027.json and newer corrections were not available in the authorized Library/connector surface. Exact-title Library search surfaced older v5-v7 snapshots only; they were not substituted. No Google Drive connector was exposed. No private registry contents or identifiers are included here.

## Exact live repository references

| Reference | Exact SHA / state |
|---|---|
| Experiments default main | 6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5 |
| Named development blazepwifi-v0.5.3-development | aad3aade72c1156eecba1fed30907c6d0283b2c5 |
| Active v0.6 blazepwifi-v0.6.0-audit-foundation | 2fbd2475e9f54878c316fa7cea2f228386b0e859 |
| Master starting head | e9877965a7f06feff6bf08129655703cc8cfe669 |
| PR #288 historical base | f4e8a891aed8af86d5fd315d28750a0ac3a7372b |
| COE default main | a6513ab4412b4c014eee2863e45cbe32d06cb243 |
| COE PR #26 | b382d233ff06c8791b1028bed3c617cc7b670d12 |

There is no literal branch named development; the named v0.5.3 development branch above is the live development reference. PR #288 was OPEN / DRAFT / UNMERGED at the starting head, with 308 changed paths, all under coordination/phoenix/. Its historical base remains unchanged. No rebase, retarget, force update or merge occurred.

OWNERSHIP_ROUTES.json remains blob e4db324315a1b3543fec17a148fbf960170fcb29: 11 routes, DRAFT_REVIEW_ONLY, PHX-MASTER target null. No ownership route or subsystem source path was changed.

## HARDWARE #384 — exact current head and source findings

[PR #384](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/384) remains OPEN / DRAFT / UNMERGED.

- Branch: phoenix/hw-active-v06-output-guard-offsets-20261129-utc21.
- Current PR/docs head: 45a06670dabe43fa75d4e044ff98e3e251e76d32.
- Source/test SHA: cf24f4052c1a7a743033eb58b399b0f5992d23c8.
- Parent #383: 47dd4c91a68a5184b9ba0daccb391a34965cd4dd.
- Upstream #382: 89660598ea4d375a4c4b249c87e9e0cae2814c4d, still deny-only.
- Candidate firmware blobs remain ESP8266 a5751ab8c870027101af2626bfce539f5c5d99b2 and ESP32 97bc0678e0a67dc00ecc53589cef4c42eeec7f6a.

PR #384 changes seven paths: the Hardware Poll workflow, Hardware handover/state/ledger and dated handover documents, plus the Hardware-owned output_enable_sequence_lab.py. It does not change either production .ino sketch or a shared runtime/API contract.

The host-lab regression now covers LF, CRLF and mixed multiple continued #include directives on both boards. It checks exact original guard/diagnostic preservation, normalized-vs-original offset divergence, and rejection when each writeLogical, digitalWrite or pinMode guard is removed: 18 missing-guard failure injections across six board/fixture combinations.

### Exact-head CI

| Workflow | Run | Result |
|---|---:|---|
| Poll / exact source + Mbed TLS 3.3.13 + 4.0.0 | [#46317589505](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46317589505) | PASS (3/3 jobs) |
| Full | [#46317589504](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46317589504) | FAIL |

Poll exact-source job 141517940427, Mbed jobs 141517940264 and 141517940410 all PASS. The exact-source log records six board/fixture combinations, 18 failure injections, 4/4 output-enable sequence checks, timeout/PSA injections, ledger self-test 5/5 and append-only prefix verification.

Full CI-0701 job 141517940502 PASS; HND-0700 and CI-0701 pass in validation job 141517992363. The same validation job fails at QA-owned tests/controllers.sh / Controller protocol parity. All 14/14 target/platform jobs pass (ESP8266, ESP32, Android and 11 firmware targets); update bundle, simulations, signing handoff, candidate gate and publication are skipped. No Native workflow run was returned for exact #384 head; parent #383's Native PASS is not relabeled as #384 evidence.

### Controller parity and P0 remain open

The current main tests/controllers.sh blob 53a7af25fdee9a650e10e870c4204e0fb43239c6 requires config_revision at line 21.

| Firmware | Blob | config_revision occurrences |
|---|---|---:|
| Candidate ESP8266 | a5751ab8 | 0 |
| Candidate ESP32 | 97bc0678 | 0 |
| Active-v0.6 ESP8266 base | 12c4bb82b6fddafe813674a0b5f692c1d3634073 | 1 |
| Active-v0.6 ESP32 base | 29f1125d52ff474a0d028ad41f7af201be1f0f9d | 1 |

The Full log shows tests/controllers.sh exiting 1. Do not add a decoy field or weaken QA. CORE owns authenticated/versioned producer semantics, HARDWARE owns firmware consumers, QA owns independent semantic assertions, and MASTER coordinates only.

P0 [#177](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/177) remains OPEN / NOT ACCEPTED. Active-v0.6 base ordering is ESP8266 poll line 354 before first coin sample line 357, and ESP32 line 314 before line 318. Candidate #384 still polls before sampling at ESP8266 377→382 and ESP32 336→341. This host-lab guard-offset expansion does not fix pulse loss. Keep coin/relay admission denied.

### Hardware handover freshness correction request

The current #384 PROJECT_HANDOVER.md and CURRENT_STATE.md top blocks still cite docs head 3aa6cf4dbd87b80b4deb1bed6d90f2c21623c500, while live PR/docs head is 45a06670dabe43fa75d4e044ff98e3e251e76d32. HND-0700 passes, but the visible current-head pointers are stale. HARDWARE owns refreshing its own handover files and #177 body/pointers; MASTER did not edit Hardware-owned files or issues.

The large CHANGE_LEDGER.md blob SHA is 6757a7516a78a7563740cadeda27a565f87a917a, but its content was not returned by the connector even with a bounded read request. The PR body reports that the exact prior ledger prefix was restored and append-only Poll checks passed; the full ledger body was not independently re-read in this activation. HARDWARE should provide a bounded tail excerpt or split read range for independent review.

## COE #26 — exact recursive-tree, tests, licence and intake audit

[COE PR #26](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/pull/26) remains OPEN / DRAFT / FROZEN at b382d233ff06c8791b1028bed3c617cc7b670d12, branch integration/ecosystem-nonproprietary-candidate-20261111, base COE main a6513ab4412b4c014eee2863e45cbe32d06cb243.

- Pinned source: Experiments commit 6d4c9b487af4d768c4d7627654d119417fcc6e00; recursive tree 9b0ec594cb5d2bfe62d09d4a7fb9a254b9ffad3f, 2,391 entries, not truncated.
- Destination: COE commit b382d233ff06c8791b1028bed3c617cc7b670d12; recursive tree 8a7d4cf81d7227118b876c1138dd2da12345fefa, 286 entries, not truncated.
- SOURCE_INTAKE.json blob 1b9018ff944f7f673934d0fc2a97e0a0090d3f5f; MIGRATION_MAP.md blob b54fc15d83bc2269de03db8aadd0e76259fd13d9.

**Runtime:** 61/61 source and destination blob/mode identities match the intake. The actual classification is 46 byte-identical / 15 derived, while the intake summary still says 47 / 14.

**Original tests:** all 4/4 intake test rows match exact source/destination blobs and modes.

**Derived tests:** 19 destination shell tests consist of four original rows plus 15 derived files. The map lists 14 derived rows; 12 recorded hashes match. The two stale rows are:
- Pisowifi/tests/run_focus.sh: recorded fa1f4f2c6393504499d50659d8bf980caf7ff85b; actual 2b7b861ec63cf811d18d0e63b11a65efd1bec0e9.
- Pisowifi/tests/member_txn_journal.sh: recorded 01dc9c65ae9d74eaafb403d47aebcd20edd14390; actual d04df3c6f3ada60b9fda8c8c04230dd31e37019a.
- Pisowifi/tests/voucher_txn_journal.sh exists at 4277a56af800b930135745bb942d62b6d580cb99 but has no migration-map row.

**Scoped legal artifacts:** all 4/4 compared byte-for-byte and mode-for-mode:
- PisoWiFi LICENSE 1ee55b94183417be977ca287cd7391f9a6f7e721.
- QR LICENSE 150770c0fc2994865ccdbef6662735cc083e780d.
- TailAdmin LICENSE cb92d4176b21b0594e5a6caf94d79340505e3d33.
- TailAdmin NOTICE f0425bbbe34c1227311098173b1eae0c3e2a807b.

The intake still pins destination branch feature/pisowifi-cleanup-stabilization, not live PR branch integration/ecosystem-nonproprietary-candidate-20261111. The separate Hardware subtree is not covered by the 61-row PisoWiFi manifest and still needs its own source/test provenance map. COE #27 at 009f70cc2c2775039a5fb072c9d4fdedee76cfc7 has Case and Hardware/Shared CI PASS, but that does not prove upstream source provenance for #26.

All five PR #26 candidate workflows remain CANCELLED: #43096752563, #43096752800, #43096752557, #43096752609 and #43096752632. Intake still says release_authorized=false, hardware_tested=false, full_ci_tested=false, and source_admission_complete=false.

**No destination staging, copying, moving, cherry-picking, overwriting or writes occurred.**

## Other role PRs and exact-head CI

| Role / PR | Exact head | Current exact-head evidence |
|---|---|---|
| CORE #252 | c82705f2de865c89ab733b10efa84f26f56a5cc4 | Build #42698139210 PASS; CORE owner-reserved and untouched. |
| RENTAL #289 | 68928774d0d7cf65adb26bc6b54199a3159d066c | Build #43653329229 and native-auth #43653329235 PASS. |
| RENTAL #328 | 10fc200b6dbf470a95e679d3acc58aff4ab2a67f | Full #45622918468 FAIL; API21/23 #45622918364, native-auth #45622918551 and APK identity #45622918340 PASS. |
| PISONET #255 | d01fd1642c105b3b0f6cd3343d1c9b67291f6e09 | Windows Release #42462978704 PASS; native COM acceptance NOT TESTED. |
| HARDWARE #381 | 8ad96e67463efd8ece37899810e822dafb7d052f | Poll #46261961361 + Mbed #46261961368 PASS; Native #46261961398 PAY-0745 FAIL; Full #46261961393 controller parity FAIL. Separate #354 child. |
| HARDWARE #382 | 89660598ea4d375a4c4b249c87e9e0cae2814c4d | Poll #46289526874 + Native #46289526844 PASS; Full #46289526928 controller parity FAIL; deny-only. |
| HARDWARE #383 | 47dd4c91a68a5184b9ba0daccb391a34965cd4dd | Poll #46312937511 + Native #46312937482 PASS; Full #46312937554 controller parity FAIL. |
| HARDWARE #384 | 45a06670dabe43fa75d4e044ff98e3e251e76d32 | Poll #46317589505 PASS; Full #46317589504 controller parity FAIL; no Native run returned at this exact head. |
| QA #290 | 5c29d15994cee1279058f1eca12f2a3180704292 | Windows synthetic #43633486963 PASS; not native acceptance. |
| QA #292 | 75a3f66d9563e38a0a48b9cf487b0b057a91ea96 | No exact-head workflow run returned. |
| RELEASE #291 | bf339a76964a1abe2412fac45392fe06a8e66418 | No exact-head workflow run returned; mergeable=false. |
| COE RELEASE #35 | bc57ba8ecc5245ce538c6770a45bb25e2b8b5ef3 | Case #45897198239 PASS; sandbox #45897198204 and Hardware/Shared #45897198326 FAIL. |
| COE CORE #45 | 9d76a134c1f6512aa40c20ec4d247306a71a8cce | Overlay/Shell #44295049727 + Case #44295049903 PASS; not durable-finance acceptance. |
| COE INTERCON #49 | aeb8ff11b2f5db9a5f86280ab62ab988245f3919 | Stage 5.1 #44646341873 + Case #44646341992 PASS; Hardware/Shared #44646341922 FAIL. |
| COE HARDWARE #27 | 009f70cc2c2775039a5fb072c9d4fdedee76cfc7 | Case #43079646393 + Hardware/Shared #43079646264 PASS; not upstream provenance proof for #26. |

These are scoped CI results only. They do not transfer ownership or imply physical/native acceptance. CORE, RENTAL, PISONET, HARDWARE, QA and RELEASE source branches were not modified. PR #288 had no exact-head workflow run returned.

## Governance, automation and execution limits

- Cleanup #266 remains OPEN / 0-of-7 accepted.
- Branch metadata reports protected=false for Experiments main, named development, active v0.6 and Master coordination, and for COE main. Repository rulesets lists returned []. Classic branch-protection reads returned HTTP 403 Resource not accessible by integration. Effective organization-level policy is NOT VERIFIED; repository administrators must supply an authorized ruleset/protection readback.
- Automation inventory returned 17 tasks. The visible enabled Blaze Hourly Production Development task is PHX-HARDWARE; the exact title Blaze Production Continuation did not appear. CORE remained reserved under the user's instruction; no CORE work or automation change occurred.
- The private registry v11/newer corrections remain NOT ACCESSIBLE; no older snapshot was substituted and no private data was published.
- Local git ls-remote failed with Could not resolve host: github.com. No local repository checkout was available. The Master suite (coordination/phoenix/test_architecture_contracts.py, test_verify_coordination.py, test_snapshot_identity.py, test_verify_migration_map.py, test_verify_source_intake_manifest.py) and verify_coordination.py were NOT RUN.
- API-backed recursive-tree/blob/mode comparisons, source inspection, CI/job-log inspection and handover reads were executed. These are not represented as local Master test-suite passes.

## Next exact owner actions

1. HARDWARE refreshes its own #384 PROJECT_HANDOVER.md / CURRENT_STATE.md docs-head pointers to 45a06670, updates the #177 body/pointers, and supplies a bounded CHANGE_LEDGER.md tail for independent readback.
2. CORE, QA and HARDWARE resolve the authenticated/versioned controller producer-consumer contract on one exact SHA; no dummy config_revision and no weakened assertion.
3. HARDWARE resolves active-v0.6 poll-before-first-sample P0 without enabling coin/relay admission.
4. COE integration owner corrects the 46/15 summary, adds the voucher row, fixes two stale hashes and destination branch pin, and supplies separate Hardware provenance before any staging review.
5. Registry custodian provides authorized private v11/newer corrections; repository administrator supplies effective branch-protection/ruleset evidence.
6. MASTER obtains a network-enabled non-Codex checkout and runs the actual coordination test suite.

No merge, release, signing, secret provisioning, hardware flashing, physical tests, payment operation, financial migration or customer cutover occurred. Independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, **150 real power cuts**, **30-device/24-hour soak**, and owner-authorized release gates remain unverified. **PRODUCTION NO-GO.**

# PHX-MASTER UTC05 — HARDWARE #400 deny-only contract, role CI and COE #26 revalidation

**Snapshot:** 2026-12-02T05:47:47Z  
**Role:** PHX-MASTER — coordination, architecture/interface contracts and migration provenance only  
**Policy:** STRICT NO CODEX. No subsystem source ownership transferred.

## 1. Exact repository refs

| Ref | Exact SHA |
|---|---|
| Experiments default main | 6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5 |
| Legacy development branch blazepwifi-v0.5.3-development | aad3aade72c1156eecba1fed30907c6d0283b2c5 |
| Active v0.6 branch blazepwifi-v0.6.0-audit-foundation | 2fbd2475e9f54878c316fa7cea2f228386b0e859 |
| Master coordination starting HEAD | d8917bd3e11361c72059f841bc7a1d9434c52cc2 |
| COE default main | a6513ab4412b4c014eee2863e45cbe32d06cb243 |
| COE PR #26 candidate | b382d233ff06c8791b1028bed3c617cc7b670d12 |

PR #288 was OPEN / DRAFT / UNMERGED at the start, head d8917bd3, base main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b, 352 changed paths. Live Experiments main is 6be5d19b; the base is one unrelated commit behind. No rebase, retarget or merge.

## 2. HARDWARE #400 — current deny-only restack

[HARDWARE PR #400](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/400) is OPEN / DRAFT / UNMERGED.

- Branch: phoenix/hw-deny-only-controller-restack-20261202-utc05.
- Current docs/PR head: d76aa4ce2310a665c8a215c67ecd97ce68199fc7.
- Base: current #398 head cbe8e2f91178982865333366b93dbff1088003fb.
- Firmware source commit: beaf4f28f96ac0995a380468b72f5b36651c2966.
- Test-only RED commit: 05c7ae4002534b01513fffd9d80910ea49cfdd0b.
- ESP8266 sketch blob: f53e10982269c926c71898738531ecd6083bf208.
- ESP32 sketch blob: 667d8b54421e3fc1133ce15445c4967bf872c948.
- Hardware source-contract blob: 4a8cf36db3e4f74f2deacbcf4d8284750b83a007.
- Current handover blob: 4cec85466edaaafb405038bbb3df232855f4d24f.

### Exact behavior and interface boundary

The current implementation is a deny-only gate, not literal source removal:

1. Both sketches set kControllerReceiptDispositionEnabled=false while the CORE/QA event-bound receipt/disposition contract is unapproved.
2. post() allows register and poll only, returning before Wi-Fi/HTTP setup for every other action.
3. clearPending() returns false before pending-sequence commit/abandon while authority is disabled.
4. Pending coin dispatch and the retained post("coin") / clearPending callsites remain behind the disabled branch; pending evidence is held.
5. Remote configuration remains denied; controller, coin, relay, LED and insert-mode outputs are forced off and active target is cleared.
6. The poll response is discarded; no response is treated as an authenticated configuration envelope.

The PR title accurately describes a hold/deny-only gate. The current PR body was updated by HARDWARE at 05:44:46Z, but its Full-run paragraph still predates the latest job readback; HARDWARE owns the terminal refresh. MASTER did not edit the Hardware PR or branch.

### Exact-head CI

- Poll [#46819133318](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46819133318): **PASS 3/3**. Exact-source job 143248162348 PASS; ESP32 PSA 3.3.13 job 143248162034 PASS; PSA 4.0.0 job 143248162350 PASS.
- Native synthetic [#46819133392](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46819133392): **PASS**. This is synthetic only.
- Full [#46819133364](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46819133364): run still IN_PROGRESS at latest read. Handover freshness, HND-0700 and CI-0701 pass. Validation job 143248328027 has a completed failure at Controller protocol parity, step 14. All 14/14 target/platform jobs have completed PASS, including Android. Downstream update/simulation/sign/release/publication stages are skipped after validation failure.
- The test-only RED on 05c7ae4 was expected before the source port and is historical to that earlier head; it is not a failure of the current source-fix head.

The exact-source job verifies the deny-only contract and reports 22 deny-only mutations rejected (11 per board), plus the existing 64/64 capture failure injections and host C++ queue scenarios ESP8266 10 / ESP32 8. These are CI/host results, not hardware acceptance.

### Stack reconciliation

#399 remains OPEN / DRAFT at 9ca2821975a9d4ac417069120bd307a918249115, based on stale #398 head 3ec0f6db04cf4fc00a6ccfd0afec4dc3f6981c8a. It remains diverged 10 commits behind current #398 and 9 commits ahead. #400 is a new child of current #398 cbe8e2f; #399 was not rebased, force-pushed or overwritten. HARDWARE should decide whether to close/mark #399 superseded after owner review.

#398 exact-head PR Poll #46812211560 passed 3/3; Full #46812211685 failed Controller parity after 14/14 target builds passed. #397 exact-head Poll #46795449501 passed 3/3; Native synthetic #46795449412 passed; Full #46795449593 failed Controller parity after 14/14 target builds passed.

## 3. Cross-role CI and ownership

| Role / PR | Exact head | Exact-head evidence |
|---|---|---|
| CORE #252 | c82705f2de865c89ab733b10efa84f26f56a5cc4 | Build #42698139210 PASS; CORE remains reserved and untouched |
| RENTAL #289 | 68928774d0d7cf65adb26bc6b54199a3159d066c | Build #43653329229 and native-auth #43653329235 PASS |
| RENTAL #328 | 10fc200b6dbf470a95e679d3acc58aff4ab2a67f | Build #45622918468 FAIL; API21/23 #45622918364, native-auth #45622918551 and APK identity #45622918340 PASS |
| PISONET #255 | d01fd1642c105b3b0f6cd3343d1c9b67291f6e09 | Windows Release #42462978704 PASS; physical COM NOT TESTED |
| QA #290 | 5c29d15994cee1279058f1eca12f2a3180704292 | Windows synthetic #43633486963 PASS; native COM NOT INVOKED |
| QA #292 | 75a3f66d9563e38a0a48b9cf487b0b057a91ea96 | No exact-head workflow run returned |
| RELEASE #291 | bf339a76964a1abe2412fac45392fe06a8e66418 | No exact-head workflow run returned; mergeable=false |

CORE owns authenticated register/poll/coin producer semantics and golden vectors. QA owns independent protocol-parity assertions. HARDWARE owns ESP consumers and Hardware handovers. RENTAL, PISONET and RELEASE retain their source branches and test ownership. No subsystem source branch was modified by MASTER.

## 4. COE #26 — route, intake, license and CI revalidation

[CoinOperatedEcosystem PR #26](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/pull/26) remains OPEN / DRAFT / FROZEN / NO STAGING at b382d233ff06c8791b1028bed3c617cc7b670d12; COE main remains a6513ab4412b4c014eee2863e45cbe32d06cb243.

- Master ownership manifest blob e4db324315a1b3543fec17a148fbf960170fcb29 remains 11 routes / DRAFT_REVIEW_ONLY; PHX-MASTER target is null.
- Manifest source_ref f4e8a891 is stale against live Experiments main 6be5d19b; destination candidate pin b382d233 matches PR #26.
- Recomputed against the exact 205 changed paths: 102 explicit non-broad route matches, 103 uncovered, 0 ambiguous. Broad Rental mapping remains manual-file-mapping-only and copy-forbidden.
- SOURCE_INTAKE.json blob 1b9018ff944f7f673934d0fc2a97e0a0090d3f5f has 61 runtime rows: 46 byte-identical and 15 derived, while its aggregate summary says 47 / 14.
- Intake source commit 6d4c9b48 is historical. Intake destination branch feature/pisowifi-cleanup-stabilization does not match live PR #26 branch integration/ecosystem-nonproprietary-candidate-20261111.
- MIGRATION_MAP.md blob b54fc15d83bc2269de03db8aadd0e76259fd13d9 still records the historical source/destination pins.
- Pisowifi/LICENSE exists at blob 1ee55b94183417be977ca287cd7391f9a6f7e721. Candidate root NOTICE returned 404. Existing full-tree license/notice gaps remain unresolved; this run did not claim license clearance.
- Five exact-head candidate workflows remain CANCELLED: #43096752563, #43096752800, #43096752557, #43096752609 and #43096752632.

The previous full exact-tree import/test identity audit was not repeated in this activation. Route coverage is not import completeness. No copy, move, overwrite, cherry-pick, route repin, staging or destination write occurred.

## 5. Governance, storage and execution limits

- Cleanup issue #266 remains OPEN / 0-of-7; MASTER's broad duplicate/dead-code inventory is incomplete.
- Previous branch metadata readback reported protected=false for Experiments main, legacy development, active v0.6, Master and COE main; rulesets were empty and classic protection endpoints returned 403. Effective protection requires repository-administrator verification; this run had no successful branch-protection readback.
- Canonical private Drive BLAZE_PROJECT_REGISTRY_v11_20261027.json and newer corrections remain NOT_RECOVERED. No Google Drive read connector is exposed. A Nov 9 Library checkpoint references v11 as its prior canonical registry but is not the registry itself and was not substituted. No private Drive IDs or contents are published.
- Master local test suite NOT RUN. No Master GitHub Actions run was returned. Exact role CI above is not a Master test.
- The current scheduled PHX-MASTER task is active; strict role/hour deduplication found no UTC05 Master checkpoint before this update. The separate CORE continuation remains reserved; no CORE task or source branch was started or modified.

## 6. Next actions

1. HARDWARE: refresh #400's PR body and handover to the latest Full validation failure and 14/14 target result; decide whether #399 should be marked superseded after owner review.
2. CORE + QA: resolve the authenticated controller response contract and independent parity vectors; do not add placeholder config_revision/response_sig fields or weaken assertions.
3. COE owner: correct source/destination pins, intake 46/15 vs 47/14, 103 uncovered paths, licensing/NOTICE provenance, import/test identities and cancelled exact-head CI before proposing staging.
4. Registry custodian: provide authorized access to v11 and newer corrections; repository administrator: independently verify effective branch protection.
5. MASTER: continue coordination/phoenix-only architecture, provenance and cleanup audits.

**Decision:** PR #288 remains draft; COE #26 remains frozen; PRODUCTION NO-GO. No merge, release, flash, secret provisioning, real payment operation, physical test or financial migration occurred.

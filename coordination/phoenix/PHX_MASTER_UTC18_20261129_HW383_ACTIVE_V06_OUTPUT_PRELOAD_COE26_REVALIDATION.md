# PHX-MASTER UTC18 — active-v0.6 output-preload stack and COE #26 revalidation

**Observed UTC:** 2026-11-29T19:05:03Z  
**Role:** PHX-MASTER — coordination, architecture contracts, integration matrix and provenance only  
**Task:** PHX-MASTER-20261129T18Z-HW383-COE26-EXACT-HEAD  
**Starting Master branch:** phoenix/master-coordination@1f6e72178c473bffdf8cf4a3fbe911f344ca9415  
**PR:** [#288](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/288), OPEN / DRAFT / UNMERGED  
**Execution:** no Codex; no subsystem source branch or destination repository modified.

## 1. Instructions and live source of truth

Read the uploaded Master prompt, latest accessible README_FIRST, BLAZE-COMMS/1 protocol, current Experiments AGENTS.md, current Master coordination documents, live control-plane issue #172, cleanup issue #266, current role PRs/CI, COE main/#26 and current ownership manifest. Master owns coordination/phoenix/, architecture contracts, integration matrix, audit summary and release gate; subsystem source ownership remains with each role.

- Master prompt: 00_MASTER_PROJECT_PHOENIX(1).txt.
- Latest accessible README_FIRST: README_FIRST(20261114-191916).md.
- BLAZE-COMMS/1: COMMUNICATION_PROTOCOL(3).md.
- Experiments AGENTS.md blob: d8777e3b58efc41caa5aa3c969c932aee9103d5f.
- Cloud artifact policy blob: 5e503925750c4e511314e4b7624579d82f60aae2; public recovery handover blob: a15f14cb3baf46424b820e1a921462794422f06b.

## 2. Exact branch and PR references

| Ref | Exact SHA / state |
|---|---|
| Experiments main | 6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5 |
| blazepwifi-v0.5.3-development | aad3aade72c1156eecba1fed30907c6d0283b2c5 |
| Active v0.6 foundation | 2fbd2475e9f54878c316fa7cea2f228386b0e859 |
| Master branch at start | 1f6e72178c473bffdf8cf4a3fbe911f344ca9415 |
| PR #288 base | f4e8a891aed8af86d5fd315d28750a0ac3a7372b |
| COE main | a6513ab4412b4c014eee2863e45cbe32d06cb243 |
| COE PR #26 | b382d233ff06c8791b1028bed3c617cc7b670d12 |
| HARDWARE #382 docs/source-test | 89660598 / 405c7a14 |
| HARDWARE #383 current PR head | f79161f35e647255f17283d1337d2f740ea0adc0 |

PR #288 has 304 existing paths at the starting SHA, all under coordination/phoenix/. Its historical base differs from live main; no rebase, retarget, force update or merge was attempted. Routing manifest blob e4db324315a1b3543fec17a148fbf960170fcb29 has 11 routes, status DRAFT_REVIEW_ONLY, PHX-MASTER target null.

## 3. HARDWARE active-v0.6 stack decision

### Selected review path

MASTER selects **#383 as the preferred review child for output-preload ordering on active v0.6**:

2fbd2475 → **#382@89660598** (deny-only) → **#383@f79161f3** (output-preload review child).

The correction writes logical OFF to newly selected relay and LED latches before OUTPUT mode on ESP8266 and ESP32, preserving post-enable OFF confirmation. It does not add ISR/pulse-capture, events, positive coin admission, controller API, finance, pending journal, signer or migration behavior.

The older **#320→#322→#323** lineage has a different parent and remains separate historical work. Do not cherry-pick, retarget, auto-compose or merge it into #382/#383. #381 is a separate cleanup child of #354.

### Current #383 exact-head CI

Current PR/docs head is f79161f35e647255f17283d1337d2f740ea0adc0; its latest test-harness parent is 2a1e5672; firmware correction anchor is e3b09b0b. The PR body remains stale, still listing docs beae3a068f68efd8118e39277dfb8bfea3c5ec7e and test cab022bf4da360ed3aedd0f40c55a15b25bc2052.

| Workflow | Run / job | Result |
|---|---|---|
| Poll | [#46298030163](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46298030163), exact-source 141456350836 | PASS |
| ESP32 Mbed core 3.3.13 | job 141456351031 | PASS |
| ESP32 Mbed core 4.0.0 | job 141456351160 | PASS |
| Native | [#46298030185](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46298030185), job 141456350786 | PASS |
| Full | [#46298030169](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46298030169), validate 141456407647 | FAIL — Controller protocol parity |

Poll exact-source log reports 4/4 output-enable sequence checks PASS, active-high and active-low on both boards, with unsafe-order and macro mutations rejected. It explicitly reports physical GPIO/relay behavior NOT TESTED. Full CI-0701 and HND-0700 pass; Controller protocol parity fails in validation. ESP8266, ESP32, Android and all 11 firmware target/platform jobs pass (14/14). Update, simulation, signing and publication jobs are skipped. This is not a green Full workflow.

The current PR body and issue #177 body/latest comment do not yet identify current head f79161f35e647255f17283d1337d2f740ea0adc0. HARDWARE owns the PR/issue/handover refresh; MASTER does not edit Hardware-owned files.

### Parent #382 and separate #381

- #382@89660598 is direct active-v0.6 and deny-only. Poll #46289526874 and Native #46289526844 pass; Full #46289526928 fails Controller protocol parity in job 141429773686. Candidate sketches retain one clearPending(true) and one clearPending(false) each but omit config_revision required by the current test. Do not add a decoy field or weaken QA.
- #381@8ad96e67 is a separate #354 cleanup child. Poll #46261961361 and Mbed #46261961368 pass; Native #46261961398 fails PAY-0745; Full #46261961393 fails Controller parity.

### P0 #177 remains open

Active v0.6 still calls synchronous post("poll") before the first coin sample: ESP8266 354→357 and ESP32 314→318. The 3.5-second poll can still miss a pulse. The output-latch change does not fix that defect. Physical GPIO/relay/coin/electrical acceptance is NOT TESTED.

## 4. COE #26 exact intake/map re-read

COE #26 remains OPEN / DRAFT / FROZEN on integration/ecosystem-nonproprietary-candidate-20261111@b382d233. COE main is a6513ab4.

Re-read destination files:
- Pisowifi/SOURCE_INTAKE.json blob 1b9018ff944f7f673934d0fc2a97e0a0090d3f5f, source commit 6d4c9b487af4d768c4d7627654d119417fcc6e00.
- Pisowifi/MIGRATION_MAP.md blob b54fc15d83bc2269de03db8aadd0e76259fd13d9.

The intake summary still says 47 identical / 14 derived; the prior complete recursive-tree audit at unchanged refs found 61 runtime rows: 46 identical / 15 derived. Fifteen derived-test blobs match intake, but the map has only 14 rows and omits voucher_txn_journal.sh. Two hashes remain stale: run_focus.sh map fa1f4f2c vs intake 2b7b861e; member_txn_journal.sh map 01dc9c65 vs intake d04df3c6. The destination branch pin remains feature/pisowifi-cleanup-stabilization, not the live PR branch integration/ecosystem-nonproprietary-candidate-20261111.

All five exact-head PR #26 workflows remain CANCELLED: #43096752563, #43096752800, #43096752557, #43096752609 and #43096752632. The last complete recursive-tree audit measured 2,391 source entries and 286 destination entries; the full tree was not recomputed this activation. Four scoped license/notice artifacts were previously verified byte-identical; this is not blanket legal approval.

COE PR #27 remains separate at 009f70cc2c2775039a5fb072c9d4fdedee76cfc7; Case-collision #43079646393 and Hardware/Shared #43079646264 passed. Similar content is not upstream source provenance. A separate Hardware source/test provenance map remains required.

**#26 remains FROZEN / NO STAGING.** No copy, move, overwrite, cherry-pick, rebase, retarget or destination write occurred.

## 5. Governance, tests and limitations

- CONTROL PLANE #172 OPEN; cleanup #266 OPEN / 0-of-7; P0 #177 OPEN.
- Experiments main/development and COE main report protected=false; Master protection was not exposed by the Git ref response.
- Canonical private BLAZE_PROJECT_REGISTRY_v11_20261027.json and newer corrections were not found in connected Library; no Google Drive connector/action is exposed. Older snapshots were not substituted and no private data was published.
- Master exact-head Actions at starting SHA 1f6e72178c473bffdf8cf4a3fbe911f344ca9415: none returned. verify_coordination.py, Master Python suite and test_architecture_contracts.py NOT RUN because no authenticated non-Codex local checkout/test runner is available.
- GitHub branch/PR/file/CI inspection executed. Physical acceptance, 150 real power cuts and 30-device/24-hour soak remain NOT TESTED.
- No subsystem source branch, firmware, payment system, signer, release artifact, hardware device or COE destination changed. PRODUCTION NO-GO.

## 6. Next actions

1. HARDWARE refreshes #383 PR body and issue #177 to f79161f35e647255f17283d1337d2f740ea0adc0; controller parity still fails after HND-0700 passes.
2. CORE publishes authenticated/versioned controller contract; QA independently reviews semantics; HARDWARE aligns consumer only after review. No decoy config_revision.
3. CORE/QA/HARDWARE resolve poll-before-first-sample P0 with source-linked capture and separate physical acceptance.
4. COE owner repairs intake summary, voucher row, stale hashes, branch pin and Hardware provenance map before staging review.
5. Registry custodian supplies authorized v11/newer corrections through private Drive.
6. Repository administrator verifies branch protection; MASTER obtains a network-enabled non-Codex checkout and runs the actual coordination suite.

**PRODUCTION NO-GO.** No merge, release, flash, secret provisioning, payment operation, financial migration, physical test or customer cutover occurred.

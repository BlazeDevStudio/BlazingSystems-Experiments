# PHX-MASTER UTC07 — HARDWARE #386 NVS save-failure, controller parity, role CI and COE #26 revalidation

**Updated:** 2026-11-30T07:01:20Z  
**Role:** PHX-MASTER  
**Task ID:** PHX-MASTER-20261130T07Z-HW386-NVS-FAILCLOSED-COE26-ROLE-CI-REVALIDATION  
**Mode:** coordination/phoenix only · strict NO CODEX · production NO-GO

## 1. Exact repository state at activation

| Ref | Exact HEAD |
|---|---|
| Experiments main (default) | 6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5 |
| Experiments development | blazepwifi-v0.5.3-development @ aad3aade72c1156eecba1fed30907c6d0283b2c5 |
| Active v0.6 comparison | blazepwifi-v0.6.0-audit-foundation @ 2fbd2475e9f54878c316fa7cea2f228386b0e859 |
| PHX-MASTER branch at start | phoenix/master-coordination @ 2cee9e508db486227e0a08d373e24eaf6fed638c |
| Master parent | ac41d96d323db74399913f5622e64713dc4463df |
| COE main (default) | a6513ab4412b4c014eee2863e45cbe32d06cb243 |
| COE integration PR #26 | b382d233ff06c8791b1028bed3c617cc7b670d12 |

PR #288 was OPEN / DRAFT / UNMERGED at the start, head 2cee9e5, historical base main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b, 313 changed paths, all under coordination/phoenix/. No rebase, retarget, force push or merge was performed. OWNERSHIP_ROUTES.json remains blob e4db324315a1b3543fec17a148fbf960170fcb29, 11 routes, DRAFT_REVIEW_ONLY; PHX-MASTER target is null.

## 2. HARDWARE #386 — current exact-head evidence

PR #386 is OPEN / DRAFT / UNMERGED on phoenix/hw-active-v06-output-guard-offsets-20261130-utc05-timing-bounds-canonical.

- Current PR/docs head: e57c20780fe6340e421caa364c0568d92e689754.
- Source/test SHA: 86de1921ecfcb80d04d78498b025b385b392e6d9.
- Parent/base: #384@b0a4be5b68e4ed2c612e4435a550c70b2b088536, matching current #384 head.
- Firmware fix: 2ef3fa1fa53bca9c1f7e875cc3d268ba9bd01657.
- Test-first RED: 1aaa1981b8bded19966e7a319e846b7ad986d6a8.

### Scoped change and limits

The ESP32 setup save path now makes saveConfig() return bool and checks all 13 Preferences writes, stopping at the first zero/false result. The /save handler returns HTTP 500 and does not reboot when a write fails. The response warns that earlier keys may already have been partially persisted. This is fail-closed error reporting, not a multi-key transaction or crash-atomic NVS guarantee.

The same candidate clamps persisted debounce to 1–2000 ms and pulse grouping to 10–10000 ms before uint16 narrowing. Setup form values are parsed as whole decimal values and rejected for empty input, signs, whitespace, suffixes, fractions, uint32 overflow, null pointers or invalid ranges before Wi-Fi verification or config mutation.

### Exact-head CI

| Run | Result | Evidence |
|---|---|---|
| PR Poll #46366269192 | PASS 3/3 | exact-source + ESP32 PSA 3.3.13 + PSA 4.0.0 |
| Native synthetic journal #46366269208 | PASS | synthetic journal gate only |
| Full #46366269410 | FAIL | validate job 141672650531; controller parity step exits 1 |

- [Poll #46366269192](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46366269192)
- [Native #46366269208](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46366269208)
- [Full #46366269410](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46366269410)

Full CI-0701 docs-sync passed. The validate job fails at experiment/openwrt/BlazePwifi/tests/controllers.sh. All 14/14 target/platform builds passed; update-bundle, simulation, candidate gate, signing and publication stages were skipped. This is CI-verified source/host-lab evidence only.

### Controller contract remains unresolved

The current test blob 53a7af25fdee9a650e10e870c4204e0fb43239c6 is identical on main and #386 and requires config_revision. Exact source readback:

| Board | #386 candidate occurrences | main occurrences |
|---|---:|---:|
| ESP8266 | 0 | 1 |
| ESP32 | 0 | 1 |

Candidate blobs: ESP8266 a5751ab8c870027101af2626bfce539f5c5d99b2; ESP32 8d973505790eeb353bbe659c82623bff58ef10fb. Main blobs: ESP8266 bfb94920eb0a189ca01d52e5443954fa133f5423; ESP32 117c6e937e8f12f3890ace2ae23b3a23ff1c3df0.

Do not add a placeholder field or weaken QA. CORE owns authenticated producer semantics, HARDWARE owns firmware consumers, QA owns independent assertions, MASTER owns coordination only.

The current #386 PR body still describes UTC05 and does not reflect the UTC06 NVS save-failure commit. P0 #177's latest Hardware pointer is also stale at #386@ee2fddf / source 29ef1351; the current #386 head/source are e57c207 / 86de1921. HARDWARE must refresh its PR body and #177 handover. P0 #177 remains OPEN; coin/relay admission remains DENIED.

## 3. Other role PRs and exact-head CI

### Experiments

| Role / PR | Exact head | Exact-head CI |
|---|---|---|
| CORE #252 | c82705f2de865c89ab733b10efa84f26f56a5cc4 | Build #42698139210 PASS |
| RENTAL #289 | 68928774d0d7cf65adb26bc6b54199a3159d066c | Build #43653329229 and native-auth #43653329235 PASS |
| RENTAL #328 | 10fc200b6dbf470a95e679d3acc58aff4ab2a67f | Build #45622918468 FAIL; API21/23 #45622918364, native-auth #45622918551 and APK identity #45622918340 PASS |
| PISONET #255 | d01fd1642c105b3b0f6cd3343d1c9b67291f6e09 | Windows synthetic #42462978704 PASS |
| HARDWARE #381 | 8ad96e67463efd8ece37899810e822dafb7d052f | Poll #46261961361 / Mbed #46261961368 PASS; Native #46261961398 / Full #46261961393 FAIL |
| HARDWARE #382 | 89660598ea4d375a4c4b249c87e9e0cae2814c4d | Poll #46289526874 / Native #46289526844 PASS; Full #46289526928 FAIL |
| HARDWARE #383 | 47dd4c91a68a5184b9ba0daccb391a34965cd4dd | Poll #46312937511 / Native #46312937482 PASS; Full #46312937554 FAIL |
| HARDWARE #384 | b0a4be5b68e4ed2c612e4435a550c70b2b088536 | Poll #46356235037 PASS; Full #46356235066 FAIL |
| HARDWARE #385 | 30b4684c003b2329539af6731a0bc9a3154f7a0b | No exact-head workflow returned |
| HARDWARE #386 | e57c20780fe6340e421caa364c0568d92e689754 | Poll/Native PASS; Full #46366269410 FAIL |
| QA #290 | 5c29d15994cee1279058f1eca12f2a3180704292 | Windows synthetic #43633486963 PASS |
| QA #292 | 75a3f66d9563e38a0a48b9cf487b0b057a91ea96 | No exact-head workflow returned |
| RELEASE #291 | bf339a76964a1abe2412fac45392fe06a8e66418 | No exact-head workflow returned |

CORE source was not modified or taken over. The separate CORE continuation owner remains authoritative for CORE implementation.

### CoinOperatedEcosystem

| PR | Exact head | Exact-head CI |
|---|---|---|
| #26 | b382d233ff06c8791b1028bed3c617cc7b670d12 | Five workflows CANCELLED |
| #27 | 009f70cc2c2775039a5fb072c9d4fdedee76cfc7 | Case #43079646393 and Hardware/Shared #43079646264 PASS |
| #35 | bc57ba8ecc5245ce538c6770a45bb25e2b8b5ef3 | Case #45897198239 PASS; Release Sandbox #45897198204 and Hardware/Shared #45897198326 FAIL |
| #45 | 9d76a134c1f6512aa40c20ec4d247306a71a8cce | PisoWiFi shell #44295049727 and Case #44295049903 PASS |
| #49 | aeb8ff11b2f5db9a5f86280ab62ab988245f3919 | Case #44646341992 and Stage 5.1 #44646341873 PASS; Hardware/Shared #44646341922 FAIL |

These independent candidate checks do not establish combined COE acceptance.

## 4. COE #26 migration provenance — no staging

Current COE main remains a6513ab4412b4c014eee2863e45cbe32d06cb243; PR #26 remains at b382d233ff06c8791b1028bed3c617cc7b670d12. Current intake blob is 1b9018ff944f7f673934d0fc2a97e0a0090d3f5f; current map blob is b54fc15d83bc2269de03db8aadd0e76259fd13d9.

SOURCE_INTAKE pins source commit 6d4c9b487af4d768c4d7627654d119417fcc6e00, original rootfs tree f4a923aaacf1374e90c7bab5f335efe6c6ec55cf, and original test tree 7e3b16f2a981c1c8ecab3b1da0d34a82b4e44f17. It still records destination branch feature/pisowifi-cleanup-stabilization, but the live PR branch is integration/ecosystem-nonproprietary-candidate-20261111.

The intake summary still says 47 byte-identical / 14 derived, while derived_tests contains 15 entries. The last full recursive exact-tree audit at unchanged pins found 46 identical / 15 derived, 14 mapped derived-test rows, a missing voucher-journal row and stale run_focus.sh / member_txn_journal.sh hashes. This activation re-read intake/map but did not repeat the full recursive tree/blob/licence comparison; treat the discrepancy as OPEN. The prior audit found four scoped PisoWiFi legal artifacts byte/mode-identical; that is not blanket legal clearance.

No destination staging, copy, move, overwrite, cherry-pick, rebase, merge or destination write occurred. #26 remains FROZEN / NO STAGING.

## 5. Governance, tests and blockers

- Cleanup #266 remains OPEN / 0-of-7; the Master cleanup checkbox remains intentionally unchecked.
- OWNERSHIP_ROUTES.json remains 11 routes / DRAFT_REVIEW_ONLY / PHX-MASTER target null.
- Private BLAZE_PROJECT_REGISTRY_v11_20261027.json and newer corrections were not recovered. Library search surfaced older v3–v7 snapshots only; no older substitute was used. No Google Drive connector is available in this runtime. No private registry contents or identifiers were published.
- Root AGENTS.md was read at main. Its linked Cloud Artifact Policy and Cloud Storage Handover could not be retrieved with the available GitHub file reader.
- Branch metadata reports protected=false for Experiments main, development, Master and COE main. Effective organization/classic protection remains NOT VERIFIED; administrator verification is required.
- Master Python suite, verify_coordination.py and test_architecture_contracts.py were NOT RUN. No authenticated local checkout was available. Role GitHub Actions results above are not Master test execution.
- Physical NVS, coin pulse, GPIO/relay acceptance, 150 power cuts and 30-device/24-hour soak are NOT TESTED.

## 6. Next owner actions

1. HARDWARE: refresh #386 PR description and #177 pointer to current head e57c207 / source-test 86de1921; preserve the explicit partial-NVS-write limitation and keep coin/relay denied.
2. CORE + HARDWARE + QA: define and independently verify authenticated config_revision producer/consumer semantics; do not add a decoy or weaken the existing test.
3. HARDWARE: resolve P0 #177 poll-before-first-sample with physical acceptance still pending.
4. COE integration owner: correct SOURCE_INTAKE destination branch, 47/14 summary, derived-test map and stale hashes; provide Hardware provenance and exact-head CI before any staging proposal.
5. Registry custodian: provide authorized private v11 and newer corrections through the restricted Drive mirror.
6. Repository administrator: verify effective branch protection and required checks.
7. MASTER: obtain a network-enabled non-Codex checkout and run the actual coordination verifier/test suite.

## 7. Safety disposition

**PRODUCTION NO-GO.** Independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain mandatory.

No merge, release, signer operation, secret provisioning, hardware flash, physical test, real payment operation, financial migration or customer cutover occurred. No CORE/RENTAL/PISONET/HARDWARE/QA/RELEASE source branch or COE destination path was modified by PHX-MASTER.

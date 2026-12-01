# PHX-MASTER UTC17 — HARDWARE #393 UART0 guard terminal CI and COE #26 revalidation

**Recorded:** 2026-12-02T17:37:27Z  
**Role:** PHX-MASTER (coordination, architecture/interface contracts, migration provenance and integration matrices only)  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Master branch at start:** `phoenix/master-coordination@37558258b4468195f9aa75e4663ff6bfa32a7d92`  
**PR #288:** OPEN / DRAFT / UNMERGED; base `main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b`; 340 changed paths, all under `coordination/phoenix/` at start.

Strict NO CODEX. No Codex app, CLI, API, agent or workflow. No subsystem source branch, destination file, real payment system, hardware, signing secret, release or deployment was touched.

## 1. Live refs and instructions re-read

- Experiments default `main`: `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5`.
- Legacy development `blazepwifi-v0.5.3-development`: `aad3aade72c1156eecba1fed30907c6d0283b2c5`.
- Active v0.6 audit foundation `blazepwifi-v0.6.0-audit-foundation`: `2fbd2475e9f54878c316fa7cea2f228386b0e859`.
- Master start: `phoenix/master-coordination@37558258b4468195f9aa75e4663ff6bfa32a7d92`.
- COE default `main`: `a6513ab4412b4c014eee2863e45cbe32d06cb243`; integration PR #26 head `b382d233ff06c8791b1028bed3c617cc7b670d12`.
- Live issue #172 and cleanup #266 re-read. #266 remains OPEN / 0-of-7.
- PR #288, role assignments, architecture contracts, integration matrix, repository routing and ownership manifest re-read.
- `00_MASTER_PROJECT_PHOENIX`, latest `README_FIRST`, `COMMUNICATION_PROTOCOL.md` (BLAZE-COMMS/1), root `AGENTS.md`, and current Master coordination docs re-read.
- The automation inventory surfaced enabled `Blaze Hourly Production Development` (PHX-HARDWARE) and this PHX-MASTER task. The exact title `Blaze Production Continuation` was not returned in the visible inventory. CORE remains reserved as instructed; no CORE issue, branch, source or automation was touched.

## 2. HARDWARE #393 — UTC16 UART0 finding now source-corrected

Current PR #393 is OPEN / DRAFT / UNMERGED at documentation HEAD `da107d04c9606e420624e1b5e9bce22b8ad7389d`. Its current source/test head is `75f42049b76948ed47ccb256fc68d9ca88b12cab`.

Source readback at the exact docs HEAD:

- ESP32 sketch blob `653a3a58ecb7b5c68bb3a0124601230b30a03fb3`: `validRuntimePins` rejects GPIO1/TX and GPIO3/RX for coin, relay and LED roles. `Serial.begin(115200)` remains on default UART0. The existing GPIO2 LED-only default is preserved and explicitly not physically qualified.
- ESP32 capture header blob `57100c8203a3e1c562355dcc0787282f65e7c4b8`: `isSupportedCoinPin` rejects GPIO1/GPIO3 before `digitalPinToInterrupt` and attachment.
- Runtime lab blob `c770621765951abb405f35a76420b1d9de8c42ad`: all six role positions are covered for GPIO1/GPIO3; a compiled harness extracts the actual `configureRuntimePins` function and counts GPIO/pinMode effects; invalid tuples require zero effects; guard-removal mutation is included.
- Capture contract blob `72fe91be2718cf3f969567041676300cf7cd65c1`: requires the two UART0 exclusions and mutation-tests removal of each guard.
- Host test blob `29f9e2d453a21396140613dbbfa0a364eda842a5`: direct ESP32 `begin(1/3)` cases must fail before mapping/attachment.

Test-first and exact-head CI:

- Test-only commit `08e34f2193e72a71603ebe014ea8978334090eb1` added the negative/mutation/no-side-effect cases. The owner handover records RED exact-source job `142818575789` while the source guard was absent.
- At source/test HEAD `75f42049`, Poll [#46697743199](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46697743199) PASS 3/3 and Native [#46697743289](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46697743289) PASS.
- At current docs HEAD `da107d04`, Poll [#46698887372](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46698887372) PASS 3/3; exact-source job `142826515647`, ESP32 PSA 3.3.13 job `142826515499`, ESP32 PSA 4.0.0 job `142826514861` all PASS.
- Native [#46698887817](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46698887817) PASS, synthetic journal gate job `142826516061`.
- Full [#46698887322](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46698887322) terminal FAIL. CI-0701 and mandatory handover freshness pass; validation job `142826723771` fails at Controller protocol parity step 14. All 14/14 target/platform jobs pass (ESP32, ESP8266, Android and 11 firmware target jobs). Update bundle, V04 simulations, signing handoff, release and publication stages are skipped.

**Disposition:** UART0 guard is SOURCE PRESENT / CI VERIFIED-HOST ONLY. Independent QA review remains pending. The controller parity failure is separate: keep the candidate deny-only, do not insert a placeholder `config_revision`, and do not enable positive remote configuration. Physical serial/electrical behavior remains NOT TESTED; coin/relay remain DENIED.

**Owner record freshness:** the current Hardware UTC17 handover file was written against source/test HEAD `75f42049` and asks for exact docs-successor CI. The docs successor `da107d04` now has terminal Full evidence. PR #393 body and P0 issue #177 have not yet been refreshed to this latest result. HARDWARE must update its own handover/ledger, PR description and issue checkpoint. Master did not edit Hardware-owned records.

## 3. HARDWARE #394 — current divergence

PR #394 remains OPEN / DRAFT at `e7392f47040bf16bfee1668c7eafd081afad7cdf`, based on former #393 `4ea9fe9233f8a7ee51cece32b1dd779a0bba9e74`. Exact GitHub compare against current #393 `da107d04...` is DIVERGED: 4 ahead / 19 behind, merge base `4ea9fe9233f8a7ee51cece32b1dd779a0bba9e74`. Poll #46673625253 PASS; Full #46673624995 FAIL. It remains a separate cleanup/reference branch. No auto-rebase, cherry-pick or merge.

## 4. Exact-head role PR and CI matrix

| Role / PR | Current exact head | CI result |
|---|---|---|
| CORE #252 | `c82705f2de865c89ab733b10efa84f26f56a5cc4` | Build #42698139210 PASS; CORE untouched |
| RENTAL #289 | `68928774d0d7cf65adb26bc6b54199a3159d066c` | Build #43653329229 + native-auth #43653329235 PASS |
| RENTAL #328 | `10fc200b6dbf470a95e679d3acc58aff4ab2a67f` | Full #45622918468 FAIL; API21/23 #45622918364, native-auth #45622918551, APK identity #45622918340 PASS |
| PISONET #255 | `d01fd1642c105b3b0f6cd3343d1c9b67291f6e09` | Windows Release #42462978704 PASS; physical COM NOT TESTED |
| HARDWARE #389 | `32547c0ca8d5d64894df95423edcbd19878528f6` | Poll #46611649964 + Native #46611649801 PASS; Full #46611650243 FAIL |
| HARDWARE #392 | `c108f2c536eeeb2d14f08f92dfc0b2697e06dc8e` | Poll #46649965241 + Native #46649965291 PASS; Full #46649965459 FAIL |
| HARDWARE #393 | docs `da107d04`; source/test `75f42049` | Poll #46698887372 PASS 3/3; Native #46698887817 PASS; Full #46698887322 FAIL at parity step 14 after 14/14 target PASS |
| HARDWARE #394 | `e7392f47040bf16bfee1668c7eafd081afad7cdf` | Poll #46673625253 PASS; Full #46673624995 FAIL; diverged 4/19 |
| QA #290 | `5c29d15994cee1279058f1eca12f2a3180704292` | Windows synthetic #43633486963 PASS; native COM lab not invoked |
| QA #292 | `75a3f66d9563e38a0a48b9cf487b0b057a91ea96` | No exact-head workflow run returned |
| RELEASE #291 | `bf339a76964a1abe2412fac45392fe06a8e66418` | No exact-head workflow run returned |

All source branches remain owner-controlled. These are GitHub Actions results at the stated exact PR heads; no status was inferred from an older SHA.

## 5. COE #26 migration admission re-audit

COE main remains `a6513ab4412b4c014eee2863e45cbe32d06cb243`; PR #26 remains at `b382d233ff06c8791b1028bed3c617cc7b670d12`. Its current changed-file list contains 205 paths. Recomputed against the current 11-route `OWNERSHIP_ROUTES.json` (blob `e4db324315a1b3543fec17a148fbf960170fcb29`), 9 explicit non-broad routes cover 102 paths; 103 remain uncovered. The manifest source_ref `f4e8a891...` is stale against live Experiments main `6be5d19b...`. PHX-MASTER target remains null and status remains `DRAFT_REVIEW_ONLY`.

Five exact-head destination workflows are CANCELLED: #43096752563, #43096752800, #43096752557, #43096752609 and #43096752632. Previous pinned runtime-tree evidence records 61/61 blob/mode matches, but that check was not repeated in this activation and is not upgraded to fresh evidence.

Known intake gaps remain: 149 source tests vs 19 destination tests; 15 derived tests listed vs 14 mapped; `voucher_txn_journal.sh` unmapped; two stale test hashes; 145 source tests without individual disposition; jsQR and Tabler UI license blobs missing; intake 46/15 actual row status vs 47/14 summary contradiction. No destination files were staged, copied, moved, overwritten or cherry-picked. **COE #26 remains FROZEN / NO STAGING.**

## 6. Private registry, governance and execution limits

- Library search did not recover `BLAZE_PROJECT_REGISTRY_v11_20261027.json` or newer corrections. No Google Drive file-read connector is exposed in the connected tools. No older registry snapshot was substituted and no private registry contents were disclosed.
- Cleanup issue #266 remains OPEN / 0-of-7.
- Issue #172 had no existing Master message ID for `PHX-MASTER-20261202T17Z`; one UTC17 checkpoint is posted after this report/commit.
- Automation inventory surfaced an enabled PHX-HARDWARE task; the exact `Blaze Production Continuation` title was not surfaced. No other automation was invoked. CORE remains untouched and reserved per owner instruction.
- Master local tests were NOT RUN; no Master Actions run is claimed. Source/tree inspection and subsystem CI are explicitly distinguished.

## 7. Next owner actions

1. HARDWARE refreshes #393 PR body, UTC17 handover/ledger and P0 #177 with the exact `da107d04` Poll/Native/Full results; keep PR draft and coin/relay denied.
2. QA independently reviews UART0 role guards, direct capture begin tests, mutation tests and zero-side-effect behavior.
3. QA owns semantic deny-only Controller parity; CORE owns the separate positive authenticated revision producer contract. No placeholder field or contract widening.
4. HARDWARE decides #394 disposition against the current 4-ahead / 19-behind comparison; no automatic restack.
5. COE integration owner resolves 103 uncovered paths, source pin, exact test identities, legal blobs and cancelled CI before proposing staging.
6. Registry custodian supplies authorized v11/newer corrections through a supported read path; repository administrator resolves cleanup #266 and verifies effective branch protections.

## 8. Production gate

**PRODUCTION NO-GO.** Independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain mandatory. No merge, release, flash, secret provisioning, physical test, real payment operation, financial migration or customer cutover occurred.
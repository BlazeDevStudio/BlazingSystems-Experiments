# PHX-MASTER UTC21 — bounded host-lab process helper, controller contract, COE #26 exact-tree provenance and role-CI revalidation

**Task:** `PHX-MASTER-20261129T21Z-HW383-COE26-EXACT-TREE-ROLE-CI-REVALIDATION`  
**Role:** PHX-MASTER  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Branch:** `phoenix/master-coordination`  
**Starting HEAD:** `c01c7fd3ccdf8ec2100ff80e70c57b63cd142cae`  
**Status:** coordination update committed to the existing draft #288; PRODUCTION NO-GO.

## Instructions and live authority

Re-read the uploaded `00_MASTER_PROJECT_PHOENIX(1).txt`, latest `README_FIRST(10).md`, `COMMUNICATION_PROTOCOL(10).md` (BLAZE-COMMS/1), current `AGENTS.md`, the Master issue #172, cleanup #266, P0 #177, PR #288, the 11-route ownership manifest, current role PRs/CI, COE main/PR #26, the active-v0.6 handover policy and live Hardware #383 handover. The canonical private Drive registry v11 and newer corrections were searched for but were not available through the authorized Library/connector surface.

No Codex app, CLI, API, agent or workflow was used.

## Exact repository references at activation

| Ref | Exact SHA / state |
|---|---|
| Experiments `main` | `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` |
| Named development `blazepwifi-v0.5.3-development` | `aad3aade72c1156eecba1fed30907c6d0283b2c5` |
| Active v0.6 `blazepwifi-v0.6.0-audit-foundation` | `2fbd2475e9f54878c316fa7cea2f228386b0e859` |
| Master start | `c01c7fd3ccdf8ec2100ff80e70c57b63cd142cae` |
| PR #288 base pointer | `f4e8a891aed8af86d5fd315d28750a0ac3a7372b` |
| COE `main` | `a6513ab4412b4c014eee2863e45cbe32d06cb243` |
| COE PR #26 | `b382d233ff06c8791b1028bed3c617cc7b670d12` |

There is no literal branch named `development`; the named v0.5.3 development branch above is the live development reference. PR #288 remains OPEN / DRAFT / UNMERGED on its historical base; no rebase, retarget, force update or merge occurred.

`OWNERSHIP_ROUTES.json` remains blob `e4db324315a1b3543fec17a148fbf960170fcb29`: 11 routes, `DRAFT_REVIEW_ONLY`, PHX-MASTER target `null`. No subsystem source ownership changed.

## HARDWARE #383 — current exact head and process boundary

[PR #383](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/383) is OPEN / DRAFT / UNMERGED, branch `phoenix/hw-active-v06-output-preload-20261129-utc17`, based on deny-only #382@`89660598ea4d375a4c4b249c87e9e0cae2814c4d`.

- Current PR/docs HEAD: `47dd4c91a68a5184b9ba0daccb391a34965cd4dd`.
- Source/test HEAD: `a7e68b8bae32d5b8571abeaf39da16dc0744144e`.
- Shared helper: `experiment/openwrt/BlazePwifi/esp8266/BlazePwifiVendo/firmware_lab_process.py`, blob `7a978584df918a73590907fb19c7c8b8f2b6eccd`.
- Poll lab blob `d5eb661604ed0b5ed35d91eecb2d9d769782298f`; output-enable lab blob `d059db1b4dd1f9dba43ca6585021e3329ce911c7`.

The helper provides 30-second compiler and 5-second generated-harness timeouts, a 4,000-character partial stdout/stderr cap, rejects nonpositive timeouts before invoking the runner, and injects compile/harness timeout failures deterministically. The Poll and output-enable labs import the shared helper; both contain zero direct `subprocess.run` call sites. The helper itself uses `subprocess.run` as the default runner. The output lab routes three compiler and two harness invocations through the bounded wrapper. This is a host-lab/tooling improvement only; the two production sketch blobs were unchanged by the UTC21 helper task: ESP8266 `a5751ab8c870027101af2626bfce539f5c5d99b2`, ESP32 `97bc0678e0a67dc00ecc53589cef4c42eeec7f6a`.

### Exact-head CI

| Workflow | Run | Result |
|---|---:|---|
| Poll | [#46312937511](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46312937511) | PASS |
| Native synthetic journal | [#46312937482](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46312937482) | PASS |
| Build / Full | [#46312937554](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46312937554) | FAIL |

The current-head Build/Full run is at `47dd4c91`, with 29 jobs: 15 success, 1 failure, 13 skipped. All 14 target/platform jobs (ESP8266, ESP32, Android and the required/optional firmware targets) pass. Validation job `141503365849` fails at `tests/controllers.sh`; the log shows that script exits 1. Release, signing, update, simulation and publication jobs are skipped. This is not a successful Full gate.

### Controller contract and P0

The exact controller test blob `53a7af25fdee9a650e10e870c4204e0fb43239c6` requires `config_revision`. Candidate ESP8266/ESP32 sketch blobs `a5751ab8` / `97bc0678` contain zero occurrences; active-v0.6 base blobs `12c4bb82` / `29f1125d` contain one each. Do not add a dummy field or weaken the QA assertion. CORE owns authenticated producer semantics, HARDWARE owns firmware consumers, QA owns independent assertions, and MASTER coordinates only.

P0 #177 remains OPEN. Active-v0.6 ESP8266 calls synchronous `post("poll")` at line 354 before the first `digitalRead` at line 357; ESP32 does so at lines 314→318. Candidate #383 still has the same order at ESP8266 377→382 and ESP32 336→341. The blocking poll can still delay pulse sampling. Keep coin/relay admission denied.

Issue #177 comment #7262878007 and #172 Hardware pointer #7262883950 still cite older docs head `970e59e`; the current PR head is `47dd4c91`. HARDWARE owns refreshing those handover pointers. MASTER did not edit Hardware-owned issues or source.

## COE #26 — exact recursive-tree and migration provenance

[COE PR #26](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/pull/26) remains OPEN / DRAFT / FROZEN at `b382d233`, branch `integration/ecosystem-nonproprietary-candidate-20261111`, base COE main `a6513ab4`.

- Source commit `6d4c9b487af4d768c4d7627654d119417fcc6e00`; complete recursive tree `9b0ec594cb5d2bfe62d09d4a7fb9a254b9ffad3f`, 2,391 entries, not truncated.
- Destination commit `b382d233ff06c8791b1028bed3c617cc7b670d12`; complete recursive tree `8a7d4cf81d7227118b876c1138dd2da12345fefa`, 286 entries, not truncated.
- Intake blob `1b9018ff944f7f673934d0fc2a97e0a0090d3f5f`; map blob `b54fc15d83bc2269de03db8aadd0e76259fd13d9`.

**Runtime:** all 61/61 source and destination blob/mode identities match the intake. Actual classification is 46 byte-identical / 15 derived; the intake summary incorrectly says 47 / 14.

**Tests:** all four original test identities match source and destination exactly. Fifteen locally derived tests exist in the destination. The map lists 14; twelve recorded hashes match, while `run_focus.sh` records `fa1f4f2c` instead of actual `2b7b861e`, and `member_txn_journal.sh` records `01dc9c65` instead of actual `d04df3c6`. The `voucher_txn_journal.sh` file exists at destination but has no migration-map row. The 15 derived files are locally authored and are not expected to exist in the pinned source tree.

**Licences/NOTICE:** four scoped artifacts match exactly: `Pisowifi/LICENSE` `1ee55b94`; QR vendor LICENSE `150770c0`; TailAdmin LICENSE `cb92d417`; TailAdmin NOTICE `f0425bbb`. The pinned source project has no root NOTICE.md, so no root NOTICE omission is claimed.

**CI and authorization:** all five PR #26 candidate workflows are CANCELLED (#43096752563, #43096752800, #43096752557, #43096752609, #43096752632). Intake flags `release_authorized=false`, `hardware_tested=false`, `full_ci_tested=false`, `source_admission_complete=false`. The manifest destination pin remains `feature/pisowifi-cleanup-stabilization`, not the live PR branch. No staging, copying, moving, cherry-picking, overwriting or destination write occurred.

COE #27 is a separate draft at `009f70cc`; its passing Case/Hardware-Shared runs do not prove upstream source provenance for #26.

## Other role PR/CI snapshot

| Role / PR | Current exact head | Exact-head CI / disposition |
|---|---|---|
| CORE #252 | `c82705f2` | Build #42698139210 PASS; CORE remains owner-reserved. |
| RENTAL #289 | `68928774` | Build #43653329229 and native-auth #43653329235 PASS. |
| RENTAL #328 | `10fc200b` | Full #45622918468 FAIL; API21/23 #45622918364, native-auth #45622918551 and APK identity #45622918340 PASS. |
| PISONET #255 | `d01fd164` | Windows Release #42462978704 PASS; native COM acceptance NOT TESTED. |
| QA #290 | `5c29d159` | Windows synthetic #43633486963 PASS; not native acceptance. |
| QA #292 | `75a3f66d` | No exact-head workflow run returned. |
| RELEASE #291 | `bf339a76` | No exact-head workflow run returned; mergeable=false. |
| HARDWARE #381 | docs `8ad96e67` / source-test `9d0f8a91` | Poll #46261961361 + Mbed #46261961368 PASS; Native #46261961398 PAY-0745 FAIL; Full #46261961393 controller parity FAIL. Separate #354 child. |
| HARDWARE #382 | docs `89660598` / source-test `405c7a14` / firmware `3e198480` | Poll #46289526874 + Native #46289526844 PASS; Full #46289526928 controller parity FAIL; deny-only. |
| HARDWARE #383 | docs/PR `47dd4c91` / source-test `a7e68b8` / parent #382@`89660598` | Poll #46312937511 PASS; Native #46312937482 PASS; exact-head Build/Full #46312937554 FAIL at `tests/controllers.sh`; 14/14 target/platform jobs PASS; 13 downstream jobs skipped. |
| COE RELEASE #35 | `bc57ba8e` | Case #45897198239 PASS; sandbox #45897198204 and Hardware/Shared #45897198326 FAIL. |
| COE CORE #45 | `9d76a134` | Overlay/Shell #44295049727 + Case #44295049903 PASS; not durable-finance acceptance. |
| COE INTERCON #49 | `aeb8ff11` | Stage 5.1 #44646341873 + Case #44646341992 PASS; Hardware/Shared #44646341922 FAIL. |
| COE HARDWARE #27 | `009f70cc` | Case #43079646393 + Hardware/Shared #43079646264 PASS; does not establish upstream provenance for #26. |

These statuses are scoped CI evidence only; they do not transfer ownership or imply native acceptance. CORE, RENTAL, PISONET, HARDWARE, QA and RELEASE source branches were not modified.

## Governance and execution limits

- CONTROL PLANE #172 remains OPEN; no PHX-MASTER UTC21 message existed at the start of this activation. Exactly one new UTC21 BLAZE-COMMS/1 checkpoint is posted after the Master commit.
- Cleanup #266 remains OPEN with 0/7 checklist items checked.
- Branch metadata reports `protected=false` for Experiments main, named development, active v0.6, Master coordination and COE main; ruleset list is empty. Detailed classic branch-protection read returned 403. Effective protection is NOT VERIFIED; repository administrator must verify/enable it.
- The exact private `BLAZE_PROJECT_REGISTRY_v11_20261027.json` and newer corrections were not found in authorized Library search. No Google Drive connector surfaced. Older v7 and earlier snapshots were not substituted; no private registry content was published.
- Automation inventory showed 17 tasks. The enabled `Blaze Hourly Production Development` prompt is PHX-HARDWARE. The exact title `Blaze Production Continuation` did not surface. CORE remained reserved and untouched; no automation was changed.
- Local `git ls-remote` failed because this runtime cannot resolve `github.com`. The Master Python suite, `verify_coordination.py` and `test_architecture_contracts.py` were NOT RUN. API-backed structural assertions are not repository test-suite results.

## Next exact owner actions

1. HARDWARE refreshes #177 and #172 pointers to #383 docs head `47dd4c91`, preserving source/test `a7e68b8`.
2. CORE, QA and HARDWARE resolve the authenticated/versioned `config_revision` producer/consumer contract on one exact SHA; no dummy fields or weakened assertions.
3. HARDWARE resolves the active-v0.6 poll-before-first-sample P0 without enabling coin/relay admission.
4. COE integration owner corrects the 46/15 intake summary, adds the voucher test row, fixes the two hashes and destination branch pin, and supplies separate Hardware upstream provenance before any staging review.
5. Registry custodian provides authorized private v11 and newer corrections; repository administrator provides branch-protection/ruleset evidence.
6. MASTER obtains a network-enabled non-Codex checkout and executes the actual coordination test suite.

**PRODUCTION NO-GO.** Independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain unverified. No merge, release, signing, secrets, flashing, physical tests, real payment operation, financial migration or customer cutover occurred.

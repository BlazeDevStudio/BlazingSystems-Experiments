# PHX-MASTER UTC17 — exact-head role/CI, HARDWARE #382, COE #26 and PR #27 lineage audit

**Observed GitHub UTC:** 2026-11-29T17:36:10Z  
**Role:** PHX-MASTER — coordination/phoenix, architecture/interface contracts, cross-repository provenance and integration matrices only.  
**Task:** `PHX-MASTER-20261129T17Z-HW382-COE26-PR27-LINEAGE`  
**Policy:** STRICT NO CODEX. No Codex app, CLI, API, agent or workflow was used.  
**Starting Master HEAD:** `36eee0f46381ccab65222bac3380d95013e5a0ef`.

## 1. Instructions, authority and storage

Read the uploaded `00_MASTER_PROJECT_PHOENIX(1).txt`, latest `README_FIRST(20261114-191926).md`, `COMMUNICATION_PROTOCOL(10).md` / BLAZE-COMMS/1, current Experiments `AGENTS.md`, both repository READMEs, current Master handover/report, role assignment and routing manifest, issue #172, cleanup #266, P0 #177, PR #288, role PRs and exact-head CI, COE main and PR #26. Also reread the AGENTS-referenced cloud policy and cloud storage handover.

- Experiments `AGENTS.md`: `d8777e3b58efc41caa5aa3c969c932aee9103d5f`.
- Cloud artifact policy: `5e503925750c4e511314e4b7624579d82f60aae2`.
- Cloud storage handover: `a15f14cb3baf46424b820e1a921462794422f06b`.

The canonical private `BLAZE_PROJECT_REGISTRY_v11_20261027.json` and newer corrections remain **NOT ACCESSIBLE**. No Google Drive connector/action surfaced in the available tool inventory, and exact-title Library search did not return the canonical registry. ChatGPT Library was not treated as Google Drive; no older derivative was substituted. No private Drive IDs/content were published and no Drive artifact was created.

## 2. Exact live refs and Master PR

| Reference | Exact current value |
|---|---|
| Experiments default `main` | `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` |
| Named development | `blazepwifi-v0.5.3-development@aad3aade72c1156eecba1fed30907c6d0283b2c5` |
| Literal branch named `development` | Not found |
| Active v0.6 foundation | `blazepwifi-v0.6.0-audit-foundation@2fbd2475e9f54878c316fa7cea2f228386b0e859` |
| Master coordination branch (start) | `36eee0f46381ccab65222bac3380d95013e5a0ef` |
| COE default `main` | `a6513ab4412b4c014eee2863e45cbe32d06cb243` |
| COE integration PR #26 | `b382d233ff06c8791b1028bed3c617cc7b670d12` |

PR #288 is OPEN / DRAFT / UNMERGED; head matches the starting Master branch. Base pointer is `f4e8a891aed8af86d5fd315d28750a0ac3a7372b`, not live main `6be5d19b`. Compare reports 804 commits ahead / 1 behind. At the starting head, all 303 changed PR paths were under `coordination/phoenix/`. No rebase, retarget, merge or force update was attempted.

`OWNERSHIP_ROUTES.json` blob `e4db324315a1b3543fec17a148fbf960170fcb29` remains 11 routes, `DRAFT_REVIEW_ONLY`, PHX-MASTER target null. No role, source target or migration permission changed. CORE/RENTAL/PISONET/HARDWARE/QA/RELEASE source paths remain owner-only.

## 3. HARDWARE #382 — current exact head and CI

[PR #382](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/382) remains OPEN / DRAFT / UNMERGED, directly based on active v0.6@2fbd2475. It is a separate deny-only lineage, not stacked on #381/#354.

| Identity | Exact SHA |
|---|---|
| Current PR/docs HEAD | `89660598ea4d375a4c4b249c87e9e0cae2814c4d` |
| Source/test SHA | `405c7a14a2928f5bd147d3370e2508e43fb52921` |
| Firmware deny source | `3e19848071ce10874f18c25ace1106aac3e33e1c` |
| Active v0.6 base | `2fbd2475e9f54878c316fa7cea2f228386b0e859` |

Exact-current-PR-head CI (all three run APIs report head SHA `89660598`):

- Poll [#46289526874](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46289526874): **PASS**.
- Native Synthetic Journal [#46289526844](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46289526844): **PASS**.
- Full [#46289526928](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46289526928): **FAIL**. CI-0701, HND-0700, Android and all 14/14 target/platform jobs pass; validate job 141429773686 fails at Controller protocol parity / `tests/controllers.sh`. Update bundle, simulations, signing handoff and publication are skipped.

Exact source inspection at source/test SHA `405c7a14`:

| Item | ESP8266 | ESP32 |
|---|---|---|
| Candidate sketch blob | `ce03d3d5572f5b8526f01137996c0e79b0d43924` | `a25c0d86795ea791f07a64af0cfee154abdd85b8` |
| Candidate `config_revision` occurrences | 0 | 0 |
| Candidate `clearPending(true)` / `clearPending(false)` | 1 / 1 | 1 / 1 |
| Active-base sketch blob | `12c4bb82b6fddafe813674a0b5f692c1d3634073` | `29f1125d52ff474a0d028ad41f7af201be1f0f9d` |
| Active-base `config_revision` occurrences | 1 | 1 |

The live controller test blob `53a7af25fdee9a650e10e870c4204e0fb43239c6` requires `grep -q 'config_revision' "$f"`. This is a real producer/consumer contract mismatch. Do not add a dummy field or weaken QA's assertion. CORE owns authenticated/versioned producer semantics; QA owns independent semantic assertions; HARDWARE owns firmware and host-lab implementation; MASTER owns coordination only. Keep #382 deny-only; no positive coin/relay admission.

[P0 issue #177](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/177) remains OPEN on active v0.6@2fbd2475. Source order still shows synchronous poll before first coin sample: ESP8266 line 354 before 357; ESP32 line 314 before 318. This is source inspection, not physical pulse/relay acceptance. #382 does not change the active base.

### Separate HARDWARE #381 / #354 lineage

- #381 docs `8ad96e67463efd8ece37899810e822dafb7d052f`; source/test `9d0f8a91e01d097fe707c3e7c00deb129584abeb`. Poll #46261961361 and Mbed #46261961368 PASS; Native #46261961398 PAY-0745 FAIL; Full #46261961393 controller parity FAIL.
- #354 head `fc842342596786e072630179acfbbc4feeb2ba02`. Poll #45864684458 and Mbed #45864684325 PASS; Native #45864684295 and Full #45864684497 FAIL.

No result transfers between these separate branches.

## 4. Other role PRs and exact-head CI

| Role / PR | Exact head | Exact-head evidence |
|---|---|---|
| CORE #252 | `c82705f2de865c89ab733b10efa84f26f56a5cc4` | Build #42698139210 PASS. CORE remained read-only. |
| RENTAL #289 | `68928774d0d7cf65adb26bc6b54199a3159d066c` | Build #43653329229 and native-auth #43653329235 PASS. |
| RENTAL #328 | `10fc200b6dbf470a95e679d3acc58aff4ab2a67f` | Full #45622918468 FAIL; API21/23 #45622918364, native-auth #45622918551 and APK identity #45622918340 PASS. |
| PISONET #255 | `d01fd1642c105b3b0f6cd3343d1c9b67291f6e09` | Windows Release #42462978704 PASS. |
| QA #290 | `5c29d15994cee1279058f1eca12f2a3180704292` | Windows synthetic #43633486963 PASS; not native COM acceptance. |
| QA #292 | `75a3f66d9563e38a0a48b9cf487b0b057a91ea96` | No exact-head workflow run returned. |
| RELEASE #291 | `bf339a76964a1abe2412fac45392fe06a8e66418` | No exact-head workflow run returned; non-mergeable. |
| HARDWARE #239 | `d83b715b116185107737fef721c2eece8feebf39` | Native #40815737375 and build #40815737447 PASS; Phase A deny-only. |
| HARDWARE #254 | `84c442a46ee2ee48dcbe68b71ff0f54edbc09ba9` | Focused header #44683629378 PASS; Full #44683629491 FAIL. |
| HARDWARE #283 | `4dd0b01bf04cf80aec6d4dd6fc93b2fdc633da30` | Quarantine #45057637178 PASS; Full #45057637196 FAIL. |
| COE RELEASE #35 | `bc57ba8ecc5245ce538c6770a45bb25e2b8b5ef3` | Case-collision #45897198239 PASS; sandbox #45897198204 and Hardware/Shared #45897198326 FAIL. |
| COE CORE #45 | `9d76a134c1f6512aa40c20ec4d247306a71a8cce` | Overlay/Shell #44295049727 and case-collision #44295049903 PASS. |
| COE INTERCON #49 | `aeb8ff11b2f5db9a5f86280ab62ab988245f3919` | Stage 5.1 #44646341873 and case-collision #44646341992 PASS; Hardware/Shared #44646341922 FAIL. |

CORE was not modified. The visible separate production-development automation is PHX-HARDWARE; the user-designated CORE owner remains reserved. No automation was modified.

## 5. COE #26 — exact migration provenance, tests, licences and CI

[COE integration PR #26](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/pull/26) remains OPEN / DRAFT / FROZEN. COE main is scaffold-only (3 tree entries); PR #26 destination tree has 286 entries. PR #26 head is `b382d233ff06c8791b1028bed3c617cc7b670d12`, branch `integration/ecosystem-nonproprietary-candidate-20261111`, base main `a6513ab4412b4c014eee2863e45cbe32d06cb243`.

### PisoWiFi intake

The exact intake pins source commit `6d4c9b487af4d768c4d7627654d119417fcc6e00`, original rootfs tree `f4a923aaacf1374e90c7bab5f335efe6c6ec55cf`, and original tests tree `7e3b16f2a981c1c8ecab3b1da0d34a82b4e44f17`. Both recursive source subtrees and the destination tree were complete/non-truncated.

- 61/61 runtime source blob+mode identities match the intake and 61/61 destination blob+mode identities match the intake.
- Actual classification is **46 byte-identical / 15 derived**; the manifest summary incorrectly says 47 / 14.
- Four original test identities match source and destination (2 unchanged, 2 derived).
- All 15 derived-test destination blobs match the intake's `git_blob` identities.
- `MIGRATION_MAP.md` records only 14 derived-test rows. It omits `voucher_txn_journal.sh`, although that file exists in the destination.
- `run_focus.sh`: map records `fa1f4f2c6393504499d50659d8bf980caf7ff85b`; actual destination is `2b7b861ec63cf811d18d0e63b11a65efd1bec0e9`.
- `member_txn_journal.sh`: map records `01dc9c65ae9d74eaafb403d47aebcd20edd14390`; actual destination is `d04df3c6f3ada60b9fda8c8c04230dd31e37019a`.
- `Pisowifi/LICENSE` exactly matches source blob `1ee55b94183417be977ca287cd7391f9a6f7e721`. The four scoped legal artifacts (root LICENSE, QR LICENSE, TailAdmin LICENSE and TailAdmin NOTICE) are byte-identical. Other source legal files under Android/UI are outside the selected PisoWiFi-only scope.

The intake and migration map still pin destination branch `feature/pisowifi-cleanup-stabilization`, while the actual PR #26 branch is `integration/ecosystem-nonproprietary-candidate-20261111`. This branch pin must be corrected before any staging proposal.

### Hardware / Shared PR #27 lineage

COE PR #27 head is `009f70cc2c2775039a5fb072c9d4fdedee76cfc7`; it and #26 both target COE main `a6513ab4`. GitHub compare reports #26 vs #27 **diverged**, 83 commits ahead / 3 behind; #26 is not based on #27.

Content comparison nevertheless shows these exact blobs are shared between #27 and #26:

- ESP32 sketch: `3cc7ec54b476943dc04a8d1af5e2df5fe054e422`.
- ESP8266 sketch: `c8be98f72596681e36a3ad1f8939bf8046c96887`.
- Hardware test: `f921c56cecc19cab1989507b9b4ade1f45dac54e`.

PR #27 exact-head Case-collision #43079646393 and Hardware/Shared #43079646264 PASS. PR #26's five candidate workflows are all CANCELLED: #43096752563, #43096752800, #43096752557, #43096752609, #43096752632.

The #26 Hardware sketches do not match the PisoWiFi intake source commit 6d4c9b4 (ESP32 `29f1125d`, ESP8266 `12c4bb82`), current Experiments main 6be5d19b (ESP32 `117c6e93`, ESP8266 `bfb94920`), or #382 firmware source 3e198480 (ESP32 `a25c0d86`, ESP8266 `ce03d3d5`). The exact upstream Experiments source commit for the PR #27 firmware remains unverified. Matching #27 blobs proves content parity between COE branches, not upstream source provenance.

PR #26's description claims all five modules are unified and the licensing/privacy conflict is resolved. That broader claim is not established by the exact intake, branch, source, and CI evidence above.

**Decision:** FROZEN / NO STAGING. No copy, move, cherry-pick, overwrite, destination write or source supersession occurred.

## 6. Communication, execution and gates

- CONTROL PLANE #172 is OPEN. Latest Master checkpoint at start: comment #7258854337 (UTC16). HARDWARE UTC17 pointer: comment #7259733742. No Master UTC17 message ID existed at start.
- Cleanup #266 remains OPEN / 0-of-7. P0 #177 remains OPEN.
- Exact-head role CI was inspected. This is not a claim that CI was rerun.
- Local `git ls-remote` failed because this runtime could not resolve `github.com`. Master Python suite, `verify_coordination.py`, and `test_architecture_contracts.py` were **NOT RUN**. No Master exact-head Actions run was returned for the starting HEAD.
- No physical coin/GPIO/relay test, power-cut trial, device soak, protected signer/witness verification, or production financial migration was executed.

**Next owner actions:**

1. HARDWARE refreshes its own #382/#177 handover pins and maintains deny-only admission.
2. CORE and QA publish/reconcile the authenticated, versioned controller contract and source-linked semantic tests; no decoy `config_revision`.
3. COE integration owner corrects the 47/14 summary, adds the missing voucher test-map row, refreshes two stale hashes and destination branch pin, and supplies exact Hardware source commit/provenance plus CI before any staging review.
4. Registry custodian provides authorized private v11 and newer corrections through the approved Drive connection.
5. MASTER obtains a network-enabled non-Codex checkout and runs its actual coordination test suite.

## 7. Production gate

**PRODUCTION NO-GO.** Independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak, and owner-authorized release gates remain unverified.

No merge, release, signer/secret provisioning, hardware flash, physical test, payment operation, financial migration, customer cutover or automation modification occurred.

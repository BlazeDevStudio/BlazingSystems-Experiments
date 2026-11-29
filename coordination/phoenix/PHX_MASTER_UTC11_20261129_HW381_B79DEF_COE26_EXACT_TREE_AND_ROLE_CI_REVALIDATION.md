# PHX-MASTER UTC11 — exact-head role CI and COE migration provenance revalidation

**Observed:** 2026-11-29T12:03:33.624Z  
**Role:** PHX-MASTER — Master Auditor / Integration Coordinator  
**Scope:** `coordination/phoenix/`, architecture/interface contracts, cross-repository migration provenance and integration matrices only  
**Execution policy:** STRICT NO CODEX. No Codex app, CLI, API, agent or workflow.

## 1. Live refs re-read

| Reference | Live value |
|---|---|
| Experiments main | `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` |
| Named development | `blazepwifi-v0.5.3-development@aad3aade72c1156eecba1fed30907c6d0283b2c5` |
| Literal `development` | Not found |
| Active v0.6 foundation | `2fbd2475e9f54878c316fa7cea2f228386b0e859` |
| Master input branch | `phoenix/master-coordination@5e4fa8e0cc846f8f70a6e20585826ae7b700cb0d` |
| COE main | `a6513ab4412b4c014eee2863e45cbe32d06cb243` |
| COE PR #26 | `integration/ecosystem-nonproprietary-candidate-20261111@b382d233ff06c8791b1028bed3c617cc7b670d12` |

Master PR #288 remains OPEN / DRAFT / UNMERGED. Its base pointer is `main@f4e8a891aed8af86d5fd315d28750a0ac3a7372b`, while live main is `6be5d19b`. No rebase, retarget, merge or force update was performed.

The current `AGENTS.md`, root README, cloud artifact policy and storage recovery handover were read. The canonical Master prompt, README_FIRST and BLAZE-COMMS/1 instructions were also reread. The 11-route ownership manifest is unchanged: `DRAFT_REVIEW_ONLY`, PHX-MASTER source `coordination/phoenix/`, target `null`.

## 2. HARDWARE #381 — latest exact-head CI

**PR:** [#381](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/381)  
**Branch:** `phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22`  
**Current docs head:** `348b63254e981f638895c1b2d74265cf2595610e`  
**Source/test commit:** `b79defd2694da5cf1e7c18cbdd63daf372008248`  
**Parent:** #354@`fc842342596786e072630179acfbbc4feeb2ba02`

The source/test commit adds bounded host-lab runner timeouts and three deterministic timeout tests. The latest docs commit refreshes Hardware-owned handovers and the change ledger. Neither commit changes production ESP sketches, authenticated controller schema, finance, signer, witness, QA source or COE destination.

| Exact-head workflow | Result | Evidence |
|---|---|---|
| Poll Intake Deny | PASS | [Run 46259595807](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46259595807), job 141335983744 |
| Mbed TLS 3/4 | 3/3 PASS | [Run 46259595772](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46259595772), jobs 141335983961 / 141335984305 / 141335984396 |
| Native Synthetic Journal | FAIL | [Run 46259595785](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46259595785), job 141335983947; QA-owned PAY-0745 requires `clearPending(true)` and `clearPending(false)` |
| Full build | FAIL | [Run 46259595765](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46259595765), validate job 141336032044 fails Controller protocol parity |

Full run details: HND-0700 and CI-0701 pass; 14/14 target/platform jobs and Android pass. Update bundle, simulations, signing and publication are skipped. The current Full failure is the Controller protocol parity step, which executes `tests/controllers.sh` and exits 1.

Exact source comparison:
- QA's `tests/controllers.sh` requires `config_revision`.
- Candidate ESP8266 blob `4eac4226690d5c79dda14c3f6e4061bea4623467` and ESP32 blob `0c69807887a021c668c763d9c710ff97ff38222b` contain zero `config_revision` occurrences and zero `clearPending(true/false)` callsites.
- Active v0.6 ESP8266 blob `12c4bb82b6fddafe813674a0b5f692c1d3634073` and ESP32 blob `29f1125d52ff474a0d028ad41f7af201be1f0f9d` contain one `config_revision`, one `clearPending(true)` and one `clearPending(false)` each.

Do not add lexical decoys or weaken QA assertions. CORE owns the authenticated/versioned producer contract; HARDWARE owns firmware and host-lab implementation; QA owns independent semantic assertions; MASTER owns coordination only.

Hardware updated issue #177 comment [#7255026916](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/177#issuecomment-7255026916) and the #172 control-plane pointer [#7255030313](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/172#issuecomment-7255030313) to docs/source heads `348b6325` / `b79defd2`. No stale Hardware pointer remains in the current issue comments.

## 3. Active v0.6 P0 — poll before first coin sample

At exact active v0.6 branch head `2fbd2475e9f54878c316fa7cea2f228386b0e859`:

| Board | HTTP timeout | Synchronous poll | First coin sample |
|---|---:|---:|---:|
| ESP8266 | line 263 | line 354 | line 357 |
| ESP32 | line 230 | line 314 | line 318 |

[Issue #177](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/177) remains OPEN. This is source-order inspection only. No physical coin pulse, relay polarity, power cut or financial-state test was performed. The #381 host-lab CI does not fix this production-source ordering.

## 4. Other role PRs and exact-head CI

| Role / PR | Exact head | Current evidence |
|---|---|---|
| CORE #252 | `c82705f2` | Build #42698139210 PASS; owner-only |
| RENTAL #289 | `68928774` | Build #43653329229 and native-auth #43653329235 PASS |
| RENTAL #328 | `10fc200b` | Build #45622918468 FAIL at HND-0700 and ESP32 `mbedtls/sha256.h` include; API21/23, native-auth and APK identity PASS |
| PISONET #255 | `d01fd164` | Windows Release #42462978704 PASS |
| QA #290 | `5c29d159` | Windows synthetic #43633486963 PASS |
| QA #292 | `75a3f66d` | No exact-head workflow |
| RELEASE #291 | `bf339a76` | No exact-head workflow |
| COE RELEASE #35 | `bc57ba8e` | Case-collision PASS; sandbox fails bubblewrap availability; Hardware/Shared profile validation fails |
| COE CORE #45 | `9d76a134` | Overlay/Shell and case-collision PASS |
| COE INTERCON #49 | `aeb8ff11` | Stage 5.1 and case-collision PASS; ESP32 compile fails because `mbedtls/sha256.h` is missing |

CORE remains read-only in this activation. The live automation inventory contains a separate active CORE-owning production-development task; no competing CORE worker or source edit was started.

## 5. COE #26 — exact source/destination migration audit

**Status: FROZEN / NO STAGING / NO DESTINATION WRITE.**

Exact immutable refs:
- Source: Experiments@`6d4c9b487af4d768c4d7627654d119417fcc6e00`, project root `experiment/openwrt/BlazePwifi/`.
- Destination: COE PR #26@`b382d233ff06c8791b1028bed3c617cc7b670d12`, branch `integration/ecosystem-nonproprietary-candidate-20261111`, root `Pisowifi/`.
- COE main remains `a6513ab4412b4c014eee2863e45cbe32d06cb243`; its recursive tree has only 3 entries, while the candidate PR tree has 286.

Both recursive trees were complete and non-truncated: 2,391 source entries and 286 destination entries.

### Runtime identity

- 61/61 runtime source/destination blob and mode identities match `SOURCE_INTAKE.json`.
- Actual status count is **46 byte-identical / 15 derived**.
- Manifest summary still claims 47/14; the summary is stale, but the 61 row-level blob/mode records are correct.

### Test identity and map completeness

- Original tests: 4/4 source and destination blobs match intake.
- Derived tests: 15/15 destination blobs and modes match intake.
- `MIGRATION_MAP.md` has 18 test rows (4 original +14 derived), omitting `voucher_txn_journal.sh`.
- The map's `run_focus.sh` and `member_txn_journal.sh` hashes are stale. Current destination blobs are `2b7b861ec63cf811d18d0e63b11a65efd1bec0e9` and `d04df3c6f3ada60b9fda8c8c04230dd31e37019a`, respectively. The destination-only voucher test exists at blob `4277a56af800b930135745bb942d62b6d580cb99` and must be represented as derived, not copied from source.

### Licensing and notices

Four in-scope artifacts are exact source/destination matches:
- PisoWiFi project LICENSE: `1ee55b94183417be977ca287cd7391f9a6f7e721`
- QR LICENSE: `150770c0fc2994865ccdbef6662735cc083e780d`
- TailAdmin LICENSE: `cb92d4176b21b0594e5a6caf94d79340505e3d33`
- TailAdmin NOTICE: `f0425bbbe34c1227311098173b1eae0c3e2a807b`

Clarification: Experiments' repository-root `NOTICE.md` is outside `experiment/openwrt/BlazePwifi/`; the project root has no separate NOTICE file. Its absence from the COE repository root is not a missing PisoWiFi project-level notice.

### Staging blockers

- `SOURCE_INTAKE.json` / `MIGRATION_MAP.md` pin destination branch `feature/pisowifi-cleanup-stabilization`, but live PR #26 uses `integration/ecosystem-nonproprietary-candidate-20261111`.
- All five candidate PR #26 workflows are CANCELLED: #43096752563, #43096752800, #43096752557, #43096752609, #43096752632.
- Release, hardware, full-CI and source-admission flags remain false.

No file was copied, moved, overwritten, cherry-picked, staged or written to COE. The COE owner must correct the summary, voucher row, hashes and destination branch pin and obtain non-cancelled exact-head CI before any staging review.

## 6. Governance, tools and verification limits

- CONTROL PLANE #172 remains OPEN; cleanup #266 remains OPEN with 0/7 cleanup tracks checked; P0 #177 remains OPEN.
- Private `BLAZE_PROJECT_REGISTRY_v11_20261027.json` and newer corrections were not surfaced by the available Library search. No Google Drive connector/action is exposed. No older registry snapshot was substituted; no private Drive IDs or contents were published.
- `AGENTS.md` directs workers to read the cloud artifact policy and storage handover; both were read. Their rules prohibit public exposure of private Drive IDs and treat CI archives as incomplete Git-history backups.
- The current workflow tree has no coordination-specific Master test workflow. Master Python suite and `verify_coordination.py` were NOT RUN; no authenticated local checkout was available. Remote role CI and GitHub API-backed tree/blob comparisons are not a Master local test execution.
- No physical acceptance, real coin pulse, power-cut, 30-device soak, signing witness, anti-rollback witness, durable financial-state acceptance or reversible production migration evidence was created.

## 7. Next owner actions

1. CORE / HARDWARE / QA resolve authenticated controller and pending-disposition semantics without decoy fields/calls or weakened assertions.
2. COE integration owner correct the runtime summary, voucher map row, two hashes and destination branch pin, then obtain exact-head non-cancelled CI.
3. Registry custodian provide authorized private v11 and newer corrections.
4. MASTER obtain an authorized non-Codex checkout and run `verify_coordination.py` plus the Master unit suite.

**PRODUCTION NO-GO.** No merge, release, signer operation, secret provisioning, hardware flash, physical test, real payment operation, financial migration or customer cutover occurred.

# PHX-MASTER UTC21 — governance, current HARDWARE #380 and COE #26 re-audit

**Observed:** 2026-11-28T21:38:55Z  
**Role:** PHX-MASTER · **Scope:** `coordination/phoenix/` only  
**Disposition:** PRODUCTION NO-GO

## Live refs and control plane
- Experiments `main`: `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5`; development `blazepwifi-v0.5.3-development@aad3aade72c1156eecba1fed30907c6d0283b2c5`; active v0.6 `blazepwifi-v0.6.0-audit-foundation@2fbd2475e9f54878c316fa7cea2f228386b0e859`.
- Master `phoenix/master-coordination@0d8a48b908078663eeadf283cb33a9541785e9be`; [PR #288](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/288) OPEN / DRAFT / UNMERGED, 279 changed paths, all under `coordination/phoenix/`.
- COE `main@a6513ab4412b4c014eee2863e45cbe32d06cb243`; [PR #26](https://github.com/BlazeDevStudio/CoinOperatedEcosystem/pull/26) OPEN / DRAFT / FROZEN at `b382d233ff06c8791b1028bed3c617cc7b670d12`.
- [CONTROL PLANE #172](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/172): prior Master UTC20 comment [#7245511468](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/172#issuecomment-7245511468); prior Hardware UTC20 pointer [#7245562251](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/172#issuecomment-7245562251). No PHX-MASTER 2026-11-28 UTC21 checkpoint existed at run start.
- Cleanup [#266](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/266) OPEN, 0/7 tracks complete.

## Governance — branch protection confirmed disabled
Fresh branch metadata reports `protected=false`, `protection.enabled=false`, required-check enforcement `off`, and empty required contexts for all four critical refs:

| Repository | Branch | Current API result |
|---|---|---|
| Experiments | `main` | Unprotected; no required checks |
| Experiments | `blazepwifi-v0.5.3-development` | Unprotected; no required checks |
| Experiments | `phoenix/master-coordination` | Unprotected; no required checks |
| COE | `main` | Unprotected; no required checks |

Both repositories' ruleset-list endpoints returned empty arrays. This replaces older UNKNOWN/403 wording: current API evidence is an explicit unprotected result. No settings were changed. **Repository administrator action:** establish and read back protected rulesets/branch protection with PR review, exact-head required checks, and force-push/deletion restrictions. PR mergeability is not protection.

Experiments root `AGENTS.md` was read at blob `d8777e3b58efc41caa5aa3c969c932aee9103d5f`. COE main's tree has 3 entries and no `AGENTS.md`.

## HARDWARE #380 — current head is not docs-only
- PR #380 remains OPEN / DRAFT / UNMERGED, based on #377@`95ace1236c2b3e4816515c372edd4853ceeed064`.
- Current PR head `7afe00f78a3c62b98460e996e71be3d90828c5aa`; source/test commit `b355d92b392c81b539e3f4e80b7839b186ef74ab`.
- Compare from prior Master pin `5297760322c3752878087d38b784ee8c715db6f2` to current head: 5 commits / 6 paths — 2 Hardware-owned host-lab Python contract/case files and 4 append-only handover records. Master does not own or edit these files.
- [Poll #46188411345](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46188411345): PASS; exact log reports 54 GPIO writer-authority mutations rejected. `POLL_INTAKE_GUARD_SIMULATED_ONLY=1`, `PHYSICAL_COIN_RELAY_ACCEPTANCE=0`, `PHYSICAL_POWER_CUT_ACCEPTANCE=0`.
- [Mbed TLS #46188411372](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46188411372): 3/3 PASS; source contract plus ESP32 core 3.3.13 / 4.0.0; SIMULATED_ONLY.
- [Full #46188411414](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46188411414): FAIL. 14/14 target/platform jobs passed; validation fails at QA-owned Controller protocol parity, `tests/controllers.sh:21`, which requires `config_revision`. Update/simulation/signing/publication stages skipped.
- Native Synthetic Journal NOT RUN by path filter. This is CI/synthetic evidence, not hardware acceptance.
- Preserve #378/#379 OPEN and unmerged as history; #376 remains separate. Do not add a decoy `config_revision`, invent `response_sig`, or enable coin/relay admission.

## P0 poll-order source recheck
Issue [#177](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/177) remains OPEN. Its body source pin `9df0a7e7...` is stale against active v0.6 `2fbd2475...`. Exact current sketch blobs/order:

| Board | Sketch blob | 3.5 s timeout | Synchronous poll | First coin sample |
|---|---|---:|---:|---:|
| ESP8266 | `12c4bb82b6fddafe813674a0b5f692c1d3634073` | 263 | 354 | 357 |
| ESP32 | `29f1125d52ff474a0d028ad41f7af201be1f0f9` | 230 | 314 | 318 |

Both still poll synchronously before the first coin sample. Source inspection only; no pulse, relay, or physical test was run.

## Role PRs and exact-head CI
| Owner | PR / head | Current evidence |
|---|---|---|
| CORE | #252 `c82705f2` | Build #42698139210 PASS; CORE owner-only |
| RENTAL | #289 `68928774` | Build #43653329229 + native auth #43653329235 PASS |
| RENTAL | #328 `10fc200b` | Build #45622918468 FAIL; API21/23 smoke, native auth/recovery, APK identity PASS |
| PISONET | #255 `d01fd164` | Windows Release #42462978704 PASS |
| QA | #290 `5c29d159` | Windows synthetic #43633486963 PASS |
| QA | #292 `75a3f66d` | No exact-head workflow |
| RELEASE | #291 `bf339a76` | No exact-head workflow; mergeable=false |
| HARDWARE | #376 `0f5968b2` | Poll/Mbed/Full PASS |
| HARDWARE | #377 `95ace123` | Poll/Mbed PASS; Native PAY-0745 FAIL; Full parity FAIL |
| HARDWARE | #378 `3f67ba41` | Poll/Mbed PASS; Full CANCELLED; mergeable=false |
| HARDWARE | #379 `5ac75dbb` | Poll/Mbed PASS; Full parity FAIL |
| HARDWARE | #380 `7afe00f7` | Current exact-head Poll/Mbed PASS; Full parity FAIL |
| COE RELEASE | #35 `bc57ba8e` | Case-collision PASS; sandbox + Hardware/Shared FAIL |
| COE CORE | #45 `9d76a134` | Overlay/Shell + case-collision PASS; durable authority blocked |
| COE INTERCON | #49 `aeb8ff11` | Stage 5.1 + case-collision PASS; Hardware/Shared FAIL |

CORE remains owner-only and read-only to PHX-MASTER. The visible separate enabled `Blaze Hourly Production Development` automation is PHX-HARDWARE. The exact named CORE automation was not independently surfaced in the inventory; Master did not start, modify, or compete with CORE work.

## COE #26 — exact source/destination tree and provenance audit
All recursive trees were complete and non-truncated:
- Pinned Experiments source snapshot `6d4c9b487af4d768c4d7627654d119417fcc6e00`: 2,391 entries.
- Current Experiments main: 2,341 entries.
- COE candidate #26 `b382d233ff06c8791b1028bed3c617cc7b670d12`: 286 entries.

**Runtime:** 61/61 source and destination Git blob identities and modes match the per-row manifest pins. Actual row classification is 46 byte-identical / 15 derived, while `SOURCE_INTAKE.json` summary still says 47/14. Compared with current Experiments main, pinned runtime paths are 33 unchanged / 20 changed / 8 absent.

**Tests:** 4 original + 15 derived = 19/19 destination blob/mode identities match manifest pins. `MIGRATION_MAP.md` omits `tests/voucher_txn_journal.sh` (present at destination); two map hashes are stale:
- `run_focus.sh`: map `fa1f4f2c6393504499d50659d8bf980caf7ff85b`; actual destination `2b7b861ec63cf811d18d0e63b11a65efd1bec0e9`.
- `member_txn_journal.sh`: map `01dc9c65ae9d74eaafb403d47aebcd20edd14390`; actual destination `d04df3c6f3ada60b9fda8c8c04230dd31e37019a`.

**Licensing:** 4/4 in-scope PisoWiFi legal artifacts match source/destination blob and mode: first-party LICENSE, QR vendor LICENSE, TailAdmin LICENSE and TailAdmin NOTICE. Other source legal artifacts are outside this PisoWiFi intake and remain separately unmapped.

**Branch/CI:** migration map pins `feature/pisowifi-cleanup-stabilization`, but actual PR branch is `integration/ecosystem-nonproprietary-candidate-20261111`. All five candidate workflows remain CANCELLED. No destination staging, copy, move, overwrite, rebase, cherry-pick or write occurred.

## Registry, tests and execution limits
The exact private Drive `BLAZE_PROJECT_REGISTRY_v11_20261027.json` and newer corrections were not available. Library search surfaced a later checkpoint that references v11, not the registry itself; it is not a substitute. No Google Drive connector/action is exposed. No private IDs or contents were copied to GitHub.

Master `verify_coordination.py`, `test_verify_coordination.py`, full Master suite and Master CI were NOT RUN because no authenticated non-Codex checkout/build environment is available. GitHub tree comparisons and in-memory assertions are audit checks, not repository test execution.

## Next owner actions
1. Repository administrator: enable and read back protected branch rulesets for Experiments main/development/Master and COE main.
2. HARDWARE + QA: resolve #380 Controller protocol parity at the agreed canonical controller contract; preserve deny-only behavior and keep PRs draft.
3. CORE: publish the canonical authenticated controller/configuration envelope; Master does not edit CORE.
4. COE integration owner: reconcile 46/15 summary, add voucher map row, repair two hashes and branch pin, then rerun all five candidate workflows.
5. Registry custodian: provide authorized v11 and newer corrections through the private Drive mirror.
6. P0 #177 owner: refresh its source pin and address poll-before-first-sample with source-linked tests and later physical acceptance.

## Release disposition
**PRODUCTION NO-GO.** Independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak and owner-authorized release gates remain mandatory.

No merge, release, signer operation, secret provisioning, flashing, physical testing, real payment operation, financial migration or customer cutover occurred.

# PHX-MASTER UTC22 — Hardware cleanup child, exact-head CI and COE gate reconciliation

**Updated:** 2026-11-28T22:42:33Z  
**Role:** PHX-MASTER — Master Auditor / Integration Coordinator  
**Task:** #172 coordination refresh; no subsystem ownership transfer  
**Disposition:** BLOCKED / PRODUCTION NO-GO  
**Execution policy:** STRICT NO CODEX

## 1. Exact repository state

| Reference | Exact SHA / state |
|---|---|
| Experiments default `main` | `6be5d19b743e7bc3e089f674ffc8bcbbe50d6be5` |
| Experiments `blazepwifi-v0.5.3-development` | `aad3aade72c1156eecba1fed30907c6d0283b2c5` |
| Active v0.6 audit foundation | `2fbd2475e9f54878c316fa7cea2f228386b0e859` |
| Master input / PR #288 head | `fe0e12403b6e68b90276fad481101d47bc18975a` |
| PR #288 base | `f4e8a891aed8af86d5fd315d28750a0ac3a7372b` |
| COE main | `a6513ab4412b4c014eee2863e45cbe32d06cb243` |
| COE integration PR #26 | `b382d233ff06c8791b1028bed3c617cc7b670d12` |

The development branch is an ancestor of main (0 ahead / 294 behind). Master compares 724 ahead / 1 behind main at merge base `f4e8a891`; no rebase or merge was attempted. PR #288 was OPEN / DRAFT / UNMERGED with 280 changed paths, all under `coordination/phoenix/`.

`OWNERSHIP_ROUTES.json` was re-read at blob `e4db324315a1b3543fec17a148fbf960170fcb29`: 11 routes, `DRAFT_REVIEW_ONLY`; PHX-MASTER source is `coordination/phoenix/`, target `null`. The manifest was not changed.

## 2. New Hardware cleanup child #381

PR [#381](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/381) is a separate Hardware-owned cleanup-only child of active v0.6 deny-only PR [#354](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/354).

- Branch: `phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22`
- Current exact PR head: `dda296775cecb9c8bb0b41f7629eb3618235dd8c`
- Source/test head recorded in the current Hardware handover: `8ed7b58e90393416190960ba5966f9ce47d0c508`
- Parent #354 exact base: `fc842342596786e072630179acfbbc4feeb2ba02`
- Active v0.6 base: `2fbd2475e9f54878c316fa7cea2f228386b0e859`

The PR changes a Hardware host-lab module split, its workflow path filters, and append-only handovers. Its 10 changed paths contain no production `.ino`, finance, receipt, shared controller-schema, QA-owned test, or COE destination path. A comparison from the previously reported `6431b636` to `dda2967` is 9 commits / 7 paths; the latest commit `dda2967` itself only refreshes `CURRENT_STATE.md`.

**Stale handover warning:** the PR description still names `6431b636` as its current docs head; the live PR API head is `dda2967`. The PR body and current handover should be refreshed by PHX-HARDWARE. Master did not edit them.

### Exact-head CI at #381@dda2967

| Workflow | Result at last read |
|---|---|
| Poll Intake Deny [#46198284435](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46198284435) | PASS |
| Mbed TLS [#46198284454](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46198284454) | IN PROGRESS; source-contract PASS, core 3.3.13 and 4.0.0 target builds still running |
| Full [#46198284446](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46198284446) | OVERALL IN PROGRESS; validation job 141144489473 failed at QA-owned Controller protocol parity after handover freshness and preceding static validation passed; target matrix still running |

The Full run is not reported as terminal. The failed validation step is a cross-role contract assertion, not proof that the host-lab modularization itself failed. No physical relay, coin, power-cut, or money-state test is represented by these CI results.

Parent #354@fc842342 has Poll #45864684458 PASS and Mbed #45864684325 PASS; Native #45864684295 fails the QA-owned literal `clearPending(true/false)` assertion, and Full #45864684497 fails Controller protocol parity. #381 remains a cleanup child, not a replacement for the separate integration candidate #380.

## 3. Existing Hardware integration candidate #380

PR [#380](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/380) remains OPEN / DRAFT / UNMERGED, based on #377@ `95ace1236c2b3e4816515c372edd4853ceeed064`.

- Current exact PR head: `6189b0471fa11e3aa96274754531dd2582056107`
- The latest commit is an append-only `CHANGE_LEDGER.md` evidence update; the previously tested source/docs checkpoint is recorded as `32b71d32ea28e10bd9dcf89b201ba5cc46f50427`.
- Poll [#46193828734](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46193828734) PASS (54/54 simulated GPIO API/register mutations rejected).
- Mbed [#46193828578](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46193828578) 3/3 PASS.
- Full [#46193828625](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46193828625) FAIL at QA-owned `tests/controllers.sh:21` requiring `config_revision`, after 14/14 target/platform builds PASS.

Keep #380 as the combined DRAFT integration candidate child of #377. Preserve #378/#379 open and unmerged; #376 remains separate. #381 is not a competing integration candidate.

## 4. P0 source and controller contract

Issue [#177](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/177) remains OPEN. The active v0.6 source still performs synchronous poll before the first coin sample:

- ESP8266: poll line 354, first coin sample line 357.
- ESP32: poll line 314, first coin sample line 318.
- Poll timeout remains 3,500 ms.

This is source-order inspection. The host pulse reproduction is simulated; no electrical relay polarity, real coin slot, physical power cut, or durable paid-state acceptance was performed.

Ownership remains: CORE produces the canonical authenticated register/poll and receipt/disposition contract; HARDWARE owns the deny-only consumer and intake-inhibit behavior; QA owns semantic parity and pending-evidence assertions; MASTER owns cross-role interface/integration records only. Do not insert a decoy `config_revision`, infer flat/nested fields, invent `response_sig`, or enable positive coin/relay admission to satisfy a stale assertion.

## 5. Other role PRs and exact-head CI

| Role / PR | Exact head | Current exact-head result |
|---|---|---|
| CORE #252 | `c82705f2de865c89ab733b10efa84f26f56a5cc4` | Build #42698139210 PASS; CORE owner-only |
| RENTAL #289 | `68928774d0d7cf65adb26bc6b54199a3159d066c` | Build #43653329229 and native auth #43653329235 PASS |
| RENTAL #328 | `10fc200b6dbf470a95e679d3acc58aff4ab2a67f` | Build #45622918468 FAIL; API21/23 smoke, native auth/recovery and APK identity PASS |
| PISONET #255 | `d01fd1642c105b3b0f6cd3343d1c9b67291f6e09` | Windows Release #42462978704 PASS |
| QA #290 | `5c29d15994cee1279058f1eca12f2a3180704292` | Windows synthetic #43633486963 PASS |
| QA #292 | `75a3f66d9563e38a0a48b9cf487b0b057a91ea96` | No exact-head workflow run |
| RELEASE #291 | `bf339a76964a1abe2412fac45392fe06a8e66418` | No exact-head workflow; mergeable=false |
| HARDWARE #376 | `0f5968b232f411943c4be3a4d4911a0da4f83fff` | Poll/Mbed/Full PASS; not physical acceptance |
| HARDWARE #377 | `95ace1236c2b3e4816515c372edd4853ceeed064` | Poll/Mbed PASS; Native PAY-0745 FAIL; Full parity FAIL |
| HARDWARE #378 | `3f67ba41dc3e087f868d3c57f6604e69f7a0e17b` | Poll/Mbed PASS; Full CANCELLED; mergeable=false |
| HARDWARE #379 | `5ac75dbb53bc36abc161fb276b6e7e80534e9b28` | Poll/Mbed PASS; Full parity FAIL |
| HARDWARE #380 | `6189b0471fa11e3aa96274754531dd2582056107` | Poll/Mbed PASS; Full parity FAIL |
| HARDWARE #381 | `dda296775cecb9c8bb0b41f7629eb3618235dd8c` | Poll PASS; Mbed in progress; Full validation parity FAIL / overall run in progress |
| COE RELEASE #35 | `bc57ba8ecc5245ce538c6770a45bb25e2b8b5ef3` | Case-collision PASS; sandbox and Hardware/Shared Contracts FAIL |
| COE CORE #45 | `9d76a134c1f6512aa40c20ec4d247306a71a8cce` | Overlay/Shell and case-collision PASS; durable financial authority blocked |
| COE INTERCON #49 | `aeb8ff11b2f5db9a5f86280ab62ab988245f3919` | Stage 5.1 and case-collision PASS; Hardware/Shared Contracts FAIL |

CORE remained read-only to PHX-MASTER. The user-designated separate CORE continuation remains the owner; this run did not start, duplicate, or modify CORE work. The visible enabled production-development automation in the current inventory is PHX-HARDWARE.

## 6. COE #26 migration gate

COE main remains `a6513ab4412b4c014eee2863e45cbe32d06cb243`; integration PR #26 remains OPEN / DRAFT at `b382d233ff06c8791b1028bed3c617cc7b670d12`. The ownership manifest still marks it `DRAFT_REVIEW_ONLY`.

The latest unchanged exact-tree audit baseline remains:
- Source snapshot `6d4c9b487af4d768c4d7627654d119417fcc6e00`: 2,391 entries; current Experiments main: 2,341; candidate #26: 286; all trees complete/non-truncated.
- Runtime: 61/61 source/destination blob+mode identities exact; actual 46 identical / 15 derived vs declared 47/14.
- Tests: 19/19 destination identities exact, but the migration map has only 18 rows; `tests/voucher_txn_journal.sh` is missing, and `run_focus.sh` plus `member_txn_journal.sh` hashes are stale.
- Four in-scope legal artifacts match exactly.
- All five candidate workflows remain CANCELLED; destination branch pin remains stale.

No staging, copy, move, overwrite, cherry-pick, or destination write was performed. No COE owner branch was modified.

## 7. Cleanup, registry, tooling and tests

- Cleanup issue [#266](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/issues/266) remains OPEN / 0 of 7; its seven role checkboxes remain unchecked.
- The exact private `BLAZE_PROJECT_REGISTRY_v11_20261027.json` and newer corrections were not available. Library search returned historical v3–v7 snapshots and an older checkpoint, not the required v11 registry. No Google Drive connector/action was exposed to this run. No historical registry was substituted and no private IDs/data were copied.
- Experiments root `AGENTS.md` was read at blob `d8777e3b58efc41caa5aa3c969c932aee9103d5f`; the COE main tree has no root `AGENTS.md`. README_FIRST and COMMUNICATION_PROTOCOL were read from the latest available Library copies.
- Master `verify_coordination.py`, repository test suite, and Master CI were NOT RUN because an authenticated non-Codex checkout is unavailable. The owner CI results above are retrieved GitHub Actions runs, not Master-executed tests.
- Bounded in-memory assertions passed: route count/unique Master route/target-null, PR #288 scope, #381 parent/head/path scope, and unchanged COE #26 refs. These are structural checks, not repository tests.
- Branch protection was last reported disabled in UTC21; no new protection mutation or administrative change was attempted.

## 8. Next exact actions

1. PHX-HARDWARE: refresh #381 PR body and handover to exact head `dda2967`; finish exact-head Mbed and Full runs and report their terminal results. Keep #381 a cleanup-only child of #354.
2. PHX-CORE + PHX-QA: publish/review the canonical authenticated controller contract and replace stale deny-only parity expectations with semantic fail-closed/pending-preservation tests in QA-owned scope.
3. PHX-HARDWARE: keep #380 as the separate combined DRAFT candidate; no merge or hardware acceptance.
4. COE integration owner: correct the intake classification, missing voucher mapping, two stale hashes, and destination branch pin; rerun all five candidate workflows before requesting staging review.
5. Registry custodian: provide authorized v11 and newer corrections through the private Drive mirror.
6. Repository administrator: establish and independently verify protected branch rulesets and required exact-head checks.
7. Keep cleanup #266 at 0/7 until independent owner/QA evidence is recorded.

**Production gate:** PRODUCTION NO-GO. Independent protected signing/anti-rollback witness, crash-atomic durable financial state, reversible migration tests, independent QA, native acceptance, 150 real power cuts, 30-device/24-hour soak, and owner-authorized release gates remain mandatory.

No merge, release, signing, secret provisioning, flashing, physical test, payment operation, financial migration, or customer cutover occurred.


---

## PHX-MASTER UTC22 follow-up — #381 advanced to current docs head bc1e28f

The Hardware branch advanced again after the f96 terminal evidence snapshot. This correction supersedes the prior #381 current-head line.

- Current PR #381 exact API head: `bc1e28fbe66673d4e92f44c7acaf2c8e3270da48`; source/test head remains `8ed7b58e90393416190960ba5966f9ce47d0c508`.
- Compare f96da11e→bc1e28f: 4 commits / 4 paths, all append-only handover records; no source/test or production sketch changed.
- The PR description still pins stale docs head `6431b6365a0d3ca9e55a8b8e05926b4a08b9a05e`; Hardware owner must refresh it.
- New exact-current-head workflow runs at #381@bc1e28f: Poll [#46199049900](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46199049900) IN PROGRESS; Mbed [#46199049888](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46199049888) PENDING; Full [#46199049961](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46199049961) IN PROGRESS. These current-docs-head runs are not terminal.
- Most recent terminal source/test evidence at prior docs head f96da11e (same source/test SHA): Poll #46198625092 PASS; Mbed #46198284454 3/3 PASS; Full #46198625106 terminal FAIL at QA-owned Controller protocol parity with 14/14 target/platform jobs PASS. Downstream update bundle, simulations, signing and publication were skipped.
- Do not treat the prior terminal run set as final CI for the newer docs head bc1e28f. #381 remains a cleanup-only child of #354, separate from #380.

---


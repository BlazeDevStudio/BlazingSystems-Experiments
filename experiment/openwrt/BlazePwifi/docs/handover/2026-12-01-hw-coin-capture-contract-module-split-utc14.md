# PHX-HARDWARE UTC14 — coin capture lab module separation

**Task:** PHX-HW-COIN-CAPTURE-MODULE-BOUNDARY-20261201T14Z-001  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Parent:** [PR #393](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/393) at `4ea9fe9233f8a7ee51cece32b1dd779a0bba9e74`  
**PR:** [#394](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/394) — OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-coin-capture-contract-modules-20261201-utc14`  
**Source/refactor commit:** `ae4c44e9b40d39a9ef3a0ebf5a33c00ffd6a9294`  
**Base:** PR #393 head `4ea9fe9233f8a7ee51cece32b1dd779a0bba9e74`

## Why this task was selected

The Hardware-owned `coin_pulse_capture_contract.py` was a 546-line monolith mixing source extraction/assertions, a 23-per-board failure-injection matrix, deterministic timestamp/debounce/burst models, and command-line orchestration. The pin-width issue discovered on #393 remains blocked pending MASTER's canonical #357/#358/#393 stack decision, so this activation did not duplicate that policy work. The independent, reversible lab-structure cleanup is unblocked and directly advances cleanup-first #266.

## Exact changes

- `coin_pulse_capture_source_contract.py` now owns the source-linked board invariants, `expect_rejected()`, and the existing 23-mutation-per-board matrix.
- `coin_pulse_capture_runtime_model.py` owns `capture()`, `split_groups()`, the blocked-poll burst model, and the edge-during-drain model.
- `coin_pulse_capture_contract.py` is a 43-line CLI runner. Its path, command, board source/header discovery, output markers, and `main()` body are preserved.
- `coin_pulse_capture_module_contract.py` adds an AST-based ownership/boundary test and six deliberate structural mutations.
- `.github/workflows/phx-hw-poll-preflight-inhibit.yml` includes the new module paths, new handover path, child branch allowlist, and module-boundary test step.

The moved source-contract function bodies compare byte-for-byte with the original section (18,127 characters); the runtime-model function bodies compare byte-for-byte (4,754 characters); the CLI `main()` body is unchanged.

## Test-first and exact-SHA evidence

### RED

- Test-first commit: `c071392d19180dd650fdfd0267982df5cc8cc7b3`.
- Push Poll [#46671728332](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46671728332), exact-source job `142728480337`: expected FAIL at the new module-boundary step because the two modules did not yet exist. The preceding poll-window and coin-capture source checks passed. The actual C++ host queue step was skipped after the intended RED failure.

### GREEN

- Source/refactor commit: `ae4c44e9b40d39a9ef3a0ebf5a33c00ffd6a9294`.
- Push Poll [#46671883410](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46671883410), exact-source job `142729042358`: PASS; module-boundary check and actual ESP8266/ESP32 C++ queue host compile/run both passed.
- PR Poll [#46672044655](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46672044655), exact-source job `142729615297`: PASS. Logs confirm 46 existing source mutations rejected (23 per board), all six new module-boundary mutations rejected, timestamped queue model PASS, and the C++ host queue step PASS.
- Push Poll PSA 3.3.13 job `142729041673`: PASS. PSA 4.0.0 job `142729042256` and PR Poll PSA 3.3.13/4.0.0 jobs `142729615895` / `142729616210` were still running at this documentation checkpoint; no terminal result is claimed here.
- Full PR run [#46672044898](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46672044898): CI-0701 PASS; validation stopped at mandatory handover freshness step 3 because this new task had not yet been synchronized into the handovers. Controller protocol parity did not run in that attempt; this is not a new parity result. Target/platform jobs were still running.
- Native Synthetic Journal workflow: NOT TRIGGERED by this path set.

## Ownership, preservation, and safety

- No ESP8266/ESP32 `.ino` or `CoinPulseCapture.h` changed.
- No controller API, `config_revision`, `response_sig`, HMAC, receipt/disposition, journal schema, coin credit, replay, finance, relay, signer, witness, migration, release, or COE destination changed.
- The pin-width guard remains unresolved: MASTER must select/reconcile #357/#358/#393 ancestry before HARDWARE changes pre-narrowing policy.
- CORE still owns authenticated producer semantics/golden vectors; QA owns independent controller semantic parity.
- The current candidate still discards idle-poll pulses under deny-only behavior. Coin and relay remain DENIED.
- Physical GPIO/electrical pulse recovery, 150 power cuts, and 30-device/24-hour soak remain NOT TESTED. Signer/witness, anti-rollback, v1-to-v2 migration, durable accounting/replay, and independent QA/release acceptance remain NOT ACCEPTED.
- PR #239, #254, and #283 remain separate OPEN / DRAFT / UNMERGED candidates; no protected branch was retargeted or merged.
- COE #26 remains FROZEN / NO STAGING. Cleanup #266 remains OPEN / 0-of-7.
- The private canonical `BLAZE_PROJECT_REGISTRY_v11_20261027.json` was not recovered. The available Library search surfaced older v3-v7 snapshots only; no Google Drive file-read connector was exposed, and no older registry was substituted.

## Next exact action

1. Finish exact-head Poll PSA and Full after this documentation synchronization.
2. Keep the module split review-only and unmerged.
3. Await MASTER's canonical pin-policy/stack decision and CORE/QA's authenticated controller contract/parity resolution.
4. Only then perform the approved Hardware-owned pre-narrowing guard work and rerun exact-head Poll/Native/Full.

**Classification:** structural test organization CI VERIFIED at source-contract level; physical hardware NOT TESTED; HARDWARE ACCEPTED = NO; PRODUCTION READY = NO-GO.


## PHX-HARDWARE UTC14 post-MASTER decision and Full terminal reconciliation

- MASTER commit `35289bef3ae60ebb7b355547ecae138916753dba` and report [PHX-MASTER UTC14 pin-width decision](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/blob/35289bef3ae60ebb7b355547ecae138916753dba/coordination/phoenix/PHX_MASTER_UTC14_20261201_HW393_PIN_WIDTH_STACK_DECISION_AND_VERIFIER_FIX.md) arrived after this cleanup task was selected. Canonical first-pulse review spine is #389 → #392 → #393 only. #357/#358/#352 remain separate reference branches; no cherry-pick/rebase/retarget.
- MASTER now assigns the raw-pin-width / board-role guard to HARDWARE on #393 and independent pre-narrowing/no-side-effect cases to QA. Next Hardware task must reject negative, out-of-range, 255/256, overflow, strap/UART/flash, role-collision and board-capability inputs before narrowing, persistence, `configureRuntimePins`/pinMode, and interrupt mapping; preserve default pin tuples and unresolved queue/pending evidence. This task did not start that second engineering task.
- MASTER corrected the controller-parity ownership: #393 is intentionally deny-only; QA owns replacing the lexical `config_revision` grep with a source-linked deny-only candidate contract. Do not add a dummy token or enable remote configuration. CORE's positive authenticated revision semantics remain a separate future requirement.
- DRAFT [PR #394](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/394) remains a behavior-preserving cleanup child of #393, not a production stack selection or merge authorization. Request MASTER to include/label this review-only child in the assignment/integration matrix; this worker did not edit MASTER-owned coordination files.
- Exact docs-head Poll push [#46672595334](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46672595334) PASS 3/3: exact-source job 142731606178; PSA 3.3.13 job 142731605099; PSA 4.0.0 job 142731605906. Exact docs-head PR Poll [#46672606803](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46672606803) PASS 3/3: exact-source job 142731646843; PSA 4.0.0 job 142731646075; PSA 3.3.13 job 142731646724.
- PR Poll exact-source log confirms 46 existing source mutations rejected (23 per board), six new module-boundary mutations rejected, C++ host queue PASS for eight scenarios on ESP8266 and eight on ESP32, and `CHANGE_LEDGER_APPEND_ONLY_PASS`: base 1,256,901 bytes, candidate 1,258,583 bytes, appended 1,682 bytes. Five ledger self-test cases also passed.
- Full [#46672606966](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46672606966) at docs HEAD `e3e91871e8b77239aa4612002cd37622b9144815` is terminal **FAIL**: CI-0701 job 142731849616 PASS; mandatory handover freshness PASS; validation job 142732032368 failed at Controller protocol parity step 14 because the QA-owned `tests/controllers.sh` lexical assertion is incompatible with the deny-only candidate. All **14/14 target/platform jobs PASS**, including Android, ESP8266, ESP32, x86_64, Ruijie and Orange Pi targets. Update bundle, simulations, signing, release and publication were skipped after the parity gate.
- Native Synthetic Journal workflow was NOT TRIGGERED by this cleanup path set. No Native PASS is claimed for PR #394.
- The prior interim note that the pin-width task was blocked pending MASTER is superseded by the above UTC14 decision. No pin-width source change is included in PR #394.
- Coin/relay remain DENIED. Idle-poll pulses remain deny/discard. Physical GPIO/electrical pulse recovery, 150 power cuts and 30-device/24-hour soak remain NOT TESTED; signer/witness, anti-rollback, v1-to-v2 migration, durable accounting/replay and independent QA/release acceptance remain NOT ACCEPTED. COE #26 FROZEN / NO STAGING; cleanup #266 OPEN / 0-of-7; PRODUCTION NO-GO.


## PHX-HARDWARE UTC23 — PR #394 lineage reconciliation (2026-12-01T23:39:38Z)

**Purpose:** reconcile the PR's stale parent snapshot without silently retargeting or rewriting the stacked branch.

### Exact live ancestry

- PR #394 remains OPEN / DRAFT / UNMERGED.
- Head branch: `phoenix/hw-coin-capture-contract-modules-20261201-utc14`
- Head SHA at readback: `e7392f47040bf16bfee1668c7eafd081afad7cdf`
- Base branch: `phoenix/hw-first-pulse-capture-restack-20261201-utc13-irq-attach-guard` (PR #393 head branch)
- PR metadata base SHA at readback: `4ea9fe9233f8a7ee51cece32b1dd779a0bba9e74`
- Current PR #393 base-branch head: `da107d04c9606e420624e1b5e9bce22b8ad7389d`
- The historical base is the merge-base of the current parent and child.

GitHub compare evidence:

| Comparison | Result |
|---|---|
| Historical base `4ea9fe92` → current #393 head `da107d04` | 19 commits ahead, 0 behind |
| Current #393 head `da107d04` → PR #394 head `e7392f47` | DIVERGED; child has 4 commits ahead and is 19 behind |
| Merge base | `4ea9fe9233f8a7ee51cece32b1dd779a0bba9e74` |
| GitHub PR mergeable | `false` |

The compare also confirms overlapping changed paths between the parent advancement and child: the Hardware Poll workflow, `PROJECT_HANDOVER.md`, `CURRENT_STATE.md`, `CHANGE_LEDGER.md`, and `coin_pulse_capture_contract.py`. These overlaps require explicit path-level reconciliation; a blind update could overwrite parent/child work or shared handover content.

### Exact-head validation re-read

- PR Poll [#46673625253](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46673625253): completed SUCCESS 3/3. Exact-source job `142735331266`; ESP32 PSA 3.3.13 job `142735331178`; ESP32 PSA 4.0.0 job `142735330843`.
- Full [#46673624995](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46673624995): terminal FAILURE at QA-owned Controller protocol parity, validation job `142735565278`. CI-0701 job `142735332513` PASS; mandatory handover freshness PASS; all 14/14 target/platform jobs PASS.
- Native Synthetic Journal workflow: NOT TRIGGERED by this cleanup path set.

### Safe disposition

No retarget, rebase, merge, force-push, branch deletion, or source rewrite was performed. The existing module split remains review-only. Because the child and parent both changed overlapping workflow/handover/runner paths, MASTER must decide whether to:
1. preserve #394 as a historical review-only child; or
2. authorize a history-preserving parent update with explicit conflict resolution and dual-owner review; or
3. direct a clean replacement child from the current #393 head.

HARDWARE does not choose among these integration dispositions. This update changes only this task-local handover; shared canonical handovers and Master-owned coordination files were not edited.

**Next exact action:** PHX-MASTER records the #394 lineage disposition. Until then, keep #394 DRAFT and do not retarget/rebase it. Continue other unblocked Hardware-owned work on a current, approved branch.

**Classification:** module split = CI VERIFIED at the recorded exact head; parent-lineage integration = BLOCKED; physical hardware = NOT TESTED; HARDWARE ACCEPTED = NO; PRODUCTION READY = NO-GO.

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

# PHX-HARDWARE — Coin pulse capture lab module separation

**Date:** 2026-12-02 UTC00  
**Role:** PHX-HARDWARE  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**Branch:** `phoenix/hw-first-pulse-capture-restack-modules-20261202-utc00`  
**Base:** Hardware PR #395 branch at `e9d6497cda49f7d7c49cda391a3d4dfc8737acd2`  
**Source SHA:** `23096c26d6d7215b3f70f18d3d8f9e4b1c4700c3`

## Objective

Make the existing timestamped coin-pulse capture host-lab contract easier for humans to debug without changing firmware behavior or payment authority. The original 577-line script mixed source extraction, source assertions, mutation injection, deterministic models, and CLI orchestration.

## Actual changes

- `coin_pulse_capture_source_contract.py`: owns source-linked ESP8266/ESP32 capture assertions and shared source extraction.
- `coin_pulse_capture_mutations.py`: owns negative source mutations and expected-rejection checks.
- `coin_pulse_capture_models.py`: owns pure deterministic queue/poll/drain models.
- `coin_pulse_capture_contract.py`: reduced to a thin CLI runner and path map.
- `coin_pulse_capture_module_contract.py`: AST contract fixes function ownership and permitted imports across the four modules.
- `.github/workflows/phx-hw-poll-preflight-inhibit.yml`: adds the module contract step and path triggers for each new module and this handover.

No sketch/header, ISR, controller API, journal, accounting, finance, signer, witness, migration, relay, or coin-admission source changed.

## Test evidence

### Test-first RED

- Commit: `877e9c373df1f113cf122c682cc00bd8a57c1a86`
- Poll: [#46780717292](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46780717292)
- Exact-source job: `143117885634`
- Expected failure at module-boundary step 8: source_contract, mutations, and models modules were absent. The pre-existing poll-window and source-extracted GPIO checks passed before the intended failure.

### Source GREEN

- Commit: `23096c26d6d7215b3f70f18d3d8f9e4b1c4700c3`
- Poll: [#46780897878](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46780897878)
- Exact-source: `143118507282` PASS
- ESP32 PSA 3.3.13: `143118507491` PASS
- ESP32 PSA 4.0.0: `143118507655` PASS
- Exact-source logs:
  - `COIN_PULSE_CAPTURE_MODULE_BOUNDARY_PASS source=1 mutations=1 models=1 runner=thin`
  - `CAPTURE_FAILURE_INJECTION_REJECTED cases=46`
  - `CAPTURE_BLOCKED_POLL_MODEL_CASES=5`
  - `CAPTURE_DRAIN_RACE_MODEL_CASES=1`
  - `COIN_PULSE_CAPTURE_CONTRACT_PASS MODEL_ONLY=1 HARDWARE_ACCEPTANCE=NOT_TESTED`

### Full integration at source SHA

- Full: [#46780897861](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46780897861)
- Validation job: `143118769745`
- Result: failed mandatory handover freshness because root handovers were older than the source commit. Controller parity did not run. Target jobs were still running at last readback; no final matrix count is claimed for this attempt.
- This docs successor appends the source SHA to canonical handovers; a new exact-head Full run is required.

## Parent #395 terminal evidence correction

PR #395 remains DRAFT / UNMERGED at `e9d6497cda49f7d7c49cda391a3d4dfc8737acd2`. Poll [#46773226289](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46773226289) passed 3/3. Full [#46773226282](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46773226282) failed at Controller protocol parity, but the Android retry `143093666561` succeeded and the final target/platform matrix was 14/14 PASS. The PR description was refreshed with this terminal correction.

## Remaining blockers and safety state

- Controller protocol parity: QA owns deny-only assertion; CORE owns authenticated producer contract/golden vectors.
- PR #394 lineage: Master decision required; no retarget/rebase/force-push performed.
- Cleanup #266 remains OPEN / 0-of-7 accepted.
- Physical GPIO/electrical acceptance, LittleFS power-loss recovery, 150 power cuts, 30-device 24-hour soak: NOT TESTED.
- Protected anti-rollback signer/witness, v1-to-v2 migration, durable accounting/replay, independent QA/release signoff: NOT ACCEPTED.
- Coin and relay remain DENIED. HARDWARE ACCEPTED = NO. PRODUCTION READY = NO-GO.

**Next exact action:** re-read the live branch head, verify the docs-head Full result, then open a DRAFT child PR against the current #395 head and request QA review of the module boundary. Do not merge, flash, sign, migrate, deploy, tag or cut over.

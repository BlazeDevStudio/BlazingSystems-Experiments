# PHX-HW-20261202T04Z-FAILCLOSED-MUTATION-MODULE-SEPARATION-002

**Role:** PHX-HARDWARE  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**PR:** [#398](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/398) — OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-first-pulse-capture-restack-failclosed-returns-20261202-utc02`  
**Parent:** #397 at `843b96d3c5dadf8e8b3bc0b6edfacc3207595454`  
**Source/test parent before handover:** `a8023368bdec7b8014553901a0b978e5681f91e9`

## Change

The return-removal failure-injection group was embedded at the bottom of the 294-line mutation coordinator. It is now isolated in `coin_pulse_capture_fail_closed_mutations.py`:

- `verify_fail_closed_return_mutations()` owns extraction of the processor, enumeration of fail-closed reasons, and independent removal/rejection of each immediate `return;`.
- `coin_pulse_capture_mutations.py` remains the coordinator for pin validation, ISR purity, queue/drain behavior, timestamp grouping, denied-pulse latching and pending-state guards; it delegates the return-removal group.
- `coin_pulse_capture_module_contract.py` declares the new module, expected function ownership and the one-way import boundary. The focused module cannot import its coordinator, source contract or sibling models.

This is a test-harness/source-organization change. No runtime firmware source was changed.

## Evidence

- [Push Poll #46811949327](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46811949327), exact-source job `143224114101`: **PASS**.
- Exact-source module boundary step 8: PASS; output `COIN_PULSE_CAPTURE_MODULE_BOUNDARY_PASS source=1 mutations=1 fail_closed=1 models=1 runner=thin`.
- Capture contract step 9: PASS; output `CAPTURE_FAILURE_INJECTION_REJECTED cases=64`, `CAPTURE_BLOCKED_POLL_MODEL_CASES=5`, `CAPTURE_DRAIN_RACE_MODEL_CASES=1`.
- Host C++ queue compile/run: ESP8266 10 scenarios PASS; ESP32 8 scenarios PASS.
- ESP32 PSA compatibility jobs `143224114243` and `143224114362` were still running at last readback.
- [Full #46811949486](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46811949486) stopped at the mandatory handover freshness gate (step 3) because these source changes preceded this handover. Controller parity did not run; downstream jobs were skipped. The target matrix had no terminal count at that readback.

## Safety / status

No `.ino`/`.h`, controller API, financial schema, journal, signer, witness, migration, relay-enable or positive coin-admission change. Coin and relay remain DENIED. All passing model/host evidence is CI evidence only; physical GPIO/electrical behavior, LittleFS power-loss recovery, 150 power cuts and 30-device/24-hour soak remain NOT TESTED.

**Classification:** source/module contract CI VERIFIED; physical hardware NOT TESTED; HARDWARE ACCEPTED NO; PRODUCTION NO-GO.

**Next exact action:** re-read exact-head Poll/Full after this handover commit, then request independent QA review of the new module boundary. Keep PR #398 DRAFT/unmerged.

# PHX-HARDWARE UTC09 — output-enable lab modularization

**Role:** PHX-HARDWARE  
**Task:** PHX-HW-381-OUTPUT-ENABLE-LAB-MODULARIZATION-20261129T09Z  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**PR:** [#381](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/381), OPEN / DRAFT / UNMERGED  
**Branch:** `phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22`  
**Parent:** #354@`fc842342596786e072630179acfbbc4feeb2ba02`  
**Source/test commit:** `f442fa37f80bff6574bda386b901a2f13ab36cec`

## Change

The 221-line output-enable host lab was separated into:
- `output_enable_sequence_lab_contract.py`: source-extractor check and deterministic source mutations;
- `output_enable_sequence_lab_harness.py`: C++ fixture and compiler runner;
- `output_enable_sequence_lab_cases.py`: ESP8266/ESP32 board orchestration;
- `output_enable_sequence_lab.py`: thin CLI entry point;
- `output_enable_sequence_lab_module_contract.py`: AST import/function ownership guard.

The existing Poll workflow now runs the module-boundary guard before the lab. No production sketch, shared API, finance, pending journal, signer, witness, QA-owned source or COE destination changed.

## Exact evidence

- RED: [Poll #46247576731](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46247576731), job `141298098477`, expected missing-module failure.
- GREEN: [Poll #46247675958](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46247675958), job `141298426027`, PASS. Module boundary PASS; ESP8266/ESP32 four polarity combinations each PASS; 14/14 injected regressions rejected; GPIO writer suite 66 mutations rejected.
- Native: [#46247675824](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46247675824), job `141298426015`, FAIL at QA-owned PAY-0745 `clearPending(true/false)` assertion.
- Full: [#46247675965](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46247675965), validate job `141298562234`, FAIL at HND-0700 freshness because this source commit had not yet been recorded. This handover and the ledger now record it; a docs-head rerun is required.
- Mbed: [#46247675874](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46247675874), source contract job `141298750555` PASS; target builds pending at handover preparation.

## Readiness boundary

Host/CI evidence only. Physical GPIO/relay, coin acceptor, electrical recovery, LittleFS power-loss, 150 power cuts and 30-device/24-hour soak remain NOT TESTED. Signer/witness, v1→v2 migration, durable accounting/replay and independent QA/release signoff remain NOT ACCEPTED. HARDWARE ACCEPTED = NO; PRODUCTION READY = NO-GO.

**Next:** terminalize Mbed and docs-head Full; Master refreshes pins; CORE/QA reconcile authenticated controller and PAY-0745; retain deny-only behavior.

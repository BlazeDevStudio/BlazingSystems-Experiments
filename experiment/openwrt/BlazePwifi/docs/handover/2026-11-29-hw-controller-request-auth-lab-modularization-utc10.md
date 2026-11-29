# PHX-HARDWARE — Controller Request-Auth Lab Modularization

**Checkpoint:** 2026-11-29T10:54:34.181Z
**PR:** [#381](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/381) — OPEN / DRAFT / UNMERGED
**Branch:** `phoenix/hw-active-v06-poll-lab-modularize-20261128-utc22`
**Source/test commit:** `23ffa48cb4dd72423e7def4baa58984aa2463d0a`
**Parent:** #354@`fc842342596786e072630179acfbbc4feeb2ba02`

## Change

Split the Hardware-owned `controller_request_auth_guard_lab.py` into:

- `controller_request_auth_guard_lab_contract.py`: pure source-analysis contract and mutation helpers
- `controller_request_auth_guard_lab_cases.py`: board fixtures and negative mutation orchestration
- `controller_request_auth_guard_lab.py`: thin CLI entry point
- `controller_request_auth_guard_lab_module_contract.py`: AST ownership/import-boundary guard

The Poll workflow now checks module boundaries before running the request-auth lab. Existing behavior and nine negative mutations per board were preserved. No production firmware sketch, controller API, finance, pending journal, signer, witness, QA-owned source or COE destination changed.

## Exact-source CI

| Workflow | Exact result |
|---|---|
| [Poll #46254106467](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46254106467), job 141318724854 | PASS — module boundary; ESP8266/ESP32 contracts; 18/18 mutations rejected |
| [Mbed #46254106518](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46254106518) | 3/3 PASS — source contract 141318725453; core 3.3.13 141318725471; core 4.0.0 141318725331 |
| [Native #46254106482](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46254106482), job 141318725231 | FAIL — QA-owned PAY-0745 requires clearPending(true/false); no dummy calls added |
| [Full #46254106478](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46254106478) | CI-0701 PASS; HND-0700 FAIL before this handover update; 13/13 target/platform jobs PASS; downstream simulation/signing/publication skipped |

## Blockers and limits

- Active v0.6 poll-before-first-sample P0 remains OPEN (#177). This is lab cleanup, not a production-source fix.
- CORE owns authenticated controller producer semantics; QA owns PAY-0745 semantic assertions; Master owns cross-role integration pins.
- Physical coin ingress, GPIO/relay polarity, electrical pulse recovery, 150 power cuts, 30-device 24-hour soak, signer/witness, v1→v2 migration, durable accounting/replay and independent release signoff remain NOT TESTED or NOT ACCEPTED.
- Private Google Drive registry v11 is not available through the connected tools; no older registry substituted.

**Status:** CI VERIFIED (source contract, mutation lab, Mbed builds); SIMULATED (host-source checks); HARDWARE ACCEPTED = NO; PRODUCTION READY = NO-GO.

**Next:** rerun Poll and Full on the docs head; request Master pin refresh; retain deny-only admission.

# PHX-HARDWARE — POSIX process API boundary

**Updated:** 2026-12-01T21:56:00Z  
**Role:** PHX-HARDWARE  
**Repository:** `BlazeDevStudio/BlazingSystems-Experiments`  
**PR:** [#395 DRAFT](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/395), child of [#393](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/pull/393)  
**Branch:** `phoenix/hw-first-pulse-capture-restack-runtime-pin-modules-20261201-utc17`  
**Base SHA:** `da107d04c9606e420624e1b5e9bce22b8ad7389d`  
**Source/test SHA:** `a2e9133dc238922fab7348f39bcc90fb716be8d6`  
**Docs predecessor:** `05a59ee7ee2f0fdd076d89c773e4d3e1db35d904`

## Defect and fix

The runtime GPIO host-lab AST boundary rejected common subprocess and dynamic-execution APIs but allowed Python's built-in `posix` module and CPython's low-level `_posixsubprocess` module. `posix.system` and `posix.fork` can create processes outside the shared bounded process runner; `_posixsubprocess` exposes the lower-level fork/exec primitive.

The guard now rejects both import roots. Three AST-only failure-injection fixtures cover `posix.system`, `posix.fork` and `_posixsubprocess.fork_exec`. The snippets are parsed, never executed.

## Test-first and Poll evidence

- Test-only commit `83587bbee4dd7eb0a501bfab3bf9806c92e61164`; expected RED [Poll #46750701051](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46750701051), exact-source job `143012681097`, failed at the new module-boundary mutation as intended.
- Fix commit `a2e9133dc238922fab7348f39bcc90fb716be8d6`.
- Source-head Poll [#46750809782](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46750809782) SUCCESS 3/3.
- Docs-head push Poll [#46752752547](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46752752547) and PR Poll [#46752759549](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46752759549) both SUCCESS 3/3, including exact-source and ESP32 PSA 3.3.13/4.0.0.

## Terminal Full result

- Full [#46752759605](https://github.com/BlazeDevStudio/BlazingSystems-Experiments/actions/runs/46752759605) terminal FAILURE: CI-0701 `143020224025` PASS; mandatory handover freshness PASS; validation `143020412294` FAIL at Controller protocol parity.
- All **14/14 target/platform jobs PASS**, including ESP32 `143020412412` and Android `143020412272`. The earlier ESP32 package-server HTTP 500 belonged to a superseded run; it did not recur at this docs head.
- Downstream update bundle, V04 simulations, signing handoff, prerelease, candidate gate, release and publication jobs are skipped after the parity failure.
- Candidate sketches intentionally omit `config_revision`, declare register/poll unauthenticated, and keep `coinEnabled=false`. Main CGI register/poll returns nested `config_revision` but no controller `response_sig`; member signatures are separate. QA owns deny-only test correction; CORE owns authenticated producer contract/golden vectors.

## Scope and readiness

No `.ino` or `.h` firmware, shared controller API, CGI, journal, finance, signer, witness, migration, relay or coin-admission source changed. No device flashing/reset, live money, customer data, production migration, signing or deployment occurred.

Host-lab AST regression: **CI VERIFIED**. Docs-head Polls: **CI VERIFIED**. Target/platform matrix: **CI VERIFIED 14/14**. Full integration: **BLOCKED at Controller protocol parity**. Physical GPIO/electrical acceptance, LittleFS power-loss recovery, 150 power cuts and 30-device/24-hour soak: **NOT TESTED**. Protected anti-rollback signer/witness, v1-to-v2 migration, durable accounting/replay and independent QA/release signoff: **NOT ACCEPTED**. Coin/relay remain DENIED; HARDWARE ACCEPTED = NO; PRODUCTION READY = NO-GO.

## Next exact action

Request PHX-QA deny-only parity correction and PHX-CORE authenticated controller response contract/golden vectors. PHX-HARDWARE next addresses Master-assigned PR #394 base-metadata reconciliation after current #395 handover/PR status is refreshed. Keep PR #395 DRAFT and do not merge/deploy.
